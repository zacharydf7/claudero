// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "page.hpp"

#include <algorithm>
#include <initializer_list>
#include <utility>

#include "battle.hpp"
#include "clif.hpp"
#include "elemental.hpp"
#include "map.hpp"
#include "mob.hpp"
#include "npc.hpp"
#include "path.hpp"
#include "pc.hpp"
#include "skill.hpp"
#include "status.hpp"
#include "unit.hpp"

bool page_has(const block_list *bl, e_page page)
{
	const map_session_data *sd = BL_CAST(BL_PC, bl);

	return sd != nullptr && sd->bonus.page == page;
}

/// Whether the page has the rune.
static bool page_rune(const map_session_data &sd, e_page_rune rune)
{
	return (sd.bonus.page_runes & (1 << rune)) != 0;
}

/// How many kills Frenzy, Quickening or Bloodied counts right now.
int32 page_stacks(const map_session_data &sd, e_page_rune rune)
{
	const int32 i = rune - RUNE_FRENZY;

	return page_rune(sd, rune) && DIFF_TICK(sd.page.stacked_until[i], gettick()) > 0 ? sd.page.stacks[i] : 0;
}

/// The level at which a page lets its character use a skill they haven't learned, or 0: Free Cast for Walk and Talk, and
/// the communions for Three's Company.
uint8 page_lends(const map_session_data &sd, uint16 skill_id)
{
	switch (skill_id) {
		case SA_FREECAST:
			return sd.bonus.page == PAGE_WALK_AND_TALK ? 10 : 0;
		case SH_COMMUNE_WITH_CHUL_HO:
		case SH_COMMUNE_WITH_HYUN_ROK:
		case SH_COMMUNE_WITH_KI_SUL:
			return sd.bonus.page == PAGE_THREES_COMPANY ? 1 : 0;
	}
	return 0;
}

/// Whether the character has any of these statuses.
static bool page_any(const block_list *bl, std::initializer_list<sc_type> types)
{
	const status_change *sc = status_get_sc(bl);

	return sc != nullptr && std::any_of(types.begin(), types.end(), [sc](sc_type type) { return sc->hasSCE(type); });
}

/// Whether the character has the spirit that a storm spell wants. Any will do with Same Difference.
bool page_spirit(const block_list *bl, sc_type spirit)
{
	return page_any(bl, { spirit }) || (page_has(bl, PAGE_SAME_DIFFERENCE) && page_any(bl, { SC_SUMMON_ELEMENTAL_ARDOR,
		SC_SUMMON_ELEMENTAL_DILUVIO, SC_SUMMON_ELEMENTAL_PROCELLA, SC_SUMMON_ELEMENTAL_TERREMOTUS,
		SC_SUMMON_ELEMENTAL_SERPENS }));
}

/// Whether the character's sun and moon skills all count as in their best hour (Midnight Sun).
bool page_sky(const block_list *bl)
{
	return page_has(bl, PAGE_MIDNIGHT_SUN)
		&& page_any(bl, { SC_RISING_SUN, SC_NOON_SUN, SC_SUNSET_SUN, SC_RISING_MOON, SC_MIDNIGHT_MOON, SC_DAWN_MOON });
}

/// Whether the talisman is free and instant (Spare Souls).
bool page_talisman(const map_session_data *sd, uint16 skill_id)
{
	return sd != nullptr && sd->bonus.page == PAGE_SPARE_SOULS && sd->soulball >= MAX_SOUL_BALL
		&& skill_id >= SOA_TALISMAN_OF_PROTECTION && skill_id <= SOA_TALISMAN_OF_FOUR_BEARING_GOD
		&& skill_id != SOA_SOUL_GATHERING && skill_id != SOA_TOTEM_OF_TUTELARY && skill_id != SOA_EXORCISM_OF_MALICIOUS_SOUL;
}

/// Whether the character can use the skill whether or not they're in a Mado (Hot Swap).
bool page_mado(const map_session_data &sd, uint16 skill_id)
{
	if (sd.bonus.page != PAGE_HOT_SWAP)
		return false;
	switch (skill_id) {
		case MT_SPARK_BLASTER:
		case MT_TRIPLE_LASER:
		case MT_ENERGY_CANNONADE:
		case MT_RUSH_STRIKE:
		case MT_POWERFUL_SWING:
			return true;
	}
	return false;
}

/// Whether the skill does damage by itself. What a skill leaves behind, such as a trap's blast, counts as the skill
/// (skill_dummy2skill_id).
bool page_attacks(uint16 skill_id)
{
	switch (skill_id) {
		case KN_BRANDISHSPEAR:	// skill_db says these do no damage, because it comes from another part of them
		case WL_CHAINLIGHTNING:
		case WM_SEVERE_RAINSTORM:
		case GN_CRAZYWEED:
		case TR_SOUNDBLEND:
		case SR_TIGERCANNON:
		case BA_DISSONANCE:
		case TK_JUMPKICK:
		case AM_DEMONSTRATION:
			return true;
	}
	return skill_id != 0 && !skill_get_nk(skill_id, NK_NODAMAGE);
}

