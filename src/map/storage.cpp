// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "storage.hpp"

#include <algorithm>
#include <cstdlib>
#include <cstring>
#include <map>
#include <string>

#include <common/cbasetypes.hpp>
#include <common/nullpo.hpp>
#include <common/showmsg.hpp>
#include <common/utilities.hpp>

#include "battle.hpp"
#include "chrif.hpp"
#include "clif.hpp"
#include "guild.hpp"
#include "intif.hpp"
#include "itemdb.hpp"
#include "log.hpp"
#include "map.hpp" // map_session_data
#include "packets.hpp"
#include "pc.hpp"
#include "pc_groups.hpp"

using namespace rathena;

std::unordered_map<uint16, std::shared_ptr<struct s_storage_table>> storage_db;

///Databases of guild_storage : int32 guild_id -> struct guild_storage
std::map<int32, struct s_storage> guild_storage_db;

/**
 * Get storage name
 * @param id Storage ID
 * @return Storage name or "Storage" if not found
 **/
const char *storage_getName(uint8 id) {
	std::shared_ptr<struct s_storage_table> storage = util::umap_find( storage_db, (uint16)id );

	if( storage ){
		return storage->name;
	}

	return "Storage";
}

/**
 * Check if sotrage ID is valid
 * @param id Storage ID
 * @return True:Valid, False:Invalid
 **/
bool storage_exists(uint8 id) {
	return util::umap_find( storage_db, (uint16)id ) != nullptr;
}

/**
 * The group an item sorts into when storage is sorted by kind: usables, ammunition, materials, weapons, armor, cards,
 * pet eggs and pet armor, then items missing from the item database.
 */
static int32 storage_kind_rank( const std::shared_ptr<item_data>& data ){
	if( data == nullptr )
		return 7;

	switch( static_cast<item_types>( data->type ) ){
		case IT_HEALING:
		case IT_USABLE:
		case IT_DELAYCONSUME:
		case IT_CASH:
			return 0;
		case IT_AMMO:
			return 1;
		case IT_ETC:
			return 2;
		case IT_WEAPON:
			return 3;
		case IT_ARMOR:
		case IT_SHADOWGEAR:
			return 4;
		case IT_CARD:
			return 5;
		default:
			return 6;
	}
}

/**
 * Sorts a storage the player is opening, if client_sort_storage is on, in the order the account chose
 * (STORAGE_SORT_VAR, e_storage_sort). The client hides an unidentified item's name, so when sorting by kind or by
 * name, unidentified items follow the identified ones (of their kind, when sorting by kind), by item number. Empty
 * slots go last, and stacks that tie keep their order.
 * @param sd : the player opening the storage
 * @param items : list of items to sort
 * @param size : number of item in list
 */
void storage_sortitem( map_session_data& sd, struct item* items, uint32 size ){
	nullpo_retv(items);

	if( !battle_config.client_sort_storage )
		return;

	int64 mode = pc_readaccountreg( &sd, add_str( STORAGE_SORT_VAR ) );

	std::stable_sort( items, items + size, [mode]( const struct item& a, const struct item& b ){
		bool a_empty = a.nameid == 0 || a.amount == 0;
		bool b_empty = b.nameid == 0 || b.amount == 0;

		if( a_empty || b_empty )
			return !a_empty && b_empty;
		if( mode == STORAGE_SORT_ID || ( a.nameid == b.nameid && a.identify == b.identify ) )
			return a.nameid < b.nameid;

		std::shared_ptr<item_data> a_data = item_db.find( a.nameid );
		std::shared_ptr<item_data> b_data = item_db.find( b.nameid );
		int32 a_rank = storage_kind_rank( a_data );
		int32 b_rank = storage_kind_rank( b_data );

		if( mode == STORAGE_SORT_KIND && a_rank != b_rank )
			return a_rank < b_rank;
		if( a.identify != b.identify )
			return a.identify > b.identify;
		if( !a.identify )
			return a.nameid < b.nameid;

		const char* a_name = a_data == nullptr ? "" : a_data->ename.c_str();
		const char* b_name = b_data == nullptr ? "" : b_data->ename.c_str();
		int32 by_name = strcmpi( a_name, b_name );

		return by_name != 0 ? by_name < 0 : a.nameid < b.nameid;
	} );
}

/**
 * Initiate storage module
 * Called from map.cpp::do_init()
 */
void do_init_storage(void)
{
}

/**
 * Destroy storage module
 * @author : [MC Cameri]
 * Called from map.cpp::do_final()
 */
void do_final_storage(void)
{
	guild_storage_db.clear();
	storage_db.clear();
}

/**
 * Function to be invoked upon server reconnection to char. To save all 'dirty' storages
 * @author [Skotlex]
 */
void do_reconnect_storage(void){
	for( const auto& entry : guild_storage_db ){
		struct s_storage stor = entry.second;

		// Save closed storages.
		if( stor.dirty && stor.status == 0 ){
			storage_guild_storagesave(0, stor.id, 0);
		}
	}
}

/**
 * Player attempt tp open his storage.
 * @param sd : player
 * @return  0:success, 1:fail
 */
int32 storage_storageopen(map_session_data *sd)
{
	nullpo_ret(sd);

	if(sd->state.storage_flag)
		return 1; //Already open?

	if( !pc_can_give_items(sd) ) { // check is this GM level is allowed to put items to storage
		clif_displaymessage( sd->fd, msg_txt( sd, 246 ) ); // Your GM level doesn't authorize you to perform this action.
		return 1;
	}

	sd->state.storage_flag = 1;
	storage_sortitem(*sd, sd->storage.u.items_storage, ARRAYLENGTH(sd->storage.u.items_storage));
	clif_storagelist(sd, sd->storage.u.items_storage, ARRAYLENGTH(sd->storage.u.items_storage), storage_getName(0));
	clif_updatestorageamount(*sd, sd->storage.amount, sd->storage.max_amount);

	return 0;
}

/**
 * Check if 2 item a and b have same values
 * @param a : item 1
 * @param b : item 2
 * @return 1:same, 0:are different
 */
int32 compare_item(struct item *a, struct item *b)
{
	if( a->nameid == b->nameid &&
		a->identify == b->identify &&
		a->refine == b->refine &&
		a->attribute == b->attribute &&
		a->expire_time == b->expire_time &&
		a->bound == b->bound &&
		a->unique_id == b->unique_id
		)
	{
		int32 i;

		for (i = 0; i < MAX_SLOTS && (a->card[i] == b->card[i]); i++);

		return (i == MAX_SLOTS);
	}

	return 0;
}

/**
 * Check if item can be added to storage
 * @param stor Storage data
 * @param idx Index item from inventory/cart
 * @param items List of items from inventory/cart
 * @param amount Amount of item will be added
 * @param max_num Max inventory/cart
 * @return @see enum e_storage_add
 **/
