// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#ifndef BOLT_HPP
#define BOLT_HPP

#include <common/cbasetypes.hpp>
#include <common/timer.hpp>

class map_session_data;
class mob_data;
struct block_list;
struct flooritem_data;
struct item_data;

/// Underfoot's monsters that run off (mob_db.yml's Bolts). A thief ('Hole') runs for the nearest mouse hole (mobhole) as
/// soon as it has taken something or something has hit it, and is gone with what it took when it gets there. Drowner's
/// Ford's ('Loot') only run with something to carry, and fight until then. Loose change ('Away') runs from whoever
/// comes close, spills a coin (mob_db.yml's Spills) for each hit until there are none left, and rolls off for good a
/// while after the first one.
enum e_bolt : uint8 { BOLT_NEVER, BOLT_HOLE, BOLT_LOOT, BOLT_AWAY };

/// Whether a monster that runs off is a thief, with a hole to run to
constexpr bool bolt_thief(uint8 bolts)
{
	return bolts == BOLT_HOLE || bolts == BOLT_LOOT;
}

/// How close a player has to be for loose change to run, in cells, as long as nobody has hit it, and how long after the
/// first hit it's gone
constexpr int32 BOLT_SCARED = 7;
constexpr t_tick BOLT_ROLLS = 20000;
/// How long after a hit that has spilled a coin the next one can, and how many coins there are
constexpr t_tick BOLT_SPILLS = 300;
constexpr int32 BOLT_PURSE = 12;

/// A golden monster (bolt_gild) is an ordinary one that's worth the loot of many kills. It's big, has GOLD_HP times the HP
/// and walks at GOLD_SPEED. It runs like loose change does, hit or not, and is gone GOLD_STAYS after it turned. Its card,
/// which it rolls only once, has at least GOLD_CARD in 10000 to drop.
constexpr t_tick GOLD_STAYS = 30000;
constexpr int64 GOLD_HP = 4;
constexpr uint16 GOLD_SPEED = 160;
constexpr int32 GOLD_CARD = 500;
/// How often its shine is shown again, for whoever comes into view
constexpr t_tick GOLD_SHINES = 2000;

/// How a monster is getting away
struct s_bolt {
	bool running = false;
	t_tick until = 0; ///< When loose change is gone
	int32 gold = 0; ///< How many kills' worth of loot a golden one has
	t_tick shown = 0; ///< When its shine was last shown
	t_tick spilled = 0; ///< When it last spilled a coin
	int32 coins = 0; ///< How many it has spilled
	t_tick errand = 0; ///< Until when a script has it wait at a cell instead of fighting (bolt_errand), or 0
	int16 errand_x = 0, errand_y = 0; ///< That cell
};

void bolt_hole(int16 m, int16 x, int16 y);
void bolt_forget(int16 m);
bool bolt_errand(mob_data &md, int16 x, int16 y, t_tick time);
bool bolt_wants(const flooritem_data &fitem);
void bolt_hurt(mob_data &md, block_list *src);
bool bolt_run(mob_data &md, t_tick tick);
int32 bolt_gild(map_session_data &sd, int32 kills, int32 range);
int32 bolt_rolls(const mob_data &md, const item_data &item, int32 &rate);
void do_init_bolt();

#endif /* BOLT_HPP */