/// Whether the skill hits an area at any level, by itself or with what it leaves on the ground. The area can be the skill's
/// or that of the part of it that strikes. Water Ball only needs the ground, and skill_db doesn't say that Spear Stab goes
/// through a whole line.
static bool page_area(uint16 skill_id)
{
	const uint16 base_id = skill_dummy2skill_id(skill_id);

	return base_id != 0 && base_id != WZ_WATERBALL && (base_id == KN_SPEARSTAB || skill_get_unit_id(base_id) != 0
		|| skill_get_splash(skill_id, skill_get_max(skill_id)) != 0 || skill_get_splash(base_id, skill_get_max(base_id)) != 0);
}

/// The creature a Spirit Handler's skill calls: 1 for the tiger, 2 for the deer, 3 for the sea leopard, or 0.
static uint8 page_creature(uint16 skill_id)
{
	switch (skill_id) {
		case SH_CHUL_HO_SONIC_CLAW:
		case SH_HOGOGONG_STRIKE:
		case SH_CHUL_HO_BATTERING:
		case SH_HOWLING_OF_CHUL_HO:
			return 1;
		case SH_HYUN_ROKS_BREEZE:
		case SH_HYUN_ROK_CANNON:
			return 2;
		case SH_KI_SUL_WATER_SPRAYING:
		case SH_KI_SUL_RAMPAGE:
			return 3;
	}
	return 0;
}

/// What the character's page adds to an attack from where it stands (Never Twice), in percent.
static int32 page_spot(map_session_data &sd)
{
	s_page_state &state = sd.page;
	int32 rate = 0;

	if (state.spot_m == sd.m) {
		const int32 cells = distance_xy(state.spot_x, state.spot_y, sd.x, sd.y);

		rate = cells >= PAGE_NEVER_TWICE_CELLS ? PAGE_NEVER_TWICE_DAMAGE : cells == 0 ? -PAGE_NEVER_TWICE_SAME : 0;
	}
	state.spot_m = sd.m;
	state.spot_x = sd.x;
	state.spot_y = sd.y;
	return rate;
}

/// How much of a skill's damage a Mirage repeats, in percent (Long Shadow).
int32 page_mirage(const block_list *bl)
{
	return page_has(bl, PAGE_LONG_SHADOW) ? PAGE_LONG_SHADOW_DAMAGE : 30;
}

/// Ends the character's Mirages.
void page_end_mirage(block_list &bl)
{
	const unit_data *ud = unit_bl2ud(&bl);

	for (const std::shared_ptr<s_skill_unit_group> &group : std::vector(ud->skillunits)) {
		if (group->skill_id == SS_SHINKIROU)
			skill_delunitgroup(group);
	}
}

/// Whether the character's attack skills reach farther (The Long End).
bool page_long_end(const map_session_data &sd)
{
	return sd.bonus.page == PAGE_LONG_END && sd.status.weapon == W_2HSPEAR;
}

/// Counts a shot, of which each fifth is a sure critical hit (One Good Arrow).
static void page_shot(s_page_state &state)
{
	state.shots = state.shots % PAGE_ONE_GOOD_ARROW_SHOTS + 1;
}

/// Whether the skill is one of an Elemental Master's five storm spells (By Hand).
static bool page_storm(uint16 skill_id)
{
	return skill_id == EM_DIAMOND_STORM || skill_id == EM_LIGHTNING_LAND || skill_id == EM_CONFLAGRATION
		|| skill_id == EM_TERRA_DRIVE || skill_id == EM_VENOM_SWAMP;
}

/// How long the character casts the skill, in percent of the usual time.
int32 page_cast_time(const block_list *bl, uint16 skill_id)
{
	if (page_has(bl, PAGE_WALK_AND_TALK))
		return 100 + PAGE_WALK_AND_TALK_CAST;
	if (page_has(bl, PAGE_BY_HAND) && page_storm(skill_id))
		return 100 - reinterpret_cast<const map_session_data *>(bl)->page.by_hand;
	return 100;
}

/// Whether a skill's hits send a Servant Weapon along: only the first one of a use can (Servants' Day Out).
bool page_sends_servant(map_session_data &sd, t_tick tick)
{
	return page_has(&sd, PAGE_SERVANTS_DAY_OUT) && std::exchange(sd.page.servants_tick, tick) != tick
		&& rnd_chance(PAGE_SERVANTS_DAY_OUT_CHANCE, 100);
}

