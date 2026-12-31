// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "followed.hpp"

#include <algorithm>
#include <tuple>
#include <unordered_set>
#include <utility>
#include <vector>

#include "battle.hpp"
#include "clif.hpp"
#include "ink.hpp"
#include "map.hpp"
#include "mob.hpp"
#include "path.hpp"
#include "pc.hpp"
#include "status.hpp"
#include "unit.hpp"

/// How often the gods call, count and get their HP back, in milliseconds
constexpr int32 FOLLOWED_INTERVAL = 1000;

/// The gods that are alive, and the monsters that trail a player
static std::unordered_set<int32> gods, trailing;

/// A god's followers on its map
static std::vector<mob_data *> followed_all(const mob_data &god)
{
	std::vector<mob_data *> found;

	map_foreachinmap([](block_list *bl, va_list ap) -> int32 {
		mob_data *md = reinterpret_cast<mob_data *>(bl);

		if (md->faith.believes && md->master_id == va_arg(ap, int32) && !status_isdead(*md))
			va_arg(ap, std::vector<mob_data *> *)->push_back(md);
		return 0;
	}, god.m, BL_MOB, god.id, &found);
	return found;
}

/// Whether a follower is close enough to its god to count. What's stopped (SC_STOPPED) or cut off from it helps nobody.
static bool followed_counts(const mob_data &god, const mob_data &md)
{
	return check_distance_bl(&god, &md, FOLLOWED_CELLS) && !md.sc.hasSCE(SC_STOPPED) && !ink_apart(god, md);
}

/// Counts a god's followers again, and shows how many there are after its name.
static void followed_count(mob_data &god, const std::vector<mob_data *> &followers)
{
	const auto near = std::count_if(followers.begin(), followers.end(),
		[&god](const mob_data *md) { return followed_counts(god, *md); });
	const uint8 counting = static_cast<uint8>(std::min<int64>(near, UINT8_MAX));

	if (counting == god.faith.followers)
		return;
	god.faith.followers = counting;
	clif_name_area(&god);
}

/// Whether a monster is free to answer a god's call.
static bool followed_answers(const mob_data &md)
{
	return md.db->followers == 0 && md.master_id == 0 && md.target_id == 0 && md.faith.trails == 0
		&& md.special_state.ai == AI_NONE && !md.dummy && !status_isdead(md) && status_has_mode(&md.status, MD_CANMOVE)
		&& !status_has_mode(&md.status, MD_STATUSIMMUNE);
}

/// A god calls the nearest monster that's free.
static mob_data *followed_call(mob_data &god)
{
	mob_data *nearest = nullptr;

	map_foreachinallrange([](block_list *bl, va_list ap) -> int32 {
		mob_data *md = reinterpret_cast<mob_data *>(bl);
		const block_list *caller = va_arg(ap, block_list *);
		mob_data *&best = *va_arg(ap, mob_data **);

		if (followed_answers(*md) && (best == nullptr || distance_bl(caller, md) < distance_bl(caller, best)))
			best = md;
		return 0;
	}, &god, FOLLOWED_CALL, BL_MOB, &god, &nearest);
	if (nearest == nullptr)
		return nullptr;
	nearest->master_id = god.id;
	nearest->faith.believes = true;
	clif_emotion(*nearest, ET_THROB);
	return nearest;
}

/// How many of a god's followers make a difference to it
static int32 followed_strength(const mob_data &god)
{
	return std::min<int32>(god.faith.followers, FOLLOWED_MOST);
}

/// Gives a god the HP its followers are worth this second. Critical Wounds takes its part, as of a healing skill.
static void followed_heal(mob_data &god)
{
	if (god.faith.followers == 0 || god.status.hp >= god.status.max_hp || god.sc.hasSCE(SC_STOPPED)
		|| status_has_mode(&god.status, MD_STATUSIMMUNE))
		return;

	int64 heal = static_cast<int64>(god.status.max_hp) * followed_strength(god) * FOLLOWED_HEAL / 100;

	if (const status_change_entry *wound = god.sc.getSCE(SC_CRITICALWOUND); wound != nullptr)
		heal -= heal * wound->val2 / 100;
	if (heal > 0)
		status_heal(&god, heal, 0, 0);
}

