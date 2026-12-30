// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#ifndef PAGE_HPP
#define PAGE_HPP

#include <array>
#include <unordered_map>
#include <utility>
#include <vector>

#include <common/cbasetypes.hpp>
#include <common/timer.hpp>

enum sc_type : int16;

class map_session_data;
struct block_list;
struct Damage;

/// A fourth class's own page (npc/custom/your_page.txt, #312): bPage,<n> gives a character rule n, one of the two made
/// for its class. In the order of the classes there, first and second.
enum e_page : uint8 {
	PAGE_NONE = 0,
	PAGE_SERVANTS_DAY_OUT, PAGE_LONG_END, // Dragon Knight
	PAGE_BOTH_SIDES, PAGE_KEPT_RECEIPTS, // Imperial Guard
	PAGE_WALK_AND_TALK, PAGE_SPENDING_SPREE, // Arch Mage
	PAGE_SAME_DIFFERENCE, PAGE_BY_HAND, // Elemental Master
	PAGE_ONE_GOOD_ARROW, PAGE_OFF_THE_LEAD, // Windhawk
	PAGE_OPEN_HOUSE, PAGE_NOTHING_WASTED, // Cardinal
	PAGE_NO_ERASING, PAGE_FULL_HANDS, // Inquisitor
	PAGE_HOT_SWAP, PAGE_TAKE_THE_HIT, // Meister
	PAGE_IN_THE_SHADE, PAGE_BAD_MIX, // Biolo
	PAGE_NOBODY_SAW, PAGE_COUNTING_CUTS, // Shadow Cross
	PAGE_LOOSE_CHANGE, PAGE_LOW_BLOW, // Abyss Chaser
	PAGE_ONE_MAN_BAND, PAGE_ON_THE_BEAT, // Troubadour
	PAGE_MEDLEY, PAGE_NEVER_TWICE, // Trouvere
	PAGE_LONG_SHADOW, PAGE_BAD_DREAMS, // Shinkiro
	PAGE_SMOKE, PAGE_SET_TABLE, // Shiranui
	PAGE_WALKING_SIGHTS, PAGE_SIX_IN_THE_CHAMBER, // Night Watch
	PAGE_MIDNIGHT_SUN, PAGE_FOLLOW_ME, // Sky Emperor
	PAGE_SHORT_WAY_ROUND, PAGE_SPARE_SOULS, // Soul Ascetic
	PAGE_MASTER_OF_NONE, PAGE_GUARDIAN_ANGEL, // Hyper Novice
	PAGE_THREES_COMPANY, PAGE_CAT_NAP, // Spirit Handler
	PAGE_MAX
};

/// The runes on a page: bPageRune,<n> gives a character rune n. They're the Labyrinth's Favors (labyrinth.txt) at about
/// half their strength, each for one kind of blow or skill. In the order of your_page.txt. The script does the last two.
enum e_page_rune : uint8 {
	RUNE_FEAST, RUNE_FRENZY, RUNE_QUICKENING, RUNE_BLOODIED, RUNE_WORD_GETS_AROUND, RUNE_ANVIL, RUNE_BRISINGAMEN,
	RUNE_BOUND, RUNE_ONE_HAND, RUNE_SOMETHING, RUNE_BOTH_CATS, RUNE_GOAT,
	RUNE_MAX
};

