// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "goback.hpp"

#include <algorithm>
#include <unordered_set>

#include "clif.hpp"
#include "map.hpp"
#include "mob.hpp"
#include "npc.hpp"
#include "pc.hpp"
#include "status.hpp"
#include "unit.hpp"

/// How often the images look for somebody walking through them, and how close to one that is, in cells
constexpr int32 GOBACK_INTERVAL = 200;
constexpr int16 GOBACK_THROUGH = 1;
/// How long a monster hangs there before it goes back, and how long it stands still where it was
constexpr t_tick GOBACK_PAUSE = 300;
constexpr t_tick GOBACK_STILL = 1000;
/// Whoever just went back can't be killed for this long: what killed them often hits more than once.
constexpr t_tick GOBACK_SAFE = 1500;

/// The monsters whose images stand
static std::unordered_set<int32> with_image;

static bool goback_rules(const mob_data &md)
{
	return md.db->goes_back && map_getmapflag(md.m, MF_GOBACK) > 0;
}

/// The HP hits can't take a monster below for now, 0 for none
uint32 goback_floor(const mob_data &md)
{
	return md.goback != GOBACK_DONE && goback_rules(md) ? md.status.max_hp / GOBACK_PART : 0;
}

/// Takes a monster's image away.
void goback_clear(mob_data &md)
{
	with_image.erase(md.id);
	mob_npc_remove(md.image_nid);
}

static TIMER_FUNC(goback_monster)
{
	mob_data *md = map_id2md(id);

	if (md == nullptr || md->prev == nullptr || status_isdead(*md) || md->goback != GOBACK_GOING)
		return 0;
	if (const npc_data *image = map_id2nd(md->image_nid); image != nullptr) {
		clif_specialeffect(md, EF_TELEPORTATION2, AREA);
		unit_stop_attack(md);
		if (unit_movepos(md, image->x, image->y, 0, false))
			clif_blown(md);
	}
	md->goback = GOBACK_DONE;
	goback_clear(*md);
	md->status.hp = md->status.max_hp;
	mob_heal(md, 0);
	// What was stopped a moment ago can't be stopped again (SC_GOING), but for this. An Early one never can.
	if (const status_change_entry *going = md->sc.getSCE(SC_GOING); going != nullptr && going->timer != INVALID_TIMER)
		status_change_end(md, SC_GOING);
	sc_start(md, md, SC_STOPPED, 100, 0, GOBACK_STILL);
	return 0;
}

/// Sends a monster back to its image. Returns false if it has none, or is on its way.
bool goback_send(mob_data &md)
{
	if (md.goback != GOBACK_IMAGE)
		return false;
	md.goback = GOBACK_GOING;
	add_timer(gettick() + GOBACK_PAUSE, goback_monster, md.id, 0);
	return true;
}

/// Leaves a monster's image when it's first hurt, and sends it back there when it's down to its floor.
void goback_hurt(mob_data &md)
{
	if (md.goback == GOBACK_DONE || !goback_rules(md) || status_isdead(md))
		return;
	if (md.goback == GOBACK_UNHURT) {
		npc_data *image = mob_npc_create(md, status_get_class(&md), "A Second Ago", NPCTYPE_IMAGE);

		clif_spawn(image);
		md.goback = GOBACK_IMAGE;
		md.image_nid = image->id;
		with_image.insert(md.id);
	}
	if (md.status.hp <= goback_floor(md))
		goback_send(md);
}

static int32 goback_through(block_list *bl, va_list)
{
	const map_session_data &sd = *reinterpret_cast<map_session_data *>(bl);

	return unit_is_walking(&sd) && !pc_isdead(&sd) ? 1 : 0;
}

static TIMER_FUNC(goback_images)
{
	const std::unordered_set<int32> looking = with_image;

	for (const int32 mob_id : looking) {
		mob_data *md = map_id2md(mob_id);
		const npc_data *image = md != nullptr ? map_id2nd(md->image_nid) : nullptr;

		if (image == nullptr) {
			with_image.erase(mob_id);
			continue;
		}
		if (md->goback != GOBACK_IMAGE || map_foreachinallrange(goback_through, image, GOBACK_THROUGH, BL_PC) == 0)
			continue;
		clif_specialeffect(image, EF_ICECRASH, AREA);
		md->goback = GOBACK_DONE;
		goback_clear(*md);
	}
	return 0;
}

/// Remembers where everybody is.
static TIMER_FUNC(goback_remember)
{
	map_foreachpc([](map_session_data *sd, va_list) -> int32 {
		if (pc_isdead(sd) || (!sd->past.empty() && sd->past.back().m != sd->m))
			sd->past.clear();
		if (pc_isdead(sd) || sd->prev == nullptr)
			return 0;
		sd->past.push_back({ gettick(), sd->m, sd->x, sd->y, sd->battle_status.hp });
		if (sd->past.size() > GOBACK_KEPT)
			sd->past.pop_front();
		return 0;
	});
	return 0;
}

/**
 * Puts a player where they were that many seconds ago, or as long ago as they've been on the map, with the HP they had.
 * @return False if they've only just come
 */
bool goback_player(map_session_data &sd, int32 seconds)
{
	const t_tick since = gettick() - seconds * 1000 - 500;
	const auto then = std::find_if(sd.past.begin(), sd.past.end(), [&](const s_moment &moment) {
		return moment.m == sd.m && DIFF_TICK(moment.at, since) >= 0;
	});

	if (then == sd.past.end() || pc_isdead(&sd))
		return false;

	const s_moment moment = *then;

	clif_specialeffect(&sd, EF_TELEPORTATION2, AREA);
	unit_stop_attack(&sd);
	if (unit_movepos(&sd, moment.x, moment.y, 0, false))
		clif_blown(&sd);
	status_set_hp(&sd, moment.hp, 0);
	return true;
}

/// Puts a player back instead of letting a hit kill them: first what the map gives (MF_GOBACK), then what they wear
/// (bGoBack), then what they ate (SC_CAMP_SECONDS). Returns whether it did, or has only just done.
bool goback_saves(map_session_data &sd)
{
	const int32 rest = sd.sc.hasSCE(SC_WENT_BACK) ? 0 : map_getmapflag(sd.m, MF_GOBACK);
	const bool worn = sd.bonus.go_back > 0 && pc_readreg2(&sd, "UniqueJewelReady") <= time(nullptr);

	if (sd.went_back != 0 && DIFF_TICK(gettick(), sd.went_back) < GOBACK_SAFE)
		return true;
	if ((rest <= 0 && !worn && !sd.sc.hasSCE(SC_CAMP_SECONDS)) || !goback_player(sd, GOBACK_SECONDS))
		return false;
	if (const uint32 least = sd.battle_status.max_hp / 100 * GOBACK_LEAST_HP; sd.battle_status.hp < least)
		status_set_hp(&sd, least, 0);
	sd.went_back = gettick();
	if (rest > 0)
		sc_start(&sd, &sd, SC_WENT_BACK, 100, 0, rest * 1000);
	else if (worn)
		pc_setreg2(&sd, "UniqueJewelReady", time(nullptr) + 3600 / sd.bonus.go_back);
	else
		status_change_end(&sd, SC_CAMP_SECONDS);
	return true;
}

void do_init_goback()
{
	add_timer_func_list(goback_monster, "goback_monster");
	add_timer_func_list(goback_images, "goback_images");
	add_timer_func_list(goback_remember, "goback_remember");
	add_timer_interval(gettick() + GOBACK_INTERVAL, goback_images, 0, 0, GOBACK_INTERVAL);
	add_timer_interval(gettick() + 1000, goback_remember, 0, 0, 1000);
}
