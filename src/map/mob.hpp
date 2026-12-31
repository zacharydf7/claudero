// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#ifndef MOB_HPP
#define MOB_HPP

#include <deque>
#include <vector>

#include <common/database.hpp>
#include <common/mmo.hpp> // struct item
#include <common/timer.hpp>

#include "bolt.hpp" // struct s_bolt
#include "family.hpp" // struct s_heir
#include "motions.hpp" // struct s_vote
#include "followed.hpp" // struct s_faith
#include "hats.hpp" // struct s_hats
#include "status.hpp" // struct status data, struct status_change
#include "current.hpp" // struct s_risen
#include "ending.hpp" // e_ending
#include "evening.hpp" // struct s_evening
#include "shadow.hpp" // struct s_shadow
#include "struck.hpp" // struct s_hallmark
#include "temper.hpp" // struct s_smith
#include "toys.hpp" // struct s_toy
#include "unit.hpp" // unit_stop_walking(), unit_stop_attack()

struct guardian_data;

//This is the distance at which @autoloot works,
//if the item drops farther from the player than this,
//it will not be autolooted. [Skotlex]
//Note: The range is unlimited unless this define is set.
//#define AUTOLOOT_DISTANCE AREA_SIZE

// The number of drops all mobs can have
#ifndef MAX_MOB_DROP
	#define MAX_MOB_DROP 10
#endif
// The number of MVP drops all mobs can have
#ifndef MAX_MVP_DROP
	#define MAX_MVP_DROP 3
#endif

//Min time between AI executions
const t_tick MIN_MOBTHINKTIME = 100;
//Min time before mobs do a check to call nearby friends for help (or for slaves to support their master)
const t_tick MIN_MOBLINKTIME = 1000;
//Min time between random walks
const t_tick MIN_RANDOMWALKTIME = 4000;

// How often a monster will check for using a skill on non-berserk and non-dead states (in ms)
const t_tick MOB_SKILL_INTERVAL = 1000;

// Custom: a spawn that waits at least this long (in milliseconds) to come back has a respawn_timer row while dead (#116)
const uint32 RESPAWN_LISTED_DELAY = 300000;

//Distance that slaves should keep from their master.
#define MOB_SLAVEDISTANCE 2

//Used to determine default enemy type of mobs (for use in eachinrange calls)
#define DEFAULT_ENEMY_TYPE(md) (md->special_state.ai?BL_CHAR:BL_MOB|BL_PC|BL_HOM|BL_MER)

/// Custom: how many cells a monster that lost its footing slides (mob_slide)
const int32 MOB_SLIDE = 8;
/// Custom: what an unfinished monster hardens by, how long a boss stays hardened, and the percent more EXP a soft one gives
const int32 HARD_RES = 200;
const t_tick BOSS_HARDENS = 15000;
const int32 SOFT_EXP = 20;

/**
 * Mob constants
 * Added definitions for WoE:SE objects and other [L0ne_W0lf], [aleos]
 */
enum MOBID {
	MOBID_PORING			= 1002,
	MOBID_DOPPELGANGER		= 1046,
	MOBID_RED_PLANT			= 1078,
	MOBID_BLUE_PLANT,
	MOBID_GREEN_PLANT,
	MOBID_YELLOW_PLANT,
	MOBID_WHITE_PLANT,
	MOBID_SHINING_PLANT,
	MOBID_BLACK_MUSHROOM	= 1084,
	MOBID_MARINE_SPHERE		= 1142,
	MOBID_EMPERIUM			= 1288,
	MOBID_G_PARASITE		= 1555,
	MOBID_G_FLORA			= 1575,
	MOBID_G_HYDRA			= 1579,
	MOBID_G_MANDRAGORA		= 1589,
	MOBID_G_GEOGRAPHER		= 1590,
	MOBID_GUARDIAN_STONE1	= 1907,
	MOBID_GUARDIAN_STONE2,
	MOBID_SILVERSNIPER		= 2042,
	MOBID_MAGICDECOY_FIRE,
	MOBID_MAGICDECOY_WATER,
	MOBID_MAGICDECOY_EARTH,
	MOBID_MAGICDECOY_WIND,
	MOBID_ZANZOU			= 2308,
	MOBID_S_HORNET			= 2158,
	MOBID_S_GIANT_HORNET,
	MOBID_S_LUCIOLA_VESPA,
	MOBID_GUILD_SKILL_FLAG	= 20269,
	MOBID_ABR_BATTLE_WARIOR = 20834,
	MOBID_ABR_DUAL_CANNON,
	MOBID_ABR_MOTHER_NET,
	MOBID_ABR_INFINITY,
	MOBID_BIONIC_WOODENWARRIOR = 20848,
	MOBID_BIONIC_WOODEN_FAIRY,
	MOBID_BIONIC_CREEPER,
	MOBID_BIONIC_HELLTREE,
	MOBID_MOTHLIGHT = 31713,	// Custom: the light the Mothlight Brooch leaves
};