/// The character used a skill: works out what its page adds to all of this use's blows. Called once the skill's SP and
/// delay are settled and before it hits.
void page_cast(map_session_data &sd, uint16 skill_id, uint16 skill_lv)
{
	s_page_state &state = sd.page;

	if (sd.bonus.page == PAGE_MEDLEY && skill_id >= TR_GEF_NOCTURN && skill_id <= TR_PRON_MARCH) {
		if (state.last_song.first != skill_id)
			state.other_song = state.last_song;
		state.last_song = { skill_id, skill_lv };
		if (state.other_song.first != 0)
			skill_castend_nodamage_id(&sd, &sd, state.other_song.first, state.other_song.second, gettick(), 0);
	}
	if (page_rune(sd, RUNE_BOTH_CATS) && skill_id != 0 && !page_attacks(skill_id))
		npc_event(&sd, "YourPage::OnCats", 0);
	if (sd.bonus.page == PAGE_NONE || !page_attacks(skill_id))
		return;

	const t_tick tick = gettick();
	int32 rate = 0;

	switch (sd.bonus.page) {
		case PAGE_KEPT_RECEIPTS:
			if (skill_id == IG_GRAND_JUDGEMENT || skill_id == IG_JUDGEMENT_CROSS || skill_id == IG_CROSS_RAIN
				|| skill_id == IG_IMPERIAL_CROSS) {
				rate = PAGE_KEPT_RECEIPTS_DAMAGE * static_cast<int32>(std::count_if(state.receipts.begin(),
					state.receipts.end(), [tick](t_tick at) { return DIFF_TICK(tick, at) < PAGE_KEPT_RECEIPTS_MS; }));
				state.receipts.clear();
			}
			break;
		case PAGE_SPENDING_SPREE:
			if (skill_get_type(skill_id) == BF_MAGIC && page_area(skill_id)
				&& sd.battle_status.ap >= PAGE_SPENDING_SPREE_AP) {
				status_zap(&sd, 0, 0, PAGE_SPENDING_SPREE_AP);
				rate = PAGE_SPENDING_SPREE_DAMAGE;
			}
			break;
		case PAGE_NOTHING_WASTED:
			if (skill_get_type(skill_id) == BF_MAGIC && skill_get_ele(skill_id, 1) == ELE_HOLY) {
				rate = PAGE_NOTHING_WASTED_DAMAGE * state.saved_heals;
				state.saved_heals = 0;
			}
			break;
		case PAGE_BY_HAND:
			if (page_storm(skill_id))
				state.by_hand = 0;
			break;
		case PAGE_ONE_GOOD_ARROW:
			page_shot(state);
			break;
		case PAGE_OFF_THE_LEAD:
			state.last_attack = tick;
			break;
		case PAGE_BAD_MIX:
			switch (skill_id) {
				case BO_ACIDIFIED_ZONE_WATER:
				case BO_ACIDIFIED_ZONE_GROUND:
				case BO_ACIDIFIED_ZONE_WIND:
				case BO_ACIDIFIED_ZONE_FIRE:
					if (state.last_zone != 0)
						rate = state.last_zone == skill_id ? -PAGE_BAD_MIX_SAME : PAGE_BAD_MIX_DAMAGE;
					state.last_zone = skill_id;
			}
			break;
		case PAGE_NOBODY_SAW:
			if (DIFF_TICK(state.unseen_until, tick) > 0) {
				state.unseen_until = 0;
				rate = PAGE_NOBODY_SAW_DAMAGE;
			}
			break;
		case PAGE_ON_THE_BEAT: {
			const int64 since = DIFF_TICK(tick, state.last_cast);

			state.beats = since >= PAGE_ON_THE_BEAT_FROM_MS && since <= PAGE_ON_THE_BEAT_TO_MS
				? std::min(state.beats + 1, PAGE_ON_THE_BEAT_MOST) : 0;
			state.last_cast = tick;
			rate = PAGE_ON_THE_BEAT_DAMAGE * state.beats;
			break;
		}
		case PAGE_NEVER_TWICE:
			rate = page_spot(sd);
			break;
		case PAGE_SMOKE:
			if (DIFF_TICK(state.smoke_until, tick) > 0) {
				state.smoke_until = 0;
				rate = PAGE_SMOKE_DAMAGE;
			}
			if (skill_id == SS_TOKEDASU || skill_id == SS_SHIMIRU)
				state.smoke_until = tick + PAGE_SMOKE_MS;
			break;
		case PAGE_SIX_IN_THE_CHAMBER:
			if (++state.rounds >= PAGE_SIX_IN_THE_CHAMBER_ROUNDS) {
				state.rounds = 0;
				rate = 100 * (PAGE_SIX_IN_THE_CHAMBER_TIMES - 1);
				sd.ud.canact_tick = std::max(sd.ud.canact_tick, tick + PAGE_SIX_IN_THE_CHAMBER_MS);
			}
			break;
		case PAGE_MASTER_OF_NONE: {
			const auto last = state.used.find(skill_id);

			if (last == state.used.end() || DIFF_TICK(tick, last->second) >= PAGE_MASTER_OF_NONE_MS)
				rate = PAGE_MASTER_OF_NONE_DAMAGE;
			state.used[skill_id] = tick;
			break;
		}
		case PAGE_THREES_COMPANY:
			if (const uint8 creature = page_creature(skill_id); creature != 0) {
				if (creature == state.last_creature && DIFF_TICK(tick, state.creature_tick) < PAGE_THREES_COMPANY_MS)
					rate = -PAGE_THREES_COMPANY_SAME;
				state.last_creature = creature;
				state.creature_tick = tick;
			}
			break;
		case PAGE_CAT_NAP:
			if (state.still_since != 0 && DIFF_TICK(tick, state.still_since) >= PAGE_CAT_NAP_MS)
				rate = PAGE_CAT_NAP_DAMAGE;
			state.still_since = tick;
			break;
	}
	state.rates[skill_id] = rate;
}