static enum e_storage_add storage_canAddItem(struct s_storage *stor, int32 idx, struct item items[], int32 amount, int32 max_num) {
	if (idx < 0 || idx >= max_num)
		return STORAGE_ADD_INVALID;

	if (items[idx].nameid <= 0)
		return STORAGE_ADD_INVALID; // No item on that spot

	if (amount < 1 || amount > items[idx].amount)
		return STORAGE_ADD_INVALID;

	if (itemdb_ishatched_egg(&items[idx]))
		return STORAGE_ADD_INVALID;

	if (!stor->state.put)
		return STORAGE_ADD_NOACCESS;

	return STORAGE_ADD_OK;
}

/**
 * Check if item can be moved from storage
 * @param stor Storage data
 * @param idx Index from storage
 * @param amount Number of item
 * @return @see enum e_storage_add
 **/
static enum e_storage_add storage_canGetItem(struct s_storage *stor, int32 idx, int32 amount) {
	// If last index check is sd->storage_size, if player isn't VIP anymore but there's item, player can't take it
	// Example the storage size when not VIP anymore is 350/300, player still can take the 301st~349th item.
	if( idx < 0 || idx >= ARRAYLENGTH(stor->u.items_storage) )
		return STORAGE_ADD_INVALID;

	if( stor->u.items_storage[idx].nameid <= 0 )
		return STORAGE_ADD_INVALID; //Nothing there

	if( amount < 1 || amount > stor->u.items_storage[idx].amount )
		return STORAGE_ADD_INVALID;

	if (!stor->state.get)
		return STORAGE_ADD_NOACCESS;

	return STORAGE_ADD_OK;
}

/**
 * Make a player add an item to his storage
 * @param sd : player
 * @param stor : Storage data
 * @param item_data : item to add
 * @param amount : quantity of items
 * @param notify : whether to tell the client, false for a storage whose window isn't open (custom, #150)
 * @return 0:success, 1:failed, 2:failed because of room or stack checks
 */
static int32 storage_additem(map_session_data* sd, struct s_storage *stor, struct item *it, int32 amount,
	bool notify = true)
{
	struct item_data *data;
	int32 i;

	if( it->nameid == 0 || amount <= 0 )
		return 1;

	data = itemdb_search(it->nameid);

	if( data->stack.storage && amount > data->stack.amount ) // item stack limitation
		return 2;

	if( !itemdb_canstore(it, pc_get_group_level(sd)) ) { // Check if item is storable. [Skotlex]
		if (notify)
			clif_displaymessage (sd->fd, msg_txt(sd,264));
		return 1;
	}

	if( (it->bound > BOUND_ACCOUNT) && !pc_can_give_bounded_items(sd) ) {
		if (notify)
			clif_displaymessage(sd->fd, msg_txt(sd,294));
		return 1;
	}

	if( itemdb_isstackable2(data) ) { // Stackable
		for( i = 0; i < stor->max_amount; i++ ) {
			if( compare_item(&stor->u.items_storage[i], it) ) { // existing items found, stack them
				if( amount > MAX_AMOUNT - stor->u.items_storage[i].amount || ( data->stack.storage && amount > data->stack.amount - stor->u.items_storage[i].amount ) )
					return 2;

				stor->u.items_storage[i].amount += amount;
				stor->dirty = true;
				if (notify)
					clif_storageitemadded(sd,&stor->u.items_storage[i],i,amount);

				return 0;
			}
		}
	}

	if( stor->amount >= stor->max_amount )
		return 2;

	// find free slot
	ARR_FIND( 0, stor->max_amount, i, stor->u.items_storage[i].nameid == 0 );
	if( i >= stor->max_amount )
		return 2;

	// add item to slot
	memcpy(&stor->u.items_storage[i],it,sizeof(stor->u.items_storage[0]));
	stor->amount++;
	stor->u.items_storage[i].amount = amount;
	stor->dirty = true;
	if (notify) {
		clif_storageitemadded(sd,&stor->u.items_storage[i],i,amount);
		clif_updatestorageamount(*sd, stor->amount, stor->max_amount);
	}

	return 0;
}

/**
 * Make a player delete an item from his storage
 * @param sd : player
 * @param n : idx on storage to remove the item from
 * @param amount :number of item to remove
 * @return 0:success, 1:fail
 */
int32 storage_delitem(map_session_data* sd, struct s_storage *stor, int32 index, int32 amount)
{
	if( stor->u.items_storage[index].nameid == 0 || stor->u.items_storage[index].amount < amount )
		return 1;

	stor->u.items_storage[index].amount -= amount;
	stor->dirty = true;

	if( stor->u.items_storage[index].amount == 0 ) {
		memset(&stor->u.items_storage[index],0,sizeof(stor->u.items_storage[0]));
		stor->amount--;
		if( sd->state.storage_flag == 1 || sd->state.storage_flag == 3 )
			clif_updatestorageamount(*sd, stor->amount, stor->max_amount);
	}

	if( sd->state.storage_flag == 1 || sd->state.storage_flag == 3 )
		clif_storageitemremoved( *sd, index, amount );

	return 0;
}

/**
 * Add an item to the storage from the inventory.
 * @param sd : player
 * @param stor : Storage data
 * @param index : inventory index to take the item from
 * @param amount : number of item to take
 * @return 0:fail, 1:success
 */
void storage_storageadd(map_session_data* sd, struct s_storage *stor, int32 index, int32 amount)
{
	enum e_storage_add result;

	nullpo_retv(sd);

	result = storage_canAddItem(stor, index, sd->inventory.u.items_inventory, amount, MAX_INVENTORY);
	if (result == STORAGE_ADD_INVALID)
		return;
	else if (result == STORAGE_ADD_OK) {
		switch( storage_additem(sd, stor, &sd->inventory.u.items_inventory[index], amount) ){
			case 0:
				pc_delitem(sd,index,amount,0,4,LOG_TYPE_STORAGE);
				return;
			case 1:
				break;
			case 2:
				result = STORAGE_ADD_NOROOM;
				break;
		}
	}

	clif_storageitemremoved( *sd, index, 0 );
	clif_dropitem( *sd, index, 0 );
}

/**
 * Retrieve an item from the storage into inventory
 * @param sd : player
 * @param index : storage index to take the item from
 * @param amount : number of item to take
 * @return 0:fail, 1:success
 */
void storage_storageget(map_session_data *sd, struct s_storage *stor, int32 index, int32 amount, bool favorite)
{
	unsigned char flag = 0;
	enum e_storage_add result;

	nullpo_retv(sd);

	result = storage_canGetItem(stor, index, amount);
	if (result != STORAGE_ADD_OK)
		return;

	if ((flag = pc_additem(sd,&stor->u.items_storage[index],amount,LOG_TYPE_STORAGE, favorite)) == ADDITEM_SUCCESS)
		storage_delitem(sd,stor,index,amount);
	else {
		clif_storageitemremoved( *sd, index, 0 );
		clif_additem(sd,0,0,flag);
	}
}

