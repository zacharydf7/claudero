// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "ink.hpp"

#include <algorithm>
#include <utility>

#include "battle.hpp"
#include "clif.hpp"
#include "map.hpp"
#include "mob.hpp"
#include "npc.hpp"
#include "path.hpp"
#include "pc.hpp"
#include "skill.hpp"
#include "status.hpp"

static TIMER_FUNC(ink_dry_timer)
{
	map_session_data *sd = map_id2sd(id);

	if (sd != nullptr && sd->ink.timer == tid) {
		sd->ink.timer = INVALID_TIMER;
		ink_dry(*sd);
	}
	return 0;
}

/// Puts a blot on the floor where a player stands.
static void ink_blot(map_session_data &sd)
{
	std::shared_ptr<s_skill_unit_group> group = skill_id2group(sd.ink.group_id);

	if (group != nullptr && sd.ink.blots < INK_MOST)
		skill_initunit(group, sd.ink.blots++, sd.x, sd.y, 0, 0, false, 1, -1);
}

/// Takes the picture of a player's line away, and puts one of what's left of it in its place.
static bool ink_redraw(map_session_data &sd)
{
	if (std::shared_ptr<s_skill_unit_group> old = skill_id2group(sd.ink.group_id); old != nullptr)
		skill_delunitgroup(old);

	// The skill is only there because a group needs one
	std::shared_ptr<s_skill_unit_group> group = skill_initunitgroup(&sd, INK_MOST, SC_MANHOLE, 1, UNT_MANHOLE, -1, -1);

	if (group == nullptr)
		return false;
	group->bl_flag = BL_NUL;
	group->state.picture = 1;
	sd.ink.group_id = group->group_id;
	sd.ink.blots = 0;
	for (size_t i = 0; i < sd.ink.line.size() && sd.ink.blots < INK_MOST; i += INK_BLOTS)
		skill_initunit(group, sd.ink.blots++, sd.ink.line[i].first, sd.ink.line[i].second, 0, 0, false, 1, -1);
	return true;
}

/// Whether a cell is inside a line whose ends are joined (even-odd rule)
static bool ink_inside(const std::vector<std::pair<int16, int16>> &line, int32 x, int32 y)
{
	bool inside = false;

	for (size_t i = 0, j = line.size() - 1; i < line.size(); j = i++) {
		const auto &[ax, ay] = line[i];
		const auto &[bx, by] = line[j];

		if ((ay > y) != (by > y) && x < (bx - ax) * (y - ay) / static_cast<double>(by - ay) + ax)
			inside = !inside;
	}
	return inside;
}

/// Cuts off the monsters inside a player's line, and takes the line away. Then the OnPCInkRingEvent labels run for the
/// player, with @InkCaught, how many it caught.
static void ink_close(map_session_data &sd)
{
	static int32 rings = 0;
	const auto &line = sd.ink.line;
	const auto [west, east] = std::minmax_element(line.begin(), line.end());
	const auto [south, north] = std::minmax_element(line.begin(), line.end(),
		[](const auto &a, const auto &b) { return a.second < b.second; });

	rings = rings % INT32_MAX + 1;

	const int32 caught = map_foreachinarea([](block_list *bl, va_list ap) -> int32 {
		map_session_data *by = va_arg(ap, map_session_data *);

		// A player's own summons stay with them.
		if (!ink_inside(by->ink.line, bl->x, bl->y) || status_isdead(*bl)
			|| reinterpret_cast<mob_data *>(bl)->special_state.ai != AI_NONE)
			return 0;
		return sc_start(by, bl, SC_CUT_OFF, 100, va_arg(ap, int32), by->ink.cut);
	}, sd.m, west->first, south->second, east->first, north->second, BL_MOB, &sd, rings);

	clif_showscript(&sd, caught > 0 ? "The ring closes." : "The ring closes, but there's nothing in it.", SELF);
	ink_dry(sd);
	pc_setreg(&sd, add_str("@InkCaught"), caught);
	npc_script_event_now(sd, NPCE_INKRING);
}

