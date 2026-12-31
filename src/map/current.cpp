// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "current.hpp"

#include <algorithm>
#include <map>
#include <memory>
#include <unordered_set>
#include <vector>

#include "clif.hpp"
#include "map.hpp"
#include "mob.hpp"
#include "path.hpp"
#include "pc.hpp"
#include "skill.hpp"
#include "status.hpp"
#include "unit.hpp"

/// The bands of water on each map
static std::map<int16, std::vector<s_current>> currents;

/// What the water carries
constexpr int32 CURRENT_CARRIES = BL_PC | BL_MOB | BL_HOM | BL_MER | BL_ELEM;
/// How far from where the water throws something out it looks for room, in cells
constexpr int16 CURRENT_ROOM = 3;

/// Lays down one more band of water.
void current_add(int16 m, const s_current &band)
{
	currents[m].push_back(band);
}

/// Forgets the water on a map that's going away.
void current_forget(int16 m)
{
	currents.erase(m);
}

/// Pours water out in front of a player, which brings the monsters in it to them.
void current_pour(map_session_data &sd)
{
	const uint8 dir = unit_getdir(&sd) & 6;	// north, west, south or east
	const int16 dx = dirx[dir], dy = diry[dir];
	const int16 x0 = sd.x + dx - abs(dy) * CURRENT_POUR_WIDE, y0 = sd.y + dy - abs(dx) * CURRENT_POUR_WIDE;
	const int16 x1 = sd.x + dx * CURRENT_POUR_LONG + abs(dy) * CURRENT_POUR_WIDE;
	const int16 y1 = sd.y + dy * CURRENT_POUR_LONG + abs(dx) * CURRENT_POUR_WIDE;
	s_current band = { std::min(x0, x1), std::min(y0, y1), std::max(x0, x1), std::max(y0, y1), static_cast<int8>(-dx),
		static_cast<int8>(-dy), 1, 1, gettick() + CURRENT_POUR_LASTS };
	int32 drawn = 0;

	if (std::shared_ptr<s_skill_unit_group> group = skill_initpicture(sd, (CURRENT_POUR_WIDE * 2 + 1) * CURRENT_POUR_LONG, UNT_DELUGE);
		group != nullptr) {
		band.picture = group->group_id;
		for (int16 x = band.x0; x <= band.x1; x++) {
			for (int16 y = band.y0; y <= band.y1; y++) {
				if (map_getcell(sd.m, x, y, CELL_CHKPASS))
					skill_initunit(group, drawn++, x, y, 0, 0, false, 1, -1);
			}
		}
	}
	currents[sd.m].push_back(band);
}

/// A monster spawns as it was before it rose.
void current_spawn(mob_data &md)
{
	md.risen = {};
}

/// Something hits a monster: if it's one that swells, it rises.
void current_rise(mob_data &md)
{
	const t_tick tick = gettick();

	if (md.db->drift != DRIFT_SWELLS || md.risen.times >= DRIFT_FULL || DIFF_TICK(md.risen.next, tick) > 0)
		return;
	md.risen.next = tick + DRIFT_RISES_EVERY;
	if (++md.risen.times == DRIFT_FULL) {
		md.risen.size = md.special_state.size;
		md.special_state.size = SZ_BIG;
		unit_refresh(&md);
	}
}

/// A blow knocks all the air out of one that swells.
void current_flatten(mob_data &md)
{
	if (md.db->drift != DRIFT_SWELLS)
		return;
	if (md.risen.times == DRIFT_FULL) {
		md.special_state.size = md.risen.size;
		unit_refresh(&md);
	}
	md.risen = {};
}

/// Something hits a player: if it's one that grips or reels, it does.
void current_hit(map_session_data &sd, const block_list &src)
{
	mob_data *md = map_id2md(src.id);

	if (md == nullptr || md->db->drift < DRIFT_GRIPS || pc_isdead(&sd) || sd.m != md->m || sd.sc.hasSCE(SC_CAMP_DUMPLINGS))
		return;

	const t_tick tick = gettick();

	if (md->db->drift == DRIFT_GRIPS) {
		if (DIFF_TICK(sd.trodden.free_until, tick) > 0)
			return;
		sd.trodden.free_until = tick + DRIFT_GRIP_LASTS + DRIFT_GRIP_RESTS;
		unit_stop_walking(&sd, USW_FIXPOS);
		sc_start(md, &sd, SC_PINNED, 100, 1, DRIFT_GRIP_LASTS);
		return;
	}
	if (DIFF_TICK(md->risen.next, tick) > 0 || unit_blown_immune(&sd, 0x3) != UB_KNOCKABLE)
		return;
	md->risen.next = tick + DRIFT_REELS_EVERY;

	const uint8 dir = map_calc_dir(&sd, md->x, md->y);

	unit_blown(&sd, dirx[dir], diry[dir], std::min(static_cast<int32>(distance_bl(&sd, md)) - 1, DRIFT_REEL_CELLS), BLOWN_NONE);
}

