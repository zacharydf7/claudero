// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#ifndef SCENERY_HPP
#define SCENERY_HPP

#include <common/cbasetypes.hpp>
#include <common/timer.hpp>

struct block_list;
class map_session_data;
struct mob_data;
struct npc_data;

/// The Small Country's scenery (#313): NPCs that somebody can pick up, carry around and throw. Whatever a piece is, it
/// does where it comes down, for a while, and then it goes back to its place. A player throws one by attacking a
/// monster, and puts it down in front of them by sitting. Scripts make an NPC a piece (setpiece), and have a player or
/// a monster pick one up (liftpiece) and a monster throw it (throwpiece).
enum e_piece : uint8 {
	PIECE_NONE = 0,
	PIECE_MOUNTAIN,		///< It Strikes whatever it comes down on (struck.hpp)
	PIECE_WOOD,			///< It holds the monsters near it
	PIECE_PYRAMID,		///< It's a wall: nobody walks or shoots through it, and it shoves aside whoever was there
	PIECE_LIGHTHOUSE,	///< It blinds the monsters near it, and they forget whom they were after
	PIECE_GRAVEYARD,	///< What falls beside it is twice as likely to drop each thing it has
	PIECE_MAX
};

/// From how far away a piece can be thrown, in cells, how long it flies, and how long it stays where it came down
constexpr int32 PIECE_THROWN = 9;
constexpr t_tick PIECE_FLIES = 450;
/// How long a monster takes aim first, while the mark shows where its piece comes down
constexpr t_tick PIECE_AIMED = 1300;
constexpr t_tick PIECE_STAYS = 20000;
/// What a stick of dumplings from the Camp Cook adds to the two (SC_CAMP_SKEWERS)
constexpr int32 PIECE_THROWN_MORE = 3;
constexpr t_tick PIECE_STAYS_MORE = 10000;
/// How far around it each works, in cells: a mountain's blow, a wood, a pyramid's wall, a lighthouse and a graveyard
constexpr int32 PIECE_CELLS[PIECE_MAX] = { 0, 2, 3, 1, 6, 4 };
/// How often a wood takes hold and a lighthouse's light comes around, and how long each of the two lasts
constexpr t_tick PIECE_EVERY = 5000;
constexpr t_tick PIECE_LASTS = 3000;
/// The percent of a player's Max HP a mountain takes, if they're under it
constexpr int32 PIECE_HURTS = 35;

void piece_set(npc_data &nd, e_piece kind, int32 carried_look);
bool piece_lift(block_list &who, npc_data &nd);
bool piece_throw(block_list &who, int16 x, int16 y);
bool piece_attack(map_session_data &sd, int32 target);
bool piece_put_down(map_session_data &sd);
int32 piece_carried(int32 who);
void piece_walk(block_list &who);
void piece_drop(const block_list &who);
void piece_forget(int16 m);
int32 piece_drops(const mob_data &md);

void do_init_scenery();

#endif /* SCENERY_HPP */
