// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#ifndef CURRENT_HPP
#define CURRENT_HPP

#include <common/cbasetypes.hpp>
#include <common/timer.hpp>

class map_session_data;
struct block_list;
struct mob_data;

/// Water that carries whatever is in it (#313, the Hammermill's race). A script lays it down in bands (setcurrent): a box,
/// the way the water runs in it, and how far it carries something how often. It carries players and monsters alike,
/// walls hold them up, and a player's own walk goes on in between, so they can still make for the bank.

/// How often the water moves things, in milliseconds. A band's <every> counts these.
constexpr t_tick CURRENT_BEAT = 250;

struct s_current {
	int16 x0 = 0, y0 = 0, x1 = 0, y1 = 0;
	int8 dx = 0, dy = 0; ///< The way the water runs, a cell in each direction
	int16 cells = 1; ///< How far it carries something each time, in cells
	uint16 every = 1; ///< Every how many beats it does
	t_tick until = 0; ///< When it has run dry, or 0 for one that doesn't
	int32 picture = 0; ///< What shows a poured one, which only carries monsters
};

/// What a player pours out in front of them (Pailful of the Race): how far it reaches to each side and ahead, in cells, and
/// how long it runs. It runs toward them.
constexpr int16 CURRENT_POUR_WIDE = 2;
constexpr int16 CURRENT_POUR_LONG = 10;
constexpr t_tick CURRENT_POUR_LASTS = 15000;

/// What water has to do with a kind of monster (Current in mob_db.yml), other than that it carries it as far as anybody
enum e_drift : uint8 {
	DRIFT_USUAL = 0,
	DRIFT_LIGHT,	///< It's carried twice as far
	DRIFT_SWELLS,	///< It rises with the hits it takes, until it's too heavy to carry. A blow (struck.hpp) knocks it flat.
	DRIFT_WADES,	///< It isn't carried at all
	DRIFT_GRIPS,	///< Whoever it hits can't walk for a moment, but the water still carries them
	DRIFT_REELS,	///< Whoever it hits comes closer to it, and into any water in between
};

/// How many times something that swells can rise, and how long each rise takes at least
constexpr uint8 DRIFT_FULL = 3;
constexpr t_tick DRIFT_RISES_EVERY = 800;

/// How long something holds a player, and how long after that before they can be held again
constexpr t_tick DRIFT_GRIP_LASTS = 2000;
constexpr t_tick DRIFT_GRIP_RESTS = 6000;
/// How far something reels a player in, in cells, and how long before it does so again
constexpr int32 DRIFT_REEL_CELLS = 4;
constexpr t_tick DRIFT_REELS_EVERY = 5000;

/// How far a monster that swells has risen
struct s_risen {
	uint8 times = 0;
	uint32 size = 0; ///< How big it was before the last time
	t_tick next = 0; ///< When it can rise again, or reel somebody in
};

void current_add(int16 m, const s_current &band);
void current_forget(int16 m);
void current_pour(map_session_data &sd);
void current_spawn(mob_data &md);
void current_rise(mob_data &md);
void current_flatten(mob_data &md);
void current_hit(map_session_data &sd, const block_list &src);
void current_wash(int16 m, const s_current &box);

void do_init_current();

#endif /* CURRENT_HPP */
