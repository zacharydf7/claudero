// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "stopped.hpp"

#include <algorithm>
#include <utility>

#include "battle.hpp"
#include "clif.hpp"
#include "map.hpp"
#include "mob.hpp"
#include "pc.hpp"
#include "status.hpp"
#include "unit.hpp"

static TIMER_FUNC(stopped_land_timer);
static TIMER_FUNC(stopped_still_timer);

/// How often the players on maps with MF_STANDSTILL are looked at, in milliseconds
constexpr int32 STILL_INTERVAL = 200;

/**
 * Adds a hit on a unit to its pile.
 * @param src: Who hit it, nullptr for nobody
 * @return False if the unit isn't stopped, so the hit lands as usual
 */
bool stopped_pile(const block_list *src, block_list &bl, int64 damage, uint16 skill_id)
{
	const status_change *sc = status_get_sc(&bl);
	unit_data *ud = unit_bl2ud(&bl);

	if (sc == nullptr || ud == nullptr || !sc->hasSCE(SC_STOPPED))
		return false;

	const int32 src_id = src != nullptr ? src->id : 0;
	auto part = std::find_if(ud->pile.begin(), ud->pile.end(), [src_id](const s_piled &p) { return p.src_id == src_id; });

	if (part == ud->pile.end())
		part = ud->pile.insert(part, { src_id, 0, 0 });
	part->damage += damage;
	part->skill_id = skill_id;
	return true;
}

/**
 * A stopped unit starts again. Its pile lands a moment later, because a unit that dies is freed, and whoever ended the
 * status may still need it.
 */
void stopped_end(block_list &bl)
{
	unit_data *ud = unit_bl2ud(&bl);

	if (status_isdead(bl) || bl.prev == nullptr) {
		if (ud != nullptr)
			ud->pile.clear();
		return;
	}
	sc_start(&bl, &bl, SC_GOING, 100, 1, STOPPED_GOING);
	if (ud != nullptr && !ud->pile.empty())
		add_timer(gettick() + 1, stopped_land_timer, bl.id, 0);
}

/// Lands a unit's pile, each attacker's part as one hit of theirs.
static TIMER_FUNC(stopped_land_timer)
{
	block_list *bl = map_id2bl(id);
	unit_data *ud = unit_bl2ud(bl);

	if (ud == nullptr)
		return 0;

	mob_data *md = BL_CAST(BL_MOB, bl);

	if (md != nullptr)
		md->pile_landing = true;
	for (const s_piled &part : std::exchange(ud->pile, {})) {
		block_list *src = map_id2bl(part.src_id);
		const status_change *sc = status_get_sc(src);
		int32 rate = md != nullptr ? 100 : STOPPED_PLAYER;

		if (md != nullptr && sc != nullptr && sc->hasSCE(SC_CAMP_FOAM))
			rate += sc->getSCE(SC_CAMP_FOAM)->val1;

		const int64 damage = std::max<int64>(part.damage * rate / 100, 1);

		if (bl->prev == nullptr || status_isdead(*bl))
			return 0;
		clif_damage(*bl, *bl, tick, 0, 0, damage, 1, DMG_ENDURE, 0, false);
		battle_fix_damage(src, bl, damage, 1, part.skill_id);
		if (map_id2bl(id) != bl)	// It died and won't be back.
			return 0;
	}
	if (md != nullptr)
		md->pile_landing = false;
	return 0;
}

/// Stops a monster for the player standing still near it.
static int32 stopped_hold_sub(block_list *bl, va_list ap)
{
	map_session_data *sd = va_arg(ap, map_session_data *);

	if (battle_check_target(sd, bl, BCT_ENEMY) <= 0 || !sc_start(sd, bl, SC_STOPPED, 100, sd->id, STOPPED_HOLD))
		return 0;
	sd->still.held.push_back(bl->id);
	return 1;
}

/// The monsters that stopped for a player start again.
static void stopped_release(map_session_data &sd)
{
	for (const int32 id : std::exchange(sd.still.held, {})) {
		mob_data *md = map_id2md(id);
		const status_change_entry *sce = md != nullptr ? md->sc.getSCE(SC_STOPPED) : nullptr;

		if (sce != nullptr && sce->val1 == sd.id)
			status_change_end(md, SC_STOPPED);
	}
}

static int32 stopped_still_sub(map_session_data *sd, va_list ap)
{
	const t_tick tick = va_arg(ap, t_tick);
	const int32 cells = map_getmapflag(sd->m, MF_STANDSTILL);
	s_still &still = sd->still;

	// Being stopped isn't standing still, or whatever stops a player would stop everything around them too.
	if (cells <= 0 || pc_isdead(sd) || sd->sc.hasSCE(SC_STOPPED) || sd->ud.walktimer != INVALID_TIMER || sd->m != still.m
		|| sd->x != still.x || sd->y != still.y) {
		stopped_release(*sd);
		still.m = sd->m;
		still.x = sd->x;
		still.y = sd->y;
		still.since = tick;
		return 0;
	}
	if (DIFF_TICK(tick, still.since) >= STOPPED_STILL)
		map_foreachinrange(stopped_hold_sub, sd, cells, BL_MOB, sd);
	return 1;
}

static TIMER_FUNC(stopped_still_timer)
{
	map_foreachpc(stopped_still_sub, tick);
	return 0;
}

void do_init_stopped()
{
	add_timer_func_list(stopped_land_timer, "stopped_land_timer");
	add_timer_func_list(stopped_still_timer, "stopped_still_timer");
	add_timer_interval(gettick() + STILL_INTERVAL, stopped_still_timer, 0, 0, STILL_INTERVAL);
}
