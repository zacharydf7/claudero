// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "ending.hpp"

#include <algorithm>
#include <deque>
#include <unordered_map>
#include <unordered_set>

#include "battle.hpp"
#include "clif.hpp"
#include "map.hpp"
#include "mob.hpp"
#include "pc.hpp"
#include "status.hpp"
#include "struck.hpp"
#include "unit.hpp"

/// How often those that block look where their players are going, in milliseconds
constexpr int32 ENDING_INTERVAL = 200;
/// The longest a map remembers a hit
constexpr t_tick ENDING_REMEMBERS = 60000;

/// Something that happens in a moment, where a monster fell or a player is going
struct s_upcoming {
	int16 m = -1, x = 0, y = 0;
	int32 by = 0; ///< Who killed the monster, or the player it's after
};

/// The hits that each map a script has asked about (hardesthit) remembers: every one is less hard than those before it
static std::unordered_map<int16, std::deque<s_hit>> hits;
/// The monsters alive that block, and what they and those that burst have started, by its timer
static std::unordered_set<int32> blockers;
static std::unordered_map<int32, s_upcoming> moments;

/// Somebody hits a monster. A hit that isn't as hard as a later one can never be the hardest again, so it's forgotten.
void ending_hit(const mob_data &md, const block_list *src, int32 damage)
{
	const auto found = hits.find(md.m);
	const block_list *master = src != nullptr ? battle_get_master(src) : nullptr;

	if (found == hits.end() || master == nullptr || master->type != BL_PC || EndingBlow::lands())
		return;

	std::deque<s_hit> &map = found->second;
	const t_tick now = gettick();

	while (!map.empty() && map.back().damage <= damage)
		map.pop_back();
	while (!map.empty() && DIFF_TICK(now, map.front().tick) > ENDING_REMEMBERS)
		map.pop_front();
	map.push_back({ now, damage, md.x, md.y, master->id });
}

/// The hardest hit on a map's monsters within some time. The first time somebody asks, the map starts to remember.
bool ending_hardest(int16 m, t_tick within, s_hit &found)
{
	const std::deque<s_hit> &map = hits[m];
	const t_tick now = gettick();
	const auto hit = std::find_if(map.begin(), map.end(), [now, within](const s_hit &it) {
		return DIFF_TICK(now, it.tick) <= within;
	});

	if (hit == map.end())
		return false;
	found = *hit;
	return true;
}

/// Forgets the hits on a map that's going away.
void ending_forget(int16 m)
{
	hits.erase(m);
}

void ending_spawn(mob_data &md)
{
	md.blocks_next = gettick();
	if (md.db->ending == ENDING_BLOCKS)
		blockers.insert(md.id);
}

/// What a burst does to one of those near it.
static int32 ending_scorch(block_list *bl, va_list ap)
{
	const mob_data *md = BL_CAST(BL_MOB, bl);

	if (status_isdead(*bl) || unit_bl2ud(bl)->immune_attack || (md != nullptr && md->db->get_bosstype() != BOSSTYPE_NONE))
		return 0;

	const int64 damage = static_cast<int64>(status_get_max_hp(bl))
		* (md != nullptr ? ENDING_BURST_MOB : ENDING_BURST_PLAYER) / 100;

	clif_damage(*bl, *bl, gettick(), 0, 0, damage, 1, DMG_ENDURE, 0, false);
	status_fix_damage(md != nullptr ? va_arg(ap, block_list *) : nullptr, bl, damage, 0, 0);
	return 1;
}

static TIMER_FUNC(ending_goes_off)
{
	const auto found = moments.find(tid);

	if (found == moments.end())
		return 0;

	const s_upcoming at = found->second;
	const EndingBlow blow;

	moments.erase(found);
	map_foreachinallarea(ending_scorch, at.m, at.x - ENDING_BURST_CELLS, at.y - ENDING_BURST_CELLS,
		at.x + ENDING_BURST_CELLS, at.y + ENDING_BURST_CELLS, BL_PC | BL_MOB, map_id2bl(at.by));
	return 0;
}

/// A monster falls. One that bursts takes a moment to, so that a crowd of them goes off one after another.
void ending_fell(mob_data &md, block_list *src)
{
	if (md.db->ending != ENDING_BURSTS || src == nullptr)
		return;
	clif_specialeffect(&md, EF_SUI_EXPLOSION, AREA);
	moments[add_timer(gettick() + ENDING_BURST_AFTER, ending_goes_off, 0, 0)] = { md.m, md.x, md.y,
		battle_get_master(src)->id };
}

/// One that blocks comes down where its player was going.
static TIMER_FUNC(ending_lands)
{
	const auto found = moments.find(tid);

	if (found == moments.end())
		return 0;

	const s_upcoming at = found->second;
	mob_data *md = map_id2md(id);

	moments.erase(found);
	if (md == nullptr || md->prev == nullptr || md->m != at.m || status_isdead(*md))
		return 0;
	unit_warp(md, at.m, at.x, at.y, CLR_TELEPORT);
	if (const map_session_data *sd = map_id2sd(at.by);
		sd != nullptr && sd->prev != nullptr && !pc_isdead(sd) && sd->m == at.m)
		md->target_id = sd->id;
	return 0;
}

static TIMER_FUNC(ending_timer)
{
	for (auto it = blockers.begin(); it != blockers.end();) {
		mob_data *md = map_id2md(*it);

		if (md == nullptr || md->prev == nullptr || status_isdead(*md)) {
			it = blockers.erase(it);
			continue;
		}
		++it;

		const map_session_data *sd = map_id2sd(md->target_id);

		if (sd == nullptr || sd->prev == nullptr || sd->m != md->m || sd->ud.walktimer == INVALID_TIMER
			|| DIFF_TICK(md->blocks_next, tick) > 0 || md->sc.cant.move)
			continue;

		const int16 x = sd->ud.to_x, y = sd->ud.to_y;

		if (check_distance_blxy(md, x, y, ENDING_BLOCK_NEAR) || !check_distance_blxy(md, x, y, ENDING_BLOCK_REACH)
			|| !map_getcell(md->m, x, y, CELL_CHKPASS))
			continue;

		s_hammer blow;

		blow.m = md->m;
		blow.x = x;
		blow.y = y;
		blow.cells = ENDING_BLOCK_CELLS;
		blow.warns = ENDING_BLOCK_WARNS;
		blow.hurts = ENDING_BLOCK_HURTS;
		blow.by = sd->id;
		md->blocks_next = tick + ENDING_BLOCK_EVERY;
		struck_blow(*md, blow);
		moments[add_timer(tick + ENDING_BLOCK_WARNS, ending_lands, md->id, 0)] = { md->m, x, y, sd->id };
	}
	return 0;
}

void do_init_ending()
{
	add_timer_func_list(ending_goes_off, "ending_goes_off");
	add_timer_func_list(ending_lands, "ending_lands");
	add_timer_func_list(ending_timer, "ending_timer");
	add_timer_interval(gettick() + ENDING_INTERVAL, ending_timer, 0, 0, ENDING_INTERVAL);
}
