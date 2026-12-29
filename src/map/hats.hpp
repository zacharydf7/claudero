// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#ifndef HATS_HPP
#define HATS_HPP

#include <common/cbasetypes.hpp>
#include <common/mmo.hpp>
#include <common/timer.hpp>

class map_session_data;
class mob_data;
struct block_list;
struct flooritem_data;

/// Folio's hats (mob_db.yml's Hat): there, a monster's hat is its job. A nurse tends to the one that's hurt worst, a
/// bailiff takes part of what hits the others, and a crier calls more of them over. A hat falls off when half of its
/// wearer's HP is gone, or else when it dies, and is for whoever picks it up: a looter, or a player, who wears it for a
/// while. A player who throws a stone with one on (a Job Offer does that) gives it to the monster they aim at. That one
/// works for them then, and nobody in their party can hurt it.
enum e_hat : uint8 { HAT_NONE = 0, HAT_NURSE = 1, HAT_BAILIFF = 2, HAT_CRIER = 4, HAT_ALL = 7, HAT_ANY = 8 };

/// The items that lie on the floor for the hats, in the order of their bits
constexpr t_itemid HAT_ITEMS[] = { 60817, 60818, 60819 };

/// How far a hat reaches, how far a crier's voice does, both in cells, and how long one works for a player
constexpr int32 HAT_CELLS = 7;
constexpr int32 HAT_VOICE = 16;
constexpr t_tick HAT_TIME = 60000;
/// How often a nurse and a crier do something, in milliseconds
constexpr t_tick HAT_NURSES = 3000;
constexpr t_tick HAT_CALLS = 5000;
/// The percent of its HP a nurse gives a monster, and a player who has hired one or wears the cap
constexpr int32 HAT_HEAL = 15;
constexpr int32 HAT_HEAL_HIRED = 6;
constexpr int32 HAT_HEAL_WORN = 3;
/// The percent a bailiff takes off what hits the monsters, a player who has hired one, and one who wears the helmet
constexpr int32 HAT_GUARD = 25;
constexpr int32 HAT_GUARD_HIRED = 20;
constexpr int32 HAT_GUARD_WORN = 10;
/// How many monsters a crier calls at a time, and with the hat on a player's own head. Those that come for a player are
/// out of breath: for how long, and the percent more damage they take.
constexpr int32 HAT_CROWD = 2;
constexpr int32 HAT_CROWD_WORN = 1;
constexpr t_tick HAT_BREATH = 5000;
constexpr int32 HAT_BREATHLESS = 20;
/// The percent of its HP that a boss's own Nurse's Cap gives it, once in HAT_NURSES, and how long one of its hats has to
/// be on the floor before it has it back
constexpr int32 HAT_HEAL_BOSS = 1;
constexpr t_tick HAT_BACK = 6000;

/// A monster's hats
struct s_hats {
	uint8 on = HAT_NONE;	// what it wears (e_hat)
	uint8 had = 0, fallen = 0;	// how many it came with, and how many of those have come off
	int32 boss = 0;	// the player it works for, 0 for its own kind
	t_tick until = 0;	// and until when
	t_tick nurses = 0, calls = 0;	// when it does something again
	int32 guard = 0;	// the bailiff that stands by it
	t_tick breathless = 0;	// until when it takes more
	int32 floor = 0;	// a boss's hat that's on the floor
	t_tick back = 0;	// and when it has it back
};

void hats_spawn(mob_data &md);
void hats_dress(mob_data &md, uint8 hats);
void hats_hurt(mob_data &md);
void hats_fallen(mob_data &md);
void hats_put_on(mob_data &md, e_hat hat, int32 boss_id);
void hats_wear(map_session_data &sd, e_hat hat, t_tick time);
void hats_take_off(map_session_data &sd);
void hats_gear(map_session_data &sd, uint8 hats);
bool hats_pick_up(map_session_data &sd, flooritem_data &fitem);
bool hats_give(map_session_data &sd, mob_data &md);
bool hats_hired(const mob_data &md, const block_list &other);
e_hat hats_of(t_itemid nameid);
int64 hats_damage(const block_list &bl, int64 damage);
const char *hats_title(uint8 hats);

void do_init_hats();

#endif /* HATS_HPP */
