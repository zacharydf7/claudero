// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "evening.hpp"

#include <algorithm>
#include <memory>
#include <unordered_map>
#include <unordered_set>

#include "battle.hpp"
#include "clif.hpp"
#include "map.hpp"
#include "mob.hpp"
#include "pc.hpp"
#include "shadow.hpp"
#include "skill.hpp"
#include "status.hpp"
#include "unit.hpp"

/// How often players' shadows are looked at, and what mends others, in milliseconds
constexpr int32 EVENING_INTERVAL = 200;
constexpr t_tick EVENING_MENDS_EVERY = 1000;

/// Something on its way down: who drops, onto whom, and the picture of the mark
struct s_drop {
	int32 player = 0;
	int32 picture = 0;
	int16 m = -1, x = 0, y = 0;
};

/// The monsters that are out of sight, and the drops by the timers they land with
static std::unordered_set<int32> aloft;
static std::unordered_map<int32, s_drop> drops;

/// Whether a monster can see somebody as far as the sun goes: what faces it sees nothing to the east.
bool evening_sees(const block_list &src, const block_list &target)
{
	const mob_data *md = BL_CAST(BL_MOB, &src);

	return md == nullptr || md->db->evening != EVENING_FACES || target.x <= md->x || map_getmapflag(md->m, MF_SHADOWS) <= 0;
}

/// A hit from where a monster isn't looking: it turns to whoever it fights, so that's more than 45 degrees to either side.
/// Some take more from there, and a player's gear can be worth more (bFromBehind).
int64 evening_damage(const block_list &src, const block_list &bl, int64 damage)
{
	const mob_data *md = BL_CAST(BL_MOB, &bl);
	const block_list *master = battle_get_master(&src);

	if (md == nullptr || damage <= 0 || master == nullptr || map_check_dir(map_calc_dir(&bl, master->x, master->y), md->ud.dir) == 0)
		return damage;

	const map_session_data *sd = BL_CAST(BL_PC, master);

	return damage + damage * ((md->db->evening == EVENING_TREADS ? EVENING_BLIND_SIDE : 0)
		+ (sd != nullptr ? sd->bonus.from_behind : 0)) / 100;
}

/// Hides a monster that hasn't dropped yet, or shows it. The client learns about it when it appears.
static void evening_hide(mob_data &md, bool hide)
{
	md.evening.aloft = hide;
	md.ud.immune_attack = hide;
	if (hide) {
		md.sc.option |= OPTION_CLOAK;
		aloft.insert(md.id);
	} else {
		md.sc.option &= ~OPTION_CLOAK;
		aloft.erase(md.id);
	}
}

/// A monster spawns, on the ground or above it.
void evening_spawn(mob_data &md)
{
	md.evening = {};
	if (md.db->evening == EVENING_CLIMBS || md.db->evening == EVENING_DROPS)
		evening_hide(md, md.db->evening == EVENING_CLIMBS || map_getmapflag(md.m, MF_SHADOWS) > 0);
}

/// Whether a monster does nothing yet, because it's still out of sight.
bool evening_waits(const mob_data &md)
{
	return md.evening.aloft;
}

/// Whether a monster stands on a player's shadow.
static bool evening_under(const map_session_data &sd, const mob_data &md)
{
	return md.m == sd.m && md.y == sd.y && md.x > sd.x && md.x - sd.x <= EVENING_PLAYER && !shadow_shade(sd.m, sd.x, sd.y);
}

/// The monster lands where its mark was, whether or not the player is still there.
static TIMER_FUNC(evening_lands)
{
	const auto found = drops.find(tid);

	if (found == drops.end())
		return 0;

	const s_drop drop = found->second;

	drops.erase(found);
	if (std::shared_ptr<s_skill_unit_group> group = skill_id2group(drop.picture); group != nullptr)
		skill_delunitgroup(group);

	mob_data *md = map_id2md(id);

	if (md == nullptr || md->prev == nullptr || !md->evening.aloft || status_isdead(*md) || md->m != drop.m)
		return 0;
	evening_hide(*md, false);
	unit_warp(md, drop.m, drop.x, drop.y, CLR_OUTSIGHT);
	clif_specialeffect(md, EF_EARTHHIT, AREA);
	if (const map_session_data *sd = map_id2sd(drop.player); sd != nullptr && sd->prev != nullptr && !pc_isdead(sd) && sd->m == md->m)
		md->target_id = sd->id;
	return 0;
}

