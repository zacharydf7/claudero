// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "scenery.hpp"

#include <algorithm>
#include <string>
#include <unordered_map>

#include "battle.hpp"
#include "clif.hpp"
#include "map.hpp"
#include "mob.hpp"
#include "npc.hpp"
#include "path.hpp"
#include "pc.hpp"
#include "status.hpp"
#include "struck.hpp"
#include "unit.hpp"

/// How often the pieces that are out look at what they do next, in milliseconds
constexpr int32 PIECE_BEAT = 250;

/// One piece, by the ID of its NPC
struct s_piece {
	e_piece kind = PIECE_NONE;
	int16 looks[2] = {};		///< Standing, and carried
	int16 m = -1, x = 0, y = 0;	///< Its place
	int16 to_x = 0, to_y = 0;	///< Where it was thrown
	int32 carrier = 0;
	t_tick lands = 0;			///< When it came down, or will. 0 while it's in its place or carried.
	bool down = false;
	t_tick stays = PIECE_STAYS;	///< How long it does
	t_tick next = 0;			///< When it does what it does again
	bool walled = false;
};

static std::unordered_map<int32, s_piece> pieces;
/// Who carries which
static std::unordered_map<int32, int32> carriers;

/// How many cells wide a pyramid is
static constexpr int32 PYRAMID_SIDE = PIECE_CELLS[PIECE_PYRAMID] * 2 + 1;

static std::string piece_wall(int32 id, int32 cell)
{
	return "piece" + std::to_string(id) + "_" + std::to_string(cell);
}

/// Makes an NPC a piece of scenery, whose place is where it stands now.
void piece_set(npc_data &nd, e_piece kind, int32 carried_look)
{
	s_piece &piece = pieces[nd.id];

	piece = {};
	piece.kind = kind;
	piece.looks[0] = nd.class_;
	piece.looks[1] = static_cast<int16>(carried_look);
	piece.m = nd.m;
	piece.x = nd.x;
	piece.y = nd.y;
}

/// The piece somebody carries, or 0.
int32 piece_carried(int32 who)
{
	const auto found = carriers.find(who);

	return found == carriers.end() ? 0 : found->second;
}

/// A pyramid's walls come down again, if they're up.
static void piece_unwall(int32 id, s_piece &piece)
{
	if (!piece.walled)
		return;
	for (int32 cell = 0; cell < PYRAMID_SIDE * PYRAMID_SIDE; cell++)
		map_iwall_remove(piece_wall(id, cell).c_str());
	piece.walled = false;
}

/// A piece goes back to its place.
static void piece_home(npc_data &nd, s_piece &piece)
{
	piece_unwall(nd.id, piece);
	carriers.erase(piece.carrier);
	piece.carrier = 0;
	piece.lands = 0;
	piece.down = false;
	unit_stop_walking(&nd, USW_FORCE_STOP);
	npc_setclass(&nd, piece.looks[0]);
	unit_warp(&nd, piece.m, piece.x, piece.y, CLR_TELEPORT);
}

/// Somebody picks a piece up, if it's in its place or lying around and they don't carry one yet.
bool piece_lift(block_list &who, npc_data &nd)
{
	const auto found = pieces.find(nd.id);

	if (found == pieces.end() || found->second.carrier != 0 || (found->second.lands != 0 && !found->second.down)
		|| piece_carried(who.id) != 0 || who.m != nd.m)
		return false;

	s_piece &piece = found->second;

	if (piece.lands != 0)
		piece_home(nd, piece);
	piece.carrier = who.id;
	carriers[who.id] = nd.id;
	npc_setclass(&nd, piece.looks[1]);
	unit_movepos(&nd, who.x, who.y, 0, false);
	clif_blown(&nd);
	return true;
}

/// Whoever carries a piece walks somewhere, stops or has been moved, and it comes along.
void piece_walk(block_list &who)
{
	if (carriers.empty())
		return;

	npc_data *nd = map_id2nd(piece_carried(who.id));
	const unit_data *ud = unit_bl2ud(&who);

	if (nd == nullptr || ud == nullptr || nd->m != who.m)
		return;

	const bool walks = ud->walktimer != INVALID_TIMER;

	// While both walk, one may already be a cell further along.
	if (!check_distance_bl(nd, &who, walks ? 1 : 0)) {
		unit_stop_walking(nd, USW_FORCE_STOP);
		unit_movepos(nd, who.x, who.y, 0, false);
		clif_blown(nd);
	}
	nd->speed = static_cast<int16>(status_get_speed(&who));
	if (walks)
		unit_walktoxy(nd, ud->to_x, ud->to_y, 2);
}