/// Puts ink on a player's boots, which starts a line where they stand. Returns false if they already have some.
bool ink_boots(map_session_data &sd, t_tick wet, t_tick cut)
{
	if (sd.ink.timer != INVALID_TIMER || sd.prev == nullptr)
		return false;

	sd.ink = {};
	sd.ink.line.emplace_back(sd.x, sd.y);
	if (!ink_redraw(sd))
		return false;
	sd.ink.m = sd.m;
	sd.ink.cut = cut;
	sd.ink.timer = add_timer(gettick() + wet, ink_dry_timer, sd.id, 0);
	sc_start(&sd, &sd, SC_WET_INK, 100, 1, wet);
	return true;
}

/// The cell of a line that something drinks last: what comes before it is gone. -1 when nothing reaches it.
static int32 ink_drunk(const map_session_data &sd)
{
	int32 last = -1;

	map_foreachinallrange([](block_list *bl, va_list ap) -> int32 {
		mob_data *md = reinterpret_cast<mob_data *>(bl);
		const auto &line = va_arg(ap, const map_session_data *)->ink.line;
		int32 &last = *va_arg(ap, int32 *);
		const t_tick now = gettick();

		if (md->db->ink != INK_DRINKS || DIFF_TICK(md->ink_full, now) > 0 || status_isdead(*bl) || md->sc.hasSCE(SC_STOPPED))
			return 0;
		for (int32 i = static_cast<int32>(line.size()) - 1; i >= 0; i--) {
			if (check_distance_blxy(bl, line[i].first, line[i].second, INK_REACH)) {
				last = std::max(last, i);
				md->ink_full = now + INK_FULL;
				break;
			}
		}
		return 0;
	}, &sd, AREA_SIZE, BL_MOB, &sd, &last);
	return last;
}

/// Whether ink holds on the floor where a player stands
static bool ink_holds(const map_session_data &sd)
{
	return map_foreachinallrange([](block_list *bl, va_list) -> int32 {
		return reinterpret_cast<mob_data *>(bl)->db->ink == INK_SHEDS && !status_isdead(*bl) ? 1 : 0;
	}, &sd, INK_SHED, BL_MOB) == 0;
}

/// Draws a player's line on to where they've just stepped, and closes it if that's back at its start.
void ink_step(map_session_data &sd)
{
	s_ink &ink = sd.ink;

	if (ink.timer == INVALID_TIMER)
		return;
	if (ink.m != sd.m) {
		ink_dry(sd);
		return;
	}
	if (!ink_holds(sd)) {
		if (!ink.broken)
			clif_showscript(&sd, "The ink won't hold here.", SELF);
		ink.broken = true;
		return;
	}
	if (std::exchange(ink.broken, false)) {
		ink.line.assign(1, { sd.x, sd.y });
		ink.left = false;
		ink_redraw(sd);
		return;
	}
	ink.line.emplace_back(sd.x, sd.y);
	if (const int32 last = ink_drunk(sd); last >= 0) {
		ink.line.erase(ink.line.begin(), ink.line.begin() + std::min<size_t>(last + 1, ink.line.size() - 1));
		ink.left = false;
		clif_showscript(&sd, "Something is drinking up your line!", SELF);
		ink_redraw(sd);
	}
	else if (ink.line.size() % INK_BLOTS == 1)
		ink_blot(sd);

	const auto &[x, y] = ink.line.front();

	if (!check_distance_blxy(&sd, x, y, INK_LEAVES))
		ink.left = true;
	else if (ink.left && check_distance_blxy(&sd, x, y, INK_CLOSES))
		ink_close(sd);
}

/// Dries a player's boots, and takes away the line they drew.
void ink_dry(map_session_data &sd)
{
	if (sd.ink.timer != INVALID_TIMER)
		delete_timer(sd.ink.timer, ink_dry_timer);
	if (std::shared_ptr<s_skill_unit_group> group = skill_id2group(sd.ink.group_id); group != nullptr)
		skill_delunitgroup(group);
	sd.ink = {};
	status_change_end(&sd, SC_WET_INK);
}

/// Whether ink keeps two units from healing or helping each other: one's in a ring, and the other isn't in the same one.
bool ink_apart(const block_list &a, const block_list &b)
{
	const auto ring = [](const block_list &bl) {
		const status_change *sc = status_get_sc(&bl);
		const status_change_entry *sce = sc != nullptr ? sc->getSCE(SC_CUT_OFF) : nullptr;

		return sce != nullptr ? sce->val1 : 0;
	};

	return ring(a) != ring(b);
}

void do_init_ink()
{
	add_timer_func_list(ink_dry_timer, "ink_dry_timer");
}