///Mob skill states.
enum MobSkillState {
	MSS_ANY = -1,
	MSS_IDLE,
	MSS_WALK,
	MSS_LOOT,
	MSS_DEAD,
	MSS_BERSERK, //Aggressive mob attacking
	MSS_ANGRY,   //Mob retaliating from being attacked.
	MSS_RUSH,    //Mob following a player after being attacked.
	MSS_FOLLOW,  //Mob following a player without being attacked.
	MSS_ANYTARGET,
};

enum MobDamageLogFlag
{
	MDLF_NORMAL = 0,
	MDLF_HOMUN,
	MDLF_PET,
	MDLF_SELF
};

enum e_size : uint8 {
	SZ_SMALL = 0,
	SZ_MEDIUM,
	SZ_BIG,
	SZ_ALL,
	SZ_MAX
};

/// Random Monster Groups
enum e_random_monster : uint16 {
	MOBG_BRANCH_OF_DEAD_TREE = 0,
	MOBG_PORING_BOX,
	MOBG_BLOODY_DEAD_BRANCH,
	MOBG_RED_POUCH_OF_SURPRISE,
	MOBG_CLASSCHANGE,
	MOBG_TAEKWON_MISSION,
	MOBG_MAX,
};

/// Random Monster Group Flags
enum e_random_monster_flags {
	RMF_NONE			= 0x00, ///< Apply no flags
	RMF_DB_RATE			= 0x01, ///< Apply the summon success chance found in the list (otherwise get any monster from the db)
	RMF_CHECK_MOB_LV	= 0x02, ///< Apply a monster level check
	RMF_MOB_NOT_BOSS	= 0x04, ///< Selected monster should not be a Boss type (except those from MOBG_BLOODY_DEAD_BRANCH)
	RMF_MOB_NOT_SPAWN	= 0x08, ///< Selected monster must have normal spawn
	RMF_MOB_NOT_PLANT	= 0x10, ///< Selected monster should not be a Plant type
	RMF_ALL				= 0xFF, ///< Apply all flags
};

enum e_mob_bosstype : uint8{
	BOSSTYPE_NONE,
	BOSSTYPE_MINIBOSS,
	BOSSTYPE_MVP
};

/// Elites are tougher, giant versions of a map's monsters that spawn with minions (see the elite_* battle settings).
enum e_mob_elite : uint8 {
	MOBELITE_NONE,
	MOBELITE_LEADER,
	MOBELITE_MINION
};

/// Modifiers an elite rolls (elite_extra_modifier_chance), shared with its minions and shown in its name.
/// Burning, Frigid, Shocking and Venomous set its element and exclude each other.
enum e_elite_modifier : uint16 {
	ELITEMOD_SWIFT = 0x001, // Moves 50% and attacks 33% faster
	ELITEMOD_STONESKIN = 0x002, // DEF and MDEF a third of the way to 99
	ELITEMOD_MIGHTY = 0x004, // Attack +50%
	ELITEMOD_VAMPIRIC = 0x008, // Heals 20% of the damage it deals
	ELITEMOD_THORNED = 0x010, // Returns 20% of melee damage
	ELITEMOD_BURNING = 0x020, // Fire; its hits have a 10% chance to cast Fire Bolt 3
	ELITEMOD_FRIGID = 0x040, // Water; its hits have a 5% chance to freeze
	ELITEMOD_SHOCKING = 0x080, // Wind; its hits have a 10% chance to cast Lightning Bolt 3
	ELITEMOD_VENOMOUS = 0x100, // Poison; its hits have a 15% chance to poison
	ELITEMOD_BLINKING = 0x200, // Teleports next to whoever hits it from 4 or more cells away, every 4 seconds at most
	// Every elite on a map with mf_possessed, on top of its random modifiers: sheds a spirit (elite_possessed_mob) at
	// each quarter of its HP lost
	ELITEMOD_POSSESSED = 0x400,
	// Every elite on a map with mf_overgrown, on top of its random modifiers: 20% more HP, but 20% slower
	ELITEMOD_OVERGROWN = 0x800,
	// Every elite on a map with mf_sporebound, on top of its random modifiers: it leaves a sleep cloud where it dies
	// (npc/custom/spore_hollow.txt)
	ELITEMOD_SPOREBOUND = 0x1000,
};

