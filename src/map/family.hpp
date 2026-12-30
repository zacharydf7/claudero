// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#ifndef FAMILY_HPP
#define FAMILY_HPP

#include <memory>
#include <utility>
#include <vector>

#include <common/cbasetypes.hpp>
#include <common/timer.hpp>

class mob_data;
class map_session_data;
struct block_list;
struct s_item_drop;
struct status_data;

/// The Bottom Drawer's families: monsters with mob_db.yml's Leaves that spawn around the same cell, or that a script
/// puts together (UMOB_FAMILY). When one falls, the others share its strength, and all of them get what it leaves,
/// unless one of them is an elite: then that one gets it all. What mob_db.yml has it drop waits for the last one, and
/// what scripts pay for a kill (loot.txt) doesn't. Nobody comes back until the last one has fallen, and then they all
/// do.

/// What a monster leaves its family, besides its strength
enum e_leaves : uint8 {
	LEAVES_NOTHING,	// not part of a family
	LEAVES_FORTUNE,	// nothing but strength, and twice as much of it
	LEAVES_FLAME,	// it burns whoever's close
	LEAVES_DISTANCE,	// it hits from far away
	LEAVES_GRUDGE,	// it goes for whoever killed the last one, and it's fast
	LEAVES_COAT,	// a coat that takes the next hits; as long as its owner lives, it's lent to whoever needs it most
};

/// What a monster has to leave in strength, in hundredths of its own, and the percent harder a relative hits and the
/// percent more EXP it gives for each hundred of it
constexpr int32 FAMILY_OWN = 100;
constexpr int32 FAMILY_FORTUNE = 200;
constexpr int32 FAMILY_HARDER = 20;
constexpr int32 FAMILY_EXP = 10;
/// How far from the middle of its home a family strays on its own, in cells
constexpr int32 FAMILY_HOME = 8;
/// How close somebody has to be to burn, in cells, and the percent of their Max HP it takes a second
constexpr int32 FAMILY_FLAME_CELLS = 2;
constexpr int32 FAMILY_FLAME = 4;
/// How far one with LEAVES_DISTANCE hits, in cells, and how fast one with LEAVES_GRUDGE is
constexpr uint16 FAMILY_DISTANCE = 9;
constexpr uint16 FAMILY_RUNS = 110;
/// How many hits a coat takes, how close to its owner whoever gets it has to be, in cells, and how often it's lent
constexpr int32 FAMILY_COAT = 5;
constexpr int32 FAMILY_COAT_CELLS = 9;
constexpr t_tick FAMILY_COAT_AGAIN = 12000;

/// Whatever somebody with a forged will (SC_FORGED_WILL) kills leaves its strength to them, on any map, and to its family
/// nothing but its loot: the percent harder they hit for each hundred of it, and how much of it counts at most
constexpr int32 FORGED_HARDER = 5;
constexpr int32 FORGED_MOST = 500;
/// How long somebody with bLearns knows the race of what they killed last (SC_LEARNED): they hit it that many percent
/// harder, and it hits them for half as many percent less
constexpr t_tick LEARNED_TIME = 20000;

/// What a monster has come into
struct s_heir {
	int32 strength = 0;	// in hundredths of a monster's own
	uint8 has = 0;	// what it was left, a bit for each e_leaves
	int32 coat = 0;	// how many more hits don't reach it
	t_tick lent = 0;	// when it last lent its coat
};

void family_spawn(mob_data &md);
void family_join(mob_data &md, int32 number);
bool family_keeps(mob_data &md, const std::shared_ptr<s_item_drop> &item, int32 rate);
std::vector<std::pair<std::shared_ptr<s_item_drop>, int32>> family_left(const mob_data &md);
void family_fallen(mob_data &md, block_list *src);
bool family_waits(mob_data &md);
void family_stats(const mob_data &md, status_data &status);
void family_homeward(const mob_data &md, int32 &dx, int32 &dy, int32 most);
int64 family_damage(const block_list &src, block_list &bl, int64 damage);
int32 family_exp(const mob_data &md, const block_list *killer);

void do_init_family();

#endif /* FAMILY_HPP */