/// A skill leaves something behind that hits later. If it went off by itself, what the page added to the last use by hand
/// ends, because those hits aren't that use's.
void page_autocast(block_list &src, uint16 skill_id)
{
	if (map_session_data *sd = BL_CAST(BL_PC, &src); sd != nullptr && sd->state.autocast)
		sd->page.rates.erase(skill_dummy2skill_id(skill_id));
}

/// Counts the ailments on somebody (Low Blow).
static int32 page_ailments(const block_list &target)
{
	const status_change *sc = status_get_sc(&target);
	int32 count = 0;

	if (sc == nullptr || sc->empty())
		return 0;
	for (const auto &[type, sce] : *sc) {
		const std::shared_ptr<s_status_change_db> status = status_db.find(type);

		if ((type >= SC_COMMON_MIN && type <= SC_COMMON_MAX) || (status != nullptr && status->flag[SCF_DEBUFF]))
			count++;
	}
	return count;
}

/// Whether one of the character's Bionic plants stands near it (In the Shade).
static bool page_shaded(map_session_data &sd)
{
	return map_foreachinallrange([](block_list *bl, va_list ap) -> int32 {
		const mob_data &md = *reinterpret_cast<mob_data *>(bl);

		return md.master_id == va_arg(ap, int32) && md.mob_id >= MOBID_BIONIC_WOODENWARRIOR
			&& md.mob_id <= MOBID_BIONIC_HELLTREE;
	}, &sd, PAGE_IN_THE_SHADE_CELLS, BL_MOB, sd.id) > 0;
}

/// What the character's page does to a blow it strikes.
void page_strike(map_session_data &sd, const block_list &target, Damage &d, uint16 skill_id)
{
	if ((sd.bonus.page == PAGE_NONE && sd.bonus.page_runes == 0) || d.damage + d.damage2 < 1)
		return;

	s_page_state &state = sd.page;

	state.blow = { d.flag, d.type == DMG_CRITICAL || d.type == DMG_MULTI_HIT_CRITICAL };

	const auto used = state.rates.find(skill_dummy2skill_id(skill_id));
	int32 rate = skill_id != 0 && !sd.state.autocast && used != state.rates.end() ? used->second : 0;

	switch (sd.bonus.page) {
		case PAGE_ONE_GOOD_ARROW:
			if (state.shots == PAGE_ONE_GOOD_ARROW_SHOTS)
				rate = PAGE_ONE_GOOD_ARROW_DAMAGE;
			break;
		case PAGE_OFF_THE_LEAD:
			if (state.hunting)
				rate = -PAGE_OFF_THE_LEAD_DAMAGE;
			break;
		case PAGE_NO_ERASING:
			if (skill_id == IQ_FIRST_BRAND || skill_id == IQ_SECOND_FLAME || skill_id == IQ_SECOND_FAITH
				|| skill_id == IQ_SECOND_JUDGEMENT)
				rate = -PAGE_NO_ERASING_DAMAGE;
			break;
		case PAGE_COUNTING_CUTS:
			if (const status_change_entry *spins = sd.sc.getSCE(SC_ROLLINGCUTTER);
				spins != nullptr && skill_id == SHC_IMPACT_CRATER)
				rate = PAGE_COUNTING_CUTS_DAMAGE * spins->val1;
			break;
		case PAGE_LONG_END:
			if (page_long_end(sd) && page_attacks(skill_id)) {
				const int32 cells = distance_bl(&sd, &target);

				rate = cells >= PAGE_LONG_END_FROM ? PAGE_LONG_END_DAMAGE : cells <= 1 ? -PAGE_LONG_END_DAMAGE : 0;
			}
			break;
		case PAGE_FULL_HANDS:
			rate = sd.spiritball;
			break;
		case PAGE_IN_THE_SHADE:
			if (page_shaded(sd))
				rate = PAGE_IN_THE_SHADE_DAMAGE;
			break;
		case PAGE_LOW_BLOW:
			rate = std::min(PAGE_LOW_BLOW_DAMAGE * page_ailments(target), PAGE_LOW_BLOW_MOST);
			break;
		case PAGE_NEVER_TWICE:
			if (skill_id == 0)
				rate = page_spot(sd);
			break;
	}
	if (d.flag & BF_WEAPON)
		rate += RUNE_FRENZY_DAMAGE * page_stacks(sd, RUNE_FRENZY);
	if (page_rune(sd, RUNE_ONE_HAND) && (d.flag & BF_WEAPON) && (d.flag & BF_SHORT))
		rate += RUNE_ONE_HAND_DAMAGE * static_cast<int32>(
			static_cast<int64>(sd.battle_status.max_hp - sd.battle_status.hp) * 10 / sd.battle_status.max_hp);
	if (page_rune(sd, RUNE_SOMETHING) && skill_id != 0) {
		const uint16 base_id = skill_dummy2skill_id(skill_id);

		if (skill_get_cooldown(base_id, std::max<uint16>(pc_checkskill(&sd, base_id), 1)) >= RUNE_SOMETHING_COOLDOWN)
			rate += RUNE_SOMETHING_DAMAGE;
	}
	d.damage += d.damage * rate / 100;
	d.damage2 += d.damage2 * rate / 100;
}

