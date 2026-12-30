// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "motions.hpp"

#include <algorithm>
#include <unordered_map>
#include <unordered_set>
#include <vector>

#include <common/random.hpp>

#include "battle.hpp"
#include "clif.hpp"
#include "map.hpp"
#include "mob.hpp"
#include "pc.hpp"
#include "status.hpp"
#include "unit.hpp"

/// How often everybody on a map is told what holds there, and looked at whether they stand still, in milliseconds
constexpr int32 MOTION_INTERVAL = 1000;

/// Where somebody was last seen, and for how many seconds they've been there
struct s_stood {
	int16 x, y;
	int32 seconds;
};

/// Everybody on a map where nobody may stand still, by their ID
static std::unordered_map<int32, s_stood> stood;

/// The motions somebody is under, a bit for each e_motion
int32 motion_rules(const block_list &bl)
{
	const status_change *sc = status_get_sc(&bl);
	const status_change_entry *sce = sc != nullptr ? sc->getSCE(SC_MOTION) : nullptr;

	return sce != nullptr ? sce->val1 : 0;
}

/// How fast somebody walks, where nobody may run
int32 motion_speed(const block_list &bl, int32 speed)
{
	return motion_rules(bl) & MOTION_SLOW ? std::max(speed, MOTION_WALK) : speed;
}

/// A player's bonuses where nobody is kept waiting (status_calc_pc_sub)
void motion_bonuses(map_session_data &sd)
{
	if ((motion_rules(sd) & MOTION_QUICK) == 0)
		return;
	pc_bonus(&sd, SP_ASPD_RATE, MOTION_ASPD);
	pc_bonus(&sd, SP_VARCASTRATE, -MOTION_CAST);
	pc_bonus(&sd, SP_FIXCASTRATE, -MOTION_CAST);
	pc_bonus(&sd, SP_DELAYRATE, -MOTION_CAST);
}

/// A hit, where everybody hits harder or the first blow counts double, for whoever gives it or takes it. A player can
/// also have a first blow of their own (bFirstBlow).
int64 motion_damage(const block_list &src, const block_list &bl, int64 damage)
{
	if (damage <= 0 || src.id == bl.id)
		return damage;

	const int32 rules = motion_rules(src) | motion_rules(bl);

	if (rules & MOTION_HARD)
		damage += damage * MOTION_HARDER / 100;
	if (status_get_hp(&bl) < status_get_max_hp(&bl))
		return damage;
	if (rules & MOTION_FIRST)
		damage *= 2;

	const map_session_data *sd = BL_CAST(BL_PC, battle_get_master(&src));

	return sd != nullptr && bl.type == BL_MOB ? damage + damage * sd->bonus.first_blow / 100 : damage;
}

/// Somebody who may not stand still has been seen again.
static void motion_stands(block_list &bl)
{
	const auto [found, added] = stood.try_emplace(bl.id, s_stood{ bl.x, bl.y, 0 });
	s_stood &here = found->second;

	if (added || here.x != bl.x || here.y != bl.y) {
		here = { bl.x, bl.y, 0 };
		return;
	}
	if (++here.seconds < MOTION_STANDS)
		return;

	const int64 most = status_get_max_hp(&bl);
	const bool player = bl.type == BL_PC;
	const int64 left = status_get_hp(&bl) - most * (player ? MOTION_PLAYER_KEEPS : MOTION_MONSTER_KEEPS) / 100;
	const bool boss = !player && status_bl_has_mode(&bl, MD_STATUSIMMUNE);

	if (left <= 0 || (player && reinterpret_cast<map_session_data &>(bl).npc_id != 0)
		|| unit_bl2ud(&bl)->immune_attack)
		return;
	status_zap(&bl, std::min(left, most * MOTION_COSTS / (boss ? 100 * MOTION_BOSS : 100)), 0);
	clif_specialeffect(&bl, EF_BASH, AREA);
}

static int32 motion_sub(block_list *bl, va_list ap)
{
	const int32 rules = va_arg(ap, int32);

	if (status_isdead(*bl))
		return 0;
	if (motion_rules(*bl) != rules) {
		if (rules == 0)
			status_change_end(bl, SC_MOTION);
		else
			sc_start(bl, bl, SC_MOTION, 100, rules, INFINITE_TICK);
	}
	if (rules & MOTION_RESTLESS)
		motion_stands(*bl);
	return 1;
}

