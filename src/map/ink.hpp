// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#ifndef INK_HPP
#define INK_HPP

#include <utility>
#include <vector>

#include <common/cbasetypes.hpp>
#include <common/timer.hpp>

class map_session_data;
struct block_list;

/// The Vacancy's ring of ink: somebody with ink on their boots leaves a line, and walking it back to where it started
/// closes a ring. The monsters inside are cut off for a while (SC_CUT_OFF): no healing and no help gets in or out.
/// Hits don't slow whoever draws one (status_isendure), or nobody could with a pack behind them.

/// How close to its start a line closes, how far it has to go first, and how many cells apart the blots are
constexpr int32 INK_CLOSES = 2;
constexpr int32 INK_LEAVES = 4;
constexpr int32 INK_BLOTS = 2;
/// The most blots a line can have
constexpr int32 INK_MOST = 128;

/// What a monster does to ink (mob_db.yml's Ink): it drinks up a line it can reach from where it started, and then
/// has had enough for a while, or no ink holds on the floor around it, where a line breaks off and starts again on the
/// other side.
enum e_ink_habit : uint8 { INK_NOTHING, INK_DRINKS, INK_SHEDS };

/// How close a monster has to be to a line to drink it, and to a step to shed it, in cells
constexpr int32 INK_REACH = 1;
constexpr int32 INK_SHED = 3;
/// How long one drink keeps a monster from another, in milliseconds
constexpr t_tick INK_FULL = 30000;

/// The line a player's boots are drawing
struct s_ink {
	int16 m = -1;
	t_tick cut = 0; ///< How long what's inside will be cut off
	int32 timer = INVALID_TIMER; ///< When the boots are dry
	int32 group_id = 0, blots = 0; ///< What the line looks like
	bool broken = false; ///< Whether it broke off here, and starts again where ink holds
	bool left = false; ///< Whether it has gone far enough from its start to close
	std::vector<std::pair<int16, int16>> line;
};

bool ink_boots(map_session_data &sd, t_tick wet, t_tick cut);
void ink_step(map_session_data &sd);
void ink_dry(map_session_data &sd);
bool ink_apart(const block_list &a, const block_list &b);

void do_init_ink();

#endif /* INK_HPP */
