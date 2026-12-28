// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "keystone.hpp"

#include <algorithm>
#include <utility>

#include <common/random.hpp>

#include "battle.hpp"
#include "clif.hpp"
#include "map.hpp"
#include "mob.hpp"
#include "path.hpp"
#include "pc.hpp"
#include "skill.hpp"
#include "status.hpp"
#include "unit.hpp"

static TIMER_FUNC(keystone_bleed_timer);
static TIMER_FUNC(keystone_leftover_timer);

bool keystone_has(const map_session_data &sd, e_keystone key)
{
	return (sd.bonus.keystones & (1u << key)) != 0;
}

/// Whether the skill is a spell that does damage.
static bool keystone_is_attack_spell(uint16 skill_id)
{
	return skill_id != 0 && skill_get_type(skill_id) == BF_MAGIC && !skill_get_nk(skill_id, NK_NODAMAGE);
}

/// Gives back a hundredth of the character's SP.
static void keystone_breathe(map_session_data &sd)
{
	status_heal(&sd, 0, std::max<int64>(sd.battle_status.max_sp / 100, 1), 0);
}

/// Whether the next weapon attack is a critical hit whatever its chance.
bool keystone_sure_critical(const map_session_data &sd)
{
	return (keystone_has(sd, KEY_SECOND_GLANCE) && sd.keystone.second_glance)
		|| (keystone_has(sd, KEY_CALLED_SHOT) && DIFF_TICK(gettick(), sd.keystone.called_shot_ready) >= 0);
}

/// What the character's keystones do to a blow it strikes, and what the blow does for them.
void keystone_strike(map_session_data &sd, block_list &target, Damage &d, int32 attack_type, int32 element)
{
	s_keystone_state &state = sd.keystone;

	if (attack_type == BF_WEAPON)
		state.second_glance = d.dmg_lv == ATK_FLEE;
	if (d.damage + d.damage2 < 1)
		return;

	const t_tick tick = gettick();
	const int32 fighting = unit_counttargeted(&sd);
	int32 rate = 0;

	// What has hit a stopped monster is in its pile (stopped.hpp), and hasn't lowered its HP yet.
	if (keystone_has(sd, KEY_OPENING_BLOW) && target.type == BL_MOB
		&& status_get_hp(&target) == status_get_max_hp(&target) && unit_bl2ud(&target)->pile.empty())
		rate += KEY_OPENING_BLOW_DAMAGE;
	if (keystone_has(sd, KEY_SINGLE_COMBAT) && fighting <= 1)
		rate += KEY_SINGLE_COMBAT_DAMAGE;
	if (keystone_has(sd, KEY_INTO_THE_THICK))
		rate += KEY_INTO_THE_THICK_DAMAGE * std::min(fighting, KEY_INTO_THE_THICK_MOST);
	if (keystone_has(sd, KEY_SETTLED_SCORE) && state.settled_id == target.id && DIFF_TICK(state.settled_until, tick) > 0)
		rate += KEY_SETTLED_SCORE_DAMAGE;
	if (keystone_has(sd, KEY_FAR_SIGHT))
		rate += std::clamp(KEY_FAR_SIGHT_DAMAGE * (static_cast<int32>(distance_bl(&sd, &target)) - KEY_FAR_SIGHT_CELLS), 0,
			KEY_FAR_SIGHT_MOST);
	if (keystone_has(sd, KEY_FULL_VESSEL) && sd.battle_status.sp > sd.battle_status.max_sp / 100. * KEY_FULL_VESSEL_SP)
		rate += KEY_FULL_VESSEL_DAMAGE;
	if (keystone_has(sd, KEY_LONG_FUSE) && attack_type == BF_MAGIC && state.fuse_lit)
		rate += KEY_LONG_FUSE_DAMAGE;

	if (d.type == DMG_CRITICAL || d.type == DMG_MULTI_HIT_CRITICAL) {
		if (keystone_has(sd, KEY_CALLED_SHOT) && DIFF_TICK(tick, state.called_shot_ready) >= 0) {
			state.called_shot_ready = tick + KEY_CALLED_SHOT_MS;
			rate += KEY_CALLED_SHOT_DAMAGE;
		}
		if (keystone_has(sd, KEY_CLEAN_SHOT)) {
			if (DIFF_TICK(tick, state.clean_shot_until) >= 0) {
				state.clean_shot_until = tick + 1000;
				state.clean_shots = 0;
			}
			if (state.clean_shots < KEY_CLEAN_SHOT_MOST) {
				state.clean_shots++;
				keystone_breathe(sd);
			}
		}
	}

	d.damage += d.damage * rate / 100;
	d.damage2 += d.damage2 * rate / 100;

	if (keystone_has(sd, KEY_SOFT_SPOT) && attack_type == BF_MAGIC && DIFF_TICK(tick, state.soft_spot_ready) >= 0) {
		const status_data &tstatus = *status_get_status_data(target);

		if (elemental_attribute_db.getAttribute(tstatus.ele_lv, element, tstatus.def_ele) > 100) {
			state.soft_spot_ready = tick + KEY_SOFT_SPOT_MS;
			sd.ud.canact_tick = std::min(sd.ud.canact_tick, tick);
		}
	}
}