/// Monster Aegis AI types
enum e_aegis_monstertype : uint16 {
	MONSTER_TYPE_01 = 0x81,
	MONSTER_TYPE_02 = 0x83,
	MONSTER_TYPE_03 = 0x1089,
	MONSTER_TYPE_04 = 0x3885,
	MONSTER_TYPE_05 = 0x2085,
	MONSTER_TYPE_06 = 0,
	MONSTER_TYPE_07 = 0x108B,
	MONSTER_TYPE_08 = 0x7085,
	MONSTER_TYPE_09 = 0x3095,
	MONSTER_TYPE_10 = 0x84,
	MONSTER_TYPE_11 = 0x84,
	MONSTER_TYPE_12 = 0x2085,
	MONSTER_TYPE_13 = 0x308D,
	//MONSTER_TYPE_14
	//MONSTER_TYPE_15
	//MONSTER_TYPE_16
	MONSTER_TYPE_17 = 0x91,
	//MONSTER_TYPE_18
	MONSTER_TYPE_19 = 0x3095,
	MONSTER_TYPE_20 = 0x3295,
	MONSTER_TYPE_21 = 0x3695,
	//MONSTER_TYPE_22
	//MONSTER_TYPE_23
	MONSTER_TYPE_24 = 0xA1,
	MONSTER_TYPE_25 = 0x1,
	MONSTER_TYPE_26 = 0xB695,
	MONSTER_TYPE_27 = 0x8084,
	// Special AI
	MONSTER_TYPE_ABR_PASSIVE = 0x21,
	MONSTER_TYPE_ABR_OFFENSIVE = 0xA5,
};

/// Aegis monster class types
enum e_aegis_monsterclass : int8 {
	CLASS_NONE = -1,
	CLASS_NORMAL = 0,
	CLASS_BOSS,
	CLASS_GUARDIAN,
	CLASS_BATTLEFIELD = 4,
	CLASS_EVENT,
	CLASS_ALL,
	CLASS_MAX,
};

struct s_mob_skill {
	enum MobSkillState state;
	uint16 skill_id,skill_lv;
	int16 permillage;
	int32 casttime,delay;
	int16 cancel;
	int16 cond1;
	int64 cond2;
	int16 target;
	int32 val[5];
	int16 emotion;
	uint16 msg_id;
};

struct s_mob_chat {
	uint16 msg_id;
	uint32 color;
	std::string msg;
};

class MobChatDatabase : public TypesafeYamlDatabase<uint16, s_mob_chat> {
public:
	MobChatDatabase() : TypesafeYamlDatabase("MOB_CHAT_DB", 1) {

	}

	const std::string getDefaultLocation() override;
	uint64 parseBodyNode(const ryml::NodeRef& node) override;
};

struct s_mob_item_drop_ratio {
	t_itemid nameid;
	uint32 drop_ratio;
	std::vector<uint16> mob_ids;
};

class MobItemRatioDatabase : public TypesafeYamlDatabase<t_itemid, s_mob_item_drop_ratio> {
public:
	MobItemRatioDatabase() : TypesafeYamlDatabase("MOB_ITEM_RATIO_DB", 1) {

	}

	const std::string getDefaultLocation() override;
	uint64 parseBodyNode(const ryml::NodeRef& node) override;
};

struct spawn_info {
	uint16 mapindex;
	uint16 qty;
};

/// Loooitem struct
struct s_mob_lootitem {
	struct item item;	   ///< Item info
	uint16 mob_id; ///< ID of monster that dropped the item
	uint32 drop_rate; ///< Its chance to drop (flooritem_data::drop_rate)
};

/// Struct for monster's drop item
struct s_mob_drop {
	t_itemid nameid;
	uint32 rate;
	uint16 randomopt_group;
	bool steal_protected;
};

