// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "hats.hpp"

#include <algorithm>
#include <unordered_set>
#include <vector>

#include <common/random.hpp>

#include "battle.hpp"
#include "clif.hpp"
#include "followed.hpp"
#include "ink.hpp"
#include "itemdb.hpp"
#include "map.hpp"
#include "mob.hpp"
#include "npc.hpp" // fake_nd
#include "path.hpp"
#include "pc.hpp"
#include "status.hpp"
#include "unit.hpp"

/// How often the timer looks at what wears a hat, in milliseconds
constexpr int32 HAT_INTERVAL = 1000;

constexpr int32 HAT_KINDS = ARRAYLENGTH(HAT_ITEMS);

/// The monsters and the players that wear one
static std::unordered_set<int32> wearers, dressed;

/// The hat an item on the floor stands for
e_hat hats_of(t_itemid nameid)
{
	const auto found = std::find(std::begin(HAT_ITEMS), std::end(HAT_ITEMS), nameid);

	return found == std::end(HAT_ITEMS) ? HAT_NONE : static_cast<e_hat>(1 << (found - std::begin(HAT_ITEMS)));
}

static int32 hats_index(e_hat hat)
{
	return hat == HAT_NURSE ? 0 : hat == HAT_BAILIFF ? 1 : 2;
}

/// What a name says after it
const char *hats_title(uint8 hats)
{
	return hats == HAT_NURSE ? "Nurse" : hats == HAT_BAILIFF ? "Bailiff" : hats == HAT_CRIER ? "Crier"
		: hats == HAT_NONE ? "" : "Holds several posts";
}

static uint16 hats_view(e_hat hat)
{
	const std::shared_ptr<item_data> item = item_db.find(HAT_ITEMS[hats_index(hat)]);

	return item != nullptr ? item->look : 0;
}

/// Shows what a monster wears: on its head when it looks like a player, and after its name.
static void hats_show(mob_data &md)
{
	if (pcdb_checkid(md.vd->look[LOOK_BASE])) {
		mob_set_dynamic_viewdata(&md);
		// Without a hat of ours, it wears what it came with (mob_avail.yml).
		md.vd->look[LOOK_HEAD_TOP] = md.hats.on == HAT_NONE ? md.db->vd.look[LOOK_HEAD_TOP]
			: hats_view(static_cast<e_hat>(md.hats.on & -md.hats.on));
		if (md.prev != nullptr)
			clif_changelook(&md, LOOK_HEAD_TOP, md.vd->look[LOOK_HEAD_TOP]);
	}
	if (md.prev != nullptr)
		clif_name_area(&md);
}

/// A monster is a boss as far as hats go: nobody can hire it, and its own work for it as well.
static bool hats_chief(const mob_data &md)
{
	return status_has_mode(&md.status, MD_STATUSIMMUNE);
}

/// A monster wears these hats from now on, as if it had come with them (setunitdata UMOB_HAT).
void hats_dress(mob_data &md, uint8 hats)
{
	md.hats = {};
	md.hats.on = hats;
	for (int32 i = 0; i < HAT_KINDS; i++)
		md.hats.had += hats >> i & 1;
	if (hats != HAT_NONE)
		wearers.insert(md.id);
	else
		wearers.erase(md.id);
	hats_show(md);
}

/// A monster spawns with its hat.
void hats_spawn(mob_data &md)
{
	hats_dress(md, md.db->hat == HAT_ANY ? 1 << rnd_value(0, HAT_KINDS - 1) : md.db->hat);
}

/// One of a monster's hats comes off, and lies where it stands. Returns the ID of what's on the floor.
static int32 hats_drop(mob_data &md, e_hat hat)
{
	struct item item = {};

	md.hats.on &= ~hat;
	if (md.hats.on == HAT_NONE)
		wearers.erase(md.id);
	item.nameid = HAT_ITEMS[hats_index(hat)];
	item.identify = 1;
	item.amount = 1;
	return map_addflooritem(&item, 1, md.m, md.x, md.y, 0, 0, 0, 4, md.mob_id, true);
}

