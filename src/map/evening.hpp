// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#ifndef EVENING_HPP
#define EVENING_HPP

#include <common/cbasetypes.hpp>
#include <common/timer.hpp>

class map_session_data;
struct block_list;
struct mob_data;

/// What Evenfall's monsters make of the low sun (#313), on maps with MF_SHADOWS (shadow.hpp). In a building's shade nothing
/// has a shadow of its own (shadeground), so there nothing can be pinned, healed or landed on.
enum e_evening : uint8 {
	EVENING_NONE = 0,
	EVENING_FACES,	///< It looks at the sun, so it only sees what's west of it
	EVENING_MENDS,	///< It goes and stands on another monster's shadow, which heals that one
	EVENING_DROPS,	///< It waits out of sight and drops onto a player's shadow, and then treads on it
	EVENING_TREADS,	///< A player can't walk while it stands on their shadow
	EVENING_CLIMBS,	///< It hangs over an edge, out of sight, and comes up behind a player. No sun needed.
};

/// The percent of its HP that a monster gets back each second somebody mends it, and a boss
constexpr int32 EVENING_MEND = 6;
constexpr int32 EVENING_MEND_BOSS = 1;
/// How far away what mends looks for another monster, in cells
constexpr int32 EVENING_MEND_REACH = 7;

/// How far a player's shadow reaches to the east, in cells
constexpr int32 EVENING_PLAYER = 2;
/// From how far away something drops, in cells, how long its mark shows first, and how long before the same player is
/// dropped on again
constexpr int32 EVENING_DROP_REACH = 7;
constexpr t_tick EVENING_DROP_WARNS = 900;
constexpr t_tick EVENING_DROP_RESTS = 3000;
/// How long a player is held at most, and how long after that before they can be held again
constexpr t_tick EVENING_HOLDS = 2500;
constexpr t_tick EVENING_RESTS = 6000;

/// The percent more damage that what treads on shadows takes from whoever it isn't looking at
constexpr int32 EVENING_BLIND_SIDE = 25;

/// What a monster has of all this
struct s_evening {
	bool aloft = false; ///< Out of sight, until it drops
	t_tick next = 0; ///< When it does something again
};

/// What a player has of it
struct s_trodden {
	int32 by = 0; ///< The monster that stands on their shadow and holds them
	t_tick until = 0, free_until = 0, dropped = 0; ///< Until when, when it can happen again, and when something last dropped
};

bool evening_sees(const block_list &src, const block_list &target);
void evening_spawn(mob_data &md);
bool evening_waits(const mob_data &md);
int64 evening_damage(const block_list &src, const block_list &bl, int64 damage);

void do_init_evening();

#endif /* EVENING_HPP */
