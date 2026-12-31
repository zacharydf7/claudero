// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "thread.hpp"

#include <algorithm>
#include <unordered_map>

#include "battle.hpp"
#include "clif.hpp"
#include "map.hpp"
#include "mob.hpp"
#include "pc.hpp"
#include "skill.hpp"
#include "status.hpp"

/// How often loose ends tie what's close and threads come undone, in milliseconds
constexpr int32 THREAD_INTERVAL = 250;
/// How long after a hit the others feel it, in milliseconds. What a skill reaches in that time feels only its own part.
constexpr t_tick THREAD_PULL = 60;

struct s_thread {
	std::vector<int32> tied; ///< The monsters on it
	int32 holder = 0; ///< The player who has its end, 0 once they've let go
	t_tick lasts = 0, until = 0; ///< For how long it holds once somebody has let go of it, and so until when
	int32 share = 0; ///< The percent of a hit that the others take
	bool through = false; ///< Whether they take it all, however little damage they take at the moment
	std::unordered_map<int32, int64> hits; ///< What each has taken since the others last felt anything
	int32 src_id = 0; ///< Who hit last
	uint16 skill_id = 0;
	int32 timer = INVALID_TIMER;
};

static std::unordered_map<int32, s_thread> threads;

static TIMER_FUNC(thread_pull);

/// Whether what the others take is landing right now, which doesn't pull at anything itself
static bool pulling = false;

/// Whether what lands now is the part that a thread passes on. That has no echo (battle_damage): an echo pulls at the
/// thread again, so the two would feed each other without end.
bool thread_is_pulling()
{
	return pulling;
}

static s_thread &thread_new(t_tick lasts, int32 share, int32 &id)
{
	static int32 last = 0;

	id = last = last % INT32_MAX + 1;

	s_thread &thread = threads[id];

	thread.lasts = lasts;
	thread.share = share;
	return thread;
}

/// Draws the thread from its first monster to the others, and to whoever holds its end.
static void thread_draw(const s_thread &thread)
{
	const mob_data *first = thread.tied.empty() ? nullptr : map_id2md(thread.tied.front());

	if (first == nullptr || first->prev == nullptr)
		return;

	std::vector<int32> to(thread.tied.begin() + 1, thread.tied.end());

	if (thread.holder != 0)
		to.push_back(thread.holder);
	clif_thread(*first, to);
}

static void thread_add(int32 id, s_thread &thread, mob_data &md)
{
	md.thread = id;
	thread.tied.push_back(md.id);
	clif_specialeffect(&md, EF_STEAL, AREA);
	clif_name_area(&md);
}

/// A monster is off its thread. If it was the first one, its lines go as well.
static void thread_loosen(mob_data &md)
{
	md.thread = 0;
	if (md.prev == nullptr)
		return;
	clif_thread(md, {});
	clif_name_area(&md);
}

static void thread_end(int32 id)
{
	const s_thread thread = threads[id];

	threads.erase(id);
	for (const int32 tied : thread.tied) {
		if (mob_data *md = map_id2md(tied); md != nullptr && md->thread == id)
			thread_loosen(*md);
	}
}

/// Whether a player can tie a monster: not a boss, which has too many ends of its own, nor one that they can't hurt, or
/// only for 1 damage a hit.
static bool thread_takes(const map_session_data &sd, const mob_data &md)
{
	return md.thread == 0 && md.special_state.ai == AI_NONE && !md.dummy && !status_isdead(md)
		&& (md.status.mode & (MD_STATUSIMMUNE | MD_IGNOREMELEE | MD_IGNOREMAGIC | MD_IGNORERANGED | MD_IGNOREMISC)) == 0
		&& battle_check_target(&sd, &md, BCT_ENEMY) > 0;
}

/// A player lets go of a thread, and it starts to come undone.
static void thread_let_go(s_thread &thread, map_session_data *sd)
{
	thread.holder = 0;
	thread.until = gettick() + thread.lasts;
	if (sd == nullptr)
		return;
	status_change_end(sd, SC_LOOSE_END);
	if (thread.tied.size() < 2)
		clif_showscript(sd, thread.tied.empty() ? "You drop the end. There was nothing on it."
			: "You drop the end. There was only one on it.", SELF);
	else {
		char message[128];

		safesnprintf(message, sizeof(message), "%zu on one thread! For %d seconds, hit one and they all feel it.",
			thread.tied.size(), static_cast<int32>(thread.lasts / 1000));
		clif_showscript(sd, message, SELF);
	}
}