/**
 * Move an item from cart to storage.
 * @param sd : player
 * @param stor : Storage data
 * @param index : cart index to take the item from
 * @param amount : number of item to take
 * @return 0:fail, 1:success
 */
void storage_storageaddfromcart(map_session_data *sd, struct s_storage *stor, int32 index, int32 amount)
{
	enum e_storage_add result;
	nullpo_retv(sd);

	if (sd->state.prevend) {
		return;
	}

	result = storage_canAddItem(stor, index, sd->cart.u.items_cart, amount, MAX_CART);
	if (result == STORAGE_ADD_INVALID)
		return;
	else if (result == STORAGE_ADD_OK) {
		switch( storage_additem(sd, stor, &sd->cart.u.items_cart[index], amount) ){
			case 0:
				pc_cart_delitem(sd,index,amount,0,LOG_TYPE_STORAGE);
				return;
			case 1:
				break;
			case 2:
				result = STORAGE_ADD_NOROOM;
				break;
		}
	}

	clif_storageitemremoved( *sd, index, 0 );
	clif_dropitem( *sd, index, 0 );
}

/**
 * Get from Storage to the Cart inventory
 * @param sd : player
 * @param stor : Storage data
 * @param index : storage index to take the item from
 * @param amount : number of item to take
 * @return 0:fail, 1:success
 */
void storage_storagegettocart(map_session_data* sd, struct s_storage *stor, int32 index, int32 amount)
{
	unsigned char flag = 0;
	enum e_storage_add result;

	nullpo_retv(sd);

	if (sd->state.prevend) {
		return;
	}

	result = storage_canGetItem(stor, index, amount);
	if (result != STORAGE_ADD_OK)
		return;

	if ((flag = pc_cart_additem(sd,&stor->u.items_storage[index],amount,LOG_TYPE_STORAGE)) == 0)
		storage_delitem(sd,stor,index,amount);
	else {
		clif_storageitemremoved( *sd, index, 0 );
		if (flag == ADDITEM_INVALID)
			clif_cart_additem_ack( *sd, ADDITEM_TO_CART_FAIL_WEIGHT );
		else
			clif_cart_additem_ack( *sd, ADDITEM_TO_CART_FAIL_COUNT );
	}
}

/**
 * Request to save storage
 * @param sd: Player who has the storage
 */
void storage_storagesave(map_session_data *sd)
{
	nullpo_retv(sd);

	intif_storage_save(sd, &sd->storage);
}

/**
 * Make player close his storage
 * @param sd: Player who has the storage
 * @author [massdriller] / modified by [Valaris]
 */
void storage_storageclose(map_session_data *sd)
{
	nullpo_retv(sd);

	if (sd->storage.dirty) {
		if (save_settings&CHARSAVE_STORAGE)
			chrif_save(sd, CSAVE_INVENTORY|CSAVE_CART);
		else
			storage_storagesave(sd);
	}
	
	if( sd->state.storage_flag == 1 ){
		sd->state.storage_flag = 0;
		clif_storageclose( *sd );
	}
}

/**
 * Force closing the storage for player without displaying result
 * (example when quitting the game)
 * @param sd : player to close storage
 * @param flag :
 *  1: Character is quitting
 *	2(x): Character is changing map-servers 
 */
void storage_storage_quit(map_session_data* sd, int32 flag)
{
	nullpo_retv(sd);

	if (save_settings&CHARSAVE_STORAGE)
		chrif_save(sd, CSAVE_INVENTORY|CSAVE_CART);
	else
		storage_storagesave(sd);
}

/**
 * Retrieve the guild_storage of a guild
 * will create a new storage if none found for the guild
 * @param guild_id : id of the guild
 * @return s_storage
 */
struct s_storage *guild2storage(int32 guild_id)
{
	struct s_storage *gs;

	if (guild_search(guild_id) == nullptr)
		return nullptr;

	gs = guild2storage2(guild_id);
	
	if( gs == nullptr ){
		gs = &guild_storage_db[guild_id];
		gs->id = guild_id;
		gs->type = TABLE_GUILD_STORAGE;
	}

	return gs;
}

/**
 * See if the guild_storage exist in db and fetch it if it's the case
 * @author : [Skotlex]
 * @param guild_id : guild_id to search the storage
 * @return s_storage or nullptr
 */
struct s_storage *guild2storage2(int32 guild_id){
	return util::map_find( guild_storage_db, guild_id );
}

/**
 * Delete a guild_storage and remove it from db
 * @param guild_id : guild to remove the storage from
 */
void storage_guild_delete(int32 guild_id)
{
	guild_storage_db.erase(guild_id);
}

/**
 * Attempt to open guild storage for player
 * @param sd : player
 * @return 0 : success, 1 : fail, 2 : no guild found
 */
char storage_guild_storageopen(map_session_data* sd)
{
	struct s_storage *gstor;

	nullpo_ret(sd);

	if(sd->status.guild_id <= 0)
		return GSTORAGE_NO_GUILD;

#ifdef OFFICIAL_GUILD_STORAGE
	uint16 level = guild_checkskill(sd->guild->guild, GD_GUILD_STORAGE);

	if (level == 0)
		return GSTORAGE_NO_STORAGE; // Can't open storage if the guild has not learned the skill

	uint16 max = 100 + level * 100; // Lv1..5 => 200..600
#endif

	if (sd->state.storage_flag == 2)
		return GSTORAGE_ALREADY_OPEN; // Guild storage already open.
	else if (sd->state.storage_flag)
		return GSTORAGE_STORAGE_ALREADY_OPEN; // Can't open both storages at a time.

#if PACKETVER >= 20140205
	int32 pos;

	if ((pos = guild_getposition(*sd)) < 0 || !(sd->guild->guild.position[pos].mode&GUILD_PERM_STORAGE))
		return GSTORAGE_NO_PERMISSION; // Guild member doesn't have permission
#endif

	if( !pc_can_give_items(sd) ) { //check is this GM level can open guild storage and store items [Lupus]
		clif_displaymessage( sd->fd, msg_txt( sd, 246 ) ); // Your GM level doesn't authorize you to perform this action.
		return GSTORAGE_ALREADY_OPEN;
	}

	if((gstor = guild2storage2(sd->status.guild_id)) == nullptr
#ifdef OFFICIAL_GUILD_STORAGE
		|| (gstor->max_amount != max)
#endif
	) {
		intif_request_guild_storage(sd->status.account_id,sd->status.guild_id);
		return GSTORAGE_OPEN;
	}

	if(gstor->status)
		return GSTORAGE_ALREADY_OPEN;

	if( gstor->lock )
		return GSTORAGE_ALREADY_OPEN;

	gstor->status = true;
	sd->state.storage_flag = 2;
	storage_sortitem(*sd, gstor->u.items_guild, ARRAYLENGTH(gstor->u.items_guild));
	clif_storagelist(sd, gstor->u.items_guild, ARRAYLENGTH(gstor->u.items_guild), "Guild Storage");
	clif_updatestorageamount(*sd, gstor->amount, gstor->max_amount);

	return GSTORAGE_OPEN;
}

