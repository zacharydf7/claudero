// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#ifndef FEATURED_HPP
#define FEATURED_HPP

#include <common/cbasetypes.hpp>

struct spawn_data;

/// What's different about a Memory Rift map while it's featured (MF_FEATURED, set by npc/custom/featured.txt each week).
/// On every one of them its MVPs and rare spawns come back sooner.
enum e_featured : uint8 {
	FEATURED_NOT,
	FEATURED_ECHOING, ///< More elites, and Echoes of the map's MVPs answer them (F_BestEcho)
	FEATURED_CROWDED, ///< More monsters
	FEATURED_LUCKY, ///< More cards
};

/// The percent of the usual time after which an MVP or a rare spawn is back
constexpr uint32 FEATURED_RESPAWN = 50;
/// What an Echoing map adds to the percent of elite_chance (mob_elite_rate)
constexpr int32 FEATURED_ELITES = 200;
/// How many times as many ordinary monsters a Crowded map has, and how many times as often cards drop on a Lucky one
constexpr int32 FEATURED_CROWD = 2;
constexpr int32 FEATURED_CARDS = 2;

e_featured featured_theme(int16 m);
int32 featured_amount(const spawn_data &spawn);
void featured_fill(int16 m);

#endif /* FEATURED_HPP */
