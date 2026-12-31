// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "shadow.hpp"

#include <algorithm>
#include <memory>
#include <unordered_map>
#include <utility>
#include <vector>

#include "clif.hpp"
#include "map.hpp"
#include "mob.hpp"
#include "npc.hpp"
#include "path.hpp"
#include "pc.hpp"
#include "skill.hpp"
#include "status.hpp"
#include "unit.hpp"

/// How often players' feet are looked at, in milliseconds
constexpr int32 SHADOW_INTERVAL = 200;
/// How far from a player shadows show, in cells, and how many of the nearest
constexpr int32 SHADOW_SHOWS = 8;
constexpr size_t SHADOW_MOST = 6;

/// The picture of a monster's shadow, and where it is
struct s_shade {
	int32 group_id = 0;
	int16 x = 0, y = 0;
	bool seen = false; ///< Whether somebody is close enough to it now
};

/// The shadows that show, by their monsters
static std::unordered_map<int32, s_shade> shades;

/// The buildings' shade, by its map
static std::unordered_map<int16, std::vector<s_shade_area>> shaded;

/// The players who have it be evening around them
static std::vector<int32> evenings;

/// How long a shadow of medium length is where a monster stands, or 0 where nothing has one.
static int32 shadow_light(const mob_data &md)
{
	if (evening_waits(md))	// it's still out of sight
		return 0;
	if (const int32 length = map_getmapflag(md.m, MF_SHADOWS); length > 0)
		return shadow_shade(md.m, md.x, md.y) ? 0 : length;
	return std::any_of(evenings.begin(), evenings.end(), [&md](int32 id) {
		const map_session_data *sd = map_id2sd(id);

		return sd != nullptr && sd->prev != nullptr && sd->m == md.m && check_distance_bl(sd, &md, SHADOW_EVENING);
	}) ? SHADOW_EVENING_LENGTH : 0;
}

void shadow_shade_add(int16 m, const s_shade_area &area)
{
	shaded[m].push_back(area);
}

/// Forgets the shade on a map that's going away.
void shadow_forget(int16 m)
{
	shaded.erase(m);
}

/// Whether a cell lies in a building's shade.
bool shadow_shade(int16 m, int16 x, int16 y)
{
	const auto found = shaded.find(m);

	return found != shaded.end() && std::any_of(found->second.begin(), found->second.end(), [x, y](const s_shade_area &area) {
		return x >= area.x0 && x <= area.x1 && y >= area.y0 && y <= area.y1;
	});
}

/// How many cells a monster's shadow reaches to the east of it.
int32 shadow_length(const mob_data &md)
{
	const int32 length = shadow_light(md);

	if (length <= 0 || md.db->shadow != SHADOW_BY_SIZE)
		return length <= 0 ? 0 : md.db->shadow;
	return length + (md.status.size == SZ_BIG) - (md.status.size == SZ_SMALL);
}

/// Whether somebody stands on a monster's shadow.
bool shadow_under(const mob_data &md, const block_list &bl)
{
	return bl.m == md.m && bl.y == md.y && bl.x > md.x && bl.x - md.x <= shadow_length(md);
}

static bool shadow_holds(const mob_data &md, const map_session_data &sd)
{
	return md.prev != nullptr && !status_isdead(md) && md.shadow.by == sd.id && md.sc.hasSCE(SC_PINNED) && shadow_under(md, sd);
}

/// A monster can walk again, and can't be pinned for a while.
static void shadow_free(mob_data &md)
{
	md.shadow = { 0, gettick() + SHADOW_RESTS };
	status_change_end(&md, SC_PINNED);
	clif_name_area(&md);
}

/// The monsters around a player, the nearest first
static std::vector<mob_data *> shadow_around(const map_session_data &sd)
{
	std::vector<mob_data *> found;

	map_foreachinallrange([](block_list *bl, va_list ap) -> int32 {
		mob_data *md = reinterpret_cast<mob_data *>(bl);

		if (!status_isdead(*md) && shadow_length(*md) > 0)
			va_arg(ap, std::vector<mob_data *> *)->push_back(md);
		return 0;
	}, &sd, SHADOW_SHOWS, BL_MOB, &found);
	std::sort(found.begin(), found.end(), [&sd](const mob_data *a, const mob_data *b) {
		return std::make_pair(distance_bl(&sd, a), a->id) < std::make_pair(distance_bl(&sd, b), b->id);
	});
	return found;
}