void storage_guild_log( map_session_data* sd, struct item* item, int16 amount ){
	int32 i;
	SqlStmt stmt{ *mmysql_handle };
	StringBuf buf;
	StringBuf_Init(&buf);

	StringBuf_Printf(&buf, "INSERT INTO `%s` (`time`, `guild_id`, `char_id`, `name`, `nameid`, `amount`, `identify`, `refine`, `attribute`, `unique_id`, `bound`, `enchantgrade`", guild_storage_log_table);
	for (i = 0; i < MAX_SLOTS; ++i)
		StringBuf_Printf(&buf, ", `card%d`", i);
	for (i = 0; i < MAX_ITEM_RDM_OPT; ++i) {
		StringBuf_Printf(&buf, ", `option_id%d`", i);
		StringBuf_Printf(&buf, ", `option_val%d`", i);
		StringBuf_Printf(&buf, ", `option_parm%d`", i);
	}
	StringBuf_Printf(&buf, ") VALUES(NOW(),'%u','%u', '%s', '%u', '%d','%d','%d','%d','%" PRIu64 "','%d','%d'",
		sd->status.guild_id, sd->status.char_id, sd->status.name, item->nameid, amount, item->identify, item->refine,item->attribute, item->unique_id, item->bound, item->enchantgrade);

	for (i = 0; i < MAX_SLOTS; i++)
		StringBuf_Printf(&buf, ",'%u'", item->card[i]);
	for (i = 0; i < MAX_ITEM_RDM_OPT; i++)
		StringBuf_Printf(&buf, ",'%d','%d','%d'", item->option[i].id, item->option[i].value, item->option[i].param);
	StringBuf_Printf(&buf, ")");

	if (SQL_SUCCESS != stmt.PrepareStr(StringBuf_Value(&buf)) || SQL_SUCCESS != stmt.Execute())
		SqlStmt_ShowDebug(stmt);
}

enum e_guild_storage_log storage_guild_log_read_sub( map_session_data* sd, std::vector<struct guild_log_entry>& log, uint32 max ){
	StringBuf buf;
	int32 j;

	StringBuf_Init(&buf);

	StringBuf_AppendStr(&buf, "SELECT `id`, `time`, `name`, `amount`");
	StringBuf_AppendStr(&buf, " , `nameid`, `identify`, `refine`, `attribute`, `expire_time`, `bound`, `unique_id`, `enchantgrade`");
	for (j = 0; j < MAX_SLOTS; ++j)
		StringBuf_Printf(&buf, ", `card%d`", j);
	for (j = 0; j < MAX_ITEM_RDM_OPT; ++j) {
		StringBuf_Printf(&buf, ", `option_id%d`", j);
		StringBuf_Printf(&buf, ", `option_val%d`", j);
		StringBuf_Printf(&buf, ", `option_parm%d`", j);
	}
	StringBuf_Printf(&buf, " FROM `%s` WHERE `guild_id`='%u'", guild_storage_log_table, sd->status.guild_id );
	StringBuf_Printf(&buf, " ORDER BY `time` DESC LIMIT %u", max);

	SqlStmt stmt{ *mmysql_handle };
	if( SQL_ERROR == stmt.PrepareStr(StringBuf_Value(&buf)) ||
		SQL_ERROR == stmt.Execute() )
	{
		SqlStmt_ShowDebug(stmt);

		return GUILDSTORAGE_LOG_FAILED;
	}

	struct guild_log_entry entry;

	// General data
	stmt.BindColumn(0, SQLDT_UINT32, &entry.id);
	stmt.BindColumn(1, SQLDT_STRING, &entry.time, sizeof(entry.time));
	stmt.BindColumn(2, SQLDT_STRING, &entry.name, sizeof(entry.name));
	stmt.BindColumn(3, SQLDT_INT16, &entry.amount);

	// Item data
	stmt.BindColumn(4, SQLDT_UINT32, &entry.item.nameid);
	stmt.BindColumn(5, SQLDT_CHAR, &entry.item.identify);
	stmt.BindColumn(6, SQLDT_CHAR, &entry.item.refine);
	stmt.BindColumn(7, SQLDT_CHAR, &entry.item.attribute);
	stmt.BindColumn(8, SQLDT_UINT32, &entry.item.expire_time);
	stmt.BindColumn(9, SQLDT_UINT32, &entry.item.bound);
	stmt.BindColumn(10, SQLDT_UINT64, &entry.item.unique_id);
	stmt.BindColumn(11, SQLDT_INT8, &entry.item.enchantgrade);
	for( j = 0; j < MAX_SLOTS; ++j )
		stmt.BindColumn(12+j, SQLDT_UINT32, &entry.item.card[j]);
	for( j = 0; j < MAX_ITEM_RDM_OPT; ++j ) {
		stmt.BindColumn(12+MAX_SLOTS+j*3, SQLDT_INT16, &entry.item.option[j].id);
		stmt.BindColumn(12+MAX_SLOTS+j*3+1, SQLDT_INT16, &entry.item.option[j].value);
		stmt.BindColumn(12+MAX_SLOTS+j*3+2, SQLDT_CHAR, &entry.item.option[j].param);
	}

	log.reserve(max);

	while( SQL_SUCCESS == stmt.NextRow() ){
		log.push_back( entry );
	}

	Sql_FreeResult(mmysql_handle);

	if( log.empty() ){
		return GUILDSTORAGE_LOG_EMPTY;
	}

	return GUILDSTORAGE_LOG_FINAL_SUCCESS;
}

enum e_guild_storage_log storage_guild_log_read( map_session_data* sd ){
	std::vector<struct guild_log_entry> log;

	enum e_guild_storage_log ret = storage_guild_log_read_sub( sd, log, MAX_GUILD_STORAGE_LOG_PACKET );

	clif_guild_storage_log( *sd, log, ret );

	return ret;
}

/**
 * Attempt to add an item in guild storage, then refresh it
 * @param sd : player attempting to open the guild_storage
 * @param stor : guild_storage
 * @param item : item to add
 * @param amount : number of item to add
 * @return True : success, False : fail
 */