/// A monster was hit: each time it has lost its next part of its HP, one of the hats it came with comes off.
void hats_hurt(mob_data &md)
{
	if (md.hats.on == HAT_NONE || md.hats.boss != 0 || md.hats.fallen >= md.hats.had || md.status.hp == 0)
		return;

	const int32 parts = md.hats.had + 1;

	if (static_cast<int64>(md.status.hp) * parts > static_cast<int64>(md.status.max_hp) * (parts - md.hats.fallen - 1))
		return;

	const e_hat hat = static_cast<e_hat>(md.hats.on & -md.hats.on);
	const int32 floor_id = hats_drop(md, hat);

	md.hats.fallen++;
	if (hats_chief(md)) {
		md.hats.floor = floor_id;
		md.hats.back = gettick() + HAT_BACK;
		wearers.insert(md.id);
	}
	hats_show(md);
}

/// A monster died: its hats fall. It still counts as wearing them until it spawns again, for the scripts that ask.
void hats_fallen(mob_data &md)
{
	const uint8 worn = md.hats.on;

	for (int32 i = 0; i < HAT_KINDS; i++) {
		if (worn & 1 << i && md.hats.boss == 0)
			hats_drop(md, static_cast<e_hat>(1 << i));
	}
	md.hats.on = worn;
	wearers.erase(md.id);
}

/// Gives a monster a hat. What it wore before comes off, and it works for a player for a while, or with 0 for its own.
void hats_put_on(mob_data &md, e_hat hat, int32 boss_id)
{
	const uint8 before = md.hats.on;

	followed_free(md);
	for (int32 i = 0; i < HAT_KINDS; i++) {
		if (before & 1 << i)
			hats_drop(md, static_cast<e_hat>(1 << i));
	}
	md.hats.on = hat;
	md.hats.boss = boss_id;
	md.hats.until = boss_id != 0 ? gettick() + HAT_TIME : 0;
	md.hats.fallen = md.hats.had;	// this one only comes off when it dies
	wearers.insert(md.id);
	if (boss_id != 0) {
		unit_stop_attack(&md);
		mob_unlocktarget(&md, gettick());
	}
	clif_specialeffect(&md, EF_STEAL, AREA);
	hats_show(md);
}

/// A hat is worn out: what wore it for a player is an ordinary monster again.
static void hats_quit(mob_data &md)
{
	md.hats.on = HAT_NONE;
	md.hats.boss = 0;
	wearers.erase(md.id);
	hats_show(md);
}

/// Whether nobody on a player's side can hurt a monster, nor it them: it works for them.
bool hats_hired(const mob_data &md, const block_list &other)
{
	if (md.hats.boss == 0)
		return false;
	if (md.hats.boss == other.id)
		return true;

	const map_session_data *boss = map_id2sd(md.hats.boss);

	return boss != nullptr && boss->status.party_id != 0 && boss->status.party_id == status_get_party_id(&other);
}

/// A player gives the hat they wear to a monster, unless it won't take one. Returns false if they have none.
bool hats_give(map_session_data &sd, mob_data &md)
{
	const status_change_entry *worn = sd.sc.getSCE(SC_HAT);

	if (worn == nullptr)
		return false;
	if (hats_chief(md) || md.dummy || (md.master_id != 0 && !md.faith.believes)
		|| !status_has_mode(&md.status, MD_CANMOVE)) {
		clif_showscript(&sd, "It isn't looking for a job.", SELF);
		return true;
	}

	const e_hat hat = static_cast<e_hat>(worn->val1);

	// Somebody can only have one monster working for them.
	for (const int32 id : std::unordered_set<int32>(wearers)) {
		if (mob_data *other = map_id2md(id); other != nullptr && other->hats.boss == sd.id)
			hats_quit(*other);
	}
	status_change_end(&sd, SC_HAT);
	hats_put_on(md, hat, sd.id);
	return true;
}

