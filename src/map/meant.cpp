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

/// What a player deals to a monster with the villains' uniques: to one that stands in one of their lights, one that they
/// know by heart, and one that hasn't hurt them.
int64 meant_damage(const block_list &src, const block_list &bl, int64 damage)
{
	const map_session_data *sd = BL_CAST(BL_PC, battle_get_master(&src));
	const mob_data *md = BL_CAST(BL_MOB, &bl);

	if (sd == nullptr || md == nullptr)
		return damage;
	if (sd->bonus.lanterns > 0 && bl.m == sd->lanterns.m && light_on(sd->id, bl.x, bl.y))
		damage += damage * sd->bonus.lanterns / 100;
	if (sd->bonus.by_heart > 0)
		damage += damage * sd->bonus.by_heart * pc_bestiary_mastery(*sd, md->mob_id) / 100;
	if (sd->bonus.unhurt > 0 && std::none_of(sd->hurt_by.begin(), sd->hurt_by.end(), [md](const auto &by) {
			return by.first == md->id && DIFF_TICK(gettick(), by.second) < UNHURT_AFTER;
		}))
		damage += damage * sd->bonus.unhurt / 100;
	return damage;
}

/// What's left of a hit on a monster that takes less from far away (UMOB_FROMAFAR) or from in front (UMOB_FROMFRONT).
int64 meant_held_off(const block_list &src, const mob_data &md, int64 damage)
{
	if (md.from_afar != 100 && !check_distance_bl(&src, &md, AFAR_CELLS))
		damage = std::max<int64>(damage * md.from_afar / 100, 1);
	if (md.from_front != 100) {
		const block_list *master = battle_get_master(&src);

		if (master != nullptr && map_check_dir(map_calc_dir(&md, master->x, master->y), md.ud.dir) == 0)
			damage = std::max<int64>(damage * md.from_front / 100, 1);
	}
	return damage;
}

/// What waited too long lands. It can kill.
static TIMER_FUNC(put_off_lands)
{
	map_session_data *sd = map_id2sd(id);

	if (sd == nullptr || sd->put_off.timer != tid)
		return 0;
	status_zap(sd, std::exchange(sd->put_off, {}).held, 0);
	return 0;
}

/// A monster hurts a player. Returns what lands now.
int64 meant_hurt(map_session_data &sd, const block_list &src, int64 damage)
{
	const t_tick tick = gettick();

	if (src.type != BL_MOB || damage < 1)
		return damage;
	if (sd.bonus.unhurt > 0) {
		sd.hurt_by.erase(std::remove_if(sd.hurt_by.begin(), sd.hurt_by.end(), [&src, tick](const auto &by) {
			return by.first == src.id || DIFF_TICK(tick, by.second) >= UNHURT_AFTER;
		}), sd.hurt_by.end());
		sd.hurt_by.emplace_back(src.id, tick);
	}
	if (sd.bonus.put_off <= 0)
		return damage;

	const int64 later = damage * std::min(sd.bonus.put_off, 100) / 100;

	sd.put_off.held += later;
	if (sd.put_off.timer == INVALID_TIMER)
		sd.put_off.timer = add_timer(tick + PUT_OFF_WAITS, put_off_lands, sd.id, 0);
	return damage - later;
}

/// Set while a hit is shared, or what waited turns around
static bool sharing = false;

/// Whether what lands now is one of those. That isn't shared again, and no thread pulls at it and nothing
/// echoes it (battle_damage), or they'd feed one another without end.
bool share_is_landing()
{
	return sharing;
}

/// Whether a monster takes only 1 damage a hit, because it's there to be hit so many times
static bool takes_one(const mob_data &md)
{
	return (md.status.mode & (MD_IGNOREMELEE | MD_IGNOREMAGIC | MD_IGNORERANGED | MD_IGNOREMISC)) != 0;
}

/// One of the monsters around takes its part.
static int32 share_out_sub(block_list *bl, va_list ap)
{
	map_session_data *sd = va_arg(ap, map_session_data *);
	const s_even_share *share = va_arg(ap, const s_even_share *);
	mob_data *md = reinterpret_cast<mob_data *>(bl);

	if (status_isdead(*md) || takes_one(*md) || battle_check_target(sd, md, BCT_ENEMY) <= 0
		|| std::find(share->hit.begin(), share->hit.end(), md->id) != share->hit.end())
		return 0;

	const int64 damage = meant_held_off(*sd, *md,
		std::max<int64>(share->damage * sd->bonus.even_share / 100 * md->damagetaken / 100, 1));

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

/// One of the monsters around what fell takes all that waited.
static int32 put_off_turns_sub(block_list *bl, va_list ap)
{
	map_session_data *sd = va_arg(ap, map_session_data *);
	const int64 held = va_arg(ap, int64);
	mob_data *md = reinterpret_cast<mob_data *>(bl);

	if (status_isdead(*md) || takes_one(*md) || battle_check_target(sd, md, BCT_ENEMY) <= 0)
		return 0;

	const int64 damage = meant_held_off(*sd, *md, std::max<int64>(held * PUT_OFF_WORTH * md->damagetaken / 100, 1));

	clif_damage(*md, *md, gettick(), 0, 0, damage, 1, DMG_ENDURE, 0, false);
	battle_fix_damage(sd, md, damage, 1, 0);
	return 1;
}

/// A player kills something, and what waited for them turns around.
void put_off_turns(map_session_data &sd, const block_list &fallen)
{
	if (sd.put_off.held <= 0 || fallen.type != BL_MOB)
		return;

	const s_put_off waited = std::exchange(sd.put_off, {});	// first, because what falls to it is a kill as well
	const bool was = std::exchange(sharing, true);

	delete_timer(waited.timer, put_off_lands);
	clif_specialeffect(&fallen, EF_WATERBALL2, AREA);
	map_foreachinallrange(put_off_turns_sub, &fallen, PUT_OFF_CELLS, BL_MOB, &sd, waited.held);
	sharing = was;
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
	add_timer_func_list(put_off_lands, "put_off_lands");
}
