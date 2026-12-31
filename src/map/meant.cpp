// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "meant.hpp"

#include <algorithm>
#include <utility>

#include "battle.hpp"
#include "clif.hpp"
#include "light.hpp"
#include "map.hpp"
#include "mob.hpp"
#include "pc.hpp"
#include "script.hpp"
#include "status.hpp"

/// Counts a player's steps, and has them leave a light where they are.
void lantern_step(map_session_data &sd)
{
	s_lanterns &lanterns = sd.lanterns;

	if (lanterns.m != sd.m)	// The lights went out when they left that map.
		lanterns = { sd.m };
	if (sd.bonus.lanterns <= 0) {
		if (!lanterns.spots.empty()) {
			lanterns.spots.clear();
			light_ground(sd, {});
		}
		return;
	}
	if (++lanterns.steps % LANTERN_STEPS != 0)
		return;
	if (lanterns.spots.size() == LANTERN_MOST)
		lanterns.spots.erase(lanterns.spots.begin());
	lanterns.spots.emplace_back(sd.x, sd.y);

	std::vector<std::pair<int16, int16>> cells;

	for (const auto &[x, y] : lanterns.spots) {
		const std::vector<std::pair<int16, int16>> around = light_round(sd.m, x, y, LANTERN_CELLS, 0, 360);

		cells.insert(cells.end(), around.begin(), around.end());
	}
	light_ground(sd, cells);
}

/// What a player deals to a monster that stands in one of their lights.
int64 lantern_damage(const block_list &src, const block_list &bl, int64 damage)
{
	const map_session_data *sd = BL_CAST(BL_PC, battle_get_master(&src));

	if (sd == nullptr || sd->bonus.lanterns <= 0 || bl.type != BL_MOB || bl.m != sd->lanterns.m || !light_on(sd->id, bl.x, bl.y))
		return damage;
	return damage + damage * sd->bonus.lanterns / 100;
}

/// Set while a hit is shared
static bool sharing = false;

/// Whether what lands now is a player's hit being shared. That isn't shared again, and no thread pulls at it and nothing
/// echoes it (battle_damage), or they'd feed one another without end.
bool share_is_landing()
{
	return sharing;
}

/// One of the monsters around takes its part.
static int32 share_out_sub(block_list *bl, va_list ap)
{
	map_session_data *sd = va_arg(ap, map_session_data *);
	const s_even_share *share = va_arg(ap, const s_even_share *);
	mob_data *md = reinterpret_cast<mob_data *>(bl);

	// Not what takes only 1 damage a hit, because it's there to be hit so many times
	if (status_isdead(*md) || (md->status.mode & (MD_IGNOREMELEE | MD_IGNOREMAGIC | MD_IGNORERANGED | MD_IGNOREMISC)) != 0
		|| battle_check_target(sd, md, BCT_ENEMY) <= 0
		|| std::find(share->hit.begin(), share->hit.end(), md->id) != share->hit.end())
		return 0;

	int64 damage = share->damage * sd->bonus.even_share / 100 * md->damagetaken / 100;

	if (!check_distance_bl(sd, md, AFAR_CELLS))
		damage = damage * md->from_afar / 100;
	damage = std::max<int64>(damage, 1);

	clif_damage(*md, *md, gettick(), 0, 0, damage, 1, DMG_ENDURE, 0, false);
	battle_fix_damage(sd, md, damage, 1, share->skill_id);
	return 1;
}

/// The monsters around the hardest of a player's last hits get their part of it.
static TIMER_FUNC(share_out)
{
	map_session_data *sd = map_id2sd(id);

	if (sd == nullptr || sd->even_share.timer != tid)
		return 0;

	const s_even_share share = std::exchange(sd->even_share, {});

	if (share.m != sd->m || status_isdead(*sd))
		return 0;
	sharing = true;
	map_foreachinallarea(share_out_sub, share.m, share.x - SHARE_CELLS, share.y - SHARE_CELLS, share.x + SHARE_CELLS,
		share.y + SHARE_CELLS, BL_MOB, sd, &share);
	sharing = false;
	return 0;
}

/// Remembers a player's hit on a monster, and has it shared in a moment.
void share_hit(block_list &src, const mob_data &md, int64 damage, uint16 skill_id)
{
	map_session_data *sd = BL_CAST(BL_PC, battle_get_master(&src));

	if (sd == nullptr || sd->bonus.even_share <= 0 || damage <= 0)
		return;

	s_even_share &share = sd->even_share;
	const int64 whole = damage * 100 / std::max<int64>(md.damagetaken, 1);

	share.hit.push_back(md.id);
	if (whole > share.damage) {
		share.m = md.m;
		share.x = md.x;
		share.y = md.y;
		share.damage = whole;
		share.skill_id = skill_id;
	}
	if (share.timer == INVALID_TIMER)
		share.timer = add_timer(gettick() + SHARE_GATHERS, share_out, sd->id, 0);
}

/// Remembers where a player was when they go to a town, for the Lady: MtFrom$, MtFromX and MtFromY. Runs, rifts and other
/// maps they couldn't walk to don't count.
void leave_off(map_session_data &sd, int16 to)
{
	map_data *from = map_getmapdata(sd.m), *town = map_getmapdata(to);

	if (from == nullptr || town == nullptr || !town->getMapFlag(MF_TOWN) || from->getMapFlag(MF_TOWN) || from->getMapFlag(MF_NOSAVE)
		|| from->instance_id > 0)
		return;
	pc_setglobalreg_str(&sd, add_str("MtFrom$"), from->name);
	pc_setglobalreg(&sd, add_str("MtFromX"), sd.x);
	pc_setglobalreg(&sd, add_str("MtFromY"), sd.y);
}

/// Whether it's night on a player's screen: as it is on their map, or as they've asked the Sun King for (MtSky: 1 day,
/// 2 night).
bool sky_isdark(map_session_data &sd)
{
	const int64 sky = pc_readglobalreg(&sd, add_str("MtSky"));

	return sky != 0 ? sky == 2 : map_isdark(sd.m);
}

void do_init_meant()
{
	add_timer_func_list(share_out, "share_out");
}