/// Puts a hat on a player for a while.
void hats_wear(map_session_data &sd, e_hat hat, t_tick time)
{
	sc_start(&sd, &sd, SC_HAT, 100, hat, time);
	dressed.insert(sd.id);
	sd.setlook_head_top = hats_view(hat);
	pc_set_costume_view(&sd);
}

/// A player picks up a hat, and has it on. Its item's script says what it does. Returns false for any other item.
bool hats_pick_up(map_session_data &sd, flooritem_data &fitem)
{
	const e_hat hat = hats_of(fitem.item.nameid);

	if (hat == HAT_NONE)
		return false;

	const std::shared_ptr<item_data> item = item_db.find(fitem.item.nameid);

	clif_takeitem(sd, fitem);
	map_clearflooritem(&fitem);
	hats_wear(sd, hat, HAT_TIME);
	if (item != nullptr && item->script != nullptr)
		run_script(item->script, 0, sd.id, fake_nd->id);
	return true;
}

/// A player's gear does the jobs of these hats (bHats), as long as they wear it. SC_CAMP_SOUP needs none of them.
void hats_gear(map_session_data &sd, uint8 hats)
{
	sd.bonus.hats |= hats;
	dressed.insert(sd.id);
}

/// The hats whose jobs a player does: the one they wear, their gear's, and a crier's after Alphabet soup
static uint8 hats_jobs(const map_session_data &sd)
{
	const status_change_entry *worn = sd.sc.getSCE(SC_HAT);

	return static_cast<uint8>(sd.bonus.hats | (worn != nullptr ? worn->val1 : HAT_NONE)
		| (sd.sc.hasSCE(SC_CAMP_SOUP) ? HAT_CRIER : HAT_NONE));
}

/// SC_HAT is over.
void hats_take_off(map_session_data &sd)
{
	sd.setlook_head_top = 0;
	pc_set_costume_view(&sd);
}

/// The monsters of its own kind that a hat reaches from where its wearer stands
static std::vector<mob_data *> hats_others(mob_data &md, int32 cells)
{
	std::vector<mob_data *> found;

	map_foreachinallrange([](block_list *bl, va_list ap) -> int32 {
		mob_data *other = reinterpret_cast<mob_data *>(bl);
		mob_data *wearer = va_arg(ap, mob_data *);

		if ((other != wearer || hats_chief(*other)) && other->hats.boss == 0 && other->special_state.ai == AI_NONE
			&& !other->dummy && !status_isdead(*other) && !ink_apart(*wearer, *other))
			va_arg(ap, std::vector<mob_data *> *)->push_back(other);
		return 0;
	}, &md, cells, BL_MOB, &md, &found);
	return found;
}

/// The players a hat reaches: whoever wears it, or its wearer's boss and their party
static std::vector<map_session_data *> hats_party(const map_session_data &boss, const block_list &wearer, int32 cells)
{
	std::vector<map_session_data *> found;

	map_foreachinallrange([](block_list *bl, va_list ap) -> int32 {
		map_session_data *sd = reinterpret_cast<map_session_data *>(bl);
		const map_session_data *who = va_arg(ap, const map_session_data *);

		if (!status_isdead(*sd) && (sd->id == who->id
			|| (who->status.party_id != 0 && sd->status.party_id == who->status.party_id)))
			va_arg(ap, std::vector<map_session_data *> *)->push_back(sd);
		return 0;
	}, &wearer, cells, BL_PC, &boss, &found);
	return found;
}