/// Most of the numbers the pages' texts give (your_page.txt), which deploy/test_your_page.py compares with the texts. The
/// rest are written where they're used.
constexpr int32 PAGE_SERVANTS_DAY_OUT_CHANCE = 15;
constexpr int32 PAGE_SERVANTS_DAY_OUT_MOST = 3;
constexpr int32 PAGE_LONG_END_CELLS = 3;
constexpr int32 PAGE_LONG_END_DAMAGE = 15;
constexpr int32 PAGE_LONG_END_FROM = 4;
constexpr int32 PAGE_KEPT_RECEIPTS_DAMAGE = 3;
constexpr int32 PAGE_KEPT_RECEIPTS_MS = 10000;
constexpr int32 PAGE_KEPT_RECEIPTS_MOST = 10;
constexpr int32 PAGE_WALK_AND_TALK_CAST = 30;
constexpr int32 PAGE_SPENDING_SPREE_AP = 10;
constexpr int32 PAGE_SPENDING_SPREE_DAMAGE = 50;
constexpr int32 PAGE_BY_HAND_CAST = 10;
constexpr int32 PAGE_BY_HAND_MOST = 50;
constexpr int32 PAGE_ONE_GOOD_ARROW_SHOTS = 5;
constexpr int32 PAGE_ONE_GOOD_ARROW_DAMAGE = 50;
constexpr int32 PAGE_OFF_THE_LEAD_SECONDS = 3;
constexpr int32 PAGE_OFF_THE_LEAD_MS = 10000;
constexpr int32 PAGE_OFF_THE_LEAD_CELLS = 9;
constexpr int32 PAGE_OFF_THE_LEAD_DAMAGE = 50;
constexpr int32 PAGE_OPEN_HOUSE_CELLS = 2;
constexpr int32 PAGE_OPEN_HOUSE_SHARE = 50;
constexpr int32 PAGE_NOTHING_WASTED_MOST = 3;
constexpr int32 PAGE_NOTHING_WASTED_DAMAGE = 15;
constexpr int32 PAGE_NO_ERASING_MS = 3000;
constexpr int32 PAGE_NO_ERASING_DAMAGE = 50;
constexpr int32 PAGE_TAKE_THE_HIT_CELLS = 2;
constexpr int32 PAGE_TAKE_THE_HIT_SHARE = 50;
constexpr int32 PAGE_IN_THE_SHADE_CELLS = 4;
constexpr int32 PAGE_IN_THE_SHADE_TAKEN = 15;
constexpr int32 PAGE_IN_THE_SHADE_DAMAGE = 10;
constexpr int32 PAGE_BAD_MIX_DAMAGE = 30;
constexpr int32 PAGE_BAD_MIX_SAME = 20;
constexpr int32 PAGE_NOBODY_SAW_MS = 2000;
constexpr int32 PAGE_NOBODY_SAW_DAMAGE = 30;
constexpr int32 PAGE_COUNTING_CUTS_DAMAGE = 3;
constexpr int32 PAGE_LOOSE_CHANGE_MOST = 3;
constexpr int32 PAGE_LOOSE_CHANGE_MS = 3000;
constexpr int32 PAGE_LOW_BLOW_DAMAGE = 4;
constexpr int32 PAGE_LOW_BLOW_MOST = 20;
constexpr int32 PAGE_ON_THE_BEAT_FROM_MS = 700;
constexpr int32 PAGE_ON_THE_BEAT_TO_MS = 1300;
constexpr int32 PAGE_ON_THE_BEAT_DAMAGE = 3;
constexpr int32 PAGE_ON_THE_BEAT_MOST = 5;
constexpr int32 PAGE_NEVER_TWICE_CELLS = 2;
constexpr int32 PAGE_NEVER_TWICE_DAMAGE = 20;
constexpr int32 PAGE_NEVER_TWICE_SAME = 5;
constexpr int32 PAGE_LONG_SHADOW_MS = 60000;
constexpr int32 PAGE_LONG_SHADOW_DAMAGE = 67;
constexpr int32 PAGE_BAD_DREAMS_CELLS = 3;
constexpr int32 PAGE_SMOKE_MS = 2000;
constexpr int32 PAGE_SMOKE_DAMAGE = 30;
constexpr int32 PAGE_SET_TABLE_MS = 15000;
constexpr int32 PAGE_WALKING_SIGHTS_MOST = 5;
constexpr int32 PAGE_SIX_IN_THE_CHAMBER_ROUNDS = 6;
constexpr int32 PAGE_SIX_IN_THE_CHAMBER_TIMES = 3;
constexpr int32 PAGE_SIX_IN_THE_CHAMBER_MS = 1000;
constexpr int32 PAGE_MASTER_OF_NONE_MS = 10000;
constexpr int32 PAGE_MASTER_OF_NONE_DAMAGE = 20;
constexpr int32 PAGE_GUARDIAN_ANGEL_SECONDS = 120;
constexpr int32 PAGE_GUARDIAN_ANGEL_HP = 50;
constexpr int32 PAGE_THREES_COMPANY_MS = 4000;
constexpr int32 PAGE_THREES_COMPANY_SAME = 25;
constexpr int32 PAGE_CAT_NAP_MS = 3000;
constexpr int32 PAGE_CAT_NAP_DAMAGE = 40;
constexpr int32 PAGE_CAT_NAP_HEAL = 3;

constexpr int32 RUNE_FEAST_HEAL = 1;
// Frenzy, Quickening and Bloodied each count the last kills of their kind, up to this
constexpr int32 RUNE_STACK_MOST = 10;
constexpr int32 RUNE_STACK_MS = 15000;
constexpr int32 RUNE_FRENZY_DAMAGE = 1;
constexpr int32 RUNE_QUICKENING_DELAY = 1;
constexpr int32 RUNE_BLOODIED_CRITICAL = 1;
constexpr int32 RUNE_WORD_GETS_AROUND_CELLS = 5;
constexpr int32 RUNE_WORD_GETS_AROUND_HP = 5;
constexpr int32 RUNE_ANVIL_KILLS = 10;
constexpr int32 RUNE_ANVIL_CELLS = 4;
constexpr int32 RUNE_ANVIL_HP = 5;
constexpr int32 RUNE_BRISINGAMEN_KILLS = 15;
constexpr int32 RUNE_BRISINGAMEN_CELLS = 5;
constexpr int32 RUNE_BOUND_CHANCE = 10;
constexpr int32 RUNE_BOUND_CELLS = 3;
constexpr int32 RUNE_BOUND_MS = 2000;
constexpr int32 RUNE_BOSS_HP = 1; // what a boss loses instead (Word Gets Around, The Anvil)
constexpr int32 RUNE_ONE_HAND_DAMAGE = 2;
constexpr int32 RUNE_SOMETHING_DAMAGE = 8;
constexpr int32 RUNE_SOMETHING_TAKEN = 5;
constexpr int32 RUNE_SOMETHING_COOLDOWN = 3000;

