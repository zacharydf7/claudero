// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "hackandslasher.hpp"

#include <config/core.hpp>

#include "map/clif.hpp"
#include "map/pc.hpp"
#include "map/status.hpp"

SkillHackAndSlasher::SkillHackAndSlasher() : SkillImplRecursiveDamageSplash(DK_HACKANDSLASHER) {
}

void SkillHackAndSlasher::calculateSkillRatio(const Damage* wd, const block_list* src, const block_list* target, uint16 skill_lv, int32& skillratio, int32 mflag) const {
	const status_data* sstatus = status_get_status_data(*src);

	skillratio += -100 + 500 + 1000 * skill_lv;
	skillratio += 7 * sstatus->pow;
	RE_LVL_DMOD(100);
}

void SkillHackAndSlasher::splashSearch(block_list* src, block_list* target, uint16 skill_lv, t_tick tick, int32 flag) const {
	clif_skill_nodamage(src, *target, getSkillId(), skill_lv);

	map_session_data* sd = BL_CAST(BL_PC, src);

	if (sd != nullptr) {
		sd->row = DIFF_TICK(tick, sd->row_tick) <= 2000 ? min(sd->row + 1, sd->bonus.next_row) : 0;
		sd->row_tick = tick;
	}

	SkillImplRecursiveDamageSplash::splashSearch(src, target, skill_lv, tick, flag);
}

int16 SkillHackAndSlasher::getSplashSearchSize(block_list* src, uint16 skill_lv) const {
	const map_session_data* sd = BL_CAST(BL_PC, src);

	return SkillImplRecursiveDamageSplash::getSplashSearchSize(src, skill_lv) + (sd != nullptr ? sd->row : 0);
}

SkillHackAndSlasherAttack::SkillHackAndSlasherAttack() : SkillImpl(DK_HACKANDSLASHER_ATK) {
}

void SkillHackAndSlasherAttack::calculateSkillRatio(const Damage* wd, const block_list* src, const block_list* target, uint16 skill_lv, int32& skillratio, int32 mflag) const {
	const status_data* sstatus = status_get_status_data(*src);

	skillratio += -100 + 500 + 1000 * skill_lv;
	skillratio += 7 * sstatus->pow;
	RE_LVL_DMOD(100);
}