/// Heals the one that has the smallest part of its HP left, for a percent of all of it.
template <typename T> static void hats_heal(const std::vector<T *> &hurt, int32 rate)
{
	const auto worst = std::min_element(hurt.begin(), hurt.end(), [](const T *a, const T *b) {
		return static_cast<int64>(status_get_hp(a)) * status_get_max_hp(b) < static_cast<int64>(status_get_hp(b)) * status_get_max_hp(a);
	});

	if (worst == hurt.end() || status_get_hp(*worst) >= status_get_max_hp(*worst))
		return;
	if ((*worst)->type == BL_MOB && hats_chief(reinterpret_cast<const mob_data &>(**worst)))
		rate = HAT_HEAL_BOSS;
	clif_specialeffect(*worst, EF_HEAL, AREA);
	status_heal(*worst, static_cast<int64>(status_get_max_hp(*worst)) * rate / 100, 0, 0);
}

/// A crier has monsters that aren't busy come for a player.
static void hats_call(block_list &crier, int32 target_id, int32 most, bool breathless)
{
	block_list *target = map_id2bl(target_id);
	std::vector<mob_data *> free;

	if (target == nullptr)
		return;

	map_foreachinallrange([](block_list *bl, va_list ap) -> int32 {
		mob_data *md = reinterpret_cast<mob_data *>(bl);

		if (md->target_id == 0 && md->master_id == 0 && md->hats.boss == 0 && md->faith.trails == 0 && !md->dummy
			&& md->special_state.ai == AI_NONE && !status_isdead(*md) && !hats_chief(*md)
			&& status_has_mode(&md->status, static_cast<e_mode>(MD_CANMOVE | MD_CANATTACK)))
			va_arg(ap, std::vector<mob_data *> *)->push_back(md);
		return 0;
	}, &crier, HAT_VOICE, BL_MOB, &free);
	std::sort(free.begin(), free.end(), [&crier](const mob_data *a, const mob_data *b) {
		return distance_bl(&crier, a) < distance_bl(&crier, b);
	});
	free.resize(std::min<size_t>(free.size(), most));
	for (mob_data *md : free) {
		if (check_distance_bl(md, target, md->db->range3))
			md->target_id = target_id;
		else	// It would give up on somebody that far away. This way it comes to look.
			unit_walktobl(md, target, MOB_SLAVEDISTANCE, 0);
		if (breathless)
			md->hats.breathless = gettick() + HAT_BREATH;
		clif_emotion(*md, ET_SURPRISE);
	}
	if (!free.empty())
		clif_emotion(crier, ET_SCRATCH);
}

/// What's left of a hit when a bailiff stands by what's hit, or more when that has just run here for a crier
int64 hats_damage(const block_list &bl, int64 damage)
{
	if (damage <= 0)
		return damage;
	if (bl.type == BL_MOB) {
		const mob_data &md = static_cast<const mob_data &>(bl);

		if (DIFF_TICK(md.hats.breathless, gettick()) > 0)
			damage += damage * HAT_BREATHLESS / 100;
		if (md.hats.guard == 0)
			return damage;

		const mob_data *bailiff = map_id2md(md.hats.guard);

		if (bailiff != nullptr && bailiff->hats.on & HAT_BAILIFF && bailiff->hats.boss == 0 && !status_isdead(*bailiff)
			&& check_distance_bl(bailiff, &bl, HAT_CELLS) && !ink_apart(*bailiff, bl))
			damage -= damage * HAT_GUARD / 100;
	} else if (bl.type == BL_PC) {
		const map_session_data &sd = static_cast<const map_session_data &>(bl);

		if (DIFF_TICK(sd.hat_guard, gettick()) > 0)
			damage -= damage * HAT_GUARD_HIRED / 100;
		else if (hats_jobs(sd) & HAT_BAILIFF)
			damage -= damage * HAT_GUARD_WORN / 100;
	}
	return damage;
}

