// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "crescivebolt.hpp"

#include <config/core.hpp>

#include "map/clif.hpp"
#include "map/status.hpp"

SkillCresciveBolt::SkillCresciveBolt() : WeaponSkillImpl(WH_CRESCIVE_BOLT) {
}

void SkillCresciveBolt::calculateSkillRatio(const Damage *wd, const block_list *src, const block_list *target, uint16 skill_lv, int32 &skillratio, int32 mflag) const {
	const status_data* sstatus = status_get_status_data(*src);
	const status_data* tstatus = status_get_status_data(*target);
	const status_change *sc = status_get_sc(src);

	skillratio += -100 + 500 + 1300 * skill_lv;
	skillratio += 5 * sstatus->con;
	RE_LVL_DMOD(100);
	if (sc) {
		if (sc->getSCE(SC_CRESCIVEBOLT))
			skillratio += skillratio * (20 * sc->getSCE(SC_CRESCIVEBOLT)->val1) / 100;

		if (sc->getSCE(SC_CALAMITYGALE)) {
			skillratio += skillratio * 20 / 100;

			if (tstatus->race == RC_BRUTE || tstatus->race == RC_FISH)
				skillratio += skillratio * 50 / 100;
		}
	}
}

/// Hits what stands in Crescendo's line. The target has been hit already.
static int32 crescendo_line(block_list* bl, va_list ap) {
	return bl->id == skill_area_temp[1] ? 0 : skill_attack_area(bl, ap);
}

void SkillCresciveBolt::castendDamageId(block_list *src, block_list *target, uint16 skill_lv, t_tick tick, int32& flag) const {
	status_change *sc = status_get_sc(src);

	clif_skill_nodamage(src, *target, getSkillId(), skill_lv);

	const map_session_data* sd = BL_CAST(BL_PC, src);
	const int32 crescendo = sd != nullptr ? sd->bonus.crescendo : 0;
	const int32 built = sc && sc->getSCE(SC_CRESCIVEBOLT) ? sc->getSCE(SC_CRESCIVEBOLT)->val1 : 0;

	WeaponSkillImpl::castendDamageId(src, target, skill_lv, tick, flag);

	// bCrescendo: it builds up more often, and the bolt after that also hits everything in line and starts over.
	if (crescendo > 0 && built >= crescendo) {
		if (status_isdead(*src))
			return; // Reflected damage killed the archer.
		skill_area_temp[1] = target->id;
		map_foreachindir(crescendo_line, src->m, src->x, src->y, target->x, target->y, 1, AREA_SIZE + 1, 0, BL_CHAR,
			BF_WEAPON, src, src, getSkillId(), skill_lv, tick, flag, BCT_ENEMY);
		status_change_end(src, SC_CRESCIVEBOLT);
		return;
	}
	sc_start(src, src, SC_CRESCIVEBOLT, 100, min(crescendo > 0 ? crescendo : 3, built + 1), skill_get_time(getSkillId(), skill_lv));
}
