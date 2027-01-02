// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "storm.hpp"

#include <algorithm>
#include <unordered_map>

#include "battle.hpp"
#include "clif.hpp"
#include "map.hpp"
#include "meant.hpp"
#include "mob.hpp"
#include "npc.hpp"
#include "pc.hpp"
#include "script.hpp"
#include "status.hpp"

/// A full charge on its way from the monster that was hit to others
struct s_static_jump {
	int32 hit = 0;
	int16 m = -1, x = 0, y = 0;
	int64 damage = 0; ///< Without what that monster's own damage taken did to it
	uint16 skill_id = 0;
};

/// The jumps by the timers they land with
static std::unordered_map<int32, s_static_jump> jumps;

/// Set while a jump lands
static bool jumping = false;

/// Whether what lands now is a jump. It starts nothing of its own (battle_damage), or each could let go another charge.
bool static_is_jumping()
{
	return jumping;
}

/// One of the monsters around takes the bolt.
static int32 static_jump_sub(block_list *bl, va_list ap)
{
	map_session_data *sd = va_arg(ap, map_session_data *);
	const s_static_jump *jump = va_arg(ap, const s_static_jump *);
	mob_data *md = reinterpret_cast<mob_data *>(bl);

	if (md->id == jump->hit || status_isdead(*md) || takes_one(*md) || battle_check_target(sd, md, BCT_ENEMY) <= 0)
		return 0;

	const int64 damage = meant_held_off(*sd, *md, std::max<int64>(jump->damage * md->damagetaken / 100, 1));

	clif_specialeffect(md, EF_LIGHTBOLT, AREA);
	clif_damage(*md, *md, gettick(), 0, 0, damage, 1, DMG_ENDURE, 0, false);
	battle_fix_damage(sd, md, damage, 1, jump->skill_id);
	return 1;
}

/// The bolt reaches the others.
static TIMER_FUNC(static_jump)
{
	const auto found = jumps.find(tid);

	if (found == jumps.end())
		return 0;

	const s_static_jump jump = found->second;
	map_session_data *sd = map_id2sd(id);

	jumps.erase(found);
	if (sd == nullptr || sd->m != jump.m || status_isdead(*sd))
		return 0;
	jumping = true;
	map_forcountinarea(static_jump_sub, jump.m, jump.x - STATIC_REACH, jump.y - STATIC_REACH, jump.x + STATIC_REACH,
		jump.y + STATIC_REACH, STATIC_JUMPS, BL_MOB, sd, &jump);
	jumping = false;
	return 0;
}

/// The bolt a charged player's hit lets go: what it adds to that hit, 0 without a charge. Scripts hear of it with
/// OnPCStaticEvent.
int64 static_hit(block_list &src, mob_data &md, int64 damage, uint16 skill_id)
{
	map_session_data *sd = BL_CAST(BL_PC, battle_get_master(&src));
	const status_change_entry *charge = sd == nullptr ? nullptr : sd->sc.getSCE(SC_STATIC);

	if (charge == nullptr || damage <= 0)
		return 0;

	const int32 charges = std::min(charge->val1, STATIC_MOST);
	const int64 bolt = std::max<int64>(damage * charges * STATIC_ADDS / 100, 1);

	status_change_end(sd, SC_STATIC);
	if (charges == STATIC_MOST)
		jumps[add_timer(gettick() + STATIC_TAKES, static_jump, sd->id, 0)] = { md.id, md.m, md.x, md.y,
			bolt * 100 / std::max<int64>(md.damagetaken, 1), skill_id };
	clif_specialeffect(&md, EF_LIGHTBOLT, AREA);
	clif_damage(md, md, gettick(), 0, 0, bolt, 1, DMG_ENDURE, 0, false);
	pc_setreg(sd, add_str("@StaticLet"), charges);
	pc_setreg(sd, add_str("@StaticMob"), md.mob_id);
	npc_script_event_now(*sd, NPCE_STATIC);
	return bolt;
}

void do_init_storm()
{
	add_timer_func_list(static_jump, "static_jump");
}
