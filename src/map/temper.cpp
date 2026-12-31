// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "temper.hpp"

#include <algorithm>
#include <memory>
#include <unordered_map>
#include <unordered_set>

#include "battle.hpp"
#include "clif.hpp"
#include "map.hpp"
#include "mob.hpp"
#include "npc.hpp"
#include "path.hpp"
#include "pc.hpp"
#include "skill.hpp"
#include "status.hpp"
#include "unit.hpp"

/// How often the hearths, what glows and the smithy's monsters look at what they do next, in milliseconds
constexpr int32 TEMPER_BEAT = 250;
/// How many cells of its flames a hearth shows to each side
constexpr int32 HEARTH_FLAMES = 1;

/// One hearth, by the ID of its NPC
struct s_hearth {
	int32 heats = HEARTH_HEATS;	///< How many more monsters it heats before it's cold
	t_tick lights = 0;			///< When it burns again, or 0 while it does
	int32 flames = 0;			///< What shows them
};

static std::unordered_map<int32, s_hearth> hearths;
/// What glows, monsters and players: the timer sees it cool, or go into water
static std::unordered_set<int32> glowing;
/// The monsters that have something to do with it (Smithy in mob_db.yml) and are alive
static std::unordered_set<int32> smiths;

static constexpr sc_type temper_status(e_temper temper)
{
	return temper == TEMPER_HOT ? SC_GLOWING : temper == TEMPER_HARD ? SC_HARDENED : SC_BRITTLE;
}

e_temper temper_of(const block_list &bl)
{
	const status_change *sc = status_get_sc(&bl);

	for (const e_temper temper : { TEMPER_HOT, TEMPER_HARD, TEMPER_BRITTLE }) {
		if (sc != nullptr && sc->hasSCE(temper_status(temper)))
			return temper;
	}
	return TEMPER_NONE;
}

/// Turns a monster or player hot, hard or brittle. A <lasts> of 0 is until something else changes it.
static void temper_set(block_list &bl, e_temper temper, t_tick lasts)
{
	const e_temper now = temper_of(bl);

	if (now != TEMPER_NONE && now != temper)
		status_change_end(&bl, temper_status(now));
	glowing.erase(bl.id);
	sc_start(&bl, &bl, temper_status(temper), 100, 1, lasts > 0 ? lasts : INFINITE_TICK);
	if (temper == TEMPER_HOT)
		glowing.insert(bl.id);
	if (now != temper)
		clif_specialeffect(&bl, temper == TEMPER_HOT ? EF_FIREHIT : temper == TEMPER_HARD ? EF_GUARD : EF_COLDHIT,
			AREA);
	if (map_session_data *sd = BL_CAST(BL_PC, &bl); sd != nullptr) {
		pc_setreg(sd, add_str("@Temper"), temper);
		npc_script_event_now(*sd, NPCE_TEMPER);
	}
}

/// Heats something, unless it glows already, is hard or is brittle. Returns whether it did.
static bool temper_heat(block_list &bl)
{
	const mob_data *md = BL_CAST(BL_MOB, &bl);
	const e_temper now = temper_of(bl);

	if (status_isdead(bl) ||
		(now != TEMPER_NONE && !(now == TEMPER_HARD && md != nullptr && md->db->smith == SMITH_HARD)))
		return false;

	const map_session_data *eater = md != nullptr ? map_id2sd(md->target_id) : nullptr;

	temper_set(bl, TEMPER_HOT,
		TEMPER_GLOWS + (eater != nullptr && eater->sc.hasSCE(SC_CAMP_BRITTLE) ? TEMPER_GLOWS_MEAL : 0));
	return true;
}

/// A hearth is lit or goes cold, and its flames show it.
static void hearth_burn(npc_data &nd, s_hearth &hearth, bool lit)
{
	if (std::shared_ptr<s_skill_unit_group> group = skill_id2group(hearth.flames); group != nullptr)
		skill_delunitgroup(group);
	hearth.flames = 0;
	hearth.heats = HEARTH_HEATS;
	hearth.lights = lit ? 0 : gettick() + HEARTH_COLD;
	if (!lit)
		return;

	constexpr int32 side = HEARTH_FLAMES * 2 + 1;
	std::shared_ptr<s_skill_unit_group> group = skill_initpicture(nd, side * side, UNT_FIREWALL);
	int32 drawn = 0;

	if (group == nullptr)
		return;
	hearth.flames = group->group_id;
	for (int32 dx = -HEARTH_FLAMES; dx <= HEARTH_FLAMES; dx++) {
		for (int32 dy = -HEARTH_FLAMES; dy <= HEARTH_FLAMES; dy++)
			skill_initunit(group, drawn++, nd.x + dx, nd.y + dy, 0, 0, false, 1, -1);
	}
}

/// Makes an NPC a hearth, which burns.
void hearth_set(npc_data &nd)
{
	hearth_burn(nd, hearths[nd.id], true);
}