/// Whoever carries a piece dies, leaves the map or is gone.
void piece_drop(const block_list &who)
{
	if (carriers.empty())
		return;
	if (npc_data *nd = map_id2nd(piece_carried(who.id)); nd != nullptr)
		piece_home(*nd, pieces[nd->id]);
	carriers.erase(who.id);
}

/// A piece moves to where it was thrown.
static void piece_flies(npc_data &nd, const s_piece &piece)
{
	npc_setclass(&nd, piece.looks[0]);
	unit_movepos(&nd, piece.to_x, piece.to_y, 0, false);
	clif_blown(&nd);
}

/// Throws the piece that somebody carries, if they can see where to and it isn't too far.
bool piece_throw(block_list &who, int16 x, int16 y)
{
	npc_data *nd = map_id2nd(piece_carried(who.id));
	const map_session_data *sd = BL_CAST(BL_PC, &who);
	const bool fed = sd != nullptr && sd->sc.hasSCE(SC_CAMP_SKEWERS);

	if (nd == nullptr || map_getcell(who.m, x, y, CELL_CHKNOREACH)
		|| !check_distance_blxy(&who, x, y, PIECE_THROWN + (fed ? PIECE_THROWN_MORE : 0))
		|| !path_search_long(nullptr, who.m, who.x, who.y, x, y, CELL_CHKWALL))
		return false;

	s_piece &piece = pieces[nd->id];
	const t_tick flies = sd != nullptr ? PIECE_FLIES : PIECE_AIMED;

	carriers.erase(who.id);
	piece.carrier = 0;
	piece.lands = gettick() + flies;
	piece.to_x = x;
	piece.to_y = y;
	piece.stays = PIECE_STAYS + (fed ? PIECE_STAYS_MORE : 0);
	unit_setdir(&who, map_calc_dir(&who, x, y));
	unit_stop_walking(nd, USW_FORCE_STOP);
	if (sd != nullptr)
		piece_flies(*nd, piece);
	if (piece.kind == PIECE_MOUNTAIN) {	// A player's is their own blow. It only Strikes monsters, and takes nobody's HP.
		s_hammer blow;

		blow.m = nd->m;
		blow.x = x;
		blow.y = y;
		blow.cells = PIECE_CELLS[PIECE_MOUNTAIN];
		blow.warns = flies;
		blow.hurts = sd != nullptr ? 0 : PIECE_HURTS;
		blow.by = sd != nullptr ? who.id : 0;
		struck_blow(*nd, blow);
	}
	return true;
}

/// A player attacks something. Whoever carries a piece throws it there instead.
bool piece_attack(map_session_data &sd, int32 target)
{
	const block_list *bl = map_id2bl(target);

	if (carriers.empty() || piece_carried(sd.id) == 0 || bl == nullptr || bl->type != BL_MOB || bl->m != sd.m)
		return false;
	if (!piece_throw(sd, bl->x, bl->y))
		clif_messagecolor(&sd, color_table[COLOR_RED], "It's too far to throw that.", false, SELF);
	return true;
}

/// A player sits down. Whoever carries a piece puts it down in front of them instead, or lets it go home if it can't lie
/// there.
bool piece_put_down(map_session_data &sd)
{
	if (carriers.empty() || piece_carried(sd.id) == 0)
		return false;

	const uint8 dir = unit_getdir(&sd);

	if (!piece_throw(sd, sd.x + dirx[dir] * 3, sd.y + diry[dir] * 3))
		piece_drop(sd);
	return true;
}

/// Shoves whoever stands where a pyramid comes down out of its way.
static int32 piece_shove(block_list *bl, va_list ap)
{
	const npc_data &nd = *va_arg(ap, npc_data *);
	const uint8 dir = bl->x == nd.x && bl->y == nd.y ? static_cast<uint8>(rnd() % DIR_MAX)
		: map_calc_dir_xy(nd.x, nd.y, bl->x, bl->y, DIR_SOUTH);

	unit_blown(bl, dirx[dir], diry[dir], PYRAMID_SIDE, BLOWN_NONE);
	return 1;
}

