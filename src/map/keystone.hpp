// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#ifndef KEYSTONE_HPP
#define KEYSTONE_HPP

#include <array>
#include <vector>

#include <common/cbasetypes.hpp>
#include <common/timer.hpp>

class map_session_data;
class mob_data;
struct block_list;
struct Damage;

/// Ascendancy keystones (npc/custom/paragon.txt): bKeystone,<n> gives a character rule n. Each path has six, in the
/// board's order: two to choose from at 10, 20 and 35 points.
enum e_keystone : uint8 {
	KEY_OPENING_BLOW = 0, KEY_FOLLOW_THROUGH, KEY_SINGLE_COMBAT, KEY_INTO_THE_THICK, KEY_CULL, KEY_SETTLED_SCORE,
	KEY_UNBROKEN_THREAD, KEY_OVERCHANNEL, KEY_RECLAIMED_BREATH, KEY_LONG_FUSE, KEY_PURE_FORCE, KEY_SOFT_SPOT,
	KEY_CLEAN_SHOT, KEY_FAR_SIGHT, KEY_SECOND_GLANCE, KEY_CALLED_SHOT, KEY_SURE_HAND, KEY_LOADED_DICE,
	KEY_UNFLINCHING, KEY_CLEAR_HEAD, KEY_TOO_MANY_HANDS, KEY_HELD_SHIELD, KEY_SLOW_TO_BLEED, KEY_WEIGHT_OF_IRON,
	KEY_WALKING_REST, KEY_BLOOD_FOR_BREATH, KEY_CHANGE_OF_HANDS, KEY_EARLY_BELL, KEY_FULL_VESSEL, KEY_EMPTY_VESSEL,
	KEY_MAX
};

/// Most of the numbers the keystones' texts give (paragon.txt), which deploy/test_paragon.py compares with the texts. The
/// fractions, such as a quarter or 1 in 5, are written where they're used.
constexpr int32 KEY_OPENING_BLOW_DAMAGE = 25;
constexpr int32 KEY_FOLLOW_THROUGH_CELLS = 3;
constexpr int32 KEY_SINGLE_COMBAT_DAMAGE = 10;
constexpr int32 KEY_INTO_THE_THICK_DAMAGE = 3;
constexpr int32 KEY_INTO_THE_THICK_MOST = 5;
constexpr int32 KEY_CULL_HP = 12;
constexpr int32 KEY_SETTLED_SCORE_DAMAGE = 15;
constexpr int32 KEY_SETTLED_SCORE_MS = 4000;
constexpr int32 KEY_UNBROKEN_THREAD_MS = 5000;
constexpr int32 KEY_LONG_FUSE_DAMAGE = 30;
constexpr int32 KEY_LONG_FUSE_MS = 3000;
constexpr int32 KEY_SOFT_SPOT_MS = 3000;
constexpr int32 KEY_CLEAN_SHOT_MOST = 3;
constexpr int32 KEY_FAR_SIGHT_DAMAGE = 2;
constexpr int32 KEY_FAR_SIGHT_CELLS = 5;
constexpr int32 KEY_FAR_SIGHT_MOST = 8;
constexpr int32 KEY_CALLED_SHOT_DAMAGE = 30;
constexpr int32 KEY_CALLED_SHOT_MS = 8000;
constexpr int32 KEY_TOO_MANY_HANDS_FOES = 3;
constexpr int32 KEY_HELD_SHIELD_MS = 6000;
constexpr int32 KEY_SLOW_TO_BLEED_SECONDS = 4;
constexpr int32 KEY_WALKING_REST_CELLS = 5;
constexpr int32 KEY_CHANGE_OF_HANDS_DELAY = 15;
constexpr int32 KEY_EARLY_BELL_MS = 5000;
constexpr int32 KEY_FULL_VESSEL_DAMAGE = 8;
constexpr int32 KEY_FULL_VESSEL_SP = 80;
constexpr int32 KEY_EMPTY_VESSEL_DELAY = 15;
constexpr int32 KEY_EMPTY_VESSEL_SP = 30;

/// What a character's keystones have to remember between blows, casts and steps.
struct s_keystone_state {
	/// The rest of a killing blow, and where it was struck (Follow-Through).
	struct s_leftover {
		int16 m, x, y;
		int64 damage;
	};

	std::vector<s_leftover> leftovers;
	int32 leftover_timer = INVALID_TIMER;
	bool following = false; // a leftover is being dealt, which leaves none of its own
	int32 settled_id = 0; // whoever struck last (Settled Score)
	t_tick settled_until = 0;
	t_tick thread_until = 0; // until when the next cast is instant (Unbroken Thread)
	int32 spell_sp = 0; // what the last attack spell cost, until a kill gives half of it back (Reclaimed Breath)
	t_tick cast_start = 0;
	t_tick spell_end = 0; // when the last attack spell was cast (Long Fuse)
	bool fuse_lit = false;
	t_tick soft_spot_ready = 0;
	t_tick clean_shot_until = 0; // the end of the second in which clean_shots counts
	uint8 clean_shots = 0;
	bool second_glance = false; // the last attack missed
	t_tick called_shot_ready = 0;
	t_tick struck_tick = 0; // when a blow last did damage (Held Shield)
	std::array<int64, KEY_SLOW_TO_BLEED_SECONDS> bleed = {}; // the damage still to come, a second each (Slow to Bleed)
	int32 bleed_timer = INVALID_TIMER;
	uint8 steps = 0; // Walking Rest
	uint16 last_skill = 0; // Change of Hands
};

bool keystone_has(const map_session_data &sd, e_keystone key);

void keystone_strike(map_session_data &sd, block_list &target, Damage &d, int32 attack_type, int32 element);
void keystone_struck(map_session_data &sd, const block_list &src, Damage &d);
int64 keystone_bleed(map_session_data &sd, int64 damage);
void keystone_kill(map_session_data &sd, const block_list &target, uint16 skill_id, int64 overkill);
bool keystone_culls(const map_session_data &sd, const mob_data &md, int64 hp);
bool keystone_sure_critical(const map_session_data &sd);

bool keystone_instant(const map_session_data &sd);
void keystone_interrupted(map_session_data &sd);
int32 keystone_blood(const map_session_data &sd, int32 sp);
void keystone_paid(map_session_data &sd, uint16 skill_id, int32 sp);
void keystone_cast(map_session_data &sd, uint16 skill_id, uint16 skill_lv);
int32 keystone_delayrate(const map_session_data &sd, uint16 skill_id);

void keystone_step(map_session_data &sd);

void do_init_keystone();

#endif /* KEYSTONE_HPP */