/// What the character's keystones do to a blow that strikes it.
void keystone_struck(map_session_data &sd, const block_list &src, Damage &d)
{
	if (d.damage + d.damage2 < 1)
		return;

	s_keystone_state &state = sd.keystone;
	const t_tick tick = gettick();
	const bool held = keystone_has(sd, KEY_HELD_SHIELD) && DIFF_TICK(tick, state.struck_tick) >= KEY_HELD_SHIELD_MS;

	state.struck_tick = tick;
	state.settled_id = src.id;
	state.settled_until = tick + KEY_SETTLED_SCORE_MS;

	if (held) {
		d.damage = d.damage2 = 0;
		d.dmg_lv = ATK_BLOCK;
		d.dmotion = 0;
		clif_specialeffect(&sd, EF_GUARD, AREA);
		return;
	}
	if (keystone_has(sd, KEY_TOO_MANY_HANDS) && unit_counttargeted(&sd) > KEY_TOO_MANY_HANDS_FOES) {
		d.damage -= d.damage / 4;
		d.damage2 -= d.damage2 / 4;
	}
}

/// Puts off half of the damage about to land on the character, in equal shares a second apart (Slow to Bleed). Returns
/// what lands now.
int64 keystone_bleed(map_session_data &sd, int64 damage)
{
	if (damage < 1 || !keystone_has(sd, KEY_SLOW_TO_BLEED))
		return damage;

	s_keystone_state &state = sd.keystone;
	const int64 later = damage / 2;

	for (int64 &second : state.bleed)
		second += later / KEY_SLOW_TO_BLEED_SECONDS;
	state.bleed[0] += later % KEY_SLOW_TO_BLEED_SECONDS;
	if (state.bleed_timer == INVALID_TIMER)
		state.bleed_timer = add_timer(gettick() + 1000, keystone_bleed_timer, sd.id, 0);
	return damage - later;
}

/// Takes a second's share of what Slow to Bleed put off. It can kill, but doesn't interrupt a cast. Death clears the
/// rest (pc_dead).
static TIMER_FUNC(keystone_bleed_timer)
{
	map_session_data *sd = map_id2sd(id);

	if (sd == nullptr || sd->keystone.bleed_timer != tid)
		return 0;

	auto &bleed = sd->keystone.bleed;
	const int64 now = bleed[0];

	std::rotate(bleed.begin(), bleed.begin() + 1, bleed.end());
	bleed.back() = 0;
	sd->keystone.bleed_timer = INVALID_TIMER;
	if (bleed[0] > 0)
		sd->keystone.bleed_timer = add_timer(tick + 1000, keystone_bleed_timer, id, 0);
	status_zap(sd, now, 0);
	return 0;
}