/// Tells a player how many monsters trail them, with the time that's left for the last one.
static void followed_show(int32 player_id)
{
	map_session_data *sd = map_id2sd(player_id);
	int32 count = 0;
	t_tick until = 0;

	if (sd == nullptr)
		return;
	for (const int32 id : trailing) {
		if (const mob_data *md = map_id2md(id); md != nullptr && md->faith.trails == player_id) {
			count++;
			until = std::max(until, md->faith.until);
		}
	}

	const status_change_entry *now = sd->sc.getSCE(SC_FOLLOWING);

	if (count == (now != nullptr ? now->val1 : 0))
		return;
	if (count > 0)
		sc_start(sd, sd, SC_FOLLOWING, 100, count, std::max<t_tick>(until - gettick(), 1));
	else
		status_change_end(sd, SC_FOLLOWING);
}

/// A monster spawns without a god, and with the gods if it is one.
void followed_spawn(mob_data &md)
{
	followed_free(md);
	md.faith = {};
	if (md.db->followers > 0)
		gods.insert(md.id);
}

/// A god trades places with one of the followers that count, whichever it is.
static TIMER_FUNC(followed_swap)
{
	mob_data *god = map_id2md(id);

	if (god == nullptr || god->prev == nullptr || status_isdead(*god))
		return 0;

	std::vector<mob_data *> followers = followed_all(*god);

	followers.erase(std::remove_if(followers.begin(), followers.end(),
		[god](const mob_data *md) { return !followed_counts(*god, *md); }), followers.end());
	if (followers.empty())
		return 0;

	mob_data &follower = *followers[rnd() % followers.size()];
	const int16 x = god->x, y = god->y, fx = follower.x, fy = follower.y;

	god->faith.swapped = tick;
	for (const auto &[md, to_x, to_y] : { std::make_tuple(god, fx, fy), std::make_tuple(&follower, x, y) }) {
		unit_stop_walking(md, USW_NONE);
		if (unit_movepos(md, to_x, to_y, 0, false))
			clif_slide(*md, to_x, to_y);
		clif_specialeffect(md, EF_SMOKE, AREA);
	}
	return 0;
}

/// Something hit a monster: a god is fighting now, and one that trails a player is an ordinary monster again. A hard hit
/// on a god that swaps finds a follower in its place a moment later.
void followed_hurt(mob_data &md, int64 damage)
{
	if (md.db->followers > 0) {
		md.faith.hurt = gettick();
		if (md.db->swaps && damage * 100 >= static_cast<int64>(md.status.max_hp) * SWAPPED_HIT
			&& DIFF_TICK(gettick(), md.faith.swapped) >= SWAPPED_AGAIN)
			add_timer(gettick(), followed_swap, md.id, 0);
	} else if (md.faith.trails != 0)
		followed_free(md);
}

/// How many monsters are around a player with bCrowdRate
static int32 followed_crowd(map_session_data &sd)
{
	if (sd.crowd.at != gettick()) {
		sd.crowd.at = gettick();
		sd.crowd.count = map_foreachinallrange([](block_list *bl, va_list ap) -> int32 {
			return battle_check_target(va_arg(ap, block_list *), bl, BCT_ENEMY) > 0 && !status_isdead(*bl) ? 1 : 0;
		}, &sd, CROWD_CELLS, BL_MOB, &sd);
	}
	return std::min(sd.crowd.count, sd.bonus.crowd_most);
}