bool storage_guild_additem(map_session_data* sd, struct s_storage* stor, struct item* item_data, int32 amount)
{
	struct item_data *id;
	int32 i;

	nullpo_ret(sd);
	nullpo_ret(stor);
	nullpo_ret(item_data);

	if(item_data->nameid == 0 || amount <= 0)
		return false;

	id = itemdb_search(item_data->nameid);

	if( id->stack.guild_storage && amount > id->stack.amount ) // item stack limitation
		return false;

	if (!itemdb_canguildstore(item_data, pc_get_group_level(sd)) || item_data->expire_time) { // Check if item is storable. [Skotlex]
		clif_displaymessage (sd->fd, msg_txt(sd,264));
		return false;
	}

	if ((item_data->bound == BOUND_ACCOUNT || item_data->bound > BOUND_GUILD) && !pc_can_give_bounded_items(sd)) {
		clif_displaymessage(sd->fd, msg_txt(sd,294));
		return false;
	}

	if(itemdb_isstackable2(id)) { //Stackable
		for(i = 0; i < stor->max_amount; i++) {
			if(compare_item(&stor->u.items_guild[i], item_data)) {
				if( amount > MAX_AMOUNT - stor->u.items_guild[i].amount || ( id->stack.guild_storage && amount > id->stack.amount - stor->u.items_guild[i].amount ) )
					return false;

				stor->u.items_guild[i].amount += amount;
				clif_storageitemadded(sd,&stor->u.items_guild[i],i,amount);
				stor->dirty = true;

				storage_guild_log( sd, &stor->u.items_guild[i], amount );

				return true;
			}
		}
	}

	//Add item
	for(i = 0; i < stor->max_amount && stor->u.items_guild[i].nameid; i++);
	if(i >= stor->max_amount)
		return false;

	memcpy(&stor->u.items_guild[i],item_data,sizeof(stor->u.items_guild[0]));
	stor->u.items_guild[i].amount = amount;
	stor->amount++;
	clif_storageitemadded(sd,&stor->u.items_guild[i],i,amount);
	clif_updatestorageamount(*sd, stor->amount, stor->max_amount);
	stor->dirty = true;

	storage_guild_log( sd, &stor->u.items_guild[i], amount );

	return true;
}

/**
 * Attempt to add an item in guild storage, then refresh i
 * @param stor : guild_storage
 * @param item : item to add
 * @param amount : number of item to add
 * @return True : success, False : fail
 */
bool storage_guild_additem2(struct s_storage* stor, struct item* item, int32 amount) {
	int32 i;

	nullpo_ret(stor);
	nullpo_ret(item);

	if (item->nameid == 0 || amount <= 0)
		return false;

	std::shared_ptr<item_data> id = item_db.find(item->nameid);

	if (id == nullptr || item->expire_time)
		return false;

	if (itemdb_isstackable2(id.get())) { // Stackable
		for (i = 0; i < stor->max_amount; i++) {
			if (compare_item(&stor->u.items_guild[i], item)) {
				// Set the amount, make it fit with max amount
				amount = min(amount, ((id->stack.guild_storage) ? id->stack.amount : MAX_AMOUNT) - stor->u.items_guild[i].amount);
				if (amount != item->amount)
					ShowWarning("storage_guild_additem2: Stack limit reached! Altered amount of item \"" CL_WHITE "%s" CL_RESET "\" (%u). '" CL_WHITE "%d" CL_RESET "' -> '" CL_WHITE"%d" CL_RESET "'.\n", id->name.c_str(), id->nameid, item->amount, amount);
				stor->u.items_guild[i].amount += amount;
				stor->dirty = true;
				return true;
			}
		}
	}

	// Add the item
	for (i = 0; i < stor->max_amount && stor->u.items_guild[i].nameid; i++);
	if (i >= stor->max_amount)
		return false;

	memcpy(&stor->u.items_guild[i], item, sizeof(stor->u.items_guild[0]));
	stor->u.items_guild[i].amount = amount;
	stor->amount++;
	stor->dirty = true;
	return true;
}

/**
 * Attempt to delete an item in guild storage, then refresh it
 * @param sd : player
 * @param stor : guild_storage
 * @param n : index of item in guild storage
 * @param amount : number of item to delete
 * @return True : success, False : fail
 */
bool storage_guild_delitem(map_session_data* sd, struct s_storage* stor, int32 n, int32 amount)
{
	nullpo_retr(1, sd);
	nullpo_retr(1, stor);

	if(!stor->u.items_guild[n].nameid || stor->u.items_guild[n].amount < amount)
		return false;

	// Log before removing it
	storage_guild_log( sd, &stor->u.items_guild[n], -amount );

	stor->u.items_guild[n].amount -= amount;

	if(!stor->u.items_guild[n].amount) {
		memset(&stor->u.items_guild[n],0,sizeof(stor->u.items_guild[0]));
		stor->amount--;
		clif_updatestorageamount(*sd, stor->amount, stor->max_amount);
	}

	clif_storageitemremoved( *sd, n, amount );
	stor->dirty = true;
	return true;
}

/**
 * Attempt to add an item in guild storage from inventory, then refresh it
 * @param sd : player
 * @param amount : number of item to delete
 */
void storage_guild_storageadd(map_session_data* sd, int32 index, int32 amount)
{
	struct s_storage *stor;

	nullpo_retv(sd);
	nullpo_retv(stor = guild2storage2(sd->status.guild_id));

	if( !stor->status || stor->amount > stor->max_amount )
		return;

	if( index < 0 || index >= MAX_INVENTORY )
		return;

	if( sd->inventory.u.items_inventory[index].nameid == 0 )
		return;

	if( amount < 1 || amount > sd->inventory.u.items_inventory[index].amount )
		return;

	if (itemdb_ishatched_egg(&sd->inventory.u.items_inventory[index]))
		return;

	if( stor->lock ) {
		storage_guild_storageclose(sd);
		return;
	}

	if(storage_guild_additem(sd,stor,&sd->inventory.u.items_inventory[index],amount))
		pc_delitem(sd,index,amount,0,4,LOG_TYPE_GSTORAGE);
	else {
		clif_storageitemremoved( *sd, index, 0 );
		clif_dropitem( *sd, index, 0 );
	}
}

/**
 * Attempt to retrieve an item from guild storage to inventory, then refresh it
 * @param sd : player
 * @param index : index of item in storage
 * @param amount : number of item to get
 * @return 1:success, 0:fail
 */
void storage_guild_storageget(map_session_data* sd, int32 index, int32 amount, bool favorite)
{
	struct s_storage *stor;
	unsigned char flag = 0;

	nullpo_retv(sd);
	nullpo_retv(stor = guild2storage2(sd->status.guild_id));

	if(!stor->status)
		return;

	if(index < 0 || index >= stor->max_amount)
		return;

	if(stor->u.items_guild[index].nameid == 0)
		return;

	if(amount < 1 || amount > stor->u.items_guild[index].amount)
		return;

	if( stor->lock ) {
		storage_guild_storageclose(sd);
		return;
	}

	if((flag = pc_additem(sd,&stor->u.items_guild[index],amount,LOG_TYPE_GSTORAGE,favorite)) == 0)
		storage_guild_delitem(sd,stor,index,amount);
	else { // inform fail
		clif_storageitemremoved( *sd, index, 0 );
		clif_additem(sd,0,0,flag);
	}
}

/**
 * Attempt to add an item in guild storage from cart, then refresh it
 * @param sd : player
 * @param index : index of item in cart
 * @param amount : number of item to transfer
 */