/// Sends the nearest monster that's still out of sight down onto a player's shadow, or up behind them.
static void evening_drop(map_session_data &sd, t_tick tick)
{
	mob_data *nearest = nullptr;
	const bool shadow = map_getmapflag(sd.m, MF_SHADOWS) > 0 && !shadow_shade(sd.m, sd.x, sd.y)
		&& map_getcell(sd.m, sd.x + 1, sd.y, CELL_CHKPASS);
	// A run waits for the last one of a pack, so that one has to come even when nobody walks right past it.
	const int32 reach = map_getmapdata(sd.m)->instance_id > 0 ? AREA_SIZE : EVENING_DROP_REACH;

	if (DIFF_TICK(sd.trodden.dropped, tick) > 0)
		return;
	for (const int32 id : aloft) {
		mob_data *md = map_id2md(id);

		if (md == nullptr || md->m != sd.m || md->prev == nullptr || DIFF_TICK(md->evening.next, tick) > 0
			|| (md->db->evening == EVENING_DROPS && !shadow) || !check_distance_bl(md, &sd, reach))
			continue;
		if (nearest == nullptr || distance_bl(md, &sd) < distance_bl(nearest, &sd))
			nearest = md;
	}
	if (nearest == nullptr)
		return;

	s_drop drop = { sd.id, 0, sd.m, static_cast<int16>(sd.x + 1), sd.y };

	if (nearest->db->evening == EVENING_CLIMBS) {
		const uint8 facing = unit_getdir(&sd);

		drop.x = sd.x - dirx[facing];
		drop.y = sd.y - diry[facing];
		if (!map_getcell(sd.m, drop.x, drop.y, CELL_CHKPASS)) {
			drop.x = sd.x;
			drop.y = sd.y;
		}
	}
	if (std::shared_ptr<s_skill_unit_group> group = skill_initpicture(sd, 1, UNT_MANHOLE); group != nullptr) {
		drop.picture = group->group_id;
		skill_initunit(group, 0, drop.x, drop.y, 0, 0, false, 1, -1);
	}
	sd.trodden.dropped = tick + EVENING_DROP_RESTS;
	nearest->evening.next = tick + EVENING_DROP_WARNS + EVENING_INTERVAL;
	drops[add_timer(tick + EVENING_DROP_WARNS, evening_lands, nearest->id, 0)] = drop;
}

/// A player can walk again, and can't be held for a while.
static void evening_free(map_session_data &sd, t_tick tick)
{
	sd.trodden.by = 0;
	sd.trodden.free_until = tick + EVENING_RESTS;
	status_change_end(&sd, SC_PINNED);
}

/// Holds a player while something stands on their shadow, and lets them go once it's gone or dead.
static void evening_tread(map_session_data &sd, t_tick tick)
{
	if (sd.trodden.by != 0) {
		const mob_data *held = map_id2md(sd.trodden.by);

		if (held == nullptr || held->prev == nullptr || status_isdead(*held) || pc_isdead(&sd) || !evening_under(sd, *held)
			|| DIFF_TICK(sd.trodden.until, tick) <= 0)
			evening_free(sd, tick);
		return;
	}
	if (pc_isdead(&sd) || DIFF_TICK(sd.trodden.free_until, tick) > 0 || sd.sc.hasSCE(SC_CAMP_DUMPLINGS))
		return;

	mob_data *found = nullptr;

	map_foreachinallrange([](block_list *bl, va_list ap) -> int32 {
		mob_data *md = reinterpret_cast<mob_data *>(bl);
		const map_session_data *player = va_arg(ap, const map_session_data *);

		if ((md->db->evening == EVENING_DROPS || md->db->evening == EVENING_TREADS) && !md->evening.aloft
			&& status_has_mode(&md->status, MD_CANMOVE) && !status_isdead(*md) && evening_under(*player, *md))
			*va_arg(ap, mob_data **) = md;
		return 0;
	}, &sd, EVENING_PLAYER, BL_MOB, &sd, &found);
	if (found == nullptr)
		return;
	sd.trodden.by = found->id;
	sd.trodden.until = tick + EVENING_HOLDS;
	unit_stop_walking(&sd, USW_FIXPOS);
	sc_start(found, &sd, SC_PINNED, 100, 1, EVENING_HOLDS);
	clif_showscript(&sd, "It's on my shadow. I can't move!", SELF);
}

