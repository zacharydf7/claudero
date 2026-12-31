// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#ifndef TOYS_HPP
#define TOYS_HPP

#include <common/cbasetypes.hpp>
#include <common/timer.hpp>

struct block_list;
struct mob_data;

/// The Small Country's toys (#313), which are what the maker made before he made people. A monster's Toy in mob_db
/// says what kind it is.
enum e_toy : uint8 {
	TOY_NONE = 0,
	TOY_COLORS,		///< Each has a color of its own, and the element that goes with it
	TOY_TOPPLES,	///< When one falls or is Struck, those within TOY_NEXT cells fall over as well
	TOY_FLIES,		///< It flies the way it's hit, and Strikes what it runs into
	TOY_MENDS,		///< It stands others back up that have fallen near it
};

/// The first of the five looks of TOY_COLORS: red, yellow, green, white and blue
constexpr int32 TOY_LOOKS = 20264;
/// How long one stays down that has fallen over, how long before it can again, and how close those are that it takes
/// along
constexpr t_tick TOY_DOWN = 4000;
constexpr t_tick TOY_STANDS = 4000;
constexpr int32 TOY_NEXT = 4;
/// How far a ball flies, in cells, and how often a hit can send it off
constexpr int32 TOY_FLIGHT = 8;
constexpr t_tick TOY_KICKED = 700;
/// From how far away one mends another, how long it takes and how long it rests after, and the percent of its HP that
/// one gets back up with
constexpr int32 TOY_REACH = 7;
constexpr t_tick TOY_MENDING = 2000;
constexpr t_tick TOY_RESTS = 8000;
constexpr int32 TOY_MENDED = 40;
/// How long one that was stood back up stays, if nobody defeats it
constexpr t_tick TOY_BORROWED = 120000;

/// What a toy remembers
struct s_toy {
	uint8 color = 0;
	bool mended = false;	///< It has been stood back up once, and won't be again
	t_tick next = 0;		///< When it can fall over, fly or mend again
};

void toy_spawn(mob_data &md);
uint8 toy_element(const mob_data &md);
void toy_hurt(mob_data &md, const block_list *src);
void toy_struck(mob_data &md);
void toy_fell(mob_data &md);

void do_init_toys();

#endif /* TOYS_HPP */
