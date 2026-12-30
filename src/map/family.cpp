// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "family.hpp"

#include <algorithm>
#include <map>
#include <tuple>
#include <unordered_set>
#include <utility>
#include <vector>

#include "battle.hpp"
#include "clif.hpp"
#include "map.hpp"
#include "mob.hpp"
#include "path.hpp"
#include "pc.hpp"
#include "status.hpp"

/// How often what a family has been left does something, in milliseconds
constexpr int32 FAMILY_INTERVAL = 1000;

/// Who's alive, who's waiting for the last one to fall, and what those were carrying, with the rate of each
struct s_family {
	std::vector<int32> living, waiting;
	std::vector<std::pair<std::shared_ptr<s_item_drop>, int32>> left;
};

/// The families by where they're at home: a map, and the cell that their spawn lines share, or FAMILY_SCRIPTED and the
/// number a script gave them
static std::map<std::tuple<int16, int32, int32>, s_family> families;
constexpr int32 FAMILY_SCRIPTED = -1;

static s_family *family_of(const mob_data &md)
{
	if (md.db->leaves == LEAVES_NOTHING)
		return nullptr;
	if (md.spawn != nullptr)
		return &families[{ md.spawn->m, md.spawn->x, md.spawn->y }];
	return md.family != 0 ? &families[{ md.m, FAMILY_SCRIPTED, md.family }] : nullptr;
}

/// The members of a family that are alive, but for one
static std::vector<mob_data *> family_living(s_family &family, const mob_data *but = nullptr)
{
	std::vector<mob_data *> found;

	for (const int32 id : family.living) {
		mob_data *md = map_id2md(id);

		if (md != nullptr && md != but && md->prev != nullptr && !status_isdead(*md) && family_of(*md) == &family)
			found.push_back(md);
	}
	return found;
}

/// Whether a monster has something, its own or left to it
static bool family_has(const mob_data &md, e_leaves what)
{
	return md.db->leaves == what || (md.heir.has & 1 << what) != 0;
}

/// Brings back everybody who's waiting for the last one of a family to fall.
static void family_return(s_family &family)
{
	family.left.clear();
	for (const int32 id : std::exchange(family.waiting, {})) {
		if (mob_data *md = map_id2md(id); md != nullptr && md->prev == nullptr && family_of(*md) == &family)
			mob_setdelayspawn(md);
	}
}

/// A monster spawns. When there's nobody left because the map had been empty for a while, the ones that wait come back,
/// too.
void family_spawn(mob_data &md)
{
	s_family *family = family_of(md);

	if (family == nullptr)
		return;
	if (family_living(*family).empty()) {
		family->living.clear();
		family_return(*family);
	}
	family->living.push_back(md.id);
}

/// A script puts a monster it has called, which has no home, into one of its map's families.
void family_join(mob_data &md, int32 number)
{
	if (md.spawn != nullptr || md.family != 0)
		return;
	md.family = number;
	family_spawn(md);
}

/// A falling monster's drop stays in the family while somebody's left. Returns whether it does.
bool family_keeps(mob_data &md, const std::shared_ptr<s_item_drop> &item, int32 rate)
{
	s_family *family = family_of(md);

	if (family == nullptr || family_living(*family, &md).empty())
		return false;
	family->left.emplace_back(item, rate);
	return true;
}

/// What the last one of a family has, besides its own drops
std::vector<std::pair<std::shared_ptr<s_item_drop>, int32>> family_left(const mob_data &md)
{
	s_family *family = family_of(md);

	if (family == nullptr || !family_living(*family, &md).empty())
		return {};
	return std::exchange(family->left, {});
}