/// The monster that needs mending most, close to the one that mends: the one with the least of its HP left.
static mob_data *evening_hurt(mob_data &mender)
{
	mob_data *worst = nullptr;

	map_foreachinallrange([](block_list *bl, va_list ap) -> int32 {
		mob_data *md = reinterpret_cast<mob_data *>(bl);
		const mob_data *self = va_arg(ap, const mob_data *);
		mob_data *&found = *va_arg(ap, mob_data **);

		if (md == self || status_isdead(*md) || md->db->evening == EVENING_MENDS || shadow_length(*md) <= 0)
			return 0;
		if (found == nullptr || static_cast<int64>(md->status.hp) * found->status.max_hp
			< static_cast<int64>(found->status.hp) * md->status.max_hp)
			found = md;
		return 0;
	}, &mender, EVENING_MEND_REACH, BL_MOB, &mender, &worst);
	return worst;
}

/// What mends goes to stand on a shadow, and heals whose it is once a second from there.
static void evening_mend(mob_data &md, t_tick tick)
{
	if (DIFF_TICK(md.evening.next, tick) > 0 || md.sc.cant.move)
		return;
	md.evening.next = tick + EVENING_MENDS_EVERY;

	mob_data *worst = evening_hurt(md);

	if (worst == nullptr)
		return;
	if (!shadow_under(*worst, md)) {
		unit_walktoxy(&md, worst->x + 1, worst->y, 0);
		return;
	}
	if (worst->status.hp >= worst->status.max_hp)
		return;
	status_percent_heal(worst, worst->db->get_bosstype() == BOSSTYPE_NONE ? EVENING_MEND : EVENING_MEND_BOSS, 0);
	clif_specialeffect(worst, EF_HEAL, AREA);
}

static TIMER_FUNC(evening_timer)
{
	for (auto it = aloft.begin(); it != aloft.end();) {
		const mob_data *md = map_id2md(*it);

		it = md == nullptr || !md->evening.aloft ? aloft.erase(it) : std::next(it);
	}
	map_foreachpc([](map_session_data *sd, va_list ap) -> int32 {
		const t_tick now = va_arg(ap, t_tick);

		const bool sun = map_getmapflag(sd->m, MF_SHADOWS) > 0;

		if (sd->prev == nullptr)
			return 0;
		if (sun || sd->trodden.by != 0)
			evening_tread(*sd, now);
		if (pc_isdead(sd))
			return 0;
		if (!aloft.empty())
			evening_drop(*sd, now);
		if (!sun)
			return 0;
		map_foreachinallrange([](block_list *bl, va_list args) -> int32 {
			mob_data *md = reinterpret_cast<mob_data *>(bl);

			if (md->db->evening == EVENING_MENDS && !status_isdead(*md))
				evening_mend(*md, va_arg(args, t_tick));
			return 0;
		}, sd, AREA_SIZE, BL_MOB, now);
		return 0;
	}, tick);
	return 0;
}

void do_init_evening()
{
	add_timer_func_list(evening_lands, "evening_lands");
	add_timer_func_list(evening_timer, "evening_timer");
	add_timer_interval(gettick() + EVENING_INTERVAL, evening_timer, 0, 0, EVENING_INTERVAL);
}