void storage_guild_storageaddfromcart(map_session_data* sd, int32 index, int32 amount)
{
	struct s_storage *stor;

	nullpo_retv(sd);
	nullpo_retv(stor = guild2storage2(sd->status.guild_id));

	if( !stor->status || stor->amount > stor->max_amount )
		return;

	if( index < 0 || index >= MAX_CART )
		return;

	if( sd->cart.u.items_cart[index].nameid == 0 )
		return;

	if( amount < 1 || amount > sd->cart.u.items_cart[index].amount )
		return;

	if(storage_guild_additem(sd,stor,&sd->cart.u.items_cart[index],amount))
		pc_cart_delitem(sd,index,amount,0,LOG_TYPE_GSTORAGE);
	else {
		clif_storageitemremoved( *sd, index, 0 );
		clif_dropitem( *sd, index, 0 );
	}
}

/**
 * Attempt to retrieve an item from guild storage to cart, then refresh it
 * @param sd : player
 * @param index : index of item in storage
 * @param amount : number of item to transfer
 * @return 1:fail, 0:success
 */
void storage_guild_storagegettocart(map_session_data* sd, int32 index, int32 amount)
{
	int16 flag;
	struct s_storage *stor;

	nullpo_retv(sd);
	nullpo_retv(stor = guild2storage2(sd->status.guild_id));

	if(!stor->status)
		return;

	if(index < 0 || index >= stor->max_amount)
		return;

	if(stor->u.items_guild[index].nameid == 0)
		return;

	if(amount < 1 || amount > stor->u.items_guild[index].amount)
		return;

	if((flag = pc_cart_additem(sd,&stor->u.items_guild[index],amount,LOG_TYPE_GSTORAGE)) == 0)
		storage_guild_delitem(sd,stor,index,amount);
	else {
		clif_storageitemremoved( *sd, index, 0 );
		if (flag == ADDITEM_INVALID)
			clif_cart_additem_ack( *sd, ADDITEM_TO_CART_FAIL_WEIGHT );
		else
			clif_cart_additem_ack( *sd, ADDITEM_TO_CART_FAIL_COUNT );
	}
}

/**
 * Request to save guild storage
 * @param account_id : account requesting the save
 * @param guild_id : guild to take the guild_storage
 * @param flag : 1=char quitting, close the storage
 * @return False : fail (no storage), True : success (requested)
 */
bool storage_guild_storagesave(uint32 account_id, int32 guild_id, int32 flag)
{
	struct s_storage *stor = guild2storage2(guild_id);

	if (stor) {
		if (flag&CSAVE_QUIT) //Char quitting, close it.
			stor->status = false;

		if (stor->dirty)
			intif_send_guild_storage(account_id,stor);

		return true;
	}

	return false;
}

/**
 * ACK save of guild storage
 * @param guild_id : guild to use the storage
 */
void storage_guild_storagesaved(int32 guild_id)
{
	struct s_storage *stor;

	if ((stor = guild2storage2(guild_id)) != nullptr) {
		if (stor->dirty && !stor->status) // Storage has been correctly saved.
			stor->dirty = false;
	}
}

/**
 * Close storage for player then save it
 * @param sd : player
 */
void storage_guild_storageclose(map_session_data* sd)
{
	struct s_storage *stor;

	nullpo_retv(sd);
	nullpo_retv(stor = guild2storage2(sd->status.guild_id));

	clif_storageclose( *sd );
	if (stor->status) {
		if (save_settings&CHARSAVE_STORAGE)
			chrif_save(sd, CSAVE_INVENTORY|CSAVE_CART); //This one also saves the storage. [Skotlex]
		else
			storage_guild_storagesave(sd->status.account_id, sd->status.guild_id,0);

		stor->status = false;
	}

	sd->state.storage_flag = 0;
}

/**
 * Close storage for player then save it
 * @param sd
 * @param flag
 */
void storage_guild_storage_quit(map_session_data* sd, int32 flag)
{
	struct s_storage *stor;

	nullpo_retv(sd);
	nullpo_retv(stor = guild2storage2(sd->status.guild_id));

	if (flag) {	//Only during a guild break flag is 1 (don't save storage)
		clif_storageclose( *sd );

		if (save_settings&CHARSAVE_STORAGE)
			chrif_save(sd, CSAVE_INVENTORY|CSAVE_CART);

		sd->state.storage_flag = 0;
		stor->status = false;
		return;
	}

	if (stor->status) {
		if (save_settings&CHARSAVE_STORAGE)
			chrif_save(sd, CSAVE_INVENTORY|CSAVE_CART);
		else
			storage_guild_storagesave(sd->status.account_id,sd->status.guild_id,1);
	}

	sd->state.storage_flag = 0;
	stor->status = false;
}

/**
 * Custom (#150): sizes one of a player's lockers (npc/custom/lockers.txt) or their Garden Chest, storages 4 to 14 in
 * conf/import/inter_server.yml. The file gives each its most slots; the account variable #LockerSlots<id> holds how
 * many the account has (0 while it's locked).
 * @param sd Player whose premium storage is loaded
 **/
static void storage_premiumStorage_size(map_session_data& sd) {
	uint8 id = sd.premiumStorage.stor_id;

	if (id < 4 || id > 14 || !storage_exists(id))
		return;
	std::string slots = "#LockerSlots" + std::to_string(id);
	int64 bought = pc_readreg2(&sd, slots.c_str());

	sd.premiumStorage.max_amount = static_cast<uint16>(std::clamp<int64>(bought, 0, storage_db[id]->max_num));
}

/**
 * Custom (#291): the title of the premium storage a player has open: the name they gave that locker
 * (npc/custom/lockers.txt), or else the one in conf/import/inter_server.yml.
 * @param sd Player whose premium storage is loaded
 **/
const char* storage_premiumStorage_name(const map_session_data& sd) {
	std::string variable = "#LockerName" + std::to_string(sd.premiumStorage.stor_id) + "$";
	const char* name = pc_readaccountregstr(&sd, add_str(variable.c_str()));

	return name != nullptr ? name : storage_getName(sd.premiumStorage.stor_id);
}

/**
 * Open premium storage
 * @param sd Player
 **/
void storage_premiumStorage_open(map_session_data *sd) {
	nullpo_retv(sd);

	storage_premiumStorage_size(*sd); // Custom (#150)
	sd->state.storage_flag = 3;
	storage_sortitem(*sd, sd->premiumStorage.u.items_storage, ARRAYLENGTH(sd->premiumStorage.u.items_storage));
	clif_storagelist(sd, sd->premiumStorage.u.items_storage, ARRAYLENGTH(sd->premiumStorage.u.items_storage), storage_premiumStorage_name(*sd));
	clif_updatestorageamount(*sd, sd->premiumStorage.amount, sd->premiumStorage.max_amount);
}

/**
 * Request to open premium storage
 * @param sd Player who request
 * @param num Storage number
 * @param mode Storage mode @see enum e_storage_mode
 * @return 1:Success to request, 0:Failed
 * @author [Cydh]
 **/