static TIMER_FUNC(motion_timer)
{
	static std::unordered_set<int16> ruled;	// the maps where somebody can still be under a motion
	bool restless = false;

	for (int16 m = 0; m < map_num; m++) {
		const map_data *mapdata = map_getmapdata(m);
		const int32 rules = mapdata != nullptr && mapdata->users > 0 ? std::max(map_getmapflag(m, MF_MOTION), 0) : 0;

		if (rules == 0 && ruled.erase(m) == 0)
			continue;
		if (rules != 0)
			ruled.insert(m);
		restless |= (rules & MOTION_RESTLESS) != 0;
		map_foreachinmap(motion_sub, m, BL_CHAR, rules);
	}
	if (!restless)
		stood.clear();
	return 0;
}

static std::vector<mob_data *> motion_voters(int16 m)
{
	std::vector<mob_data *> voters;

	map_foreachinmap([](block_list *bl, va_list ap) -> int32 {
		mob_data *md = reinterpret_cast<mob_data *>(bl);

		if (md->db->votes != VOTES_NEVER && !status_isdead(*md))
			va_arg(ap, std::vector<mob_data *> *)->push_back(md);
		return 0;
	}, m, BL_MOB, &voters);
	return voters;
}

/// How a monster votes on the motion that has been called, VOTES_AYE or VOTES_NAY, or VOTES_NEVER if it doesn't
uint8 motion_side(const mob_data &md)
{
	if (!md.vote.called)
		return VOTES_NEVER;

	const mob_data *whip = md.vote.whip != 0 ? map_id2md(md.vote.whip) : nullptr;

	return whip != nullptr && !status_isdead(*whip) ? whip->vote.side : md.vote.side;
}

/// Shows how a monster votes: with an O or an X, and under its name.
static void motion_show(mob_data &md)
{
	if (const uint8 side = motion_side(md); side != VOTES_NEVER)
		clif_emotion(md, side == VOTES_AYE ? ET_O : ET_X);
	clif_name_area(&md);
}

/// Calls a motion, or is done with it. Whoever is there now has a vote, unless they're next to somebody who abstains.
void motion_call(int16 m, bool open)
{
	const std::vector<mob_data *> voters = motion_voters(m);
	uint8 told = rnd_chance(50, 100) ? VOTES_AYE : VOTES_NAY;	// what the next Whip says: they split evenly
	const auto close = [&voters](const mob_data &md, e_votes votes, int32 cells) -> const mob_data * {
		const auto found = std::find_if(voters.begin(), voters.end(), [&](const mob_data *other) {
			return other != &md && other->db->votes == votes && distance_bl(other, &md) <= cells
				&& (votes != VOTES_WHIP || other->vote.called);
		});

		return found != voters.end() ? *found : nullptr;
	};

	for (mob_data *md : voters) {
		md->vote = {};
		if (!open || md->db->votes == VOTES_ABSTAIN || close(*md, VOTES_ABSTAIN, MOTION_ABSTAIN_CELLS) != nullptr)
			continue;
		md->vote.called = true;
		md->vote.side = md->db->votes;
		if (md->db->votes == VOTES_WHIP) {
			md->vote.side = told;
			told = told == VOTES_AYE ? VOTES_NAY : VOTES_AYE;
		}
	}
	for (mob_data *md : voters) {
		if (md->vote.called && md->db->votes != VOTES_WHIP) {
			if (const mob_data *whip = close(*md, VOTES_WHIP, MOTION_WHIP_CELLS); whip != nullptr)
				md->vote.whip = whip->id;
		}
		motion_show(*md);
	}
}

/// How many votes a side of the motion has
int32 motion_votes(int16 m, uint8 side)
{
	int32 votes = 0;

	for (const mob_data *md : motion_voters(m)) {
		if (motion_side(*md) == side)
			votes += md->elite == MOBELITE_LEADER ? MOTION_ELITE_VOTES : 1;
	}
	return votes;
}

/// A monster has fallen. If it was a Whip, whoever it told how to vote is free to do as they like.
void motion_fallen(mob_data &md)
{
	const bool whip = md.db->votes == VOTES_WHIP && md.vote.called;

	md.vote = {};
	if (!whip)
		return;
	for (mob_data *other : motion_voters(md.m)) {
		if (other->vote.whip != md.id)
			continue;
		other->vote.whip = 0;
		motion_show(*other);
	}
}

void do_init_motions()
{
	add_timer_func_list(motion_timer, "motion_timer");
	add_timer_interval(gettick() + MOTION_INTERVAL, motion_timer, 0, 0, MOTION_INTERVAL);
}
