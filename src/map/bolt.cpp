// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "bolt.hpp"

#include <algorithm>
#include <deque>
#include <unordered_map>
#include <utility>
#include <vector>

#include <common/random.hpp>

#include "battle.hpp"
#include "clif.hpp"
#include "itemdb.hpp"
#include "map.hpp"
#include "mob.hpp"
#include "path.hpp"
#include "pc.hpp"
#include "status.hpp"
#include "unit.hpp"

/// How many cells of its way a thief walks at a time
constexpr int32 BOLT_STEPS = 10;
constexpr uint16 BOLT_FAR = UINT16_MAX;

/// A map's mouse holes, and how many steps each of its cells is from the nearest (BOLT_FAR where none can be reached).
/// The steps are counted when a thief first needs them.
struct s_holes {
	std::vector<std::pair<int16, int16>> at;
	std::vector<uint16> steps;
};

static std::unordered_map<int16, s_holes> holes;

/// Adds a mouse hole to a map.
void bolt_hole(int16 m, int16 x, int16 y)
{
	s_holes &here = holes[m];

	if (std::find(here.at.begin(), here.at.end(), std::make_pair(x, y)) == here.at.end())
		here.at.emplace_back(x, y);
	here.steps.clear();
}

static bool bolt_free(int16 m, int32 x, int32 y)
{
	return map_getcell(m, x, y, CELL_CHKPASS) != 0;
}

/// Counts every cell's steps to the nearest hole.
static void bolt_count(int16 m, s_holes &here)
{
	const map_data *mapdata = map_getmapdata(m);
	std::deque<std::pair<int32, int32>> next;

	here.steps.assign(mapdata->xs * mapdata->ys, BOLT_FAR);
	for (const auto &[x, y] : here.at) {
		here.steps[x + y * mapdata->xs] = 0;
		next.emplace_back(x, y);
	}
	while (!next.empty()) {
		const auto [x, y] = next.front();
		const uint16 steps = here.steps[x + y * mapdata->xs] + 1;

		next.pop_front();
		for (int32 dir = 0; dir < DIR_MAX; dir++) {
			const int32 tx = x + dirx[dir], ty = y + diry[dir];

			// Nothing walks around a corner diagonally.
			if (!bolt_free(m, tx, ty) || !bolt_free(m, tx, y) || !bolt_free(m, x, ty))
				continue;
			if (uint16 &there = here.steps[tx + ty * mapdata->xs]; there > steps) {
				there = steps;
				next.emplace_back(tx, ty);
			}
		}
	}
}

/// Whether a thief takes what lies there: only what's worth money and nothing else, so no gear and no cards.
bool bolt_wants(const flooritem_data &fitem)
{
	const std::shared_ptr<item_data> item = item_db.find(fitem.item.nameid);

	return item != nullptr && item->type == IT_ETC && item->value_sell > 0;
}

/// A monster is gone from its map with what it has, and comes back like one that died.
static TIMER_FUNC(bolt_gone)
{
	mob_data *md = map_id2md(id);

	if (md == nullptr || md->prev == nullptr || status_isdead(*md))
		return 0;
	clif_specialeffect(md, EF_SMOKE, AREA);
	unit_remove_map(md, CLR_TELEPORT);
	mob_setdelayspawn(md);
	return 0;
}

static void bolt_start(mob_data &md)
{
	if (md.bolt.running)
		return;
	md.bolt.running = true;
	md.bolt.until = gettick() + BOLT_ROLLS;
	md.target_id = 0;
	unit_stop_attack(&md);
	unit_stop_walking(&md, USW_FIXPOS);
	clif_emotion(md, md.db->bolts == BOLT_HOLE ? ET_THROB : ET_SURPRISE);
}

/// A monster that runs was hit.
void bolt_hurt(mob_data &md, block_list *src)
{
	if (md.db->bolts == BOLT_NEVER || src == nullptr)
		return;
	bolt_start(md);
	if (md.db->spills == 0 || md.bolt.coins >= BOLT_PURSE || DIFF_TICK(gettick(), md.bolt.spilled) < BOLT_SPILLS)
		return;
	md.bolt.spilled = gettick();
	md.bolt.coins++;
	mob_spill(md, *src, md.db->spills);
}

/// A thief goes on toward the nearest hole.
static bool bolt_home(mob_data &md)
{
	const auto found = holes.find(md.m);

	if (found == holes.end())
		return false;
	if (found->second.steps.empty())
		bolt_count(md.m, found->second);

	const std::vector<uint16> &steps = found->second.steps;
	const int32 xs = map_getmapdata(md.m)->xs;
	int32 x = md.x, y = md.y;

	if (steps[x + y * xs] == BOLT_FAR)
		return false;
	if (steps[x + y * xs] <= 1) {
		add_timer(gettick(), bolt_gone, md.id, 0);
		return true;
	}
	for (int32 i = 0; i < BOLT_STEPS; i++) {
		const int32 left = steps[x + y * xs];

		for (int32 dir = 0; dir < DIR_MAX && left > 0; dir++) {
			const int32 tx = x + dirx[dir], ty = y + diry[dir];

			if (bolt_free(md.m, tx, ty) && bolt_free(md.m, tx, y) && bolt_free(md.m, x, ty) && steps[tx + ty * xs] < left) {
				x = tx;
				y = ty;
				break;
			}
		}
	}
	unit_walktoxy(&md, x, y, 0);
	return true;
}

/// Loose change gets away from whoever is closest.
static bool bolt_away(mob_data &md, t_tick tick)
{
	if (md.bolt.running && DIFF_TICK(tick, md.bolt.until) >= 0) {
		add_timer(tick, bolt_gone, md.id, 0);
		return true;
	}

	block_list *close = nullptr;

	map_foreachinallrange([](block_list *bl, va_list ap) -> int32 {
		const mob_data *md = va_arg(ap, const mob_data *);
		block_list *&close = *va_arg(ap, block_list **);

		if (!status_isdead(*bl) && !pc_isinvisible(reinterpret_cast<map_session_data *>(bl))
			&& (close == nullptr || distance_bl(md, bl) < distance_bl(md, close)))
			close = bl;
		return 0;
	}, &md, md.bolt.running ? AREA_SIZE : BOLT_SCARED, BL_PC, &md, &close);
	if (close == nullptr)
		return false;
	// In a corner it slips past instead.
	if (unit_escape(&md, close, BOLT_SCARED, 0) == 0) {
		int16 x = 0, y = 0;

		if (map_search_freecell(&md, 0, &x, &y, BOLT_SCARED, BOLT_SCARED, 0))
			unit_walktoxy(&md, x, y, 0);
	}
	return true;
}

/// What a monster that runs does instead of anything else. Returns whether it's running.
bool bolt_run(mob_data &md, t_tick tick)
{
	if (md.db->bolts == BOLT_NEVER || !status_has_mode(&md.status, MD_CANMOVE))
		return false;
	if (md.db->bolts == BOLT_HOLE && !md.bolt.running) {
		if (md.lootitem_count == 0)
			return false;
		bolt_start(md);
	}
	if (unit_is_walking(&md) && (md.db->bolts == BOLT_HOLE || md.bolt.running))
		return true;
	return md.db->bolts == BOLT_HOLE ? bolt_home(md) : bolt_away(md, tick);
}

void do_init_bolt()
{
	add_timer_func_list(bolt_gone, "bolt_gone");
}
