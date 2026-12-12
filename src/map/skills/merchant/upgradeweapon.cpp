// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "upgradeweapon.hpp"

#include "map/npc.hpp"
#include "map/pc.hpp"

SkillUpgradeWeapon::SkillUpgradeWeapon() : SkillImpl(WS_WEAPONREFINE) {
}

void SkillUpgradeWeapon::castendNoDamageId(block_list *src, block_list *target, uint16 skill_lv, t_tick tick, int32& flag) const {
	map_session_data* sd = BL_CAST( BL_PC, src );

	// Opens the custom refine (npc/custom/refiner.txt) instead of the official refine list, which would get around the
	// custom stones and failure rules.
	if( sd != nullptr ){
		npc_event( sd, "Refiner#ws::OnWeaponRefine", 0 );
	}
}
