// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "struck.hpp"

#include <algorithm>
#include <array>
#include <map>
#include <memory>
#include <tuple>
#include <unordered_map>
#include <unordered_set>

#include "battle.hpp"
#include "clif.hpp"
#include "current.hpp"
#include "ending.hpp"
#include "map.hpp"
#include "mob.hpp"
#include "npc.hpp"
#include "pc.hpp"
#include "skill.hpp"
#include "status.hpp"

/// How often Hallmarked monsters look at what they do next, in milliseconds
constexpr int32 HALLMARK_INTERVAL = 250;

/// A blow whose mark shows, with what draws it: the edge and what's inside, so it can be told apart without its colors
struct s_coming {
	s_hammer blow;
	std::array<int32, 2> pictures = {};
};

/// The blows by the timers that they land with
static std::unordered_map<int32, s_coming> coming;
/// The Hallmarked monsters that are alive, and the one of each pack, by its map and the cell its spawn lines share
static std::unordered_set<int32> hallmarked;
static std::map<std::tuple<int16, int16, int16>, int32> packs;

/// A monster spawns: it's the Hallmarked one of its pack if that one has fallen. An elite never is. Its status is worked
/// out after this (status_calc_mob_).
void hallmark_spawn(mob_data &md)
{
	md.hallmark = {};
	if (md.spawn == nullptr || md.elite != MOBELITE_NONE || md.db->get_bosstype() != BOSSTYPE_NONE
		|| map_getmapflag(md.m, MF_HALLMARK) <= 0)
		return;

	int32 &chief = packs[{ md.spawn->m, md.spawn->x, md.spawn->y }];

	if (const mob_data *other = map_id2md(chief);
		other != nullptr && other != &md && other->hallmark.on && other->prev != nullptr && !status_isdead(*other))
		return;
	chief = md.id;
	md.hallmark = { true, gettick() + HALLMARK_EVERY / 4 };
	hallmarked.insert(md.id);
}

/// A script Hallmarks a monster (UMOB_HALLMARK), as a rival of the others it does that to. It gets no more HP from this.
void hallmark_rival(mob_data &md)
{
	md.hallmark = { true, gettick() + HALLMARK_EVERY / 4, true };
	hallmarked.insert(md.id);
}

/// Draws one part of a mark: its edge, or what's inside.
static int32 struck_draw(block_list &owner, const s_hammer &blow, bool edge)
{
	const int32 side = blow.cells * 2 + 1, inside = (side - 2) * (side - 2);
	std::shared_ptr<s_skill_unit_group> group = skill_initpicture(owner, edge ? side * side - inside : inside,
		edge ? UNT_LANDPROTECTOR : UNT_VOLCANO);
	int32 drawn = 0;

	if (group == nullptr)
		return 0;
	for (int32 dx = -blow.cells; dx <= blow.cells; dx++) {
		for (int32 dy = -blow.cells; dy <= blow.cells; dy++) {
			if ((std::max(abs(dx), abs(dy)) == blow.cells) == edge && map_getcell(blow.m, blow.x + dx, blow.y + dy, CELL_CHKPASS))
				skill_initunit(group, drawn++, blow.x + dx, blow.y + dy, 0, 0, false, 1, -1);
		}
	}
	return group->group_id;
}

static void struck_erase(const s_coming &mark)
{
	for (const int32 picture : mark.pictures) {
		if (std::shared_ptr<s_skill_unit_group> group = skill_id2group(picture); group != nullptr)
			skill_delunitgroup(group);
	}
}

/// What a player's gear adds against a monster that's Struck (bStruckRate)
int64 struck_damage(const block_list &src, const block_list &bl, int64 damage)
{
	const map_session_data *sd = BL_CAST(BL_PC, battle_get_master(&src));
	const mob_data *md = BL_CAST(BL_MOB, &bl);

	if (sd == nullptr || md == nullptr || sd->bonus.struck_rate == 0 || !md->sc.hasSCE(SC_STRUCK))
		return damage;
	return damage + damage * sd->bonus.struck_rate / 100;
}

/// Whether a hit is critical because it's the first on a monster since it was Struck (bStruckCrits). Only for a hit that
/// could be critical anyway. The status keeps in val3 that somebody has had theirs.
bool struck_crits(const block_list &src, const block_list &bl)
{
	const map_session_data *sd = BL_CAST(BL_PC, &src);

	if (sd == nullptr || sd->bonus.struck_crits == 0)
		return false;

	mob_data *md = map_id2md(bl.id);
	status_change_entry *struck = md == nullptr ? nullptr : md->sc.getSCE(SC_STRUCK);

	if (struck == nullptr || struck->val3 != 0)
		return false;
	struck->val3 = 1;
	return true;
}

/// Another one's blow hits a rival, and that settles it: it loses a good part of its HP, though it doesn't die of that, and
/// it's worth more from then on.
static void rival_outdone(mob_data &md, block_list *by)
{
	const EndingBlow lands;
	const int64 damage = std::min<int64>(static_cast<int64>(md.status.max_hp) * RIVAL_LOSES / 100, md.status.hp - 1);

	md.hallmark.outdone = true;
	md.exprate *= RIVAL_WORTH;
	md.droprate *= RIVAL_WORTH;
	clif_showscript(&md, "Outdone!", AREA);
	if (damage > 0) {
		clif_damage(md, md, gettick(), 0, 0, damage, 1, DMG_ENDURE, 0, false);
		status_fix_damage(by, &md, damage, 0, 0);
	}
}

