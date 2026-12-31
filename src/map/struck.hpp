// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#ifndef STRUCK_HPP
#define STRUCK_HPP

#include <common/cbasetypes.hpp>
#include <common/timer.hpp>

struct block_list;
struct mob_data;

/// The Last Anvil's blows (#313). A blow marks the ground first and lands a moment later on whoever still stands there,
/// monsters and players alike. What it hits is Struck (SC_STRUCK): it has no RES and no MRES for a while, and a monster
/// that falls Struck gives more EXP. On maps with MF_HALLMARK, one monster in every pack is Hallmarked: it keeps bringing
/// such blows down on whoever it fights. Scripts can strike as well (strikeground), and Hallmark monsters of their own,
/// which are rivals (UMOB_HALLMARK): when one's blow hits another, that one is outdone.

/// How long something stays Struck, and the percent more EXP a monster gives that falls Struck
constexpr t_tick STRUCK_LASTS = 6000;
/// How much longer it lasts on monsters if whoever brought the blow down has had a Smith's Breakfast (SC_CAMP_BREAKFAST)
constexpr t_tick STRUCK_BREAKFAST = 3000;
constexpr int32 STRUCK_EXP = 20;
/// What part of a blow's share of a monster's HP it takes from a boss: one in this many
constexpr int32 STRUCK_BOSS_PART = 8;

/// How many ordinary monsters a Hallmarked one is worth: in HP, EXP and drops
constexpr int32 HALLMARK_WORTH = 2;

/// What a rival loses when another one's blow hits it, in percent of its Max HP, and how many times as much it's worth then
constexpr int32 RIVAL_LOSES = 50;
constexpr int32 RIVAL_WORTH = 2;

/// How often a Hallmarked monster winds up, how long its mark shows before the blow lands, how far the blow reaches from
/// its middle, in cells, and the percent of a player's Max HP it takes
constexpr t_tick HALLMARK_EVERY = 6000;
constexpr t_tick HALLMARK_WARNS = 1500;
constexpr int32 HALLMARK_CELLS = 2;
constexpr int32 HALLMARK_HURTS = 35;
/// From how far away it strikes, in cells, and how many such marks there can be that close to one player
constexpr int32 HALLMARK_REACH = 9;
constexpr int32 HALLMARK_MOST = 3;

/// A blow: where it lands, how far it reaches, how long its mark shows first, and what it does to those it hits
struct s_hammer {
	int16 m = -1, x = 0, y = 0;
	int32 cells = HALLMARK_CELLS;
	t_tick warns = HALLMARK_WARNS;
	int32 hurts = HALLMARK_HURTS; ///< The percent of a player's Max HP it takes. 0 leaves players alone.
	int32 takes = 0; ///< The percent of a monster's Max HP it takes, for the player it's by. Of a boss's, an eighth of that.
	t_tick lasts = STRUCK_LASTS; ///< How long what it hits is Struck. 0 if it isn't.
	int32 by = 0; ///< The player a Hallmarked monster meant it for, or who threw it (scenery.hpp). 0 for a script's.
	int32 rival = 0; ///< The monster it's from, if that one has rivals. A blow that hits one of them outdoes it.
};

/// What a monster has of the smith's mark
struct s_hallmark {
	bool on = false;
	t_tick next = 0; ///< When it winds up again
	bool rival = false; ///< Whether it's a rival of the others like it (UMOB_HALLMARK)
	bool outdone = false; ///< Whether one of them has outdone it, which happens only once
};

void hallmark_spawn(mob_data &md);
void hallmark_rival(mob_data &md);
int64 struck_damage(const block_list &src, const block_list &bl, int64 damage);
bool struck_crits(const block_list &src, const block_list &bl);
bool struck_blow(block_list &owner, const s_hammer &blow);

void do_init_struck();

#endif /* STRUCK_HPP */
