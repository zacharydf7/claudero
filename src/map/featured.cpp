// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "featured.hpp"

#include "map.hpp"
#include "mob.hpp"
#include "npc.hpp"

/// A map's theme this week
e_featured featured_theme(int16 m)
{
	return static_cast<e_featured>(map_getmapflag(m, MF_FEATURED));
}

/// How many monsters a spawn line keeps on its map
int32 featured_amount(const spawn_data &spawn)
{
	return spawn.num * (featured_theme(spawn.m) == FEATURED_CROWDED && mob_is_ordinary(spawn) ? FEATURED_CROWD : 1);
}

/// A map's theme has changed: whoever is on it gets to see the crowd right away. When it's over, those too many just
/// don't come back (mob_delayspawn).
void featured_fill(int16 m)
{
	const map_data *mapdata = map_getmapdata(m);

	// The monsters of a map that was only just left are still there.
	if (mapdata->users == 0 && mapdata->mob_delete_timer == INVALID_TIMER)
		return;
	for (spawn_data *spawn : mapdata->moblist) {
		if (spawn != nullptr)
			npc_parse_mob2(spawn);
	}
}
