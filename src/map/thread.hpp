// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#ifndef THREAD_HPP
#define THREAD_HPP

#include <utility>
#include <vector>

#include <common/cbasetypes.hpp>
#include <common/timer.hpp>

class map_session_data;
class mob_data;
struct block_list;

/// Underfoot's thread. Whoever has picked up a loose end (SC_LOOSE_END) ties the monsters that come close to them, up to
/// THREAD_MOST. From then on, a hit on one of them also pulls at the others: those that it didn't reach take a part of
/// it, whatever their own DEF, RES and friends would have taken off. Scripts can tie monsters together, too (tiethread),
/// and a player's gear can tie what they hit to whatever's nearest (bTieNearest).

/// How many monsters fit on a thread: the client draws no more than five lines from one creature
constexpr int32 THREAD_MOST = 5;
/// How close to somebody with a loose end a monster has to be to get tied, in cells
constexpr int32 THREAD_REACH = 1;
/// The percent of a hit that the others on the thread take
constexpr int32 THREAD_SHARE = 50;
/// After One long noodle (SC_CAMP_THREAD): how much farther a loose end reaches, and how much longer its thread holds
constexpr int32 NOODLE_REACH = 1;
constexpr t_tick NOODLE_LAST = 10000;
/// How close to what a player with bTieNearest hits something has to be to get tied to it, in cells, and for how long
constexpr int32 NEAREST_CELLS = 5;
constexpr t_tick NEAREST_LASTS = 5000;
/// How many cells apart the marks of a thread on the floor are, and how many there are at most
constexpr int32 LAID_GAP = 2;
constexpr int32 LAID_MOST = 128;

bool thread_pick_up(map_session_data &sd, t_tick hold, t_tick lasts);
int32 thread_tie(const std::vector<mob_data *> &monsters, t_tick lasts);
void thread_hit(const block_list &src, mob_data &md, int64 damage, uint16 skill_id);
bool thread_is_pulling();
void thread_lay(map_session_data &sd, const std::vector<std::pair<int16, int16>> &corners);
void do_init_thread();

#endif /* THREAD_HPP */
