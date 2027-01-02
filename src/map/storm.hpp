// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#ifndef STORM_HPP
#define STORM_HPP

#include <common/cbasetypes.hpp>
#include <common/timer.hpp>

struct block_list;
class mob_data;

/// Static (SC_STATIC): a charge somebody picks up inside a thundercloud, as many times as its first value says. The next
/// hit they, or something of theirs, lands on a monster lets it go as a bolt. A full one jumps on a moment later.

/// The most charges somebody holds
constexpr int32 STATIC_MOST = 5;
/// How many percent of the hit the bolt adds for each charge
constexpr int32 STATIC_ADDS = 20;
/// A full charge jumps to this many others within so many cells
constexpr int32 STATIC_JUMPS = 4;
constexpr int32 STATIC_REACH = 3;
/// How long the jump takes, in milliseconds
constexpr t_tick STATIC_TAKES = 100;

/// The look of a thundercloud (client-patch's THUNDERHEAD). It hangs over what's behind it, so the client gets it as a pet:
/// nobody can click one, and a click goes through to the ground or the monster there (clif_bl_type).
constexpr int32 STORM_CLOUD_LOOK = 30981;

int64 static_hit(block_list &src, mob_data &md, int64 damage, uint16 skill_id);
bool static_is_jumping();

void do_init_storm();

#endif /* STORM_HPP */