/// What the character's page does to a blow that strikes it.
void page_struck(map_session_data &sd, Damage &d)
{
	if (d.damage + d.damage2 < 1)
		return;
	if (page_rune(sd, RUNE_SOMETHING)) {
		d.damage += d.damage * RUNE_SOMETHING_TAKEN / 100;
		d.damage2 += d.damage2 * RUNE_SOMETHING_TAKEN / 100;
	}

	switch (sd.bonus.page) {
		case PAGE_KEPT_RECEIPTS: {
			std::vector<t_tick> &receipts = sd.page.receipts;

			if (receipts.size() >= PAGE_KEPT_RECEIPTS_MOST)
				receipts.erase(receipts.begin());
			receipts.push_back(gettick());
			break;
		}
		case PAGE_FULL_HANDS:
			if (sd.spiritball > 0)
				pc_delspiritball(&sd, 1, 0);
			break;
		case PAGE_IN_THE_SHADE:
			if (page_shaded(sd)) {
				d.damage -= d.damage * PAGE_IN_THE_SHADE_TAKEN / 100;
				d.damage2 -= d.damage2 * PAGE_IN_THE_SHADE_TAKEN / 100;
			}
			break;
	}
}

/// The character swings or shoots without a skill. Called before the blow is worked out.
void page_swing(map_session_data &sd)
{
	switch (sd.bonus.page) {
		case PAGE_ONE_GOOD_ARROW:
			page_shot(sd.page);
			break;
		case PAGE_OFF_THE_LEAD:
			sd.page.last_attack = gettick();
			break;
		case PAGE_CAT_NAP:
			sd.page.still_since = gettick();
			break;
		case PAGE_BY_HAND:
			sd.page.by_hand = std::min(sd.page.by_hand + PAGE_BY_HAND_CAST, PAGE_BY_HAND_MOST);
			break;
	}
}

/// The character took a step.
void page_step(map_session_data &sd)
{
	sd.page.still_since = gettick();
}

/// Heals somebody near the target of a heal (Open House).
static int32 page_house_sub(block_list *bl, va_list ap)
{
	block_list *src = va_arg(ap, block_list *);
	const int32 target_id = va_arg(ap, int32), heal = va_arg(ap, int32);

	if (bl->id == target_id || status_isdead(*bl) || (bl != src && battle_check_target(src, bl, BCT_PARTY) <= 0))
		return 0;
	clif_skill_nodamage(src, *bl, AL_HEAL, heal);
	status_heal(bl, heal, 0, 0);
	return 1;
}

/// Saves a heal on somebody at full HP (Nothing Wasted).
void page_wasted(block_list &src, const block_list &target)
{
	if (page_has(&src, PAGE_NOTHING_WASTED) && status_get_hp(&target) == status_get_max_hp(&target)) {
		uint8 &saved = reinterpret_cast<map_session_data &>(src).page.saved_heals;

		saved = static_cast<uint8>(std::min(saved + 1, PAGE_NOTHING_WASTED_MOST));
	}
}

