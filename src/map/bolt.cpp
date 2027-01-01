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

/// Forgets a map's mouse holes, because an instance's map is gone and its ID goes to the next one.
void bolt_forget(int16 m)
{
	holes.erase(m);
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
	clif_emotion(md, bolt_thief(md.db->bolts) ? ET_THROB : ET_SURPRISE);
}

/// A monster that runs was hit.
void bolt_hurt(mob_data &md, block_list *src)
{
	if (md.db->bolts == BOLT_NEVER || src == nullptr || (md.db->bolts == BOLT_LOOT && md.lootitem_count == 0))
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

/// Loose change, or gold, gets away from whoever is closest.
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

/// Whether a monster can be sent on an errand: it can walk, and nobody has frozen it, tied it, cut it off or hired it.
static bool bolt_sendable(const mob_data &md)
{
	return status_has_mode(&md.status, MD_CANMOVE) && !status_has_mode(&md.status, MD_STATUSIMMUNE)
		&& md.sc.cant.move == 0 && !md.sc.hasSCE(SC_CUT_OFF) && md.thread == 0 && md.hats.boss == 0
		&& md.faith.trails == 0 && !md.bolt.running;
}

/// Has a monster drop whatever it's doing and go to a cell, and wait there without fighting until the time is up. No
/// time ends its errand. Returns false if it doesn't go: something holds it (bolt_sendable), or there's no way there.
bool bolt_errand(mob_data &md, int16 x, int16 y, t_tick time)
{
	if (time <= 0) {
		md.bolt.errand = 0;
		return true;
	}
	if (md.prev == nullptr || status_isdead(md) || !bolt_sendable(md)
		|| !path_search(nullptr, md.m, md.x, md.y, x, y, 0, CELL_CHKNOPASS))
		return false;
	md.bolt.errand = gettick() + time;
	md.bolt.errand_x = x;
	md.bolt.errand_y = y;
	md.target_id = 0;
	unit_stop_attack(&md);
	return true;
}

/// Sees to a monster's errand. Returns whether it's still on it: it isn't once something holds it.
static bool bolt_sent(mob_data &md, t_tick tick)
{
	const int16 x = md.bolt.errand_x, y = md.bolt.errand_y;

	if (md.bolt.errand == 0)
		return false;
	if (DIFF_TICK(tick, md.bolt.errand) >= 0 || !bolt_sendable(md)) {
		md.bolt.errand = 0;
		return false;
	}
	md.target_id = md.attacked_id = md.norm_attacked_id = 0;
	if (!check_distance_blxy(&md, x, y, 1) && !(unit_is_walking(&md) && md.ud.to_x == x && md.ud.to_y == y))
		unit_walktoxy(&md, x, y, 0);
	return true;
}

/// What a monster that runs, or is on an errand, does instead of anything else. Returns whether it does.
bool bolt_run(mob_data &md, t_tick tick)
{
	if (bolt_sent(md, tick))
		return true;
	if (md.bolt.gold > 0) {
		if (DIFF_TICK(tick, md.bolt.shown) >= GOLD_SHINES) {
			md.bolt.shown = tick;
			clif_efst_status_change(md, md, AREA, EFST_STEELBODY, DIFF_TICK(md.bolt.until, tick), 0, 0, 0);
			clif_specialeffect(&md, EF_GUMGANG, AREA);
		}
		if (!unit_is_walking(&md))
			bolt_away(md, tick);
		return true;
	}
	if (md.db->bolts == BOLT_NEVER || !status_has_mode(&md.status, MD_CANMOVE))
		return false;
	if (bolt_thief(md.db->bolts) && !md.bolt.running) {
		if (md.lootitem_count == 0)
			return false;
		bolt_start(md);
	}
	if (unit_is_walking(&md) && (bolt_thief(md.db->bolts) || md.bolt.running))
		return true;
	return bolt_thief(md.db->bolts) ? bolt_home(md) : bolt_away(md, tick);
}

/// Whether a monster can turn golden: an ordinary one that walks, and that nothing else is going on with
static bool bolt_gildable(const mob_data &md)
{
	return md.spawn != nullptr && mob_is_ordinary(*md.spawn) && md.mob_id == md.spawn->id && md.elite == MOBELITE_NONE
		&& md.bolt.gold == 0 && !status_isdead(md) && status_has_mode(&md.status, MD_CANMOVE);
}

/// Its time is up.
static TIMER_FUNC(bolt_tarnish)
{
	mob_data *md = map_id2md(id);

	// By now it can have fallen, and even have come back and turned again.
	if (md == nullptr || md->prev == nullptr || status_isdead(*md) || md->bolt.gold == 0
		|| DIFF_TICK(tick, md->bolt.until) < 0)
		return 0;

	char message[CHAT_SIZE_MAX];

	safesnprintf(message, sizeof(message), "The golden %s got away.", md->db->jname.c_str());
	clif_broadcast2(md, message, strlen(message) + 1, 0xFFD700, FW_NORMAL, 12, 0, 0, ALL_SAMEMAP);
	return bolt_gone(tid, tick, id, data);
}

/// Turns one of the ordinary monsters around a player golden, and worth that many kills' loot. Returns its ID, or 0.
int32 bolt_gild(map_session_data &sd, int32 kills, int32 range)
{
	std::vector<mob_data *> close;

	map_foreachinallrange([](block_list *bl, va_list ap) -> int32 {
		const map_session_data *sd = va_arg(ap, const map_session_data *);
		std::vector<mob_data *> &close = *va_arg(ap, std::vector<mob_data *> *);
		mob_data *md = reinterpret_cast<mob_data *>(bl);

		if (bolt_gildable(*md) && path_search(nullptr, sd->m, sd->x, sd->y, md->x, md->y, 0, CELL_CHKNOPASS))
			close.push_back(md);
		return 0;
	}, &sd, range, BL_MOB, &sd, &close);
	if (close.empty())
		return 0;

	mob_data &md = *close[rnd_value<size_t>(0, close.size() - 1)];
	const t_tick tick = gettick();

	bolt_start(md);
	md.bolt.gold = kills;
	md.bolt.until = tick + GOLD_STAYS;
	md.special_state.size = SZ_BIG;
	safesnprintf(md.name, NAME_LENGTH, "Golden %s", md.spawn->name);
	status_calc_mob(&md, SCO_FIRST);
	unit_refresh(&md);
	add_timer(md.bolt.until, bolt_tarnish, md.id, 0);
	return md.id;
}

/// How many times a monster rolls one of its drops at a rate in 10000: a golden one as often as it's worth kills, except
/// for its card, whose rate it raises.
int32 bolt_rolls(const mob_data &md, const item_data &item, int32 &rate)
{
	if (md.bolt.gold == 0)
		return 1;
	if (item.type != IT_CARD)
		return md.bolt.gold;
	rate = std::max(rate, GOLD_CARD);
	return 1;
}

void do_init_bolt()
{
	add_timer_func_list(bolt_gone, "bolt_gone");
	add_timer_func_list(bolt_tarnish, "bolt_tarnish");
}