/// Lets go of the monster a player has pinned once they've left its shadow, and pins the nearest whose shadow they're on.
static void shadow_step(map_session_data &sd, const std::vector<mob_data *> &around)
{
	if (mob_data *held = map_id2md(sd.pins); held != nullptr && held->shadow.by == sd.id) {
		if (shadow_holds(*held, sd) && !pc_isdead(&sd))
			return;
		shadow_free(*held);
	}
	sd.pins = 0;
	if (pc_isdead(&sd))
		return;

	const auto found = std::find_if(around.begin(), around.end(), [&sd](const mob_data *md) {
		return shadow_under(*md, sd) && DIFF_TICK(md->shadow.free_until, gettick()) <= 0
			&& md->db->get_bosstype() == BOSSTYPE_NONE && status_has_mode(&md->status, MD_CANMOVE);
	});

	if (found == around.end())
		return;

	mob_data &md = **found;

	sd.pins = md.id;
	// If the player leaves the game with it, it can be pinned again after the same rest
	md.shadow = { sd.id, gettick() + SHADOW_HOLDS + SHADOW_RESTS };
	unit_stop_walking(&md, USW_FIXPOS);
	sc_start(&sd, &md, SC_PINNED, 100, 1, SHADOW_HOLDS);
	clif_name_area(&md);
	pc_setreg(&sd, add_str("@PinnedGid"), md.id);
	npc_script_event_now(sd, NPCE_PIN);
}

/// Shows the shadow of a monster, or moves it with it.
static void shadow_show(mob_data &md)
{
	s_shade &shade = shades[md.id];
	const int16 x = md.x + (shadow_length(md) + 1) / 2;

	shade.seen = true;
	if (shade.group_id != 0 && shade.x == x && shade.y == md.y)
		return;
	if (std::shared_ptr<s_skill_unit_group> old = skill_id2group(shade.group_id); old != nullptr)
		skill_delunitgroup(old);
	shade = { 0, x, md.y, true };

	std::shared_ptr<s_skill_unit_group> group = skill_initpicture(md, 1, UNT_MANHOLE);

	if (group == nullptr)
		return;
	shade.group_id = group->group_id;
	skill_initunit(group, 0, x, md.y, 0, 0, false, 1, -1);
}

static TIMER_FUNC(shadow_timer)
{
	for (auto &[gid, shade] : shades)
		shade.seen = false;
	evenings.clear();
	map_foreachpc([](map_session_data *sd, va_list ap) -> int32 {
		if (sd->prev != nullptr && sd->sc.hasSCE(SC_EVENING))
			evenings.push_back(sd->id);
		return 0;
	});
	map_foreachpc([](map_session_data *sd, va_list ap) -> int32 {
		if (sd->prev == nullptr || (sd->pins == 0 && evenings.empty() && map_getmapflag(sd->m, MF_SHADOWS) <= 0))
			return 0;

		const std::vector<mob_data *> around = shadow_around(*sd);

		shadow_step(*sd, around);
		for (size_t i = 0; i < std::min(around.size(), SHADOW_MOST); i++)
			shadow_show(*around[i]);
		return 0;
	});
	for (auto it = shades.begin(); it != shades.end();) {
		if (it->second.seen) {
			++it;
			continue;
		}
		if (std::shared_ptr<s_skill_unit_group> group = skill_id2group(it->second.group_id); group != nullptr)
			skill_delunitgroup(group);
		it = shades.erase(it);
	}
	return 0;
}

void do_init_shadow()
{
	add_timer_func_list(shadow_timer, "shadow_timer");
	add_timer_interval(gettick() + SHADOW_INTERVAL, shadow_timer, 0, 0, SHADOW_INTERVAL);
}
