// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#ifndef AGE_HPP
#define AGE_HPP

#include <common/cbasetypes.hpp>
#include <common/timer.hpp>

struct block_list;
struct mob_data;

/// The Backwater's two waters, on maps with MF_AGING. A monster that wades in the gold (CELL_GOLD) turns into what it
/// grows into (GrowsInto in mob_db.yml), with all its HP back. In the silver (CELL_SILVER) it turns back into what it
/// grew from, as hurt as it was. One that has no other age gets bigger and tougher, or smaller and weaker, and pays by
/// it. Whatever changes stands still for a moment (SC_STOPPED). For a player, gold costs HP and gives SP back, and
/// silver does the reverse. Somebody with SC_CAMP_CHEESE ages some of what they hit on any
/// map, but not elites or what a script gave its own stats.

/// Values of MF_AGING
enum e_aging : int32 {
	AGING_POOLS = 1, ///< The waters stay where they are
	AGING_FLOOD, ///< The gold is over everything but the silver
};

/// How long a monster has to wade before it changes, and how long it stands still when it does
constexpr t_tick AGE_AFTER = 4000;
constexpr t_tick AGE_PAUSE = 2000;
/// The percent of their HP and SP players in a water get and lose every second. Gold never takes the last AGE_LEAST_HP.
constexpr int32 AGE_GIVES = 3;
constexpr int32 AGE_TAKES = 2;
constexpr int32 AGE_LEAST_HP = 10;

/// What a monster without other ages has and pays when it's young or old, in percent of what it does otherwise
struct s_age_rate {
	int32 hp, atk, exp, drop;
};
constexpr s_age_rate AGE_YOUNG = { 40, 80, 30, 50 };
constexpr s_age_rate AGE_OLD = { 250, 125, 320, 200 };

void age_cheese(const block_list &src, mob_data &md);

void do_init_age();

#endif /* AGE_HPP */