struct s_mob_db {
	uint32 id;
	std::string sprite;
	std::string name;
	std::string jname;
	t_exp base_exp;
	t_exp job_exp;
	t_exp mexp;
	uint16 range2;
	uint16 range3;
	std::vector<e_race2> race2;
	uint16 lv;
	std::vector<std::shared_ptr<s_mob_drop>> dropitem;
	std::vector<std::shared_ptr<s_mob_drop>> mvpitem;
	status_data status;
	view_data vd;
	uint32 option;
	std::vector<std::shared_ptr<s_mob_skill>> skill;
	uint16 damagetaken;
	uint8 side; // Custom: the army it fights for, 0 for none (battle_side)
	bool footing; // Custom: it loses its footing at half HP (mob_footing)
	bool unfinished; // Custom: it hardens against what touches it first (battle_first_touch)
	std::string older; // Custom: the AegisName of what it grows into (age.hpp), empty for nothing
	uint16 grows_into, grew_from; // Custom: that monster and the one that grows into this, 0 for nothing
	uint16 followers; // Custom: how many followers it gathers, for a small god (followed.hpp), 0 for the others
	uint8 ink; // Custom: what it does to a line of ink (e_ink_habit in ink.hpp)
	uint8 hat; // Custom: what it wears, and so what it does for the others (e_hat in hats.hpp)
	uint8 bolts; // Custom: where it runs off to (e_bolt in bolt.hpp)
	uint8 leaves; // Custom: what it leaves its family (e_leaves in family.hpp)
	t_itemid spills; // Custom: what each hit shakes out of it while it runs
	uint16 pricks; // Custom: the percent of their Max HP that a hit with a short-range weapon costs whoever hits it
	bool swaps; // Custom: whether a small god trades places with a follower when it's hit hard (followed.hpp)
	int8 shadow; // Custom: how many cells its shadow reaches (shadow.hpp), or SHADOW_BY_SIZE
	e_evening evening; // Custom: what it makes of the low sun (evening.hpp)
	e_drift drift; // Custom: what running water does with it (current.hpp)
	e_toy toy; // Custom: what kind of toy it is (toys.hpp)
	e_smith smith; // Custom: what it does in the Smithy (temper.hpp)
	e_ending ending; // Custom: what it does on the hilltop of the Last Anvil (ending.hpp)
	bool goes_back; // Custom: it goes back to where it was first hurt, on maps with MF_GOBACK (goback.hpp)
	uint8 votes; // Custom: how it votes on a motion (e_votes in motions.hpp)
	int32 group_id;
	std::string title;

	e_mob_bosstype get_bosstype() const;
	s_mob_db();
};

class MobDatabase : public TypesafeCachedYamlDatabase <uint32, s_mob_db> {
private:
	bool parseDropNode( std::string nodeName, const ryml::NodeRef& node, uint8 max, std::vector<std::shared_ptr<s_mob_drop>>& drops );

public:
	MobDatabase() : TypesafeCachedYamlDatabase("MOB_DB", 5, 1) {

	}

	const std::string getDefaultLocation() override;
	uint64 parseBodyNode(const ryml::NodeRef& node) override;
	void loadingFinished() override;
};

extern MobDatabase mob_db;

struct s_map_mob_drop{
	uint16 mob_id;
	std::shared_ptr<s_mob_drop> drop;
};

struct s_map_drops{
	uint16 mapid;
	std::unordered_map<uint16, std::shared_ptr<s_mob_drop>> globals;
	std::unordered_map<uint16, std::unordered_map<uint16, std::shared_ptr<s_mob_drop>>> specific;
};

class MapDropDatabase : public TypesafeYamlDatabase<uint16, s_map_drops>{
public:
	MapDropDatabase() : TypesafeYamlDatabase( "MAP_DROP_DB", 2 ){

	}

	const std::string getDefaultLocation() override;
	uint64 parseBodyNode( const ryml::NodeRef& node ) override;

private:
	bool parseDrop( const ryml::NodeRef& node, std::unordered_map<uint16, std::shared_ptr<s_mob_drop>>& drops );
};

extern MapDropDatabase map_drop_db;
extern std::unordered_map<uint16, std::vector<spawn_info>> mob_spawn_data;

struct s_dmglog{
	int32 id; //char id
	int64 dmg;
	int64 dmg_tanked; //Damage tanked from normal attacks of the monster, MVP is the player with highest dmg+dmg_tanked
	uint32 flag : 2; //0: Normal. 1: Homunc exp. 2: Pet exp
};

/// Custom: the damage a training dummy has counted, and the biggest single hit in it.
struct s_hit_count {
	int64 total, top;

	void add(int32 damage) {
		total += damage;
		if (damage > top)
			top = damage;
	}
};