/// A wood takes hold of one of the monsters near it, or a lighthouse's light falls on it.
static int32 piece_works(block_list *bl, va_list ap)
{
	npc_data &nd = *va_arg(ap, npc_data *);
	mob_data &md = *reinterpret_cast<mob_data *>(bl);

	if (status_isdead(*bl) || status_has_mode(&md.status, MD_STATUSIMMUNE))
		return 0;
	if (pieces[nd.id].kind == PIECE_WOOD) {
		sc_start(&nd, bl, SC_PINNED, 100, 1, PIECE_LASTS);
		return 1;
	}
	status_change_start(&nd, bl, SC_BLIND, 10000, 1, 0, 0, 0, PIECE_LASTS, SCSTART_NOAVOID | SCSTART_NOTICKDEF);
	unit_stop_attack(bl);
	mob_unlocktarget(&md, gettick());
	return 1;
}

/// What the chance of everything a monster drops here is multiplied by. A boss always leaves what it would anywhere.
int32 piece_drops(const mob_data &md)
{
	if (md.db->get_bosstype() != BOSSTYPE_NONE)
		return 1;
	for (const auto &[id, piece] : pieces) {
		if (piece.kind != PIECE_GRAVEYARD || !piece.down)
			continue;
		if (const npc_data *nd = map_id2nd(id); nd != nullptr && nd->m == md.m
			&& check_distance_bl(nd, &md, PIECE_CELLS[PIECE_GRAVEYARD]))
			return 2;
	}
	return 1;
}

/// Forgets the pieces on a map that's going away, while its cells are still there for a pyramid's walls to come down.
void piece_forget(int16 m)
{
	for (auto it = pieces.begin(); it != pieces.end();) {
		if (it->second.m != m) {
			++it;
			continue;
		}
		piece_unwall(it->first, it->second);
		carriers.erase(it->second.carrier);
		it = pieces.erase(it);
	}
}

static TIMER_FUNC(piece_timer)
{
	for (auto it = pieces.begin(); it != pieces.end();) {
		const int32 piece_id = it->first;
		s_piece &piece = it->second;
		npc_data *nd = map_id2nd(piece_id);

		if (nd == nullptr) {
			piece_unwall(piece_id, piece);
			carriers.erase(piece.carrier);
			it = pieces.erase(it);
			continue;
		}
		++it;
		if (block_list *who = map_id2bl(piece.carrier); who != nullptr && unit_bl2ud(who)->walktimer == INVALID_TIMER)
			piece_walk(*who);	// knocked back or pulled away
		if (piece.lands == 0 || DIFF_TICK(piece.lands, tick) > 0)
			continue;
		if (DIFF_TICK(tick, piece.lands) >= piece.stays) {
			piece_home(*nd, piece);
			continue;
		}

		const int32 cells = PIECE_CELLS[piece.kind];

		if (!piece.down) {
			piece.down = true;
			piece.next = tick;
			if (nd->x != piece.to_x || nd->y != piece.to_y)
				piece_flies(*nd, piece);	// a monster only took aim until now
			clif_soundeffect(*nd, "_hit_mace.wav", 0, AREA);
			if (piece.kind == PIECE_PYRAMID) {
				map_foreachinallarea(piece_shove, nd->m, nd->x - cells, nd->y - cells, nd->x + cells, nd->y + cells,
					BL_PC | BL_MOB, nd);
				// One for each cell: a longer one would end at the first cell that's a wall already.
				for (int32 cell = 0; cell < PYRAMID_SIDE * PYRAMID_SIDE; cell++)
					map_iwall_set(nd->m, nd->x - cells + cell % PYRAMID_SIDE, nd->y - cells + cell / PYRAMID_SIDE, 1,
						DIR_EAST, false, piece_wall(piece_id, cell).c_str());
				piece.walled = true;
			}
		}
		if ((piece.kind != PIECE_WOOD && piece.kind != PIECE_LIGHTHOUSE) || DIFF_TICK(piece.next, tick) > 0)
			continue;
		piece.next = tick + PIECE_EVERY;
		if (piece.kind == PIECE_LIGHTHOUSE)
			clif_specialeffect(nd, EF_FLASHER, AREA);
		map_foreachinallarea(piece_works, nd->m, nd->x - cells, nd->y - cells, nd->x + cells, nd->y + cells, BL_MOB, nd);
	}
	return 0;
}

void do_init_scenery()
{
	add_timer_func_list(piece_timer, "piece_timer");
	add_timer_interval(gettick() + PIECE_BEAT, piece_timer, 0, 0, PIECE_BEAT);
}