/// Whether a blow of <hp> leaves the monster so low that it falls at once (Cull).
bool keystone_culls(const map_session_data &sd, const mob_data &md, int64 hp)
{
	if (!keystone_has(sd, KEY_CULL) || md.elite_mods != 0 || md.status.class_ == CLASS_BOSS
		|| status_has_mode(&md.status, MD_STATUSIMMUNE))
		return false;
	return hp > 0 && md.status.hp - hp < md.status.max_hp / 100. * KEY_CULL_HP;
}

/// What a kill does for the character's keystones. <overkill> is the damage the killing blow had left.
void keystone_kill(map_session_data &sd, const block_list &target, uint16 skill_id, int64 overkill)
{
	s_keystone_state &state = sd.keystone;

	if (keystone_has(sd, KEY_RECLAIMED_BREATH) && keystone_is_attack_spell(skill_id) && state.spell_sp > 0) {
		status_heal(&sd, 0, state.spell_sp / 2, 0);
		state.spell_sp = 0;
	}
	if (keystone_has(sd, KEY_FOLLOW_THROUGH) && overkill > 0 && !state.following) {
		state.leftovers.push_back({ target.m, target.x, target.y, overkill });
		// The dead monster is still on the map here, and other monsters may be dying of the same blow.
		if (state.leftover_timer == INVALID_TIMER)
			state.leftover_timer = add_timer(gettick() + 100, keystone_leftover_timer, sd.id, 0);
	}
}

/// Finds the monster nearest to a cell that a leftover can strike: not a boss, which would take what's left of every
/// monster around it, nor one that takes 1 damage from every hit. Parameters: the character, x, y, the nearest one yet,
/// how far it is.
static int32 keystone_nearest_sub(block_list *bl, va_list ap)
{
	map_session_data *sd = va_arg(ap, map_session_data *);
	const int32 x = va_arg(ap, int32);
	const int32 y = va_arg(ap, int32);
	block_list **nearest = va_arg(ap, block_list **);
	int32 *cells = va_arg(ap, int32 *);
	const int32 away = distance_xy(x, y, bl->x, bl->y);
	const mob_data &md = *reinterpret_cast<mob_data *>(bl);

	if (away >= *cells || status_isdead(*bl) || md.get_bosstype() != BOSSTYPE_NONE
		|| (md.status.mode & (MD_IGNOREMELEE | MD_IGNOREMAGIC | MD_IGNORERANGED | MD_IGNOREMISC)) != 0
		|| battle_check_target(sd, bl, BCT_ENEMY) <= 0)
		return 0;
	*nearest = bl;
	*cells = away;
	return 1;
}

/// Deals what killing blows had left to the nearest monster within a few cells of each kill (Follow-Through).
static TIMER_FUNC(keystone_leftover_timer)
{
	map_session_data *sd = map_id2sd(id);

	if (sd == nullptr || sd->keystone.leftover_timer != tid)
		return 0;

	std::vector<s_keystone_state::s_leftover> leftovers = std::exchange(sd->keystone.leftovers, {});

	sd->keystone.leftover_timer = INVALID_TIMER;
	if (status_isdead(*sd))
		return 0;
	sd->keystone.following = true;
	for (const s_keystone_state::s_leftover &left : leftovers) {
		block_list *nearest = nullptr;
		int32 cells = KEY_FOLLOW_THROUGH_CELLS + 1;

		if (left.m != sd->m)
			continue;
		map_foreachinallarea(keystone_nearest_sub, left.m, left.x - KEY_FOLLOW_THROUGH_CELLS, left.y - KEY_FOLLOW_THROUGH_CELLS,
			left.x + KEY_FOLLOW_THROUGH_CELLS, left.y + KEY_FOLLOW_THROUGH_CELLS, BL_MOB, sd, left.x, left.y, &nearest, &cells);
		if (nearest == nullptr)
			continue;

		// What the monster takes of a hit (UMOB_DAMAGETAKEN), which battle_fix_damage doesn't look at.
		const int64 damage = std::max<int64>(left.damage * reinterpret_cast<mob_data *>(nearest)->damagetaken / 100, 1);

		clif_damage(*sd, *nearest, tick, 0, 0, damage, 1, DMG_NORMAL, 0, false);
		battle_fix_damage(sd, nearest, damage, 1, 0);
	}
	sd->keystone.following = false;
	return 0;
}

