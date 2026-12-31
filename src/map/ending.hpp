// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#ifndef ENDING_HPP
#define ENDING_HPP

#include <common/cbasetypes.hpp>
#include <common/timer.hpp>

struct block_list;
struct mob_data;

/// What the last map of the Last Anvil (#313) runs on. A map can remember the hardest hits on its monsters, so that
/// a script can bring its great hammer down there (hardesthit, strikeground). And its monsters each do something that
/// puts an end to a plan (mob_db.yml's Ending).
enum e_ending : uint8 {
	ENDING_NONE = 0,
	ENDING_BLOCKS,	///< When the player it's after walks off, it comes down where they're going, with a blow
	ENDING_BURSTS,	///< It goes off when it falls, and takes some of the HP of everything near it
};

/// How far away a player's goal can be for one that blocks to go there, how close it has to be itself for it to walk,
/// how long its mark shows, how far its blow reaches, what it takes of a player's Max HP in percent, and how often it
/// does
constexpr int32 ENDING_BLOCK_REACH = 12;
constexpr int32 ENDING_BLOCK_NEAR = 2;
constexpr t_tick ENDING_BLOCK_WARNS = 900;
constexpr int32 ENDING_BLOCK_CELLS = 1;
constexpr int32 ENDING_BLOCK_HURTS = 20;
constexpr t_tick ENDING_BLOCK_EVERY = 7000;

/// How long after it fell one goes off, how far that reaches, and the percent it takes of the Max HP of monsters
/// (bosses don't mind) and players
constexpr t_tick ENDING_BURST_AFTER = 400;
constexpr int32 ENDING_BURST_CELLS = 2;
constexpr int32 ENDING_BURST_MOB = 30;
constexpr int32 ENDING_BURST_PLAYER = 8;

/// A hit on a monster: when, how hard, where it stood, and the player it came from
struct s_hit {
	t_tick tick = 0;
	int32 damage = 0;
	int16 x = 0, y = 0;
	int32 by = 0;
};

/// While one of these lives, what monsters lose is a blow's or a burst's doing and not a player's hit: no map remembers
/// it, and it takes HP that hits can't (UMOB_HPMARK).
class EndingBlow {
public:
	EndingBlow() { ++blows; }
	~EndingBlow() { --blows; }
	static bool lands() { return blows > 0; }
private:
	static inline int32 blows = 0;
};

void ending_hit(const mob_data &md, const block_list *src, int32 damage);
bool ending_hardest(int16 m, t_tick within, s_hit &found);
void ending_forget(int16 m);

void ending_spawn(mob_data &md);
void ending_fell(mob_data &md, block_list *src);

void do_init_ending();

#endif /* ENDING_HPP */