/// Custom: when a monster's fight began and when it was last hurt. After MOB_FIGHT_REST without a hit, the next one begins
/// another.
constexpr t_tick MOB_FIGHT_REST = 30000;
struct s_fight {
	t_tick began = 0, hurt = 0;
};

struct mob_data : public block_list {
	struct unit_data  ud;
	struct view_data *vd;
	bool vd_changed;
	struct status_data status, *base_status; //Second one is in case of leveling up mobs, or tiny/large mobs.
	status_change sc;
	std::shared_ptr<s_mob_db> db;	//For quick data access (saves doing mob_db(md->mob_id) all the time) [Skotlex]
	char name[NAME_LENGTH];
	struct s_specialState {
		uint32 size : 2; //Small/Big monsters.
		enum mob_ai ai; //Special ai for summoned monsters.
		uint32 clone : 1;/* is clone? 1:0 */
	} special_state; //Special mob information that does not needs to be zero'ed on mob respawn.
	e_mob_elite elite; // Rolled again at each respawn
	uint16 elite_mods; // e_elite_modifier flags, rolled with elite
	t_tick elite_blink_tick; // When Blinking can teleport again
	uint8 possessed_spirits; // Spirits a Possessed elite has shed
	struct s_MobState {
		uint32 aggressive : 1; //Signals whether the mob AI is in aggressive mode or reactive mode. [Skotlex]
		uint32 steal_coin_flag : 1;
		uint32 soul_change_flag : 1; // Celest
		uint32 can_escape: 1;
		uint32 npc_killmonster: 1; //for new killmonster behavior
		uint32 rebirth: 1; // NPC_Rebirth used
		uint32 boss : 1;
		uint32 copy_master_mode : 1; ///< Whether the spawned monster should copy the master's mode.
		uint32 killevent : 1; // Custom: runs the OnNPCKillEvent labels after its own event label (UMOB_KILLEVENT)
		uint32 branch : 1; // Custom: a branch called it up, so its death counts toward no quest (UMOB_BRANCH)
		enum MobSkillState skillstate;
		unsigned char steal_flag; //number of steal tries (to prevent steal exploit on mobs with few items) [Lupus]
		unsigned char attacked_count; //For rude attacked.
		int32 provoke_flag; // Celest
	} state;
	struct guardian_data* guardian_data;
	std::deque<s_dmglog> dmglog;
	uint32 spotted_log[DAMAGELOG_SIZE];
	struct spawn_data *spawn; //Spawn data.
	int32 spawn_timer; //Required for Convex Mirror
	bool respawn_listed; // Custom: has a row in respawn_timer until it spawns again (#116)
	int16 centerX, centerY; // Spawn center of this individual monster
	struct s_mob_lootitem *lootitems;
	int16 mob_id;
	int32 level;
	int32 target_id,attacked_id,norm_attacked_id;
	int32 areanpc_id; //Required in OnTouchNPC (to avoid multiple area touchs)
	int32 bg_id; // BattleGround System

	t_tick next_walktime,next_thinktime,last_linktime,last_pcneartime,last_canmove,last_skillcheck;
	t_tick trickcasting; // Special state where you show a fake castbar while moving
	int16 move_fail_count;
	int16 lootitem_count;
	unsigned char walktoxy_fail_count; //Pathfinding succeeds but the actual walking failed (e.g. Icewall lock)

	int32 deletetimer;
	int32 master_id,master_dist;

