// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#ifndef ECHO_HPP
#define ECHO_HPP

#include <common/cbasetypes.hpp>
#include <common/timer.hpp>

struct block_list;

/// The Splash's echo: on a map with MF_ECHO, every blow lands again where it fell, for <value> percent of its damage. It
/// hits every enemy of its attacker who's there by then, each once, whatever they shrug off (UMOB_DAMAGETAKEN), and
/// doesn't echo again. Whoever has eaten SC_CAMP_PUDDING gets one for some of their blows on any map, but what a monster
/// shrugs off elsewhere it shrugs off of those too.

/// How long after the blow
constexpr t_tick ECHO_AFTER = 4000;
/// An attacker's blows within this time of the first one share its echo, so a skill that hits a crowd many times doesn't
/// come back once for each hit
constexpr t_tick ECHO_TOGETHER = 400;
/// How many cells around the spot it reaches
constexpr int16 ECHO_REACH = 1;

/// bSecondLook: of every this many blows that its wearer lands on monsters, the hardest one lands once more, for that
/// percent of its damage, on what the last one hit and everything within ECHO_REACH of it
constexpr int32 SECOND_LOOK_BLOWS = 10;
/// How long after the last of them
constexpr t_tick SECOND_LOOK_AFTER = 300;
/// Whatever one skill hits within this many milliseconds is one blow, or it would count for everyone in a crowd
constexpr t_tick SECOND_LOOK_TOGETHER = 50;

/// The hardest blow since the last time, as damage to a monster that shrugs off nothing
struct s_second_look {
	int32 blows = 0;
	int64 damage = 0;
	uint16 skill_id = 0;
	uint16 last_id = 0; ///< The last blow's skill, and when it landed
	t_tick last = 0;
};

void echo_blow(block_list &src, const block_list &target, int64 damage, uint16 skill_id);
bool echo_is_landing();

void do_init_echo();

#endif /* ECHO_HPP */