/// Heal or Highness Heal is about to heal somebody.
void page_healed(block_list &src, block_list &target, int32 heal)
{
	map_session_data *sd = BL_CAST(BL_PC, &src);

	if (sd == nullptr || heal < 1)
		return;
	if (sd->bonus.page == PAGE_OPEN_HOUSE)
		map_foreachinallrange(page_house_sub, &target, PAGE_OPEN_HOUSE_CELLS, BL_PC, &src, target.id,
			heal * PAGE_OPEN_HOUSE_SHARE / 100);
	page_wasted(src, target);
}

/// One of an Inquisitor's Third skills uses up the brand on somebody, or leaves it on a while longer (No Erasing).
void page_brand(block_list &src, block_list &target, uint16 skill_lv)
{
	if (page_has(&src, PAGE_NO_ERASING) && page_any(&target, { SC_SECOND_BRAND }))
		sc_start(&src, &target, SC_SECOND_BRAND, 100, skill_lv, PAGE_NO_ERASING_MS);
	else
		status_change_end(&target, SC_SECOND_BRAND);
}

/// The keystone changed: ends what only the last one allowed.
void page_changed(map_session_data &sd)
{
	sd.page.rates.clear();
	if (sd.bonus.page != PAGE_BOTH_SIDES && sd.sc.hasSCE(SC_GUARD_STANCE) && sd.sc.hasSCE(SC_ATTACK_STANCE))
		status_change_end(&sd, SC_GUARD_STANCE);
	status_change_end(&sd, SC_INTENSIVE_AIM);
	status_change_end(&sd, SC_INTENSIVE_AIM_COUNT);
	page_end_mirage(sd);
	// Adding none takes away what's over the new keystone's most.
	if (sd.servantball != 0)
		pc_addservantball(sd, 0);
	if (sd.abyssball != 0)
		pc_addabyssball(sd, 0);
	if (sd.ed != nullptr && sd.bonus.page == PAGE_SAME_DIFFERENCE)
		elemental_unlocktarget(sd.ed);
}

/// Gives a spent abyss sphere back (Loose Change).
static TIMER_FUNC(page_sphere_timer)
{
	map_session_data *sd = map_id2sd(id);

	if (sd != nullptr && sd->bonus.page == PAGE_LOOSE_CHANGE && sd->sc.hasSCE(SC_ABYSSFORCEWEAPON))
		pc_addabyssball(*sd, 1);
	return 0;
}

/// The character used up an abyss sphere.
void page_sphere_spent(map_session_data &sd)
{
	if (sd.bonus.page == PAGE_LOOSE_CHANGE)
		add_timer(gettick() + PAGE_LOOSE_CHANGE_MS, page_sphere_timer, sd.id, 0);
}

/// One more kill for Frenzy, Quickening or Bloodied.
static void page_stack(map_session_data &sd, e_page_rune rune)
{
	const int32 i = rune - RUNE_FRENZY;

	sd.page.stacks[i] = static_cast<uint8>(std::min(page_stacks(sd, rune) + 1, RUNE_STACK_MOST));
	sd.page.stacked_until[i] = gettick() + RUNE_STACK_MS;
}

/// What a deed does to each enemy around it.
static int32 page_deed_sub(block_list *bl, va_list ap)
{
	map_session_data *sd = va_arg(ap, map_session_data *);
	const s_page_state::s_deed &deed = *va_arg(ap, const s_page_state::s_deed *);
	const bool boss = status_get_class_(bl) == CLASS_BOSS;

	if (status_isdead(*bl) || battle_check_target(sd, bl, BCT_ENEMY) <= 0)
		return 0;
	switch (deed.rune) {
		case RUNE_WORD_GETS_AROUND:
		case RUNE_ANVIL: {
			const int64 share = deed.rune == RUNE_ANVIL ? RUNE_ANVIL_HP : RUNE_WORD_GETS_AROUND_HP;
			const int64 damage = std::max<int64>(status_get_max_hp(bl) * (boss ? RUNE_BOSS_HP : share) / 100, 1);

			clif_damage(*sd, *bl, gettick(), 0, 0, damage, 1, DMG_NORMAL, 0, false);
			sd->page.blow = {};	// what a rune kills doesn't count for the others
			battle_fix_damage(sd, bl, damage, 1, 0);
			break;
		}
		case RUNE_BRISINGAMEN:
			if (!boss && unit_movepos(bl, sd->x, sd->y, 0, true))
				clif_blown(bl);
			break;
		case RUNE_BOUND:
			if (!boss)
				sc_start(sd, bl, SC_STOP, 100, 1, RUNE_BOUND_MS);
			break;
		default:
			return 0;
	}
	return 1;
}

