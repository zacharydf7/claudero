// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#ifndef BOLT_HPP
#define BOLT_HPP

#include <common/cbasetypes.hpp>
#include <common/timer.hpp>

class mob_data;
struct block_list;
struct flooritem_data;

/// Underfoot's monsters that run off (mob_db.yml's Bolts). A thief ('Hole') runs for the nearest mouse hole (mobhole) as
/// soon as it has taken something or something has hit it, and is gone with what it took when it gets there. Loose
/// change ('Away') runs from whoever comes close, spills a coin (mob_db.yml's Spills) for each hit until there are none
/// left, and rolls off for good a while after the first one.
enum e_bolt : uint8 { BOLT_NEVER, BOLT_HOLE, BOLT_AWAY };

/// How close a player has to be for loose change to run, in cells, as long as nobody has hit it, and how long after the
/// first hit it's gone
constexpr int32 BOLT_SCARED = 7;
constexpr t_tick BOLT_ROLLS = 20000;
/// How long after a hit that has spilled a coin the next one can, and how many coins there are
constexpr t_tick BOLT_SPILLS = 300;
constexpr int32 BOLT_PURSE = 12;

/// How a monster is getting away
struct s_bolt {
	bool running = false;
	t_tick until = 0; ///< When loose change is gone
	t_tick spilled = 0; ///< When it last spilled a coin
	int32 coins = 0; ///< How many it has spilled
};

void bolt_hole(int16 m, int16 x, int16 y);
bool bolt_wants(const flooritem_data &fitem);
void bolt_hurt(mob_data &md, block_list *src);
bool bolt_run(mob_data &md, t_tick tick);
void do_init_bolt();

#endif /* BOLT_HPP */
