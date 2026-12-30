// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#ifndef MOTIONS_HPP
#define MOTIONS_HPP

#include <common/cbasetypes.hpp>
#include <common/timer.hpp>

class map_session_data;
class mob_data;
struct block_list;

/// The Inkwell's motions: rules that the monsters of a map vote on, and that hold for everybody on it once they're
/// passed, players and monsters alike. A script calls a motion (motioncall) and counts the votes a while later
/// (motionvotes). The monsters with mob_db.yml's Votes that were there when it was called have a vote as long as they
/// live. What has passed is the map's MF_MOTION, a bit for each e_motion, and everybody there is under it with
/// SC_MOTION. A player can have SC_MOTION for themselves on any other map (PrivateMotion, npc/custom/inkwell.txt),
/// until they leave it: then MOTION_FIRST and MOTION_HARD hold for what they hit and what hits them as well, and any
/// other for them alone.

/// How a monster votes
enum e_votes : uint8 {
	VOTES_NEVER,
	VOTES_AYE,
	VOTES_NAY,
	VOTES_WHIP,	// aye or nay, half of them each, and so does everybody it has under its eye when a motion is called
	VOTES_ABSTAIN,	// not at all, and neither does anybody who's next to it when a motion is called
};

/// What a motion says, one from each of the seven sisters
enum e_motion : uint8 {
	MOTION_SLOW = 1,	// that nobody run
	MOTION_FIRST = 2,	// that the first blow count double
	MOTION_QUICK = 4,	// that nobody be kept waiting
	MOTION_HARD = 8,	// that everybody hit harder
	MOTION_HEALS = 16,	// that heals count double
	MOTION_RESTLESS = 32,	// that nobody stand still
	MOTION_LEAVES = 64,	// that whoever falls leave more
};

/// How far a Whip and somebody who abstains reach, in cells, and how many votes an elite has
constexpr int32 MOTION_WHIP_CELLS = 9;
constexpr int32 MOTION_ABSTAIN_CELLS = 4;
constexpr int32 MOTION_ELITE_VOTES = 3;

/// How fast anybody gets while nobody may run, in milliseconds a cell
constexpr int32 MOTION_WALK = 260;
/// While nobody is kept waiting: the percent faster that a player attacks, and less that they wait for a cast and after
/// it. A monster attacks again as soon as its last attack is done (status_calc_bl_main).
constexpr int32 MOTION_ASPD = 35;
constexpr int32 MOTION_CAST = 50;
/// How many percent harder everybody hits, and how many percent more monsters leave
constexpr int32 MOTION_HARDER = 30;
constexpr int32 MOTION_MORE = 50;
/// While nobody may stand still, whoever hasn't moved for this many seconds loses this percent of their Max HP each
/// second from then on (a boss a twentieth of it), until a player has this percent left, or a monster that one
constexpr int32 MOTION_STANDS = 3;
constexpr int32 MOTION_COSTS = 4;
constexpr int32 MOTION_BOSS = 20;
constexpr int32 MOTION_PLAYER_KEEPS = 20;
constexpr int32 MOTION_MONSTER_KEEPS = 50;

/// A monster's vote on the motion that has been called
struct s_vote {
	bool called = false;	// it was there, so it has one
	uint8 side = VOTES_NEVER;	// how it would vote on its own
	int32 whip = 0;	// the ID of the Whip that tells it how to
};

int32 motion_rules(const block_list &bl);
int32 motion_speed(const block_list &bl, int32 speed);
void motion_bonuses(map_session_data &sd);
int64 motion_damage(const block_list &src, const block_list &bl, int64 damage);
void motion_call(int16 m, bool open);
uint8 motion_side(const mob_data &md);
int32 motion_votes(int16 m, uint8 side);
void motion_fallen(mob_data &md);

void do_init_motions();

#endif /* MOTIONS_HPP */