bool storage_premiumStorage_load(map_session_data *sd, uint8 num, uint8 mode) {
	nullpo_ret(sd);

	if (sd->state.storage_flag)
		return 0;

	if (sd->state.vending || sd->state.buyingstore || sd->state.prevend || sd->state.autotrade)
		return 0;

	if (sd->state.banking || sd->state.callshop)
		return 0;

	if (!pc_can_give_items(sd)) { // check is this GM level is allowed to put items to storage
		clif_displaymessage( sd->fd, msg_txt( sd, 246 ) ); // Your GM level doesn't authorize you to perform this action.
		return 0;
	}

	storage_dropsecond(*sd); // Custom (#341): it may be the same storage
	if (sd->premiumStorage.stor_id != num) {
		// Custom (#150): a script may have filled the storage in memory (storage_stashitem); save it before another
		// replaces it. A window opened by the player wins over a load for a script still on its way.
		if (sd->premiumStorage.dirty)
			storage_premiumStorage_save(sd);
		pc_setreg2(sd, STORAGE_QUIET_VAR, 0);
		if (!intif_storage_request(sd, TABLE_STORAGE, num, mode))
			return 0;
		pc_setreg2(sd, STORAGE_LOADING_VAR, num); // Custom: hand-ins leave lockers alone until it arrives
		return 1;
	} else {
		sd->premiumStorage.state.put = (mode&STOR_MODE_PUT) ? 1 : 0;
		sd->premiumStorage.state.get = (mode&STOR_MODE_GET) ? 1 : 0;
		storage_premiumStorage_open(sd);
	}
	return 1;
}

/**
 * Custom (#150): loads a premium storage for a script without opening its window (loadstorage).
 * intif_parse_StorageReceived skips the window while STORAGE_QUIET_VAR names the storage.
 * @param sd Player who has the storage
 * @param num Storage number
 * @return true when the storage is loaded; otherwise asks the char server for it, once, and returns false
 **/
bool storage_premiumStorage_loadquiet(map_session_data& sd, uint8 num) {
	int64 loading = pc_readreg2(&sd, STORAGE_QUIET_VAR);

	if (pc_readreg2(&sd, STORAGE_LOADING_VAR)) // the player is opening a window, and this would fill it
		return false;
	if (sd.premiumStorage.stor_id == num && !loading) {
		storage_premiumStorage_size(sd);
		return true;
	}
	if (loading == num)
		return false;
	storage_dropsecond(sd); // it may be the same storage
	if (sd.premiumStorage.dirty)
		storage_premiumStorage_save(&sd);
	if (intif_storage_request(&sd, TABLE_STORAGE, num, STOR_MODE_ALL))
		pc_setreg2(&sd, STORAGE_QUIET_VAR, num);
	return false;
}

/**
 * Custom (#341): loads another premium storage for a script next to the one storage_premiumStorage_loadquiet loaded, so
 * items can go from one to the other in one step. Call that one first: loading a storage lets go of the second.
 * @param sd Player who has the storage
 * @param num Storage number, another one than premiumStorage's
 * @return true when the storage is loaded; otherwise asks the char server for it, once, and returns false
 **/
bool storage_loadsecond(map_session_data& sd, uint8 num) {
	if (sd.secondStorage != nullptr && sd.secondStorage->stor_id == num && !sd.secondStorage->dirty)
		return sd.secondStorage->state.second;
	storage_dropsecond(sd);
	if (sd.secondStorage != nullptr) // the char server hasn't saved it yet
		return false;
	if (intif_storage_request(&sd, TABLE_STORAGE, num, STOR_MODE_ALL | STOR_MODE_SECOND)) {
		sd.secondStorage = std::make_unique<s_storage>();
		sd.secondStorage->stor_id = num;
	}
	return false;
}

/**
 * Custom (#341): lets go of the player's second premium storage. One that a script changed is saved first, and stays,
 * closed to scripts, until the char server answers (intif_parse_StorageSaved). If no answer comes, chrif_save sends it
 * again later; nothing else does, since the first answer opens the storage and a later copy would undo what came after.
 * @param sd Player who has the storage
 * @param again Whether to send it even if it's already on its way
 **/
void storage_dropsecond(map_session_data& sd, bool again) {
	if (sd.secondStorage == nullptr)
		return;
	if (!sd.secondStorage->dirty)
		sd.secondStorage.reset();
	else if ((sd.secondStorage->state.second || again) && intif_storage_save(&sd, sd.secondStorage.get()))
		sd.secondStorage->state.second = 0;
}

/**
 * Custom (#150): whether scripts may move items between the player's bag and a storage whose window isn't open: only
 * when the player may open storage at all, and not while any storage window, a trade or a shop is open, whose windows
 * would no longer match.
 * @param sd Player
 **/
bool storage_canstash(const map_session_data& sd) {
	return pc_can_give_items(&sd) && !sd.state.storage_flag && !sd.state.trading && !sd.state.vending &&
		!sd.state.prevend && !sd.state.buyingstore && !sd.state.banking && !sd.state.callshop;
}

/**
 * Custom (#150): moves an item from the player's bag to a storage whose window isn't open (storeitem). Call
 * storage_canstash first.
 * @param sd Player
 * @param stor The player's Kafra storage, or their loaded premium storage
 * @param index Inventory index
 * @param amount Number to move
 * @return true when the item moved; false when it's equipped, can't be stored or doesn't fit
 **/
bool storage_stashitem(map_session_data& sd, s_storage& stor, int32 index, int32 amount) {
	if (storage_canAddItem(&stor, index, sd.inventory.u.items_inventory, amount, MAX_INVENTORY) != STORAGE_ADD_OK
		|| sd.inventory.u.items_inventory[index].equip)
		return false;
	if (storage_additem(&sd, &stor, &sd.inventory.u.items_inventory[index], amount, false) != 0)
		return false;
	pc_delitem(&sd, index, amount, 0, 4, LOG_TYPE_STORAGE);
	return true;
}

/**
 * Custom: whether a stored item is a plain copy, the only kind hand-ins use from a locker: not refined, carded, broken
 * or with random options, so a hand-in never uses up anything better. F_LockerHave and F_LockerSqlTake in
 * npc/custom/fetch.txt pick the same rows.
 **/
static bool storage_isplain(const item& it) {
	return it.refine == 0 && it.attribute == 0 && it.option[0].id == 0 && it.card[0] == 0 && it.card[1] == 0
		&& it.card[2] == 0 && it.card[3] == 0;
}

/**
 * Custom: how many plain copies of an item a storage holds (lockercountitem, for hand-ins).
 * @param stor The player's loaded premium storage
 * @param nameid Item to count
 **/
int32 storage_countplain(const s_storage& stor, t_itemid nameid) {
	int32 count = 0;

	for (int32 i = 0; i < ARRAYLENGTH(stor.u.items_storage); i++) {
		if (stor.u.items_storage[i].nameid == nameid && storage_isplain(stor.u.items_storage[i]))
			count += stor.u.items_storage[i].amount;
	}
	return count;
}