/// Whether the next cast is instant, since a blow broke the last one (Unbroken Thread).
bool keystone_instant(const map_session_data &sd)
{
	return keystone_has(sd, KEY_UNBROKEN_THREAD) && DIFF_TICK(sd.keystone.thread_until, gettick()) > 0;
}

/// A blow broke the character's cast.
void keystone_interrupted(map_session_data &sd)
{
	sd.keystone.thread_until = gettick() + KEY_UNBROKEN_THREAD_MS;
}

/// The HP that pays for <sp> the character doesn't have (Blood for Breath): half the share of its Max HP that <sp> is of
/// its Max SP. 0 if the character has the SP, or not the keystone.
int32 keystone_blood(const map_session_data &sd, int32 sp)
{
	const status_data &status = sd.battle_status;

	if (sp < 1 || status.sp >= static_cast<uint32>(sp) || !keystone_has(sd, KEY_BLOOD_FOR_BREATH))
		return 0;
	return std::max(static_cast<int32>(static_cast<int64>(sp) * status.max_hp / status.max_sp / 2), 1);
}

/// The character paid <sp> for a skill.
void keystone_paid(map_session_data &sd, uint16 skill_id, int32 sp)
{
	if (keystone_is_attack_spell(skill_id))
		sd.keystone.spell_sp = sp;
}

/// The character finished casting a skill. Called once its SP and delay are settled and before it hits.
void keystone_cast(map_session_data &sd, uint16 skill_id, uint16 skill_lv)
{
	s_keystone_state &state = sd.keystone;

	state.last_skill = skill_id;
	if (skill_get_cast(skill_id, skill_lv) > 0 || skill_get_fixed_cast(skill_id, skill_lv) > 0)
		state.thread_until = 0;
	if (keystone_is_attack_spell(skill_id)) {
		state.fuse_lit = DIFF_TICK(state.cast_start, state.spell_end) >= KEY_LONG_FUSE_MS;
		state.spell_end = gettick();
	}
}

/// How much of a skill's after-cast delay the character's keystones leave, in percent.
int32 keystone_delayrate(const map_session_data &sd, uint16 skill_id)
{
	int32 rate = 100;

	if (keystone_has(sd, KEY_CHANGE_OF_HANDS) && skill_id != sd.keystone.last_skill)
		rate = rate * (100 - KEY_CHANGE_OF_HANDS_DELAY) / 100;
	if (keystone_has(sd, KEY_EMPTY_VESSEL) && sd.battle_status.sp < sd.battle_status.max_sp / 100. * KEY_EMPTY_VESSEL_SP)
		rate = rate * (100 - KEY_EMPTY_VESSEL_DELAY) / 100;
	return rate;
}

/// The character walked a cell.
void keystone_step(map_session_data &sd)
{
	if (!keystone_has(sd, KEY_WALKING_REST) || ++sd.keystone.steps < KEY_WALKING_REST_CELLS)
		return;
	sd.keystone.steps = 0;
	keystone_breathe(sd);
}

void do_init_keystone()
{
	add_timer_func_list(keystone_bleed_timer, "keystone_bleed_timer");
	add_timer_func_list(keystone_leftover_timer, "keystone_leftover_timer");
}