/// What a blow does to one of those under it. Returns 1 for a monster.
static int32 struck_under(block_list *bl, va_list ap)
{
	const s_hammer &blow = *va_arg(ap, const s_hammer *);
	block_list *by = map_id2bl(blow.by);

	if (status_isdead(*bl) || (blow.hurts == 0 && bl->type == BL_PC))
		return 0;

	const map_session_data *eater = BL_CAST(BL_MOB, bl) != nullptr ? BL_CAST(BL_PC, by) : nullptr;
	map_session_data *sd = BL_CAST(BL_PC, bl);
	const bool eased = sd != nullptr && blow.takes > 0 && sd->sc.hasSCE(SC_CAMP_LEFTOVERS); // only the great hammer takes HP from both

	if (!eased && blow.lasts > 0)
		sc_start2(bl, bl, SC_STRUCK, 100, 1, blow.by, blow.lasts + (eater != nullptr && eater->sc.hasSCE(SC_CAMP_BREAKFAST) ? STRUCK_BREAKFAST : 0));
	if (sd != nullptr) {
		const status_change_entry *roll = sd->sc.getSCE(SC_CAMP_ROLL); // Rice-paper wrap, as with every marked attack
		const int64 damage = static_cast<int64>(sd->battle_status.max_hp) * blow.hurts / (eased ? 200 : 100)
			* (100 - (roll != nullptr ? roll->val1 : 0)) / 100;

		if (damage > 0) {
			clif_damage(*sd, *sd, gettick(), 0, 0, damage, 1, DMG_ENDURE, 0, false);
			status_fix_damage(nullptr, sd, damage, 0, 0);
		}
		return 0;
	}

	mob_data &md = *BL_CAST(BL_MOB, bl);

	current_flatten(md);
	toy_struck(md);
	if (blow.rival != 0 && blow.rival != md.id && md.hallmark.rival && !md.hallmark.outdone && !md.ud.immune_attack)
		rival_outdone(md, by);
	if (blow.takes > 0 && !md.ud.immune_attack) {
		const EndingBlow lands;
		const int64 damage = static_cast<int64>(md.status.max_hp) * blow.takes / 100 / (md.db->get_bosstype() == BOSSTYPE_NONE ? 1 : STRUCK_BOSS_PART);

		clif_damage(md, md, gettick(), 0, 0, damage, 1, DMG_ENDURE, 0, false);
		status_fix_damage(by, &md, damage, 0, 0);
	}
	return 1;
}

/// The blow lands.
static TIMER_FUNC(struck_lands)
{
	const auto found = coming.find(tid);

	if (found == coming.end())
		return 0;

	const s_coming mark = found->second;
	const s_hammer &blow = mark.blow;

	coming.erase(found);
	struck_erase(mark);
	if (const mob_data *md = map_id2md(id); blow.by != 0 && map_id2nd(id) == nullptr && (md == nullptr || md->prev == nullptr || status_isdead(*md)))
		return 0;

	const int32 monsters = map_foreachinallarea(struck_under, blow.m, blow.x - blow.cells, blow.y - blow.cells, blow.x + blow.cells,
		blow.y + blow.cells, BL_PC | BL_MOB, &blow);

	if (map_session_data *sd = map_id2sd(blow.by); sd != nullptr && monsters > 0) {
		pc_setreg(sd, add_str("@BlowHit"), monsters);
		npc_script_event_now(*sd, NPCE_BLOW);
	}
	return 0;
}

/// Marks the ground and brings a blow down there. <owner>, who draws the mark, can be any unit: a script gives its NPC.
bool struck_blow(block_list &owner, const s_hammer &blow)
{
	if (map_getmapdata(blow.m) == nullptr || blow.cells < 1)
		return false;

	s_coming &mark = coming[add_timer(gettick() + blow.warns, struck_lands, owner.id, 0)];

	mark = { blow, { struck_draw(owner, blow, true), struck_draw(owner, blow, false) } };
	return true;
}

/// Whether there's room for one more mark near a player: they need somewhere to go.
static bool hallmark_room(const block_list &target)
{
	return std::count_if(coming.begin(), coming.end(), [&target](const auto &mark) {
		const s_hammer &blow = mark.second.blow;

		return blow.by != 0 && blow.m == target.m && check_distance_blxy(&target, blow.x, blow.y, HALLMARK_REACH);
	}) < HALLMARK_MOST;
}

/// The Hallmarked monsters that fight somebody wind up and strike where that player stands.
static TIMER_FUNC(hallmark_timer)
{
	for (auto it = hallmarked.begin(); it != hallmarked.end();) {
		mob_data *md = map_id2md(*it);

		if (md == nullptr || !md->hallmark.on || md->prev == nullptr || status_isdead(*md)) {
			it = hallmarked.erase(it);
			continue;
		}
		++it;

		const map_session_data *target = map_id2sd(md->target_id);

		if (DIFF_TICK(md->hallmark.next, tick) > 0 || target == nullptr || target->prev == nullptr || pc_isdead(target)
			|| target->m != md->m || !check_distance_bl(md, target, HALLMARK_REACH) || md->sc.cant.attack
			|| !hallmark_room(*target))
			continue;

		s_hammer blow;

		blow.m = target->m;
		blow.x = target->x;
		blow.y = target->y;
		blow.by = target->id;	// they led it there
		blow.rival = md->hallmark.rival ? md->id : 0;
		md->hallmark.next = tick + HALLMARK_EVERY;
		clif_emotion(*md, ET_FRET);
		struck_blow(*md, blow);
	}
	return 0;
}

void do_init_struck()
{
	add_timer_func_list(struck_lands, "struck_lands");
	add_timer_func_list(hallmark_timer, "hallmark_timer");
	add_timer_interval(gettick() + HALLMARK_INTERVAL, hallmark_timer, 0, 0, HALLMARK_INTERVAL);
}
