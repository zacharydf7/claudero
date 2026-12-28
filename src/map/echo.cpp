// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "echo.hpp"

#include <algorithm>
#include <cstdlib>
#include <deque>
#include <utility>
#include <vector>

#include <common/random.hpp>

#include "battle.hpp"
#include "clif.hpp"
#include "map.hpp"
#include "mob.hpp"
#include "pc.hpp"
#include "status.hpp"

/// What one target took on one spot
struct s_blow {
	int32 target_id;
	int16 x, y;
	int64 damage;
};

/// One attacker's blows that come back together
struct s_echo {
	int32 src_id;
	bool of_monster; ///< Whether it's players it hits: a monster's blows come back even if it's dead by then
	int16 m;
	t_tick due;
	uint16 skill_id;
	int32 rate; ///< The percent of them that comes back, and 0 for an unlucky SC_CAMP_PUDDING's
	std::vector<s_blow> blows;
};

/// Every echo on its way, the next one first: they all take as long
static std::deque<s_echo> echoes;
static bool landing = false;

static TIMER_FUNC(echo_timer);

/// Whether an echo is landing right now, which neither echoes nor piles up on a stopped unit (stopped.hpp).
bool echo_is_landing()
{
	return landing;
}

/**
 * Remembers a blow for its echo, if its map has them or its attacker is lucky (SC_CAMP_PUDDING, val1 percent of the
 * time). The luck is for all the blows that come back together, or a crowd would get a chance for everyone in it.
 * @param damage: What it does, before anything it can't do to a target with less HP. What a monster shrugs off
 *   (UMOB_DAMAGETAKEN) goes back on, and echo_land takes it off again where not everything echoes.
 */
void echo_blow(block_list &src, const block_list &target, int64 damage, uint16 skill_id)
{
	const int32 here = map_getmapflag(target.m, MF_ECHO);
	const status_change *sc = status_get_sc(&target), *eaten = target.type == BL_MOB ? status_get_sc(&src) : nullptr;
	const status_change_entry *pudding = eaten != nullptr ? eaten->getSCE(SC_CAMP_PUDDING) : nullptr;

	// What hits a stopped unit lands later as its pile (stopped.hpp), and that echoes.
	if ((here <= 0 && pudding == nullptr) || landing || damage <= 0 || (sc != nullptr && sc->hasSCE(SC_STOPPED)))
		return;

	const t_tick due = gettick() + ECHO_AFTER;
	auto echo = std::find_if(echoes.rbegin(), echoes.rend(), [&](const s_echo &e) {
		return DIFF_TICK(due, e.due) > ECHO_TOGETHER || (e.src_id == src.id && e.m == target.m);
	});

	if (echo == echoes.rend() || DIFF_TICK(due, echo->due) > ECHO_TOGETHER) {
		const int32 rate = here + (pudding != nullptr && rnd_chance(pudding->val1, 100) ? 100 : 0);

		echoes.push_back({ src.id, battle_get_master(&src)->type == BL_MOB, target.m, due, skill_id, rate, {} });
		echo = echoes.rbegin();
		add_timer(due, echo_timer, 0, 0);
	}
	if (echo->rate <= 0)
		return;

	// Where everything echoes, a monster that takes more than it should keeps taking more.
	if (const mob_data *md = BL_CAST(BL_MOB, &target); md != nullptr && md->damagetaken > 0
		&& (here <= 0 || md->damagetaken < 100))
		damage = damage * 100 / md->damagetaken;

	auto blow = std::find_if(echo->blows.begin(), echo->blows.end(), [&target](const s_blow &b) {
		return b.target_id == target.id && b.x == target.x && b.y == target.y;
	});

	if (blow == echo->blows.end())
		blow = echo->blows.insert(blow, { target.id, target.x, target.y, 0 });
	blow->damage += damage * echo->rate / 100;
}

/// Finds who stands where an echo lands.
static int32 echo_find_sub(block_list *bl, va_list ap)
{
	block_list *src = va_arg(ap, block_list *);
	std::vector<int32> *found = va_arg(ap, std::vector<int32> *);
	const map_session_data *sd = BL_CAST(BL_PC, bl);

	if (status_isdead(*bl) || (sd != nullptr && sd->invincible_timer != INVALID_TIMER)
		|| (src != nullptr && battle_check_target(src, bl, BCT_ENEMY) <= 0)
		|| std::find(found->begin(), found->end(), bl->id) != found->end())
		return 0;
	found->push_back(bl->id);
	return 1;
}

static void echo_land(const s_echo &echo, t_tick tick)
{
	const auto attacker = [&echo]() {
		block_list *src = map_id2bl(echo.src_id);

		return src != nullptr && src->m == echo.m ? src : nullptr;
	};
	std::vector<int32> found;

	if (attacker() == nullptr && !echo.of_monster)
		return;
	for (const s_blow &b : echo.blows)
		map_foreachinallarea(echo_find_sub, echo.m, b.x - ECHO_REACH, b.y - ECHO_REACH, b.x + ECHO_REACH, b.y + ECHO_REACH,
			echo.of_monster ? BL_PC | BL_HOM | BL_MER | BL_ELEM : BL_MOB, attacker(), &found);
	for (const int32 id : found) {
		block_list *bl = map_id2bl(id);

		if (bl == nullptr || bl->prev == nullptr || status_isdead(*bl))
			continue;

		int64 damage = 0;

		for (const s_blow &b : echo.blows) {
			if (std::abs(b.x - bl->x) <= ECHO_REACH && std::abs(b.y - bl->y) <= ECHO_REACH)
				damage = std::max(damage, b.damage);
		}
		if (damage <= 0)
			continue;

		mob_data *md = BL_CAST(BL_MOB, bl);

		if (md != nullptr) {
			if (map_getmapflag(echo.m, MF_ECHO) <= 0)
				damage = std::max<int64>(damage * md->damagetaken / 100, 1);
			md->echo_landing = true;
		}
		clif_specialeffect(bl, EF_HIT2, AREA);
		clif_damage(*bl, *bl, tick, 0, 0, damage, 1, DMG_ENDURE, 0, false);
		battle_fix_damage(attacker(), bl, damage, 1, echo.skill_id);
		if (md != nullptr && map_id2bl(id) == bl)
			md->echo_landing = false;
	}
}

static TIMER_FUNC(echo_timer)
{
	while (!echoes.empty() && DIFF_TICK(echoes.front().due, tick) <= 0) {
		const s_echo echo = std::move(echoes.front());

		echoes.pop_front();
		landing = true;
		echo_land(echo, tick);
		landing = false;
	}
	return 0;
}

void do_init_echo()
{
	add_timer_func_list(echo_timer, "echo_timer");
}
