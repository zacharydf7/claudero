// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#ifndef SHADOW_HPP
#define SHADOW_HPP

#include <common/cbasetypes.hpp>
#include <common/timer.hpp>

struct block_list;
struct mob_data;

/// Evenfall's long shadows (#313). On maps with MF_SHADOWS the sun is low in the west, and everything throws its shadow
/// east, <value> cells long for a monster of medium size, one fewer for a small one and one more for a large one, or as
/// long as the monster's own Shadow says (mob_db). Whoever stands on a monster's shadow pins it (SC_PINNED): it can't
/// walk, but it can still fight. A player holds one at a time, and never a boss. Shadows show on the ground around
/// players. Anywhere else, a player can have it be evening around them for a while (SC_EVENING), for everybody there.

/// How long a monster stays pinned at most, and how long after that before it can be pinned again
constexpr t_tick SHADOW_HOLDS = 5000;
constexpr t_tick SHADOW_RESTS = 5000;

/// How far around a player with SC_EVENING things throw a shadow, in cells, and how long those are for one of medium size
constexpr int32 SHADOW_EVENING = 9;
constexpr int32 SHADOW_EVENING_LENGTH = 3;

/// A monster whose shadow's length goes by its size
constexpr int8 SHADOW_BY_SIZE = -1;

/// What a monster has of all this
struct s_shadow {
	int32 by = 0; ///< The account that pins it
	t_tick free_until = 0; ///< Until when it can't be pinned again
};

/// A building's shade on a map with MF_SHADOWS (shadeground): in there nothing has a shadow of its own
struct s_shade_area {
	int16 x0 = 0, y0 = 0, x1 = 0, y1 = 0;
};

void shadow_shade_add(int16 m, const s_shade_area &area);
void shadow_forget(int16 m);
bool shadow_shade(int16 m, int16 x, int16 y);
int32 shadow_length(const mob_data &md);
bool shadow_under(const mob_data &md, const block_list &bl);

void do_init_shadow();

#endif /* SHADOW_HPP */