	int8 skill_idx; // Index of last used skill from db->skill[]
	t_tick skilldelay[MAX_MOBSKILL];
	char npc_event[EVENT_NAME_LENGTH];
	char idle_event[EVENT_NAME_LENGTH];
	/**
	 * Did this monster summon something?
	 * Used to flag summon deletions, saves a worth amount of memory
	 **/
	bool can_summon;
	/**
	 * MvP Tombstone NPC ID
	 **/
	int32 tomb_nid;
	uint16 damagetaken;
	uint16 droprate; // Custom: the percent of its drop chances it keeps (UMOB_DROPRATE), 100 unless a script sets it
	uint16 exprate; // Custom: the percent of its base and job EXP it gives (UMOB_EXPRATE), 100 unless a script sets it
	uint16 from_afar; // Custom: the percent of the damage from far away that it takes (UMOB_FROMAFAR, meant.hpp), 100 unless a script sets it
	uint16 from_front; // Custom: the percent of the damage from in front that it takes (UMOB_FROMFRONT, meant.hpp), 100 unless a script sets it
	uint8 resist_ele; // Custom: the element it resists (UMOB_RESISTELE), with resist_rate
	uint8 resist_rate; // Custom: the percent less damage it takes from resist_ele (UMOB_RESISTRATE), 0 to 50
	uint8 hit_ele; // Custom: the element of the last attack that hurt it (UMOB_HITELEMENT)
	uint32 hp_mark; // Custom: the HP no hit takes it below until a script lifts it (UMOB_HPMARK), 0 for none
	uint32 duelist; // Custom: the account of the only player it fights and can be hurt by (UMOB_DUELIST), 0 for all
	uint8 side; // Custom: the army it fights for (UMOB_SIDE) instead of its monster's own, 0 for that one
	uint8 footing; // Custom: 0 while it stands, 1 once it slips and 2 once it has slid (mob_footing)
	int64 touches[2]; // Custom: the weapon and magic damage an unfinished boss has taken since it last hardened
	bool pile_landing; // Custom: what hit it while it was stopped is landing now (stopped.hpp)
	bool echo_landing; // Custom: an echo is landing on it now (echo.hpp)
	int32 wading; // Custom: the milliseconds it has been in gold water, or less than 0 for silver (age.hpp)
	int8 age; // Custom: 1 if it's old and -1 if it's young, for one that doesn't grow into another (age.hpp)
	uint8 goback; // Custom: whether it's still to go back to where it was first hurt (e_goback in goback.hpp)
	int32 image_nid; // Custom: the NPC that shows where that is
	t_tick ink_full; // Custom: until when it has had enough ink to drink
	s_hats hats; // Custom: what it wears, and whom it works for (hats.hpp)
	s_bolt bolt; // Custom: how it's getting away (bolt.hpp)
	s_heir heir; // Custom: what its family has left it (family.hpp)
	s_hallmark hallmark; // Custom: whether it's Hallmarked (struck.hpp)
	s_shadow shadow; // Custom: who pins it by its shadow (shadow.hpp)
	s_evening evening; // Custom: whether it has dropped yet (evening.hpp)
	s_risen risen; // Custom: how far it has risen (current.hpp)
	s_toy toy; // Custom: its color, and what it did last as a toy (toys.hpp)
	s_smith smith; // Custom: what it did last in the Smithy (temper.hpp)
	t_tick blocks_next; // Custom: when it can cut a player off again (ending.hpp)
	s_fight fight; // Custom: how long it has been fought (UMOB_FOUGHT)
	int32 family; // Custom: the number of the family a script has put it in (UMOB_FAMILY), or 0
	s_vote vote; // Custom: its vote on the motion that has been called (motions.hpp)
	int32 thread; // Custom: the thread it's tied to, or 0 (thread.hpp)
	s_faith faith; // Custom: the god it believes in, or how many believe in it (followed.hpp)
	bool dummy; // Custom: a training dummy (UMOB_DUMMY): no hit lowers its HP or, from it, kills, and it counts both
	s_hit_count hits_taken, hits_dealt; // Custom: what a training dummy has counted since a script last set UMOB_DUMMY
	s_hit_count hits_by_players; // Custom: hits_taken without those of allies, such as a homunculus

	uint8 army() const { return side != 0 ? side : db->side; }
	e_mob_bosstype get_bosstype() const;
	map_session_data* get_mvp_player(map_session_data* first_sd);
};

class MobAvailDatabase : public YamlDatabase {
public:
	MobAvailDatabase() : YamlDatabase("MOB_AVAIL_DB", 1) {

	}

	void clear() override{ };
	const std::string getDefaultLocation() override;
	uint64 parseBodyNode(const ryml::NodeRef& node) override;
};

struct s_randomsummon_entry {
	uint16 mob_id;
	uint32 rate;
};

struct s_randomsummon_group {
	uint16 random_id;
	uint16 default_mob_id;
	std::unordered_map<uint16, std::shared_ptr<s_randomsummon_entry>> list;
};

class MobSummonDatabase : public TypesafeYamlDatabase<uint16, s_randomsummon_group> {
public:
	MobSummonDatabase() : TypesafeYamlDatabase("MOB_SUMMONABLE_DB", 1) {

	}

	const std::string getDefaultLocation() override;
	uint64 parseBodyNode(const ryml::NodeRef& node) override;
};