/// Gives what a monster leaves to the others: its strength in equal shares, and to each of them everything else. An elite
/// is the favorite, and gets all of it alone.
static void family_share(const mob_data &md, int32 strength, std::vector<mob_data *> heirs, map_session_data *killer)
{
	if (const auto favorite = std::find_if(heirs.begin(), heirs.end(),
			[](const mob_data *heir) { return heir->elite == MOBELITE_LEADER; }); favorite != heirs.end())
		heirs = { *favorite };
	for (mob_data *heir : heirs) {
		heir->heir.strength += strength / static_cast<int32>(heirs.size());
		heir->heir.has |= md.heir.has | 1 << md.db->leaves;
		heir->heir.coat = std::max(heir->heir.coat, md.db->leaves == LEAVES_COAT ? FAMILY_COAT : md.heir.coat);
		if (heir->family != 0 && heir->base_status != nullptr) {
			// status_calc_mob would make its stats anew, without what a script has given it (setunitdata).
			family_stats(*heir, *heir->base_status);
			heir->status.rhw.range = heir->base_status->rhw.range;	// status_calc_bl_ leaves the range as it is
			status_calc_bl_(heir, status_db.getSCB_BATTLE());
		} else
			status_calc_mob(heir, SCO_NONE);
		if (family_has(*heir, LEAVES_GRUDGE) && killer != nullptr && killer->m == heir->m)
			mob_target(heir, killer, distance_bl(heir, killer));
		clif_emotion(*heir, ET_CRY);
		clif_specialeffect(heir, EF_ENHANCE, AREA);
		clif_name_area(heir);
	}
}

/// The player behind a hit or a kill: whoever dealt it, or the owner of whatever did
static map_session_data *family_player(const block_list *src)
{
	return src != nullptr ? map_id2sd(battle_get_master(src)->id) : nullptr;
}

/// A monster fell. What it leaves goes to its family, or its strength to whoever killed it, if they've got a forged will.
void family_fallen(mob_data &md, block_list *src)
{
	map_session_data *sd = family_player(src);

	if (sd != nullptr && sd->bonus.learns > 0)
		sc_start(sd, sd, SC_LEARNED, 100, md.status.race, LEARNED_TIME);

	s_family *family = family_of(md);
	status_change_entry *will = sd != nullptr && md.special_state.ai == AI_NONE ? sd->sc.getSCE(SC_FORGED_WILL) : nullptr;
	const int32 strength = (md.db->leaves == LEAVES_FORTUNE ? FAMILY_FORTUNE : FAMILY_OWN) + md.heir.strength;

	if (will != nullptr && will->val1 < FORGED_MOST) {
		char message[CHAT_SIZE_MAX];

		will->val1 = std::min(will->val1 + strength, FORGED_MOST);
		safesnprintf(message, sizeof(message), "It left you its strength. You hit %d%% harder.",
			will->val1 * FORGED_HARDER / FAMILY_OWN);
		clif_showscript(sd, message, SELF);
		clif_specialeffect(sd, EF_ENHANCE, AREA);
	}
	if (family == nullptr)
		return;
	family->living.erase(std::remove(family->living.begin(), family->living.end(), md.id), family->living.end());
	if (will == nullptr)
		family_share(md, strength, family_living(*family), sd);
	md.heir = {};
}

/// Whether a monster that fell stays away until the last one of its family has. That one brings the others back.
bool family_waits(mob_data &md)
{
	s_family *family = family_of(md);

	if (family == nullptr)
		return false;
	if (!family_living(*family).empty()) {
		family->waiting.push_back(md.id);
		return true;
	}
	family_return(*family);
	return false;
}

/// What a monster was left makes it quicker, and lets it hit from farther away.
void family_stats(const mob_data &md, status_data &status)
{
	if (family_has(md, LEAVES_DISTANCE))
		status.rhw.range = std::max(status.rhw.range, FAMILY_DISTANCE);
	if (family_has(md, LEAVES_GRUDGE))
		status.speed = std::min(status.speed, FAMILY_RUNS);
}

/// Turns the next step of a monster that has strayed from its family's home back toward it.
void family_homeward(const mob_data &md, int32 &dx, int32 &dy, int32 most)
{
	if (md.spawn == nullptr || family_of(md) == nullptr
		|| check_distance_blxy(&md, md.spawn->x, md.spawn->y, FAMILY_HOME))
		return;
	dx = std::clamp(md.spawn->x - md.x, -most, most);
	dy = std::clamp(md.spawn->y - md.y, -most, most);
}

/// The percent that a player knows a monster's race by (bLearns), or 0
static int32 family_learned(const map_session_data *sd, const mob_data &md)
{
	const status_change_entry *learned = sd != nullptr ? sd->sc.getSCE(SC_LEARNED) : nullptr;

	return learned != nullptr && learned->val1 == md.status.race ? sd->bonus.learns : 0;
}

