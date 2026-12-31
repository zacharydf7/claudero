// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "toys.hpp"

#include <array>
#include <unordered_map>

#include "battle.hpp"
#include "clif.hpp"
#include "map.hpp"
#include "mob.hpp"
#include "path.hpp"
#include "status.hpp"
#include "struck.hpp"
#include "unit.hpp"

/// How long after one has fallen over the next one does, and how long after a ball has hit another that one flies on
constexpr t_tick TOY_SPREADS = 180;

/// What a TOY_MENDS is standing back up, by its own ID
struct s_mending {
	int32 mob_id;
	uint8 color;
	uint16 exprate, droprate;
	int16 m, x, y;
};
static std::unordered_map<int32, s_mending> mending;

/// The elements that go with TOY_COLORS' looks
static constexpr std::array<uint8, 5> TOY_ELEMENTS = { ELE_FIRE, ELE_WIND, ELE_EARTH, ELE_NEUTRAL, ELE_WATER };

/// A monster spawns: a toy of many colors gets one. Its status is worked out after this (status_calc_mob_).
void toy_spawn(mob_data &md)
{
	if (!md.toy.mended) {	// one that was stood back up is what it was before
		md.toy = {};
		md.toy.color = static_cast<uint8>(rnd_value<size_t>(0, TOY_ELEMENTS.size() - 1));
	}
	if (md.db->toy == TOY_COLORS)
		status_set_viewdata(&md, TOY_LOOKS + md.toy.color);
}

/// The element of one of many colors.
uint8 toy_element(const mob_data &md)
{
	return TOY_ELEMENTS[md.toy.color];
}

/// One that topples goes over, and takes the ones next to it along.
static void toy_topple(mob_data &md);

static int32 toy_topples(block_list *bl, va_list ap)
{
	toy_topple(*reinterpret_cast<mob_data *>(bl));
	return 1;
}

static void toy_spread(const mob_data &md)
{
	map_foreachinallarea(toy_topples, md.m, md.x - TOY_NEXT, md.y - TOY_NEXT, md.x + TOY_NEXT, md.y + TOY_NEXT, BL_MOB);
}

static TIMER_FUNC(toy_spreads)
{
	if (const mob_data *md = map_id2md(id); md != nullptr && md->prev != nullptr)
		toy_spread(*md);
	return 0;
}

static void toy_topple(mob_data &md)
{
	const t_tick tick = gettick();

	if (md.db->toy != TOY_TOPPLES || status_isdead(md) || DIFF_TICK(md.toy.next, tick) > 0)
		return;
	md.toy.next = tick + TOY_DOWN + TOY_STANDS;
	status_change_start(&md, &md, SC_STUN, 10000, 1, 0, 0, 0, TOY_DOWN, SCSTART_NOAVOID | SCSTART_NOTICKDEF);
	add_timer(tick + TOY_SPREADS, toy_spreads, md.id, 0);
}

/// A monster within a cell of a ball's way, or nullptr.
static mob_data *toy_in_the_way(const mob_data &ball, int16 x, int16 y)
{
	mob_data *into = nullptr;

	map_foreachinallarea([](block_list *bl, va_list ap) -> int32 {
		const int32 ball = va_arg(ap, int32);
		mob_data **into = va_arg(ap, mob_data **);

		if (bl->id != ball && *into == nullptr && !status_isdead(*bl))
			*into = reinterpret_cast<mob_data *>(bl);
		return 0;
	}, ball.m, x - 1, y - 1, x + 1, y + 1, BL_MOB, ball.id, &into);
	return into;
}

static TIMER_FUNC(toy_flies_on);

/// A ball flies off in a direction, up to the first wall or monster, which it Strikes. If that's another ball, it
/// flies on.
static void toy_fly(mob_data &md, uint8 dir)
{
	const t_tick tick = gettick();

	if (DIFF_TICK(md.toy.next, tick) > 0 || status_isdead(md))
		return;
	md.toy.next = tick + TOY_KICKED;

	int16 x = md.x, y = md.y;
	mob_data *into = nullptr;

	for (int32 cells = 0; cells < TOY_FLIGHT && into == nullptr; cells++) {
		if (map_getcell(md.m, x + dirx[dir], y + diry[dir], CELL_CHKNOPASS))
			break;
		x += dirx[dir];
		y += diry[dir];
		if (cells > 0)	// not what already stood next to it
			into = toy_in_the_way(md, x, y);
	}
	if (x == md.x && y == md.y)
		return;
	unit_stop_walking(&md, USW_FIXPOS);
	if (unit_movepos(&md, x, y, 0, false))
		clif_blown(&md);
	if (into == nullptr)
		return;
	struck_blow(md, { md.m, into->x, into->y, 1, TOY_SPREADS, 0 });
	if (into->db->toy == TOY_FLIES)
		add_timer(tick + TOY_SPREADS, toy_flies_on, into->id, dir);
}