/// What a kill has to know about the blow it came from. Each blow takes it along, because others can be worked out before
/// it lands (delay_damage in battle.cpp).
struct s_page_blow {
	int32 flag = 0; ///< BF_SHORT, BF_WEAPON and the like
	bool critical = false;
};

/// What a character's page has to remember between blows, casts and steps
struct s_page_state {
	/// What a rune does where somebody died, once their death is over (Word Gets Around, The Anvil, Brisingamen, Bound).
	struct s_deed {
		e_page_rune rune;
		int16 m, x, y;
	};

	std::vector<s_deed> deeds;
	int32 deed_timer = INVALID_TIMER;
	std::array<uint8, 3> stacks = {}; // Frenzy, Quickening, Bloodied
	std::array<t_tick, 3> stacked_until = {};
	uint8 anvil_kills = 0, brisingamen_kills = 0;
	s_page_blow blow; // the one that's landing
	std::unordered_map<uint16, int32> rates; // what the last use of each skill deals more, in percent, for all its blows
	std::unordered_map<uint16, t_tick> used; // when each attack skill was last used (Master of None)
	std::vector<t_tick> receipts; // when the hits it still counts landed (Kept Receipts)
	t_tick servants_tick = 0; // the last use of a skill that could send one of them (Servants' Day Out)
	uint8 by_hand = 0; // what the next storm spell's cast loses, in percent (By Hand)
	uint8 shots = 0; // One Good Arrow
	t_tick last_attack = 0; // Off the Lead
	bool hunting = false; // whether the hawk or the warg strikes by itself right now
	std::pair<uint16, uint16> last_song, other_song; // the last song and its level, and the last different one (Medley)
	uint8 saved_heals = 0; // Nothing Wasted
	uint16 last_zone = 0; // the last Acidified Zone (Bad Mix)
	t_tick unseen_until = 0; // Nobody Saw
	t_tick smoke_until = 0; // Smoke
	t_tick last_cast = 0; // On the Beat
	uint8 beats = 0;
	int16 spot_m = -1, spot_x = 0, spot_y = 0; // where the last attack was made (Never Twice)
	uint8 rounds = 0; // Six in the Chamber
	uint8 last_creature = 0; // whose skill was used last, and when (Three's Company)
	t_tick creature_tick = 0;
	t_tick still_since = 0; // Cat Nap
	bool long_end = false; // whether the client has its longer ranges (The Long End)
	uint8 key = 0; // the keystone at the last look (page_changed)
};

bool page_has(const block_list *bl, e_page page);
bool page_attacks(uint16 skill_id);
uint8 page_lends(const map_session_data &sd, uint16 skill_id);
bool page_spirit(const block_list *bl, sc_type spirit);
bool page_sky(const block_list *bl);
bool page_talisman(const map_session_data *sd, uint16 skill_id);
bool page_mado(const map_session_data &sd, uint16 skill_id);
bool page_long_end(const map_session_data &sd);
int32 page_mirage(const block_list *bl);
void page_end_mirage(block_list &bl);

int32 page_cast_time(const block_list *bl, uint16 skill_id);
bool page_sends_servant(map_session_data &sd, t_tick tick);
void page_cast(map_session_data &sd, uint16 skill_id, uint16 skill_lv);
void page_autocast(block_list &src, uint16 skill_id);
void page_swing(map_session_data &sd);
void page_step(map_session_data &sd);
void page_changed(map_session_data &sd);
void page_wasted(block_list &src, const block_list &target);
void page_healed(block_list &src, block_list &target, int32 heal);
void page_brand(block_list &src, block_list &target, uint16 skill_lv);
void page_sphere_spent(map_session_data &sd);
void page_kill(map_session_data &sd, block_list &target, uint16 skill_id);
int32 page_stacks(const map_session_data &sd, e_page_rune rune);
int64 page_shared(map_session_data &sd, int64 damage);
bool page_saves(map_session_data &sd);
void page_strike(map_session_data &sd, const block_list &target, Damage &d, uint16 skill_id);
void page_struck(map_session_data &sd, Damage &d);

void do_init_page();

#endif /* PAGE_HPP */