/// What a hit comes to with what whoever gives it has been left, or knows (bLearns), and nothing at all for whoever's
/// wearing the coat
int64 family_damage(const block_list &src, block_list &bl, int64 damage)
{
	if (damage <= 0)
		return damage;
	if (bl.type == BL_MOB) {
		if (s_heir &heir = static_cast<mob_data &>(bl).heir; heir.coat > 0) {
			heir.coat--;
			clif_specialeffect(&bl, EF_GUARD, AREA);
			clif_name_area(&bl);
			return 0;
		}
	}

	const map_session_data *sd = family_player(&src);

	if (sd == nullptr) {
		if (src.type != BL_MOB)
			return damage;

		const mob_data &md = static_cast<const mob_data &>(src);
		const map_session_data *target = BL_CAST(BL_PC, &bl);

		return damage * (100 + md.heir.strength * FAMILY_HARDER / FAMILY_OWN - family_learned(target, md) / 2) / 100;
	}

	int32 rate = 100;

	if (const status_change_entry *will = sd->sc.getSCE(SC_FORGED_WILL); will != nullptr)
		rate += will->val1 * FORGED_HARDER / FAMILY_OWN;
	if (bl.type == BL_MOB)
		rate += family_learned(sd, static_cast<const mob_data &>(bl));
	return damage * rate / 100;
}

/// The percent more EXP a monster gives for what it has been left, twice as much after Seed cake (SC_CAMP_CAKE)
int32 family_exp(const mob_data &md, const block_list *killer)
{
	const map_session_data *sd = family_player(killer);

	return md.heir.strength * FAMILY_EXP / FAMILY_OWN * (sd != nullptr && sd->sc.hasSCE(SC_CAMP_CAKE) ? 2 : 1);
}

/// Burns everybody close to a monster that's fighting. Nobody burns twice.
static void family_burn(mob_data &md, std::unordered_set<int32> &burnt)
{
	map_foreachinallrange([](block_list *bl, va_list ap) -> int32 {
		mob_data *md = va_arg(ap, mob_data *);
		std::unordered_set<int32> &burnt = *va_arg(ap, std::unordered_set<int32> *);
		const map_session_data &sd = *reinterpret_cast<map_session_data *>(bl);

		if (pc_isdead(&sd) || !burnt.insert(sd.id).second)
			return 0;

		const int32 damage = std::max(1, static_cast<int32>(static_cast<int64>(sd.battle_status.max_hp) * FAMILY_FLAME / 100));

		clif_specialeffect(bl, EF_FIREHIT, AREA);
		clif_damage(*bl, *bl, gettick(), 0, 0, damage, 1, DMG_ENDURE, 0, false);
		battle_fix_damage(md, bl, damage, 0, 0);
		return 1;
	}, &md, FAMILY_FLAME_CELLS, BL_PC, &md, &burnt);
}

/// The owner of the coat puts it around whoever has the least HP left.
static void family_lend(mob_data &md, const std::vector<mob_data *> &family, t_tick tick)
{
	mob_data *worst = nullptr;
	const auto left = [](const mob_data *of) { return static_cast<double>(of->status.hp) / of->status.max_hp; };

	if (DIFF_TICK(tick, md.heir.lent) < FAMILY_COAT_AGAIN)
		return;
	for (mob_data *other : family) {
		if (other != &md && other->heir.coat == 0 && other->status.hp < other->status.max_hp
			&& check_distance_bl(&md, other, FAMILY_COAT_CELLS) && (worst == nullptr || left(other) < left(worst)))
			worst = other;
	}
	if (worst == nullptr)
		return;
	md.heir.lent = tick;
	worst->heir.coat = FAMILY_COAT;
	clif_emotion(md, ET_THROB);
	clif_specialeffect(worst, EF_GUARD, AREA);
	clif_name_area(worst);
}

static TIMER_FUNC(family_timer)
{
	std::unordered_set<int32> burnt;

	for (auto &[home, family] : families) {
		if (map_getmapdata(std::get<0>(home))->users == 0)
			continue;

		const std::vector<mob_data *> living = family_living(family);

		for (mob_data *md : living) {
			if (md->db->leaves == LEAVES_COAT)
				family_lend(*md, living, tick);
			if (md->target_id != 0 && family_has(*md, LEAVES_FLAME))
				family_burn(*md, burnt);
		}
	}
	return 0;
}

void do_init_family()
{
	add_timer_func_list(family_timer, "family_timer");
	add_timer_interval(gettick() + FAMILY_INTERVAL, family_timer, 0, 0, FAMILY_INTERVAL);
}