/// Does what the character's runes put off until the deaths that set them off were over.
static TIMER_FUNC(page_deed_timer)
{
	map_session_data *sd = map_id2sd(id);

	if (sd == nullptr || sd->page.deed_timer != tid)
		return 0;

	const std::vector<s_page_state::s_deed> deeds = std::exchange(sd->page.deeds, {});

	sd->page.deed_timer = INVALID_TIMER;
	for (const s_page_state::s_deed &deed : deeds) {
		if (deed.m != sd->m || status_isdead(*sd))
			continue;
		if (deed.rune == RUNE_BRISINGAMEN) {
			map_foreachinallrange(page_deed_sub, sd, RUNE_BRISINGAMEN_CELLS, BL_MOB, sd, &deed);
			continue;
		}

		const int32 cells = deed.rune == RUNE_ANVIL ? RUNE_ANVIL_CELLS : deed.rune == RUNE_BOUND ? RUNE_BOUND_CELLS
			: RUNE_WORD_GETS_AROUND_CELLS;

		map_forcountinarea(page_deed_sub, deed.m, deed.x - cells, deed.y - cells, deed.x + cells, deed.y + cells,
			deed.rune == RUNE_WORD_GETS_AROUND ? 1 : 0, BL_MOB, sd, &deed);
	}
	return 0;
}

/// Puts what a rune does off until the death it comes from is over.
static void page_put_off(map_session_data &sd, const block_list &target, e_page_rune rune)
{
	sd.page.deeds.push_back({ rune, target.m, target.x, target.y });
	if (sd.page.deed_timer == INVALID_TIMER)
		sd.page.deed_timer = add_timer(gettick() + 1, page_deed_timer, sd.id, 0);
}

/// What the runes do about a kill by the blow that <skill_id> just struck.
static void page_kill_runes(map_session_data &sd, const block_list &target, uint16 skill_id)
{
	s_page_state &state = sd.page;
	const bool magic = (state.blow.flag & BF_MAGIC) != 0, weapon = (state.blow.flag & BF_WEAPON) != 0;
	const bool area = page_area(skill_id);

	if (page_rune(sd, RUNE_FEAST) && magic)
		status_percent_heal(&sd, RUNE_FEAST_HEAL, 0);
	if (page_rune(sd, RUNE_FRENZY) && weapon)
		page_stack(sd, RUNE_FRENZY);
	if (page_rune(sd, RUNE_QUICKENING) && magic)
		page_stack(sd, RUNE_QUICKENING);
	if (page_rune(sd, RUNE_BLOODIED) && state.blow.critical)
		page_stack(sd, RUNE_BLOODIED);
	if (page_rune(sd, RUNE_WORD_GETS_AROUND) && skill_id != 0 && !area)
		page_put_off(sd, target, RUNE_WORD_GETS_AROUND);
	if (page_rune(sd, RUNE_ANVIL) && weapon && (state.blow.flag & BF_SHORT) && ++state.anvil_kills >= RUNE_ANVIL_KILLS) {
		state.anvil_kills = 0;
		page_put_off(sd, target, RUNE_ANVIL);
	}
	if (page_rune(sd, RUNE_BRISINGAMEN) && area && ++state.brisingamen_kills >= RUNE_BRISINGAMEN_KILLS) {
		state.brisingamen_kills = 0;
		page_put_off(sd, target, RUNE_BRISINGAMEN);
	}
	if (page_rune(sd, RUNE_BOUND) && weapon && (state.blow.flag & BF_LONG) && rnd_chance(RUNE_BOUND_CHANCE, 100))
		page_put_off(sd, target, RUNE_BOUND);
}

/// The character killed somebody, whose statuses are still there.
void page_kill(map_session_data &sd, block_list &target, uint16 skill_id)
{
	if (sd.bonus.page_runes != 0)
		page_kill_runes(sd, target, skill_id);
	switch (sd.bonus.page) {
		case PAGE_NOBODY_SAW:
			sd.page.unseen_until = gettick() + PAGE_NOBODY_SAW_MS;
			sc_start(&sd, &sd, SC_CLOAKINGEXCEED, 100, 1, PAGE_NOBODY_SAW_MS);
			break;
		case PAGE_SPARE_SOULS:
			pc_addsoulball(sd, 1);
			break;
		case PAGE_BAD_DREAMS:
			if (page_any(&target, { SC_NIGHTMARE }))
				map_foreachinallrange([](block_list *bl, va_list ap) -> int32 {
					block_list *src = va_arg(ap, block_list *);

					if (bl->id == va_arg(ap, int32) || status_isdead(*bl)
						|| battle_check_target(src, bl, BCT_ENEMY) <= 0)
						return 0;
					return sc_start(src, bl, SC_NIGHTMARE, 100, 1, skill_get_time2(SS_KAGEGARI, 1));
				}, &target, PAGE_BAD_DREAMS_CELLS, BL_CHAR, &sd, target.id);
			break;
	}
}