/// Ties what's close to whoever has the end of a thread.
static void thread_hold(int32 id, s_thread &thread)
{
	map_session_data *sd = map_id2sd(thread.holder);

	if (sd == nullptr || sd->prev == nullptr || pc_isdead(sd) || !sd->sc.hasSCE(SC_LOOSE_END)) {
		thread_let_go(thread, sd);
		return;
	}

	std::vector<mob_data *> close;

	map_foreachinallrange([](block_list *bl, va_list ap) -> int32 {
		mob_data *md = reinterpret_cast<mob_data *>(bl);

		if (thread_takes(*va_arg(ap, const map_session_data *), *md))
			va_arg(ap, std::vector<mob_data *> *)->push_back(md);
		return 0;
	}, sd, THREAD_REACH + (sd->sc.hasSCE(SC_CAMP_THREAD) ? NOODLE_REACH : 0), BL_MOB, sd, &close);
	for (mob_data *md : close) {
		if (thread.tied.size() < THREAD_MOST)
			thread_add(id, thread, *md);
	}
	if (thread.tied.size() >= THREAD_MOST)
		thread_let_go(thread, sd);
}

static TIMER_FUNC(thread_timer)
{
	std::vector<int32> over;

	for (auto &[number, thread] : threads) {
		const int32 at = number;

		thread.tied.erase(std::remove_if(thread.tied.begin(), thread.tied.end(), [at](int32 tied) {
			mob_data *md = map_id2md(tied);

			if (md != nullptr && md->thread == at && md->prev != nullptr && !status_isdead(*md))
				return false;
			if (md != nullptr && md->thread == at)
				thread_loosen(*md);
			return true;
		}), thread.tied.end());

		if (thread.holder != 0)
			thread_hold(at, thread);
		// Not while a hit is still on its way to the others: it may have killed what it hit.
		if (thread.holder == 0 && thread.timer == INVALID_TIMER
			&& (thread.tied.size() < 2 || DIFF_TICK(tick, thread.until) >= 0))
			over.push_back(at);
		else
			thread_draw(thread);	// Again each time: somebody new may have come close enough to see it.
	}
	for (const int32 thread : over)
		thread_end(thread);
	return 0;
}

/// A player picks up a loose end, and holds it for a while. Returns false if they already have one.
bool thread_pick_up(map_session_data &sd, t_tick hold, t_tick lasts)
{
	int32 id;

	if (sd.prev == nullptr || sd.sc.hasSCE(SC_LOOSE_END))
		return false;
	sc_start(&sd, &sd, SC_LOOSE_END, 100, 1, hold);
	thread_new(lasts + (sd.sc.hasSCE(SC_CAMP_THREAD) ? NOODLE_LAST : 0), THREAD_SHARE, id).holder = sd.id;
	return true;
}

/// Ties monsters together, bosses as well, for a script. What pulls at them gets through to them whatever else they
/// have against damage. Returns how many are on the thread.
int32 thread_tie(const std::vector<mob_data *> &monsters, t_tick lasts)
{
	int32 id;
	s_thread &thread = thread_new(lasts, THREAD_SHARE, id);

	thread.through = true;
	for (mob_data *md : monsters) {
		if (thread.tied.size() < THREAD_MOST && md->thread == 0 && !status_isdead(*md))
			thread_add(id, thread, *md);
	}

	const int32 tied = static_cast<int32>(thread.tied.size());

	thread_let_go(thread, nullptr);
	if (tied < 2)
		thread_end(id);
	else
		thread_draw(thread);
	return tied < 2 ? 0 : tied;
}

/// Ties what a player with bTieNearest hits to the nearest monster that isn't tied yet.
static void thread_nearest(const map_session_data &sd, mob_data &md)
{
	mob_data *nearest = nullptr;

	if (sd.bonus.tie_nearest <= 0 || !thread_takes(sd, md))
		return;
	map_foreachinallrange([](block_list *bl, va_list ap) -> int32 {
		mob_data *other = reinterpret_cast<mob_data *>(bl);
		const map_session_data *who = va_arg(ap, const map_session_data *);
		const mob_data *hit = va_arg(ap, const mob_data *);
		mob_data *&best = *va_arg(ap, mob_data **);

		if (other != hit && thread_takes(*who, *other)
			&& (best == nullptr || distance_bl(hit, other) < distance_bl(hit, best)))
			best = other;
		return 0;
	}, &md, NEAREST_CELLS, BL_MOB, &sd, &md, &nearest);
	if (nearest == nullptr)
		return;

	int32 id;
	s_thread &thread = thread_new(NEAREST_LASTS, sd.bonus.tie_nearest, id);

	thread.until = gettick() + thread.lasts;
	thread_add(id, thread, md);
	thread_add(id, thread, *nearest);
	thread_draw(thread);
}

