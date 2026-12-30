// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#ifndef FOLLOWED_HPP
#define FOLLOWED_HPP

#include <common/cbasetypes.hpp>
#include <common/timer.hpp>

class mob_data;
struct block_list;

/// The Vacancy's small gods (mob_db.yml's Followers) and what believes in them. A god that isn't fighting calls the
/// nearest free monster every second until it has its number (a boss takes longer), and whatever answers walks and
/// fights with it. Followers close enough take part of what hits their god and heal it. When it falls, they trail
/// behind whoever beat it for a while, who hits harder for each one. A hit makes one an ordinary monster again. But if
/// one of them is an elite, it takes the god's place.

/// How close to its god a follower has to be, in cells, and how many make a difference to it at most
constexpr int32 FOLLOWED_CELLS = 7;
constexpr int32 FOLLOWED_MOST = 5;
/// For each of those: the percent it takes off what hits its god, the percent of its HP the god gets back a second (a
/// boss gets nothing back), and the percent more EXP the god gives when it dies with it still there
constexpr int32 FOLLOWED_GUARD = 10;
constexpr int32 FOLLOWED_HEAL = 1;
constexpr int32 FOLLOWED_EXP = 4;
/// How far a god's call reaches, how far behind a follower gives up on it, both in cells, and how long a boss waits
/// before its next call, so that its crowd shows how long it has been around
constexpr int32 FOLLOWED_CALL = 14;
constexpr int32 FOLLOWED_LOST = 28;
constexpr t_tick FOLLOWED_BOSS_WAITS = 12000;
/// How long after the last hit a god is still fighting, and calls nobody
constexpr t_tick FOLLOWED_RESTS = 10000;
/// How long followers trail whoever beat their god, and the percent harder that player hits for each
constexpr t_tick FOLLOWING_TIME = 30000;
constexpr int32 FOLLOWING_HARDER = 3;
/// How close to a player with bCrowdRate a monster has to be to count for it, in cells, and how many count at most
constexpr int32 CROWD_CELLS = 5;
constexpr int32 CROWD_MOST = 10;
/// A god with mob_db.yml's Swaps trades places with a follower when a hit takes this percent of its HP, at most once in
/// this many milliseconds.
constexpr int32 SWAPPED_HIT = 5;
constexpr t_tick SWAPPED_AGAIN = 4000;
/// How close to a monster somebody with SC_CAMP_CRUMB has to be, in cells, and the percent of any healing that's left
constexpr int32 CRUMB_CELLS = 14;
constexpr int32 CRUMB_LEFT = 50;

/// A monster's part in it
struct s_faith {
	uint8 followers = 0;	// how many of a god's followers are close enough to it now
	bool believes = false;	// whether its master is its god
	int32 trails = 0;	// the player it trails since its god fell, 0 for nobody
	t_tick until = 0;	// and until when
	t_tick calls = 0;	// when a god may call again
	t_tick hurt = 0;	// when something last hit a god
	t_tick swapped = 0;	// when a god last traded places with a follower
};

/// How many monsters were around a player, and when that was: a skill that hits a whole pack counts once.
struct s_crowd {
	t_tick at = 0;
	int32 count = 0;
};

void followed_spawn(mob_data &md);
void followed_hurt(mob_data &md, int64 damage);
int32 followed_exp(const mob_data &md);
int64 followed_crumbs(const block_list &bl, int64 heal);
int64 followed_damage(const block_list &src, const block_list &bl, int64 damage);
void followed_fallen(mob_data &god, block_list *src);
void followed_trail(mob_data &md, int32 player_id);
void followed_free(mob_data &md);
void followed_join(mob_data &md, int32 god_id);
void followed_behind(mob_data &md, int32 player_id);

void do_init_followed();

#endif /* FOLLOWED_HPP */