/// What's left of a hit on a god that its followers stand by, or what a player's hit comes to with some of their own
/// (SC_FOLLOWING), and with gear that counts the target's (bFollowedRate), the monsters around them (bCrowdRate) or
/// whether the target is on a thread (bTiedRate, thread.hpp).
int64 followed_damage(const block_list &src, const block_list &bl, int64 damage)
{
	if (damage <= 0)
		return damage;

	const int32 followers = bl.type == BL_MOB ? followed_strength(static_cast<const mob_data &>(bl)) : 0;
	const block_list *master = battle_get_master(&src);
	map_session_data *sd = map_id2sd(master != nullptr ? master->id : src.id);
	int32 rate = 100;

	if (sd != nullptr) {
		if (const status_change_entry *sce = sd->sc.getSCE(SC_FOLLOWING); sce != nullptr)
			rate += FOLLOWING_HARDER * std::min(sce->val1, FOLLOWED_MOST);
		rate += sd->bonus.followed_rate * followers;
		if (sd->bonus.crowd_rate != 0)
			rate += sd->bonus.crowd_rate * followed_crowd(*sd) / sd->bonus.crowd_most;
		if (bl.type == BL_MOB && static_cast<const mob_data &>(bl).thread != 0)
			rate += sd->bonus.tied_rate;
	}
	damage -= damage * FOLLOWED_GUARD * followers / 100;
	return damage * rate / 100;
}

/// The percent more EXP a god gives for the followers it still has
int32 followed_exp(const mob_data &md)
{
	return FOLLOWED_EXP * followed_strength(md);
}

/// What's left of a monster's healing when somebody close has eaten a Squid-ink crumble (SC_CAMP_CRUMB)
int64 followed_crumbs(const block_list &bl, int64 heal)
{
	const int32 eaters = map_foreachinallrange([](block_list *near, va_list) -> int32 {
		return map_id2sd(near->id)->sc.hasSCE(SC_CAMP_CRUMB) && !status_isdead(*near) ? 1 : 0;
	}, &bl, CRUMB_CELLS, BL_PC);

	return eaters > 0 ? heal * CRUMB_LEFT / 100 : heal;
}

/// Makes a follower, or a monster that trails a player, an ordinary one again.
void followed_free(mob_data &md)
{
	if (md.faith.believes) {
		mob_data *god = map_id2md(md.master_id);

		md.faith.believes = false;
		md.master_id = 0;
		if (god != nullptr && !status_isdead(*god))
			followed_count(*god, followed_all(*god));
	}
	if (md.faith.trails != 0) {
		const int32 player_id = std::exchange(md.faith.trails, 0);

		trailing.erase(md.id);
		followed_show(player_id);
	}
}

/// Has a monster believe in a god right away, called or not (setunitdata UMOB_GOD). 0 for no god.
void followed_join(mob_data &md, int32 god_id)
{
	const mob_data *god = map_id2md(god_id);

	followed_free(md);
	if (god == nullptr || god->db->followers == 0 || status_isdead(*god) || god->id == md.id)
		return;
	md.master_id = god_id;
	md.faith.believes = true;
}

/// Has a monster trail a player for a while (setunitdata UMOB_TRAILS), as after its god's death.
void followed_behind(mob_data &md, int32 player_id)
{
	const map_session_data *sd = map_id2sd(player_id);

	followed_free(md);
	if (sd == nullptr || md.db->followers > 0 || status_isdead(md))
		return;
	md.faith.trails = sd->id;
	md.faith.until = gettick() + FOLLOWING_TIME;
	trailing.insert(md.id);
	unit_stop_attack(&md);
	clif_emotion(md, ET_THROB);
	followed_show(sd->id);
}

/// An elite that still stood by a god takes its place: it's a god itself now, with all of its HP, and the others believe
/// in it. Nobody takes a boss's.
static bool followed_succeeded(const mob_data &god, const std::vector<mob_data *> &followers)
{
	const auto elite = std::find_if(followers.begin(), followers.end(), [&god](const mob_data *md) {
		return md->elite == MOBELITE_LEADER && followed_counts(god, *md);
	});

	if (elite == followers.end() || status_has_mode(&god.status, MD_STATUSIMMUNE))
		return false;

	mob_data &heir = **elite;
	const int32 target_id = heir.target_id;
	const uint16 droprate = heir.droprate, exprate = heir.exprate;

	heir.faith = {};
	heir.master_id = 0;
	heir.level = 0;	// status_calc_mob gives it the god's
	mob_class_change(&heir, god.mob_id);
	heir.status.hp = heir.status.max_hp;
	heir.droprate = droprate;
	heir.exprate = exprate;
	heir.target_id = target_id;
	gods.insert(heir.id);
	for (mob_data *md : followers) {
		if (md != &heir)
			followed_join(*md, heir.id);
	}
	clif_showscript(&heir, "My turn.", AREA);
	return true;
}

