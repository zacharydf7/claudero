// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#ifndef TEMPER_HPP
#define TEMPER_HPP

#include <common/cbasetypes.hpp>
#include <common/timer.hpp>

class map_session_data;
struct block_list;
struct mob_data;
struct npc_data;

/// The Smithy's rule (#313): what passes a lit hearth glows, and is soft while it does. Left alone it cools and is hard
/// for a while. Taken into water while it still glows, it's brittle, and the next hit breaks a piece out of it. It goes
/// for monsters and players alike. A script says where the hearths are (sethearth); any water cell is water.
enum e_temper : uint8 {
	TEMPER_NONE = 0,
	TEMPER_HOT,		///< SC_GLOWING: takes more damage
	TEMPER_HARD,	///< SC_HARDENED: takes less, and can't be heated
	TEMPER_BRITTLE,	///< SC_BRITTLE: the next hit takes a share of its Max HP as well
};

/// How long it glows, how much longer on the monsters of somebody who has had SC_CAMP_BRITTLE, and how long it's hard
constexpr t_tick TEMPER_GLOWS = 8000;
constexpr t_tick TEMPER_GLOWS_MEAL = 4000;
constexpr t_tick TEMPER_HOLDS = 12000;
/// What else a glowing one takes, what a hardened one doesn't, in percent, and what the hit on a brittle one takes in
/// percent of its Max HP: a boss's, and anybody else's
constexpr int32 TEMPER_SOFT = 50;
constexpr int32 TEMPER_LESS = 25;
constexpr int32 TEMPER_BREAKS = 25;
constexpr int32 TEMPER_BREAKS_BOSS = 3;

/// How far a hearth heats monsters, and players, in cells; how many monsters it heats before it's cold; and how long it
/// then takes until it burns again by itself
constexpr int32 HEARTH_REACH = 3;
constexpr int32 HEARTH_REACH_PLAYER = 1;
constexpr int32 HEARTH_HEATS = 10;
constexpr t_tick HEARTH_COLD = 60000;

/// What a kind of monster has to do with all this (Smithy in mob_db.yml)
enum e_smith : uint8 {
	SMITH_NONE = 0,
	SMITH_BURNS,	///< Never cools: it's hot unless it has just been in water, and heats what it runs past
	SMITH_CLINGS,	///< When one is hit, the others near it are drawn to it
	SMITH_FEEDS,	///< Winds up, then throws whoever stands next to it toward the nearest hearth
	SMITH_LIGHTS,	///< Lights a cold hearth near it
	SMITH_HARD,		///< Hard for as long as nothing has heated it
};

/// How far one that burns heats others, in cells
constexpr int32 SMITH_BURN_REACH = 1;
/// How far those that cling are drawn, how close they come, and how often
constexpr int32 SMITH_CLING_REACH = 7;
constexpr t_tick SMITH_CLING_EVERY = 3000;
/// How near somebody has to be for one that feeds, how long it winds up, how far it throws them, and how often
constexpr int32 SMITH_FEED_REACH = 2;
constexpr t_tick SMITH_FEED_WARNS = 1200;
constexpr int32 SMITH_FEED_CELLS = 6;
constexpr t_tick SMITH_FEED_EVERY = 9000;
/// How near a cold hearth one that lights has to be, how long it takes, and how often it does
constexpr int32 SMITH_LIGHT_REACH = 9;
constexpr t_tick SMITH_LIGHT_TAKES = 3000;
constexpr t_tick SMITH_LIGHT_EVERY = 15000;

/// What a monster has done last as one of these
struct s_smith {
	t_tick next = 0;	///< When it does what it does again
	t_tick acts = 0;	///< When what it has started happens, or 0
	uint32 breaks = 0;	///< How many hits have broken a piece out of it (gettemperbreaks)
};

void hearth_set(npc_data &nd);
bool hearth_lit(int32 id);

e_temper temper_of(const block_list &bl);
void temper_spawn(mob_data &md);
int64 temper_damage(const block_list &bl, int64 damage);
void temper_hurt(block_list &bl, block_list *src);

void do_init_temper();

#endif /* TEMPER_HPP */