/// A monster's hats do what they do for it, or for the player it works for.
static void hats_work(mob_data &md, t_tick tick)
{
	const map_session_data *boss = map_id2sd(md.hats.boss);
	const bool nurse = md.hats.on & HAT_NURSE && DIFF_TICK(tick, md.hats.nurses) >= 0;
	const bool crier = md.hats.on & HAT_CRIER && DIFF_TICK(tick, md.hats.calls) >= 0;

	if (nurse)
		md.hats.nurses = tick + HAT_NURSES;
	if (boss != nullptr) {
		if (nurse)
			hats_heal(hats_party(*boss, md, HAT_CELLS), HAT_HEAL_HIRED);
		if (md.hats.on & HAT_BAILIFF) {
			for (map_session_data *sd : hats_party(*boss, md, HAT_CELLS))
				sd->hat_guard = tick + HAT_INTERVAL + MIN_MOBTHINKTIME;
		}
	} else {
		if (nurse)
			hats_heal(hats_others(md, HAT_CELLS), HAT_HEAL);
		if (md.hats.on & HAT_BAILIFF) {
			for (mob_data *other : hats_others(md, HAT_CELLS))
				other->hats.guard = md.id;
		}
	}
	if (crier) {
		const block_list *at = map_id2bl(md.hats.boss != 0 ? md.hats.boss : md.target_id);

		if (at != nullptr && at->type != BL_ITEM) {	// a looter's target may be lying on the floor
			md.hats.calls = tick + HAT_CALLS;
			hats_call(md, at->id, HAT_CROWD, md.hats.boss != 0);
		}
	}
}

/// A boss has a hat back that nobody has picked up.
static void hats_back(mob_data &md)
{
	block_list *fitem = map_id2bl(md.hats.floor);

	md.hats.floor = 0;
	if (fitem == nullptr || fitem->type != BL_ITEM)
		return;
	md.hats.on |= hats_of(reinterpret_cast<flooritem_data *>(fitem)->item.nameid);
	map_clearflooritem(fitem);
	clif_specialeffect(&md, EF_STEAL, AREA);
	hats_show(md);
}

static TIMER_FUNC(hats_timer)
{
	for (const int32 id : std::unordered_set<int32>(wearers)) {
		mob_data *md = map_id2md(id);

		if (md == nullptr) {
			wearers.erase(id);
			continue;
		}
		if (md->prev == nullptr || status_isdead(*md) || map_getmapdata(md->m)->users == 0)
			continue;
		if (md->hats.floor != 0 && DIFF_TICK(tick, md->hats.back) >= 0)
			hats_back(*md);
		if (md->hats.boss != 0) {
			const map_session_data *boss = map_id2sd(md->hats.boss);

			if (boss == nullptr || boss->m != md->m || pc_isdead(boss) || DIFF_TICK(tick, md->hats.until) >= 0) {
				hats_quit(*md);
				continue;
			}
		}
		hats_work(*md, tick);
	}
	for (const int32 id : std::unordered_set<int32>(dressed)) {
		map_session_data *sd = map_id2sd(id);
		const uint8 jobs = sd != nullptr ? hats_jobs(*sd) : HAT_NONE;

		if (jobs == HAT_NONE) {
			dressed.erase(id);
			continue;
		}
		if (sd->prev == nullptr || pc_isdead(sd))
			continue;
		if (jobs & HAT_NURSE && DIFF_TICK(tick, sd->hat_nurses) >= 0) {
			sd->hat_nurses = tick + HAT_NURSES;
			hats_heal(std::vector<map_session_data *>{ sd }, HAT_HEAL_WORN);
		}
		if (jobs & HAT_CRIER && DIFF_TICK(tick, sd->hat_calls) >= 0) {
			sd->hat_calls = tick + HAT_CALLS;
			hats_call(*sd, sd->id, HAT_CROWD_WORN, true);
		}
	}
	return 0;
}

void do_init_hats()
{
	add_timer_func_list(hats_timer, "hats_timer");
	add_timer_interval(gettick() + HAT_INTERVAL, hats_timer, 0, 0, HAT_INTERVAL);
}