/// A god fell: an elite takes its place, or its followers that count trail whoever beat it. The others are ordinary
/// monsters again.
void followed_fallen(mob_data &god, block_list *src)
{
	if (god.db->followers == 0)
		return;
	gods.erase(god.id);

	const block_list *master = src != nullptr ? battle_get_master(src) : nullptr;
	const map_session_data *sd = BL_CAST(BL_PC, master != nullptr ? master : src);
	int32 left = sd != nullptr ? FOLLOWED_MOST : 0;
	const std::vector<mob_data *> followers = followed_all(god);

	if (sd != nullptr && followed_succeeded(god, followers))
		return;
	for (mob_data *md : followers) {
		md->faith.believes = false;
		md->master_id = 0;
		if (left == 0 || !followed_counts(god, *md))
			continue;
		left--;
		followed_behind(*md, sd->id);
	}
}

/// Walks a monster behind a player it trails, or works for (hats.hpp).
void followed_trail(mob_data &md, int32 player_id)
{
	map_session_data *sd = map_id2sd(player_id);

	md.target_id = md.attacked_id = md.norm_attacked_id = 0;
	if (sd != nullptr && sd->m == md.m && !check_distance_bl(&md, sd, MOB_SLAVEDISTANCE + 1) && unit_can_move(&md))
		unit_walktobl(&md, sd, MOB_SLAVEDISTANCE, 1);
}

/// Keeps a follower by its god, even where no player's close enough for monsters to move. Returns false for one that's
/// too far behind, which is an ordinary monster again.
static bool followed_keeps(mob_data &god, mob_data &md)
{
	if (!check_distance_bl(&god, &md, FOLLOWED_LOST)) {
		followed_free(md);
		return false;
	}
	if (md.target_id == 0 && !check_distance_bl(&god, &md, MOB_SLAVEDISTANCE + 1) && unit_can_move(&md))
		unit_walktobl(&md, &god, MOB_SLAVEDISTANCE, 1);
	return true;
}

static TIMER_FUNC(followed_timer)
{
	const std::unordered_set<int32> looking = gods, behind = trailing;

	for (const int32 id : looking) {
		mob_data *god = map_id2md(id);

		if (god == nullptr || god->db->followers == 0) {
			gods.erase(id);
			continue;
		}
		if (god->prev == nullptr || status_isdead(*god) || map_getmapdata(god->m)->users == 0)
			continue;

		std::vector<mob_data *> followers = followed_all(*god);

		followers.erase(std::remove_if(followers.begin(), followers.end(),
			[god](mob_data *md) { return !followed_keeps(*god, *md); }), followers.end());
		if (followers.size() < god->db->followers && god->target_id == 0
			&& DIFF_TICK(tick, god->faith.hurt) >= FOLLOWED_RESTS && DIFF_TICK(tick, god->faith.calls) >= 0) {
			if (mob_data *answered = followed_call(*god); answered != nullptr) {
				followers.push_back(answered);
				if (status_has_mode(&god->status, MD_STATUSIMMUNE))
					god->faith.calls = tick + FOLLOWED_BOSS_WAITS;
			}
		}
		followed_count(*god, followers);
		followed_heal(*god);
	}
	for (const int32 id : behind) {
		mob_data *md = map_id2md(id);
		const map_session_data *sd = md != nullptr ? map_id2sd(md->faith.trails) : nullptr;

		if (md != nullptr && (sd == nullptr || sd->m != md->m || pc_isdead(sd) || DIFF_TICK(tick, md->faith.until) >= 0))
			followed_free(*md);
	}
	return 0;
}

void do_init_followed()
{
	add_timer_func_list(followed_timer, "followed_timer");
	add_timer_interval(gettick() + FOLLOWED_INTERVAL, followed_timer, 0, 0, FOLLOWED_INTERVAL);
}