/// A player hits a monster: the others on its thread feel it a moment later.
void thread_hit(const block_list &src, mob_data &md, int64 damage, uint16 skill_id)
{
	const map_session_data *sd = BL_CAST(BL_PC, battle_get_master(&src));

	if (sd == nullptr || pulling || damage <= 0)
		return;
	thread_nearest(*sd, md);

	const auto found = threads.find(md.thread);

	if (found == threads.end())
		return;

	s_thread &thread = found->second;

	// The hit without what the monster's own damage taken did to it
	thread.hits[md.id] += damage * 100 / std::max<int64>(md.damagetaken, 1);
	thread.src_id = src.id;
	thread.skill_id = skill_id;
	if (thread.timer == INVALID_TIMER)
		thread.timer = add_timer(gettick() + THREAD_PULL, thread_pull, md.thread, 0);
}

/// The others on a thread take their part of the hardest hit on it.
static TIMER_FUNC(thread_pull)
{
	const auto found = threads.find(id);

	if (found == threads.end())
		return 0;

	const s_thread thread = found->second;	// What they take can kill one, and end it.
	const int64 hardest = std::max_element(thread.hits.begin(), thread.hits.end(),
		[](const auto &a, const auto &b) { return a.second < b.second; })->second;

	found->second.timer = INVALID_TIMER;
	found->second.hits.clear();
	pulling = true;
	for (const int32 tied : thread.tied) {
		mob_data *md = map_id2md(tied);
		block_list *src = map_id2bl(thread.src_id);

		if (src == nullptr || md == nullptr || md->thread != id || md->m != src->m || md->prev == nullptr
			|| status_isdead(*md) || thread.hits.count(tied) > 0 || battle_check_target(src, md, BCT_ENEMY) <= 0)
			continue;

		const int64 taken = thread.through ? 100 : md->damagetaken;
		const int64 damage = std::max<int64>(hardest * thread.share / 100 * taken / 100, 1);

		clif_damage(*md, *md, tick, 0, 0, damage, 1, DMG_ENDURE, 0, false);
		battle_fix_damage(src, md, damage, 1, thread.skill_id);
	}
	pulling = false;
	return 0;
}

/// Shows a thread on the floor for a player and their party, from each of these cells to the next, instead of the one
/// they laid before.
void thread_lay(map_session_data &sd, const std::vector<std::pair<int16, int16>> &corners)
{
	if (std::shared_ptr<s_skill_unit_group> old = skill_id2group(sd.laid_thread); old != nullptr)
		skill_delunitgroup(old);
	sd.laid_thread = 0;
	if (corners.empty() || sd.prev == nullptr)
		return;

	// The skill is only there because a group needs one
	std::shared_ptr<s_skill_unit_group> group = skill_initunitgroup(&sd, LAID_MOST, SC_MANHOLE, 1, UNT_MANHOLE, -1, -1);
	int32 marks = 0;

	if (group == nullptr)
		return;
	group->bl_flag = BL_NUL;
	group->state.picture = 1;
	sd.laid_thread = group->group_id;
	for (size_t i = 0; i + 1 < corners.size(); i++) {
		const auto &[x, y] = corners[i];
		const int32 dx = corners[i + 1].first - x, dy = corners[i + 1].second - y;
		const int32 steps = std::max(1, std::max(abs(dx), abs(dy)) / LAID_GAP);

		for (int32 step = 0; step < steps && marks < LAID_MOST; step++)
			skill_initunit(group, marks++, x + dx * step / steps, y + dy * step / steps, 0, 0, true, 1, -1);
	}
}

void do_init_thread()
{
	add_timer_func_list(thread_timer, "thread_timer");
	add_timer_func_list(thread_pull, "thread_pull");
	add_timer_interval(gettick() + THREAD_INTERVAL, thread_timer, 0, 0, THREAD_INTERVAL);
}
