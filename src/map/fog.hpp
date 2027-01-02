// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#ifndef FOG_HPP
#define FOG_HPP

#include <common/cbasetypes.hpp>
#include <common/timer.hpp>

struct block_list;

/// Cloud on the ground (SC_FOGGED): what a script puts on whoever stands in it, for as long as they do. No monster but
/// a boss sees them in there from farther than FOG_SEES cells, until they hit something. Then they're seen for
/// FOG_SHOWS.
constexpr int32 FOG_SEES = 2;
constexpr t_tick FOG_SHOWS = 3000;

/// Somebody who smells like a wyrm (SC_SCENTED) is one of them to every dragon but a boss, however near, until they hit
/// something. That ends it.

/// The look of a bank of cloud (client-patch's CLOUD_BANK). Like a thundercloud's (storm.hpp), nobody can click it.
constexpr int32 CLOUD_BANK_LOOK = 30998;

bool fog_sees(const block_list &src, const block_list &target);
void fog_shows(block_list &src);

#endif /* FOG_HPP */
