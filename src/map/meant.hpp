// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#ifndef MEANT_HPP
#define MEANT_HPP

#include <utility>
#include <vector>

#include <common/cbasetypes.hpp>
#include <common/timer.hpp>

struct block_list;
struct map_session_data;
struct mob_data;

/// As Meant (as_meant.txt, #313): what the villains' own uniques do that no other gear does, and what some of them do for a
/// player once they live in Morrow.

/// bLanterns, the Lady's: every so many steps its wearer leaves a light behind (light.hpp), the last few of them stay, and
/// monsters in one take that percent more damage from them.
constexpr int32 LANTERN_STEPS = 5;
constexpr size_t LANTERN_MOST = 3;
constexpr int32 LANTERN_CELLS = 2;

/// bEvenShare, the Sun King's: that percent of the hardest of a player's hits within a moment also goes to the monsters
/// around the one it landed on that weren't hit themselves.
constexpr t_tick SHARE_GATHERS = 100;
constexpr int32 SHARE_CELLS = 4;

/// bPutOff, the Tyrant's: that percent of what a monster does to its wearer waits before it lands. A kill in that time
/// sends all of it at the monsters around what fell instead, and there each point is worth more.
constexpr t_tick PUT_OFF_WAITS = 5000;
constexpr int32 PUT_OFF_CELLS = 5;
constexpr int64 PUT_OFF_WORTH = 200;

/// bUnhurt, the Queen's: that percent more damage to monsters that haven't hurt its wearer for this long.
constexpr t_tick UNHURT_AFTER = 10000;

/// The rule At arm's length: from farther away than this, a hit does only UMOB_FROMAFAR percent of its damage.
constexpr int32 AFAR_CELLS = 7;

/// Where a player has left lights, oldest first
struct s_lanterns {
	int16 m = -1;
	int32 steps = 0;
	std::vector<std::pair<int16, int16>> spots;
};

/// What a player has hit within the last moment, and the hardest of those hits
struct s_even_share {
	int32 timer = INVALID_TIMER;
	std::vector<int32> hit;
	int16 m = -1, x = 0, y = 0;	///< Where it landed. What it hit may be dead by the time it's shared.
	int64 damage = 0;	///< Without what the monster's own damage taken did to it
	uint16 skill_id = 0;
};

/// What waits for a player before it lands
struct s_put_off {
	int32 timer = INVALID_TIMER;
	int64 held = 0;
};

void lantern_step(map_session_data &sd);
int64 meant_damage(const block_list &src, const block_list &bl, int64 damage);
int64 meant_held_off(const block_list &src, const mob_data &md, int64 damage);
int64 meant_hurt(map_session_data &sd, const block_list &src, int64 damage);
void put_off_turns(map_session_data &sd, const block_list &fallen);
void share_hit(block_list &src, const mob_data &md, int64 damage, uint16 skill_id);
bool share_is_landing();
bool takes_one(const mob_data &md);

void leave_off(map_session_data &sd, int16 to);
bool sky_isdark(map_session_data &sd);

void do_init_meant();

#endif /* MEANT_HPP */
