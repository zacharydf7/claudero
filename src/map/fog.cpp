// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "fog.hpp"

#include "map.hpp"
#include "mob.hpp"
#include "path.hpp"
#include "status.hpp"

/// Whether a monster makes out somebody in the cloud
bool fog_sees(const block_list &src, const block_list &target)
{
	if (src.type != BL_MOB || target.type != BL_PC)
		return true;

	const status_change *sc = status_get_sc(&target);
	const status_change_entry *fog = sc == nullptr ? nullptr : sc->getSCE(SC_FOGGED);

	// Its first value says that they've given themselves away.
	return fog == nullptr || fog->val1 > 0 || check_distance_bl(&src, &target, FOG_SEES)
		|| status_get_class_(&src) == CLASS_BOSS;
}

/// A player in the cloud hit something, which gives them away.
void fog_shows(block_list &src)
{
	const status_change *sc = src.type == BL_PC ? status_get_sc(&src) : nullptr;

	if (sc != nullptr && sc->getSCE(SC_FOGGED) != nullptr)
		sc_start(&src, &src, SC_FOGGED, 100, 1, FOG_SHOWS);
}