/// How far the water carries something that would go <cells> cells. A monster that can't be knocked back stands firm.
static int32 current_reach(const block_list &bl, int32 cells)
{
	if (bl.type != BL_MOB)
		return cells;

	const mob_data &md = static_cast<const mob_data &>(bl);

	if (status_has_mode(&md.status, MD_KNOCKBACKIMMUNE) || md.db->drift == DRIFT_WADES || md.risen.times == DRIFT_FULL)
		return 0;
	return md.db->drift == DRIFT_LIGHT ? cells * 2 : cells;
}

/// The IDs of those in a box of a map that are alive. IDs, since moving one can run a script that takes others away.
static std::vector<int32> current_in(int16 m, const s_current &box)
{
	std::vector<int32> in;

	map_foreachinallarea([](block_list *bl, va_list ap) -> int32 {
		if (!status_isdead(*bl))
			va_arg(ap, std::vector<int32> *)->push_back(bl->id);
		return 0;
	}, m, box.x0, box.y0, box.x1, box.y1, box.until > 0 ? BL_MOB : CURRENT_CARRIES, &in);
	return in;
}

/// Carries something along, and has a player walk on to where they were going.
static void current_carry(block_list &bl, const s_current &band)
{
	const int32 cells = current_reach(bl, band.cells);

	if (cells <= 0)
		return;

	const unit_data *ud = unit_bl2ud(&bl);
	const bool walks = bl.type == BL_PC && ud->walktimer != INVALID_TIMER && ud->target_to == 0;
	const int16 x = ud->to_x, y = ud->to_y;

	unit_blown(&bl, band.dx, band.dy, cells, BLOWN_NONE);
	if (walks && bl.prev != nullptr)
		unit_walktoxy(&bl, x, y, 4);
}

/// Throws everything in a box of water out at once, <dx> and <dy> cells away and over whatever stands between.
void current_wash(int16 m, const s_current &box)
{
	for (const int32 id : current_in(m, box)) {
		block_list *bl = map_id2bl(id);

		if (bl == nullptr || bl->m != m || current_reach(*bl, 100) <= 0)
			continue;

		int16 x = bl->x + box.dx, y = bl->y + box.dy;

		if (map_getcell(m, x, y, CELL_CHKNOPASS) && !map_search_freecell(nullptr, m, &x, &y, CURRENT_ROOM, CURRENT_ROOM, 1))
			continue;
		if (unit_movepos(bl, x, y, 0, false))
			clif_blown(bl);
	}
}

static TIMER_FUNC(current_timer)
{
	static uint32 beat = 0;

	beat++;
	for (auto &[m, bands] : currents) {
		bands.erase(std::remove_if(bands.begin(), bands.end(), [tick](const s_current &band) {
			if (band.until == 0 || DIFF_TICK(band.until, tick) > 0)
				return false;
			if (std::shared_ptr<s_skill_unit_group> group = skill_id2group(band.picture); group != nullptr)
				skill_delunitgroup(group);
			return true;
		}), bands.end());
		if (map_getmapdata(m)->users == 0)
			continue;

		std::vector<std::pair<int32, s_current>> carried;
		std::unordered_set<int32> in_water;

		// First who's where, so nobody is carried by two bands in one beat
		for (const s_current &band : bands) {
			for (const int32 id : current_in(m, band)) {
				if (in_water.insert(id).second && beat % band.every == 0)
					carried.emplace_back(id, band);
			}
		}
		for (const auto &[id, band] : carried) {
			if (block_list *bl = map_id2bl(id); bl != nullptr && bl->prev != nullptr && bl->m == m)
				current_carry(*bl, band);
		}
	}
	return 0;
}

void do_init_current()
{
	add_timer_func_list(current_timer, "current_timer");
	add_timer_interval(gettick() + CURRENT_BEAT, current_timer, 0, 0, CURRENT_BEAT);
}