enum e_mob_skill_target {
	MST_TARGET	=	0,
	MST_RANDOM,	//Random Target!
	MST_SELF,
	MST_FRIEND,
	MST_MASTER,
	MST_AROUND5,
	MST_AROUND6,
	MST_AROUND7,
	MST_AROUND8,
	MST_AROUND1,
	MST_AROUND2,
	MST_AROUND3,
	MST_AROUND4,
	MST_AROUND	=	MST_AROUND4,
};

enum e_mob_skill_condition {
	MSC_ALWAYS	=	0x0000,
	MSC_MYHPLTMAXRATE,
	MSC_MYHPINRATE,
	MSC_FRIENDHPLTMAXRATE,
	MSC_FRIENDHPINRATE,
	MSC_MYSTATUSON,
	MSC_MYSTATUSOFF,
	MSC_FRIENDSTATUSON,
	MSC_FRIENDSTATUSOFF,
	MSC_ATTACKPCGT,
	MSC_ATTACKPCGE,
	MSC_SLAVELT,
	MSC_SLAVELE,
	MSC_CLOSEDATTACKED,
	MSC_LONGRANGEATTACKED,
	MSC_AFTERSKILL,
	MSC_SKILLUSED,
	MSC_CASTTARGETED,
	MSC_RUDEATTACKED,
	MSC_MASTERHPLTMAXRATE,
	MSC_MASTERATTACKED,
	MSC_ALCHEMIST,
	MSC_SPAWN,
	MSC_MOBNEARBYGT,
	MSC_GROUNDATTACKED,
	MSC_DAMAGEDGT,
	MSC_TRICKCASTING,
};

// The data structures for storing delayed item drops
struct s_item_drop{
	struct item item_data;
	uint16 mob_id;
	enum bl_type src_type;
	int32 owner; ///< Char ID of the party member this personal loot is for (personal_loot_time), or 0
	uint32 drop_rate; ///< Its chance to drop (flooritem_data::drop_rate)
};

struct s_item_drop_list{
	// coordinates
	int16 m, x, y;
	// charid's of players with higher pickup priority
	int32 first_charid, second_charid, third_charid;
	std::vector<std::shared_ptr<s_item_drop>> items;
};

uint16 mobdb_searchname(const char * const str);
std::shared_ptr<s_mob_db> mobdb_search_aegisname( const char* str );
uint16 mobdb_searchname_array(const char *str, uint16 * out, uint16 size);
int32 mobdb_checkid(const int32 id);
struct view_data* mob_get_viewdata(int32 mob_id);
void mob_set_dynamic_viewdata( mob_data* md );
void mob_free_dynamic_viewdata( mob_data* md );

mob_data *mob_once_spawn_sub(block_list *bl, int16 m, int16 x, int16 y, const char *mobname, int32 mob_id, const char *event, uint32 size, enum mob_ai ai);

int32 mob_once_spawn(map_session_data* sd, int16 m, int16 x, int16 y,
	const char* mobname, int32 mob_id, int32 amount, const char* event, uint32 size, enum mob_ai ai);

int32 mob_once_spawn_area(map_session_data* sd, int16 m,
	int16 x0, int16 y0, int16 x1, int16 y1, const char* mobname, int32 mob_id, int32 amount, const char* event, uint32 size, enum mob_ai ai);

bool mob_ksprotected (block_list *src, block_list *target);

int32 mob_spawn_guardian(const char* mapname, int16 x, int16 y, const char* mobname, int32 mob_id, const char* event, int32 guardian, bool has_index);	// Spawning Guardians [Valaris]
int32 mob_spawn_bg(const char* mapname, int16 x, int16 y, const char* mobname, int32 mob_id, const char* event, uint32 bg_id);
int32 mob_guardian_guildchange(mob_data *md); //Change Guardian's ownership. [Skotlex]