bool hearth_lit(int32 id)
{
	const auto found = hearths.find(id);

	return found != hearths.end() && found->second.lights == 0;
}

/// The nearest hearth on somebody's map that is as asked, or nullptr.
static npc_data *hearth_near(const block_list &bl, int32 cells, bool lit)
{
	npc_data *nearest = nullptr;

	for (const auto &[id, hearth] : hearths) {
		npc_data *nd = map_id2nd(id);

		if (nd == nullptr || nd->m != bl.m || (hearth.lights == 0) != lit || !check_distance_bl(nd, &bl, cells))
			continue;
		if (nearest == nullptr || distance_bl(nd, &bl) < distance_bl(nearest, &bl))
			nearest = nd;
	}
	return nearest;
}

/// A monster spawns: one that comes hard is, and one that burns does.
void temper_spawn(mob_data &md)
{
	md.smith = {};
	if (md.db->smith == SMITH_NONE)
		return;
	smiths.insert(md.id);
	if (md.db->smith == SMITH_HARD)
		temper_set(md, TEMPER_HARD, 0);
	else if (md.db->smith == SMITH_BURNS)
		temper_set(md, TEMPER_HOT, 0);
}

/// What a hit does to something hot or hard.
int64 temper_damage(const block_list &bl, int64 damage)
{
	switch (temper_of(bl)) {
	case TEMPER_HOT:
		return damage + damage * TEMPER_SOFT / 100;
	case TEMPER_HARD:
		return damage - damage * TEMPER_LESS / 100;
	default:
		return damage;
	}
}

/// A piece breaks out of something that was brittle when it was hit.
static TIMER_FUNC(temper_breaks)
{
	block_list *bl = map_id2bl(id);

	if (bl == nullptr || bl->prev == nullptr || status_isdead(*bl))
		return 0;

	const mob_data *md = BL_CAST(BL_MOB, bl);
	const int64 share = md != nullptr && md->db->get_bosstype() != BOSSTYPE_NONE ? TEMPER_BREAKS_BOSS : TEMPER_BREAKS;
	const int64 damage = static_cast<int64>(status_get_max_hp(bl)) * share / 100;
	block_list *src = map_id2bl(static_cast<int32>(data));

	clif_specialeffect(bl, EF_ICECRASH, AREA);
	clif_damage(*bl, *bl, tick, 0, 0, damage, 1, DMG_ENDURE, 0, false);
	status_fix_damage(src, bl, damage, 0, 0);
	return 0;
}

/// Drags something toward something else, up to the first wall.
static void temper_pull(block_list &bl, const block_list &to, int32 cells)
{
	const uint8 dir = map_calc_dir(&bl, to.x, to.y);

	unit_blown(&bl, dirx[dir], diry[dir], cells, BLOWN_NONE);
}

/// Those that cling are drawn to one that was hit.
static void smith_cling(mob_data &md)
{
	const t_tick tick = gettick();

	if (DIFF_TICK(md.smith.next, tick) > 0)
		return;
	md.smith.next = tick + SMITH_CLING_EVERY;
	map_foreachinallrange([](block_list *bl, va_list ap) -> int32 {
		const mob_data &to = *va_arg(ap, const mob_data *);
		mob_data &md = *reinterpret_cast<mob_data *>(bl);

		if (md.id == to.id || md.db->smith != SMITH_CLINGS || status_isdead(md))
			return 0;
		md.smith.next = to.smith.next;	// they don't all pull at once
		if (const int32 cells = distance_bl(&md, &to) - 1; cells > 0)
			temper_pull(md, to, cells);
		return 1;
	}, &md, SMITH_CLING_REACH, BL_MOB, &md);
}

/// Something takes a hit from somebody.
void temper_hurt(block_list &bl, block_list *src)
{
	if (src == nullptr)
		return;

	mob_data *md = BL_CAST(BL_MOB, &bl);

	if (temper_of(bl) == TEMPER_BRITTLE) {
		status_change_end(&bl, SC_BRITTLE);
		add_timer(gettick() + 1, temper_breaks, bl.id, src->id);	// once this hit is through
		if (md != nullptr)
			md->smith.breaks++;
	}
	if (md != nullptr && md->db->smith == SMITH_CLINGS)
		smith_cling(*md);
}

/// What passes a lit hearth is heated.
static void hearth_heats(npc_data &nd, s_hearth &hearth, t_tick tick)
{
	if (map_getmapdata(nd.m)->users == 0)
		return;
	if (hearth.lights != 0) {
		if (DIFF_TICK(hearth.lights, tick) <= 0)
			hearth_burn(nd, hearth, true);
		return;
	}
	map_foreachinallrange([](block_list *bl, va_list ap) -> int32 {
		return temper_heat(*bl);
	}, &nd, HEARTH_REACH_PLAYER, BL_PC);
	hearth.heats -= map_foreachinallrange([](block_list *bl, va_list ap) -> int32 {
		return temper_heat(*bl);
	}, &nd, HEARTH_REACH, BL_MOB);
	if (hearth.heats <= 0)
		hearth_burn(nd, hearth, false);
}