static TIMER_FUNC(toy_flies_on)
{
	if (mob_data *md = map_id2md(id); md != nullptr && md->prev != nullptr)
		toy_fly(*md, static_cast<uint8>(data));
	return 0;
}

/// A monster is hit: a ball flies away from whoever did it.
void toy_hurt(mob_data &md, const block_list *src)
{
	if (md.db->toy != TOY_FLIES || src == nullptr)
		return;

	const block_list *by = battle_get_master(src);

	if (by != nullptr && by->type == BL_PC && by->m == md.m)
		toy_fly(md, src->x == md.x && src->y == md.y ? unit_getdir(src)
			: map_calc_dir_xy(src->x, src->y, md.x, md.y, DIR_SOUTH));
}

/// A marked blow lands on a monster.
void toy_struck(mob_data &md)
{
	toy_topple(md);
}

/// One that mends has had its time: if it's still standing, so is the other.
static TIMER_FUNC(toy_mends)
{
	const auto found = mending.find(id);

	if (found == mending.end())
		return 0;

	const s_mending job = found->second;
	mob_data *mender = map_id2md(id);

	mending.erase(found);
	if (mender == nullptr || mender->prev == nullptr || status_isdead(*mender) || mender->m != job.m
		|| mender->sc.hasSCE(SC_STUN))
		return 0;

	mob_data *md = mob_once_spawn_sub(mender, job.m, job.x, job.y, "--ja--", job.mob_id, "", SZ_SMALL, AI_NONE);

	if (md == nullptr)
		return 0;
	md->toy.mended = true;
	md->toy.color = job.color;
	mob_spawn(md);
	md->exprate = job.exprate;
	md->droprate = job.droprate;
	md->deletetimer = add_timer(gettick() + TOY_BORROWED, mob_timer_delete, md->id, 0);
	status_set_hp(md, static_cast<uint32>(static_cast<uint64>(md->status.max_hp) * TOY_MENDED / 100), 0);
	clif_specialeffect(md, EF_RESURRECTION, AREA);
	return 0;
}

/// A monster dies: those next to one that topples go over, and one that mends may stand it back up.
void toy_fell(mob_data &md)
{
	if (md.db->toy == TOY_TOPPLES)
		toy_spread(md);
	if (md.toy.mended || md.db->toy == TOY_MENDS || md.db->get_bosstype() != BOSSTYPE_NONE || md.master_id != 0)
		return;

	const t_tick tick = gettick();
	mob_data *mender = nullptr;

	map_foreachinallarea([](block_list *bl, va_list ap) -> int32 {
		const t_tick tick = va_arg(ap, t_tick);
		mob_data **mender = va_arg(ap, mob_data **);
		mob_data *md = reinterpret_cast<mob_data *>(bl);

		if (*mender == nullptr && md->db->toy == TOY_MENDS && !status_isdead(*bl)
			&& DIFF_TICK(md->toy.next, tick) <= 0 && !md->sc.hasSCE(SC_STUN))
			*mender = md;
		return 0;
	}, md.m, md.x - TOY_REACH, md.y - TOY_REACH, md.x + TOY_REACH, md.y + TOY_REACH, BL_MOB, tick, &mender);
	if (mender == nullptr)
		return;
	mender->toy.next = tick + TOY_MENDING + TOY_RESTS;
	mending[mender->id] = { md.mob_id, md.toy.color, md.exprate, md.droprate, md.m, md.x, md.y };
	unit_setdir(mender, map_calc_dir(mender, md.x, md.y));
	clif_emotion(*mender, ET_HELP);
	clif_specialeffect(mender, EF_HEAL, AREA);
	add_timer(tick + TOY_MENDING, toy_mends, mender->id, 0);
}

void do_init_toys()
{
	add_timer_func_list(toy_spreads, "toy_spreads");
	add_timer_func_list(toy_flies_on, "toy_flies_on");
	add_timer_func_list(toy_mends, "toy_mends");
}
