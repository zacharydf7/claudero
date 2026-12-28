// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "age.hpp"

#include <algorithm>
#include <cstring>
#include <string>

#include <common/random.hpp>
#include <common/strlib.hpp>

#include "clif.hpp"
#include "map.hpp"
#include "mob.hpp"
#include "pc.hpp"
#include "status.hpp"
#include "unit.hpp"

/// How often the waters look at who's in them, in milliseconds
constexpr int32 AGE_INTERVAL = 500;

static TIMER_FUNC(age_timer);

/// Makes a monster what it grows into or grew from. It keeps its target, its place among elites and who has hurt it.
static void age_family(mob_data &md, uint16 mob_id)
{
	const std::string base = md.db->jname, name = md.name;
	const size_t at = name.rfind(base);
	const auto dmglog = md.dmglog;
	const uint16 droprate = md.droprate, exprate = md.exprate;
	const int32 target_id = md.target_id;

	md.level = 0;	// status_calc_mob gives it the other one's
	mob_class_change(&md, mob_id);
	if (at != std::string::npos)	// "Elite Swift Brook"
		safestrncpy(md.name, (name.substr(0, at) + md.db->jname).c_str(), NAME_LENGTH);
	md.dmglog = dmglog;
	md.droprate = droprate;
	md.exprate = exprate;
	md.target_id = target_id;
	clif_name_area(&md);
}

/// Makes a monster without a family young, itself again or old.
static void age_alone(mob_data &md, int8 age)
{
	const auto rate = [](int8 of) { return of > 0 ? AGE_OLD : of < 0 ? AGE_YOUNG : s_age_rate{ 100, 100, 100, 100 }; };
	const s_age_rate was = rate(md.age), now = rate(age);
	const uint16 droprate = md.droprate * now.drop / was.drop, exprate = md.exprate * now.exp / was.exp;

	md.age = age;
	md.special_state.size = age > 0 ? SZ_BIG : age < 0 ? SZ_MEDIUM : SZ_SMALL;	// as elites have it: small is none
	status_calc_mob(&md, SCO_FIRST);
	md.droprate = droprate;
	md.exprate = exprate;
	unit_refresh(&md);
}

/**
 * Makes a monster one age older, with all its HP, or one age younger, as hurt as it was.
 * @return False if it can't be: it's as old or young as it gets, a boss, worth nothing, or, if it has no family, an
 *   elite or something a script gave its own stats
 */
static bool age_change(mob_data &md, bool older)
{
	const uint16 mob_id = older ? md.db->grows_into : md.db->grew_from;
	const bool family = md.db->grows_into != 0 || md.db->grew_from != 0;
	const int8 age = md.age + (older ? 1 : -1);

	if (md.prev == nullptr || status_isdead(md) || md.db->get_bosstype() != BOSSTYPE_NONE || md.db->base_exp == 0)
		return false;
	if (family ? mob_id == 0 : age < -1 || age > 1 || md.elite != MOBELITE_NONE || (md.age == 0 && md.base_status != nullptr))
		return false;

	const int64 share = static_cast<int64>(md.status.hp) * 1000 / std::max<uint32>(md.status.max_hp, 1);
	const bool pile_landing = md.pile_landing, echo_landing = md.echo_landing;

	if (family)
		age_family(md, mob_id);
	else
		age_alone(md, age);
	md.wading = 0;
	md.pile_landing = pile_landing;
	md.echo_landing = echo_landing;
	md.status.hp = older ? md.status.max_hp : static_cast<uint32>(std::max<int64>(md.status.max_hp * share / 1000, 1));
	mob_heal(&md, 0);
	clif_specialeffect(&md, older ? EF_GUMGANG : EF_ENHANCE, AREA);
	sc_start(&md, &md, SC_STOPPED, 100, 0, AGE_PAUSE);
	return true;
}

/// Ages a monster that nobody has hurt yet, for val1 percent of those that somebody with SC_CAMP_CHEESE hits.
void age_cheese(const block_list &src, mob_data &md)
{
	const status_change *sc = status_get_sc(&src);
	const status_change_entry *cheese = sc != nullptr ? sc->getSCE(SC_CAMP_CHEESE) : nullptr;

	// What hits a stopped monster isn't in its log until its pile lands (stopped.hpp), and then it gets its turn.
	if (cheese != nullptr && md.dmglog.empty() && !md.sc.hasSCE(SC_STOPPED) && rnd_chance(cheese->val1, 100))
		age_change(md, true);
}

/// Which water a unit is in: more than 0 for gold, less for silver, 0 for neither.
static int32 age_water(const block_list &bl, int32 rule)
{
	if (map_getcell(bl.m, bl.x, bl.y, CELL_CHKSILVER))
		return -1;
	return rule == AGING_FLOOD || map_getcell(bl.m, bl.x, bl.y, CELL_CHKGOLD) ? 1 : 0;
}

static int32 age_mob_sub(block_list *bl, va_list ap)
{
	mob_data &md = *reinterpret_cast<mob_data *>(bl);
	const int32 water = age_water(md, va_arg(ap, int32));

	if (md.sc.hasSCE(SC_STOPPED))
		return 0;
	// Out of one water, or out of it and into the other, and it starts over.
	md.wading = water == 0 || md.wading * water < 0 ? 0 : md.wading + water * AGE_INTERVAL;
	return std::abs(md.wading) >= AGE_AFTER && age_change(md, water > 0) ? 1 : 0;
}

static int32 age_pc_sub(block_list *bl, va_list ap)
{
	map_session_data &sd = *reinterpret_cast<map_session_data *>(bl);
	const int32 water = age_water(sd, va_arg(ap, int32));
	const status_data &status = sd.battle_status;
	const int64 hp = status.max_hp, sp = status.max_sp;

	if (water == 0 || pc_isdead(&sd) || sd.invincible_timer != INVALID_TIMER)
		return 0;
	if (water > 0) {
		status_heal(&sd, 0, sp * AGE_GIVES / 100, 0);
		if (const int64 left = status.hp - hp * AGE_LEAST_HP / 100; left > 0)
			status_zap(&sd, std::min(left, hp * AGE_TAKES / 100), 0);
	} else {
		status_heal(&sd, hp * AGE_GIVES / 100, 0, 0);
		status_zap(&sd, 0, std::min<int64>(status.sp, sp * AGE_TAKES / 100));
	}
	return 1;
}

static TIMER_FUNC(age_timer)
{
	static bool second = false;

	second = !second;
	for (int16 m = 0; m < map_num; m++) {
		const map_data *mapdata = map_getmapdata(m);
		const int32 rule = mapdata != nullptr && mapdata->users > 0 ? map_getmapflag(m, MF_AGING) : 0;

		if (rule <= 0)
			continue;
		map_foreachinmap(age_mob_sub, m, BL_MOB, rule);
		if (second)
			map_foreachinmap(age_pc_sub, m, BL_PC, rule);
	}
	return 0;
}

void do_init_age()
{
	add_timer_func_list(age_timer, "age_timer");
	add_timer_interval(gettick() + AGE_INTERVAL, age_timer, 0, 0, AGE_INTERVAL);
}