/// Something that glows has cooled, or is in water.
static void temper_cools()
{
	const std::unordered_set<int32> now = glowing;

	for (const int32 id : now) {
		block_list *bl = map_id2bl(id);

		if (bl == nullptr || status_isdead(*bl)) {
			glowing.erase(id);
			continue;
		}
		if (bl->prev == nullptr)	// on its way from one place to another
			continue;

		const mob_data *md = BL_CAST(BL_MOB, bl);

		if (map_getcell(bl->m, bl->x, bl->y, CELL_CHKWATER))
			temper_set(*bl, TEMPER_BRITTLE, TEMPER_GLOWS);
		else if (temper_of(*bl) != TEMPER_HOT)
			temper_set(*bl, TEMPER_HARD, md != nullptr && md->db->smith == SMITH_HARD ? 0 : TEMPER_HOLDS);
	}
}

/// One that feeds has wound up: whoever still stands next to it goes toward the nearest hearth.
static void smith_throw(mob_data &md)
{
	map_session_data *sd = map_id2sd(md.target_id);

	if (sd == nullptr || sd->prev == nullptr || pc_isdead(sd) || !check_distance_bl(&md, sd, SMITH_FEED_REACH) ||
		unit_blown_immune(sd, 0x3) != UB_KNOCKABLE)
		return;

	if (const npc_data *hearth = hearth_near(*sd, AREA_SIZE * 3, true); hearth != nullptr)
		temper_pull(*sd, *hearth, std::min<int32>(SMITH_FEED_CELLS, distance_bl(hearth, sd)));
}

/// One of the smithy's monsters does what it does.
static void smith_acts(mob_data &md, t_tick tick)
{
	if (md.db->smith == SMITH_BURNS) {
		if (const e_temper now = temper_of(md); now == TEMPER_NONE || now == TEMPER_HARD)
			temper_set(md, TEMPER_HOT, 0);
		if (md.ud.walktimer != INVALID_TIMER && temper_of(md) == TEMPER_HOT) {
			map_foreachinallrange([](block_list *bl, va_list ap) -> int32 {
				return temper_heat(*bl);
			}, &md, SMITH_BURN_REACH, BL_MOB | BL_PC);
		}
		return;
	}
	if (md.sc.cant.attack) {
		md.smith.acts = 0;
		return;
	}
	if (md.smith.acts != 0) {
		if (DIFF_TICK(md.smith.acts, tick) > 0)
			return;
		md.smith.acts = 0;
		if (md.db->smith == SMITH_FEEDS)
			smith_throw(md);
		else if (npc_data *hearth = hearth_near(md, SMITH_LIGHT_REACH, false); hearth != nullptr)
			hearth_burn(*hearth, hearths[hearth->id], true);
		return;
	}
	if (DIFF_TICK(md.smith.next, tick) > 0)
		return;
	if (md.db->smith == SMITH_FEEDS) {
		const map_session_data *sd = map_id2sd(md.target_id);

		if (sd == nullptr || sd->m != md.m || !check_distance_bl(&md, sd, SMITH_FEED_REACH))
			return;
		md.smith.next = tick + SMITH_FEED_EVERY;
		md.smith.acts = tick + SMITH_FEED_WARNS;
		clif_emotion(md, ET_FRET);
	} else if (md.db->smith == SMITH_LIGHTS) {
		const npc_data *hearth = hearth_near(md, SMITH_LIGHT_REACH, false);

		if (hearth == nullptr)
			return;
		md.smith.next = tick + SMITH_LIGHT_EVERY;
		md.smith.acts = tick + SMITH_LIGHT_TAKES;
		unit_setdir(&md, map_calc_dir(&md, hearth->x, hearth->y));
		clif_specialeffect(&md, EF_BEGINSPELL4, AREA);
	}
}

static TIMER_FUNC(temper_timer)
{
	for (auto it = hearths.begin(); it != hearths.end();) {
		npc_data *nd = map_id2nd(it->first);

		if (nd == nullptr) {	// its script was reloaded
			it = hearths.erase(it);
			continue;
		}
		hearth_heats(*nd, it->second, tick);
		++it;
	}
	temper_cools();
	for (auto it = smiths.begin(); it != smiths.end();) {
		mob_data *md = map_id2md(*it);

		if (md == nullptr || md->prev == nullptr || status_isdead(*md)) {
			it = smiths.erase(it);
			continue;
		}
		++it;
		if (map_getmapdata(md->m)->users > 0)
			smith_acts(*md, tick);
	}
	return 0;
}

void do_init_temper()
{
	add_timer_func_list(temper_breaks, "temper_breaks");
	add_timer_func_list(temper_timer, "temper_timer");
	add_timer_interval(gettick() + TEMPER_BEAT, temper_timer, 0, 0, TEMPER_BEAT);
}