/**
 * Custom: removes up to an amount of plain copies of an item (storage_isplain) from one of the player's storages, with
 * its window closed (lockerdelitem, for hand-ins). Call storage_canstash first.
 * @param sd Player
 * @param stor Their Kafra storage or loaded premium storage
 * @param nameid Item to remove
 * @param amount Most to remove
 * @return how many it removed
 **/
int32 storage_takeitem(map_session_data& sd, s_storage& stor, t_itemid nameid, int32 amount) {
	int32 taken = 0;

	for (int32 i = 0; i < ARRAYLENGTH(stor.u.items_storage) && taken < amount; i++) {
		item& it = stor.u.items_storage[i];

		if (it.nameid != nameid || !storage_isplain(it))
			continue;
		int32 take = std::min(amount - taken, static_cast<int32>(it.amount));

		log_pick_pc(&sd, LOG_TYPE_SCRIPT, -take, &it);
		storage_delitem(&sd, &stor, i, take);
		taken += take;
	}
	return taken;
}

/**
 * Custom (#242): adds plain copies of an item to the player's loaded premium storage, with its window closed
 * (lockeradditem, for the Garden Chest). Call storage_canstash first.
 * @param sd Player
 * @param stor Their loaded premium storage
 * @param nameid Item to add
 * @param amount Number to add
 * @return true when they fit
 **/
bool storage_putitem(map_session_data& sd, s_storage& stor, t_itemid nameid, int32 amount) {
	item it = {};

	it.nameid = nameid;
	it.identify = 1;
	if (storage_additem(&sd, &stor, &it, amount, false) != 0)
		return false;
	log_pick_pc(&sd, LOG_TYPE_SCRIPT, amount, &it);
	return true;
}

/**
 * Custom (#150): moves up to an amount of an item from one of the player's storages, with its window closed, to their
 * bag (restockitem), stopping when the bag is full or too heavy. Call storage_canstash first.
 * @param sd Player
 * @param stor Their Kafra storage or loaded premium storage
 * @param nameid Item to move
 * @param amount Most to move
 * @return how many moved
 **/
int32 storage_restockitem(map_session_data& sd, s_storage& stor, t_itemid nameid, int32 amount) {
	int32 moved = 0;

	for (int32 i = 0; i < ARRAYLENGTH(stor.u.items_storage) && moved < amount; i++) {
		item& it = stor.u.items_storage[i];

		if (it.nameid != nameid)
			continue;
		int32 take = std::min(amount - moved, static_cast<int32>(it.amount));
		if (pc_additem(&sd, &it, take, LOG_TYPE_STORAGE) != ADDITEM_SUCCESS)
			break;
		storage_delitem(&sd, &stor, i, take);
		moved += take;
	}
	return moved;
}

/**
 * Custom (#341): moves up to an amount of a stack from one of the player's places, their bag, cart or a storage, to
 * another, without opening a window (movestored). A stack that's worn, set for the gear switch or a favorite stays, and
 * so does a hatched pet's egg. Call storage_canstash first.
 * @param sd Player
 * @param wanted The stack, with everything that sets it apart
 * @param amount Most to move
 * @param from, to The two places, or nullptr for `to` to delete them
 * @return how many moved, or an e_storage_move
 **/
int32 storage_moveitem(map_session_data& sd, item& wanted, int32 amount, s_storage& from, s_storage* to) {
	item* items = from.u.items_storage; // the union has every kind's items at the same place
	bool bag = from.type == TABLE_INVENTORY;
	int32 size = bag ? MAX_INVENTORY : from.type == TABLE_CART ? MAX_CART : MAX_STORAGE, i;

	// Only the bag's rows say what's worn or a favorite: the char server doesn't fill those fields in for a storage.
	ARR_FIND(0, size, i, compare_item(&items[i], &wanted) && items[i].enchantgrade == wanted.enchantgrade
		&& memcmp(items[i].option, wanted.option, sizeof(wanted.option)) == 0
		&& !(bag && (items[i].equip || items[i].equipSwitch || items[i].favorite)) && !itemdb_ishatched_egg(&items[i]));
	if (i == size || amount < 1)
		return STORAGE_MOVE_GONE;
	amount = std::min(amount, static_cast<int32>(items[i].amount));
	if ((from.type == TABLE_CART || (to != nullptr && to->type == TABLE_CART)) && !pc_iscarton(&sd))
		return STORAGE_MOVE_NOCART;

	if (to != nullptr && (to->type == TABLE_INVENTORY || to->type == TABLE_CART)) {
		e_additem_result result = to->type == TABLE_CART ? pc_cart_additem(&sd, &items[i], amount, LOG_TYPE_STORAGE)
			: pc_additem(&sd, &items[i], amount, LOG_TYPE_STORAGE);

		if (result != ADDITEM_SUCCESS)
			return result == ADDITEM_OVERWEIGHT ? STORAGE_MOVE_HEAVY
				: result == ADDITEM_INVALID ? STORAGE_MOVE_REFUSED : STORAGE_MOVE_FULL;
	} else if (int32 failed = to == nullptr ? 0 : storage_additem(&sd, to, &items[i], amount, false); failed != 0)
		return failed == 1 ? STORAGE_MOVE_REFUSED : STORAGE_MOVE_FULL;

	if (bag)
		pc_delitem(&sd, i, amount, 0, 4, LOG_TYPE_STORAGE);
	else if (from.type == TABLE_CART)
		pc_cart_delitem(&sd, i, amount, 0, LOG_TYPE_STORAGE);
	else
		storage_delitem(&sd, &from, i, amount);
	return amount;
}

/**
 * Request to save premium storage
 * @param sd Player who has the storage
 * @author [Cydh]
 **/
void storage_premiumStorage_save(map_session_data *sd) {
	nullpo_retv(sd);

	intif_storage_save(sd, &sd->premiumStorage);
}

/**
 * Request to close premium storage
 * @param sd Player who has the storage
 * @author [Cydh]
 **/
void storage_premiumStorage_close(map_session_data *sd) {
	nullpo_retv(sd);

	if (sd->premiumStorage.dirty) {
		if (save_settings&CHARSAVE_STORAGE)
			chrif_save(sd, CSAVE_INVENTORY|CSAVE_CART);
		else
			storage_premiumStorage_save(sd);	
	}

	if( sd->state.storage_flag == 3 ){
		sd->state.storage_flag = 0;
		clif_storageclose( *sd );
	}
}

/**
 * Force save the premium storage
 * @param sd Player who has the storage
 * @author [Cydh]
 **/
void storage_premiumStorage_quit(map_session_data *sd) {
	nullpo_retv(sd);

	if (save_settings&CHARSAVE_STORAGE)
		chrif_save(sd, CSAVE_INVENTORY|CSAVE_CART);
	else
		storage_premiumStorage_save(sd);
}
