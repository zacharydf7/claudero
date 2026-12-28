// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#ifndef GOBACK_HPP
#define GOBACK_HPP

#include <deque>

#include <common/cbasetypes.hpp>
#include <common/timer.hpp>

struct block_list;
class map_session_data;
struct mob_data;

/// The Last Second's rule, on maps with MF_GOBACK: things go back.
/// A monster with GoesBack in mob_db.yml leaves an image of itself where it's first hurt. While that stands, hits can't
/// take it below a third of its HP: there it goes back to its image, with all of its HP, once. It doesn't if a player
/// has walked through the image first.
/// For a player, a hit that would kill them puts them where they were GOBACK_SECONDS ago instead, with the HP they had.
/// SC_WENT_BACK is how long until it can again, the map flag's value in seconds. SC_CAMP_SECONDS does it once, on any map.

enum e_goback : uint8 {
	GOBACK_UNHURT = 0,
	GOBACK_IMAGE, ///< Its image stands
	GOBACK_GOING, ///< It's about to go back to it
	GOBACK_DONE, ///< It has gone back, or somebody has walked through its image
};

/// Hits stop at this share of a monster's HP: a third
constexpr uint32 GOBACK_PART = 3;
/// How many seconds a hit that would kill puts a player back, and the least of their HP they have then, in percent
constexpr int32 GOBACK_SECONDS = 5;
constexpr int32 GOBACK_LEAST_HP = 30;
/// How many seconds of everybody's past are kept
constexpr size_t GOBACK_KEPT = 12;

/// Where a player was at some moment, and with how much HP
struct s_moment {
	t_tick at;
	int16 m, x, y;
	uint32 hp;
};

uint32 goback_floor(const mob_data &md);
void goback_hurt(mob_data &md);
void goback_clear(mob_data &md);
bool goback_send(mob_data &md);
bool goback_player(map_session_data &sd, int32 seconds);
bool goback_saves(map_session_data &sd);

void do_init_goback();

#endif /* GOBACK_HPP */
