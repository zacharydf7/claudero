// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#ifndef STOPPED_HPP
#define STOPPED_HPP

#include <vector>

#include <common/cbasetypes.hpp>
#include <common/timer.hpp>

class map_session_data;
struct block_list;

/// The Standstill's stopped time: a stopped unit (SC_STOPPED) can't act, and what hits it, but for an echo (echo.hpp),
/// piles up without looking at its RES and MRES. It all lands at once when the unit starts again, and then it can't be
/// stopped for a while (SC_GOING).

/// How long a unit can't be stopped again for
constexpr t_tick STOPPED_GOING = 8000;
/// The percent more EXP a monster gives when its own pile kills it, and the percent of a pile that lands on a player
constexpr int32 STOPPED_EXP = 20;
constexpr int32 STOPPED_PLAYER = 50;
/// The percent of a stop's time that somebody with SC_CAMP_FOAM is stopped for. Their piles land val1 percent harder.
constexpr int32 STOPPED_FOAM = 50;
/// On a map with MF_STANDSTILL, how long a player has to stand still before the monsters around stop, and for how long
constexpr t_tick STOPPED_STILL = 500;
constexpr t_tick STOPPED_HOLD = 5000;

/// What one attacker has done to a stopped unit, and the last skill it was with
struct s_piled {
	int32 src_id;
	int64 damage;
	uint16 skill_id;
};

/// Where a player has been standing on a map with MF_STANDSTILL, since when, and the monsters that stopped for it
struct s_still {
	int16 m = -1, x = 0, y = 0;
	t_tick since = 0;
	std::vector<int32> held;
};

bool stopped_pile(const block_list *src, block_list &bl, int64 damage, uint16 skill_id);
void stopped_end(block_list &bl);

void do_init_stopped();

#endif /* STOPPED_HPP */