int32 mob_randomwalk(mob_data *md,t_tick tick);
int32 mob_warpchase(mob_data *md, block_list *target);
void mob_setstate(mob_data& md, MobSkillState skillstate);
bool mob_ai_sub_hard_attacktimer(mob_data &md, t_tick tick);
TIMER_FUNC(mob_attacked);
TIMER_FUNC(mob_norm_attacked);
int32 mob_target(mob_data *md,block_list *bl,int32 dist);
bool mob_randomtarget(mob_data& md, int32& target_id);
int32 mob_unlocktarget(mob_data *md, t_tick tick);
mob_data* mob_spawn_dataset(struct spawn_data *data);
int32 mob_spawn(mob_data *md);
TIMER_FUNC(mob_delayspawn);
int32 mob_setdelayspawn(mob_data *md);
bool mob_is_ordinary(const spawn_data &spawn);
/// How long it takes until the next hit on a monster with Pricks hurts, in milliseconds
constexpr t_tick MOB_PRICKS = 500;
void mob_prick(mob_data &md, map_session_data &sd, t_tick tick);
void mob_spill(mob_data &md, block_list &src, t_itemid nameid);
int32 mob_parse_dataset(struct spawn_data *data);
void mob_log_damage(mob_data* md, block_list* src, int64 damage, int64 damage_tanked = 0);
void mob_damage(mob_data *md, block_list *src, int32 damage);
int32 mob_elite_modifier_count(const mob_data& md);
int32 mob_elite_reward_rate(const mob_data& md);
void mob_elite_hit(mob_data& md, block_list& target, int64 damage, uint16 skill_id, t_tick tick);
void mob_elite_struck(mob_data& md, block_list& src, t_tick tick);
void mob_elite_damaged(mob_data& md);
bool mob_elite_exorcised(const mob_data& md);
bool mob_from_branch(const mob_data& md);
void mob_make_elite(mob_data& md, int32 mods);
int32 mob_dead(mob_data *md, block_list *src, int32 type);
void mob_revive(mob_data *md, uint32 hp);
void mob_heal(mob_data *md,uint32 heal);

void mob_clear_spawninfo();
void do_init_mob(void);
void do_final_mob(bool is_reload);

TIMER_FUNC(mob_timer_delete);
int32 mob_deleteslave(mob_data *md);

int32 mob_random_class ( const int32 *value, size_t count );
int32 mob_get_random_id(int32 type, enum e_random_monster_flags flag, int32 lv);
int32 mob_class_change(mob_data *md,int32 mob_id);
int32 mob_warpslave(block_list *bl, int32 range);
int32 mob_linksearch(block_list *bl,va_list ap);

bool mob_chat_display_message( const mob_data& md, uint16 msg_id );
void mobskill_delay(mob_data& md, t_tick tick);
bool mobskill_use(mob_data *md,t_tick tick,int32 event, int64 damage = 0);
int32 mobskill_event(mob_data *md,block_list *src,t_tick tick, int32 flag, int64 damage = 0);
void mob_set_delay(mob_data& md, t_tick tick, e_delay_event event);
int32 mob_summonslave(mob_data *md2,int32 *value,int32 amount,uint16 skill_id);
int32 mob_countslave(block_list *bl);
int32 mob_count_sub(block_list *bl, va_list ap);
int32 mob_removeslaves(block_list* bl);

int32 mob_is_clone(int32 mob_id);

int32 mob_clone_spawn(map_session_data *sd, int16 m, int16 x, int16 y, const char *event, int32 master_id, enum e_mode mode, int32 flag, uint32 duration);
int32 mob_clone_delete(mob_data *md);

void mob_reload_itemmob_data(void);
void mob_reload(void);
void mob_add_spawn(uint16 mob_id, const struct spawn_info& new_spawn);
const std::vector<spawn_info> mob_get_spawns(uint16 mob_id);
bool mob_has_spawn(uint16 mob_id);

int32 mob_getdroprate(block_list *src, std::shared_ptr<s_mob_db> mob, int32 base_rate, int32 drop_modifier,
	mob_data* md = nullptr, int32 factor = 1, int32 luck = 0);
void mob_count_drop(map_session_data& sd, const char* name, uint16 mob_id, t_itemid nameid, int32 value);

// MvP Tomb System
int32 mvptomb_setdelayspawn(npc_data *nd);
TIMER_FUNC(mvptomb_delayspawn);
npc_data *mob_npc_create(const mob_data &md, int32 class_, const char *name, npc_subtype subtype);
void mob_npc_remove(int32 &npc_id);
void mvptomb_create(mob_data *md, char *killer, time_t time);
void mvptomb_destroy(mob_data *md);

void mob_setdropitem_option( item& itm, const std::shared_ptr<s_mob_drop>& mobdrop );
t_itemid mob_foil_card( t_itemid nameid );
void mob_copy_announce( const map_session_data& sd, t_itemid nameid, bool elite );

#define CHK_MOBSIZE(size) ((size) >= SZ_SMALL && (size) < SZ_MAX) /// Check valid Monster Size

#endif /* MOB_HPP */