/// What is left for the character of a blow that an ABR beside them shares (Take the Hit).
int64 page_shared(map_session_data &sd, int64 damage)
{
	mob_data *abr = nullptr;

	if (sd.bonus.page != PAGE_TAKE_THE_HIT || damage < 2)
		return damage;
	map_foreachinallrange([](block_list *bl, va_list ap) -> int32 {
		mob_data *md = reinterpret_cast<mob_data *>(bl);

		if (md->master_id != va_arg(ap, int32) || md->mob_id < MOBID_ABR_BATTLE_WARIOR || md->mob_id > MOBID_ABR_INFINITY
			|| status_isdead(*bl))
			return 0;
		*va_arg(ap, mob_data **) = md;
		return 1;
	}, &sd, PAGE_TAKE_THE_HIT_CELLS, BL_MOB, sd.id, &abr);
	if (abr == nullptr)
		return damage;

	const int64 share = damage * PAGE_TAKE_THE_HIT_SHARE / 100;

	status_zap(abr, share, 0);
	return damage - share;
}

/// Saves the character from a hit that would kill them, once in a while (Guardian Angel). Returns whether it did.
bool page_saves(map_session_data &sd)
{
	if (sd.bonus.page != PAGE_GUARDIAN_ANGEL || pc_readreg2(&sd, "PageAngelReady") > time(nullptr))
		return false;
	pc_setreg2(&sd, "PageAngelReady", time(nullptr) + PAGE_GUARDIAN_ANGEL_SECONDS);
	status_set_hp(&sd, static_cast<uint32>(static_cast<int64>(sd.battle_status.max_hp) * PAGE_GUARDIAN_ANGEL_HP / 100),
		0);
	skill_blockpc_clear(sd);
	clif_specialeffect(&sd, EF_ANGEL2, AREA);
	return true;
}

/// Sends the character's hawk or warg at whoever stands nearest (Off the Lead).
static void page_hunt(map_session_data &sd, t_tick tick)
{
	const uint16 hawk = pc_isfalcon(&sd) ? pc_checkskill(&sd, WH_HAWKRUSH) : 0;
	const uint16 warg = pc_iswug(&sd) ? pc_checkskill(&sd, RA_WUGSTRIKE) : 0;
	block_list *prey = nullptr;
	int32 cells = PAGE_OFF_THE_LEAD_CELLS + 1;

	if (hawk == 0 && warg == 0)
		return;
	map_foreachinallrange([](block_list *bl, va_list ap) -> int32 {
		map_session_data *sd = va_arg(ap, map_session_data *);
		block_list **prey = va_arg(ap, block_list **);
		int32 *cells = va_arg(ap, int32 *);
		const int32 away = distance_bl(sd, bl);

		if (away >= *cells || status_isdead(*bl) || battle_check_target(sd, bl, BCT_ENEMY) <= 0
			|| !path_search_long(nullptr, sd->m, sd->x, sd->y, bl->x, bl->y, CELL_CHKWALL))
			return 0;
		*prey = bl;
		*cells = away;
		return 1;
	}, &sd, PAGE_OFF_THE_LEAD_CELLS, BL_CHAR, &sd, &prey, &cells);
	if (prey == nullptr)
		return;

	const int32 prey_id = prey->id;

	sd.page.hunting = true;
	if (hawk > 0)
		skill_castend_damage_id(&sd, prey, WH_HAWKRUSH, hawk, tick, 0);
	if (warg > 0 && (prey = map_id2bl(prey_id)) != nullptr && !status_isdead(*prey))
		skill_castend_damage_id(&sd, prey, RA_WUGSTRIKE, warg, tick, 0);
	sd.page.hunting = false;
}

/// What pages do by themselves, every second.
static TIMER_FUNC(page_second)
{
	map_foreachpc([](map_session_data *sd, va_list ap) -> int32 {
		const t_tick tick = va_arg(ap, t_tick);
		s_page_state &state = sd->page;

		if (sd->prev == nullptr || status_isdead(*sd))
			return 0;
		if (sd->bonus.page == PAGE_OFF_THE_LEAD && state.last_attack != 0
			&& DIFF_TICK(tick, state.last_attack) < PAGE_OFF_THE_LEAD_MS
			&& tick / 1000 % PAGE_OFF_THE_LEAD_SECONDS == 0)
			page_hunt(*sd, tick);
		else if (sd->bonus.page == PAGE_CAT_NAP && state.still_since != 0
			&& DIFF_TICK(tick, state.still_since) >= PAGE_CAT_NAP_MS)
			status_percent_heal(sd, PAGE_CAT_NAP_HEAL, PAGE_CAT_NAP_HEAL);
		return 1;
	}, tick);
	return 0;
}

void do_init_page()
{
	add_timer_func_list(page_sphere_timer, "page_sphere_timer");
	add_timer_func_list(page_second, "page_second");
	add_timer_func_list(page_deed_timer, "page_deed_timer");
	add_timer_interval(gettick() + 1000, page_second, 0, 0, 1000);
}
