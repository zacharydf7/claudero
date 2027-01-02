import type { IssueWithComments } from "./digest.ts";
import type { NewFile } from "./files.ts";
import type { GardenGate, GardenRecord, SlateLine } from "./garden.ts";
import type { Issue, Kind, Status } from "./issues.ts";
import type { JournalRecord } from "./journal.ts";

/** A row of rAthena's `login` table. */
export interface Account {
  accountId: number;
  userid: string;
  passwordHash: string;
  sex: "M" | "F" | "S";
  groupId: number;
  /** Non-zero when the account is banned or blocked. */
  state: number;
}

export interface OnlineCharacter {
  name: string;
  classId: number;
  baseLevel: number;
  jobLevel: number;
  map: string;
  /** Power from the last act area entry or @power, once the character is saved (every few minutes), else null. */
  power: number | null;
}

/** A character with Paragon levels, from its character variables (npc/custom/paragon.txt). */
export interface ParagonCharacter {
  name: string;
  classId: number;
  level: number;
  /** As OnlineCharacter's. */
  power: number | null;
  /** Points spent on each board node, by node number. */
  ranks: number[];
}

/** One of the signed-in account's own characters at Paragon, with what its board's buttons need. */
export interface OwnParagonCharacter extends ParagonCharacter {
  charId: number;
  online: boolean;
  /** Resets so far (ParagonResets), and paid resets (ParagonPaid) in the week ParagonWeek. */
  resets: number;
  paid: number;
  week: number;
  /** A bit for each keystone held (ParagonKeys). */
  keys: number;
}

/**
 * A change asked for on the portal, which the game applies within seconds (npc/custom/webrequests.txt). A request for
 * the whole account, such as buying a storage locker, has `charId` 0, and any of its characters applies it.
 */
export interface WebRequest {
  id: number;
  charId: number;
  kind: "ParagonSpend" | "ParagonReset" | "ParagonKey" | "ShardBuy" | "ShardUp" | "StoneSell" | "StoneMarks"
    | "UniqueBuy" | "Refine" | "Reforge" | "Fuse" | "PullCards" | "Salvage" | "SalvageOne" | "Craft" | "CraftKeep" | "Reset"
    | "StatUp"
    | "SkillUp" | "SkillPlan" | "AlbumRegister" | "AlbumRank" | "AlbumTrade" | "AlbumSalvage"
    | "LockerBuy" | "LockerGrow" | "LockerName" | "LockerKinds" | "RestockBuy" | "RelicBuy" | "RelicDust"
    | "RelicBoots" | "CaneDust" | "UniqueRank" | "UniqueMerge" | "Repair" | "Crate"
    | "AtlasTake" | "AtlasDrop" | "Garden" | "RiftGo" | "PageKey" | "PageRune";
  arg: string;
  createdAt: Date;
  state: "pending" | "done" | "refused";
  /** What the game said when it applied or refused it. */
  message: string;
  /** When the game applied or refused it; null while it's pending. */
  doneAt: Date | null;
}

/** Copies of a unique or set piece that an account gave for its rank (rank_log, F_RankLog in
 * npc/custom/collections.txt), or Deepwood Knots in one's place, with the Shard Dust and the rank before and after. */
export interface RankEvent {
  at: Date; item: number; copies: number; knots: number; dust: number; from: number; to: number;
}

/** A step of an account's bestiary progress (bestiary_log, F_BestLog in npc/custom/bestiary.txt): the tier a monster
 * reached, or for monster 0 the act area `map` turning Devoted (tier 1) or Exalted (tier 2). */
export interface BestiaryEvent {
  at: Date;
  character: string;
  monster: number;
  tier: number;
  map: string;
}

/** A character's hunting streak on one map (StreakMap$, StreakKills and StreakLast in npc/custom/stars.txt). */
export interface Streak {
  name: string;
  map: string;
  kills: number;
  /** When the character last killed there; the streak lapses an hour later, not counting time logged out. */
  last: Date;
  /** When the character logged out, until its next login moves `last` on by the time away; null otherwise. */
  loggedOut: Date | null;
  online: boolean;
}

/** An account's own record of one monster, from its account variables (#119). */
export interface MonsterRecord {
  /** Every kill of it, from #BestSlain (npc/custom/bestiary.txt), or 0 before the first one it counted. */
  slain: number;
  /** How many of each item on its drop list dropped for the account (#Drop_<monster>, mob.cpp and loot.txt). */
  drops: Map<number, number>;
  /** How many of each to expect from the same rolls: each roll's chance added up (#DropX_<monster>). */
  expected: Map<number, number>;
  /** How many of each MVP prize went to the account (#DropM_<monster>, mob.cpp). */
  prizes: Map<number, number>;
  /** How many of each item dropped for the account as the extra loot every kill rolls (#Loot_<monster>, loot.txt). */
  loot: Map<number, number>;
  /** For each of its cards asked about, the misses card luck counts (#CardLuck, mob.cpp). */
  cardLuck: Map<number, number>;
}

/** How many accounts and characters the players have, and how many Ventures they've cleared in all. */
export interface ServerCounts {
  accounts: number;
  characters: number;
  ventureClears: number;
}

/** An account's Waystone records (npc/custom/waystones.txt), under the name of its highest-Paragon character. */
export interface WaystoneRecord {
  name: string;
  classId: number;
  bestTier: number;
  guardianKills: number;
  hellKills: number;
  infernoKills: number;
  havocKills: number;
  strifeKills: number;
  revisionKills: number;
  limboKills: number;
  oblivionKills: number;
  ragnarokKills: number;
}

/** An account's records in a Venture, from its account variables (npc/custom/ventures.txt). */
export interface VentureRecord {
  venture: number;
  /** A bit for each star earned, from the first (the clear). */
  stars: number;
  clears: number;
  /** The best Normal run's time in seconds, or 0 for none. */
  bestTime: number;
  /** The best Empowered tier cleared, or 0 for none. */
  bestTier: number;
}

/** One of an account's characters, from rAthena's `char` table. */
export interface AccountCharacter {
  charId: number;
  name: string;
  classId: number;
  baseLevel: number;
  jobLevel: number;
  zeny: number;
  map: string;
  online: boolean;
  /** As OnlineCharacter's. */
  power: number | null;
  /** STR, AGI, VIT, INT, DEX and LUK, without gear. */
  stats: number[];
  /** POW, STA, WIS, SPL, CON and CRT, without gear: 0 but for the fourth classes. */
  traits: number[];
  maxHp: number;
  maxSp: number;
  statusPoints: number;
  traitPoints: number;
  skillPoints: number;
  /** The job level it changed to its second class at, as the game records it (jobchange_level), or 0. */
  changeLevel: number;
  /** What it answered at each of Reforged's three strokes (A5Strokes, npc/custom/forges_heart.txt), a digit from 1 to
   * 3 each, or 0. */
  strokes: number;
  /** How many stacks fit in its bag. */
  bagSlots: number;
  /** Whether it has learned Pushcart, which a cart takes. */
  pushcart: boolean;
  /** Minutes of active play that npc/custom/playtime.txt has counted, or 0. */
  playMinutes: number;
  /** The EXP earned toward the next base and job level. */
  baseExp: number;
  jobExp: number;
  /** The highest base level its account has ever had (#TopLevel, npc/custom/alt_exp.txt), or 0 until its next login. */
  topLevel: number;
  /** The account's Legacy level (#LegacyLv, npc/custom/legacy.txt). */
  legacy: number;
  look: CharacterLook;
}

/** How a character looks on the character select screen, as the game last saved it. */
export interface CharacterLook {
  sex: "M" | "F";
  hair: number;
  hairColor: number;
  clothesColor: number;
  /** Whether it rides a Peco Peco. */
  riding: boolean;
  /** The headgear views shown in each slot, a costume's over the gear's, or 0. */
  top: number;
  middle: number;
  bottom: number;
}

/** One of an account's loot filters (npc/custom/commands.txt, #249). */
export interface LootFilter {
  id: number;
  name: string;
  /** Whether it's the one new characters start on. Each account has one. */
  isDefault: boolean;
  /** Its settings, as parseLootSettings reads them. */
  settings: string;
  /** The char_ids of the account's characters that use it. */
  characters: number[];
}

/** An item a character keeps on hand: Restock (npc/custom/stash.txt) tops it up to `amount` from Kafra storage. */
export interface RestockEntry {
  itemId: number;
  amount: number;
}

/** A stack of items in an inventory, a cart or storage. */
export interface ItemStack {
  itemId: number;
  amount: number;
  /** The equipment slots it's worn in (rAthena's EQP_ bits), or 0. */
  equip: number;
  identified: boolean;
  refine: number;
  /** The gear step re-forging took it to (db/gear_steps.yml), 1 for Emberfall; 0 for none. */
  step: number;
  broken: boolean;
  /** card0 to card3: the cards in its slots, unless card0 marks a made item or a pet egg (see slotCards). */
  cards: number[];
  /** [random option ID, value] for each random option it rolled. */
  options: [number, number][];
  /** An Ancient's extra bonus (npc/custom/ancient.txt), as one of those. */
  ancient?: [number, number];
  /** Its unique ID, as text since it can pass 2^53; starting items all share 0. */
  uniqueId: string;
  /** Marked as a favorite in the bag, which keeps the Salvager off it. */
  favorite: boolean;
  /** A rental, which expires. */
  rental: boolean;
  /** How it's bound, for a stack in one of the account's own places: 0 if it isn't, 1 to the account, or more to a guild,
   * party or character. Shops don't buy what's bound. */
  bound?: number;
  /** How many bonus locks the Artificer has put on it. */
  locks: number;
  /** Which of its bonuses the Artisan moved in from another item, 0 for the first; -1 for none. */
  moved: number;
  /** For a stack in one of the account's own places: its row in that place's table, and everything that sets it apart
   * from other stacks, as the game's movestored takes it. */
  rowId?: number;
  key?: string;
}

/** An item on sale at the Market Square's Consignment Clerk (npc/custom/consign.txt). Its stack's amount is how many
 * are left. */
export interface Listing {
  id: number;
  charId: number;
  seller: string;
  /** The sign over the seller's stall, or "" while it shows the seller's name. */
  sign: string;
  stack: ItemStack;
  /** The zeny for each one. */
  price: number;
  expires: Date;
  /** False once it's back at the clerk, because its time ran out or the seller took it back. */
  onSale: boolean;
}

/** A sale from a character's stall. */
export interface Sale {
  itemId: number;
  amount: number;
  zeny: number;
  buyer: string;
  sold: Date;
  /** Its zeny waits at the clerk, because the selling character was offline. */
  waiting: boolean;
}

/** Some of an item that an account owns, and where it is. */
export interface ItemHolding {
  itemId: number;
  place: "storage" | "locker" | "inventory" | "cart";
  /** The locker's storage id (4 to 13, or 14 for the Garden Chest) when `place` is "locker", else 0. */
  tab: number;
  /** The locker's name, when `place` is "locker". */
  locker?: string;
  /** The character holding it, in an inventory or a cart; else null. */
  character: string | null;
  amount: number;
  /** How many of them the character wears. */
  equipped: number;
}

/** One of an account's lockers (npc/custom/lockers.txt): its storage id (4 to 13), name and slots, and the kinds of item
 * Quick Stash puts in it, a bit for each of LOCKER_KINDS. */
export interface Locker {
  id: number;
  name: string;
  slots: number;
  kinds: number;
}

/** A search saved on the Storage page: its name and the page's address with it (pickAddress in storage.ts). */
export interface SavedSearch { name: string; address: string }

/** A stack in a move, by its number in it: `from` and `to` are its places' numbers (placeNumber in moves.ts), `stack` its
 * key. */
export interface NewLine { line: number; from: number; to: number; stack: string; amount: number }
/** What the game fills in once it has made the move: how many moved, null until then, and why the rest didn't (REASONS in
 * moves.ts), or 0. In a sale or a buyback, `price` is what each one sold for. `kept` is how many of a sold stack can
 * still be bought back. */
export interface MoveLine extends NewLine { moved: number | null; reason: number; price: number; kept: number }

/** A move from the Storage page (npc/custom/moves.txt): the character whose bag or cart it's about, or 0, the move it
 * takes back, or 0, and whether a sale's zeny goes to the account's bank, or comes from it in a buyback, instead of the
 * character's purse. */
export interface NewMove { charId: number; undoes: number; bank: boolean; lines: NewLine[] }
export interface ItemMove extends NewMove {
  lines: MoveLine[];
  id: number;
  createdAt: Date;
  /** When the game finished it, or null while it waits. */
  doneAt: Date | null;
  /** What a character who's online still waits for: 1 for a town or camp, 2 for an open window, 3 for a locker that
   * didn't load, 4 for an open dialog, or 0. */
  waits: number;
}

/** How an account likes to sell on the Storage page: whether the zeny goes to its bank, and above what price for one a
 * sale asks again. */
export interface SellChoice { bank: boolean; above: number }

/** An item the account locked on the Storage page: every copy of it, or with `copy` (copyName in moves.ts), that one. */
export interface ItemLock { itemId: number; copy: string }

/** A tag of an account's own, in one of TAG_COLORS (sorting.ts), and an item that has it, as ItemLock names it. */
export interface Tag { id: number; name: string; color: number }
export interface ItemTag extends ItemLock { tagId: number }

/** Where the account wants what a search of its Storage page finds (`address`, which names it): a storage's ID. */
export interface SortRule { address: string; place: number }

/** What an account's rules, locks and tags come to for one item, as Quick Stash reads it (F_QuickStash in
 * npc/custom/stash.txt): the storage it belongs in, or STAYS (lockers.ts) when it's locked. `step` is 1 for gear that was
 * re-forged, and `copy` names the only copy it's for, as in ItemLock. */
export interface SortRow { itemId: number; step: number; copy: string; place: number }

/** A quest in a character's quest log: 1 while under way, 2 once handed in, and the kills each target has counted. */
export interface CharacterQuest {
  questId: number;
  state: number;
  counts: number[];
}

/** A dead monster from a slow spawn, and when it comes back (respawn_timer, kept by the map server's mob.cpp). */
export interface RespawnTimer {
  map: string;
  mobId: number;
  respawnAt: Date;
}

/** Which of an act's areas and waypoints an account has found (npc/custom/acts.txt). */
export interface ActProgress {
  act: number;
  /** A bit for each area found, by its index in the act's areas. */
  reached: number;
  /** A bit for each waypoint found, by its index in the act's waypoints. */
  waypoints: number;
}

/** An account's own Waystone records (npc/custom/waystones.txt). */
export interface WaystoneProgress {
  /** The best tier cleared, or 0 for none. */
  bestTier: number;
  guardianKills: number;
  hellKills: number;
  infernoKills: number;
  havocKills: number;
  strifeKills: number;
  revisionKills: number;
  limboKills: number;
  oblivionKills: number;
  ragnarokKills: number;
  /** Fortune charges left as the game last counted them, the day it did (days since 1970, UTC; 0 before the account's
   * first chest) and whether the account saves them for later (npc/custom/fortune.txt). */
  fortune: { charges: number; day: number; saved: boolean };
}

export type Author = { accountId: number | null; name: string };

export interface Store {
  findAccountByUserid(userid: string): Promise<Account | null>;
  findAccountById(accountId: number): Promise<Account | null>;
  listPlayerAccounts(): Promise<Account[]>;
  /** The new account's id, or null when the userid is taken. */
  createAccount(userid: string, passwordHash: string, sex: "M" | "F", groupId: number): Promise<number | null>;
  setPasswordHash(accountId: number, passwordHash: string): Promise<void>;

  listIssues(): Promise<Issue[]>;
  getIssue(id: number): Promise<IssueWithComments | null>;
  createIssue(kind: Kind, title: string, body: string, author: Author, files: NewFile[]): Promise<number>;
  /** Adds a comment; when `statusTo` is given, also moves the issue and records the move. */
  addComment(issueId: number, author: Author, body: string, statusTo: Status | null, files: NewFile[]): Promise<void>;
  getFile(id: number): Promise<{ name: string; contentType: string; data: Uint8Array } | null>;

  onlineCharacters(): Promise<OnlineCharacter[]>;
  /** The players' characters at Paragon with a Paragon level, highest first, at most `limit`; ranks are left empty. */
  paragonLadder(limit: number): Promise<ParagonCharacter[]>;
  /** The account's characters at Paragon (ParagonOn), highest Paragon level first. */
  accountParagon(accountId: number): Promise<OwnParagonCharacter[]>;
  /** The account's Marks (#CASHPOINTS). */
  accountMarks(accountId: number): Promise<number>;
  /** The account's minutes of active play, deleted characters' included. */
  accountPlayMinutes(accountId: number): Promise<number>;
  accountJournal(accountId: number): Promise<JournalRecord>;
  /** The streaks the account's characters keep, as of each character's last save, lapsed ones included. */
  accountStreaks(accountId: number): Promise<Streak[]>;
  /** The account's latest bestiary progress, newest first (#163). */
  bestiaryLog(accountId: number): Promise<BestiaryEvent[]>;
  /** The account's latest `most` ranks, newest first. */
  rankLog(accountId: number, most: number): Promise<RankEvent[]>;
  /** The monsters the account pinned to its Bestiary (#163), in the order it pinned them. */
  bestiaryPins(accountId: number): Promise<number[]>;
  /** Pins a monster to the account's Bestiary, or unpins it; pinning a pinned monster changes nothing. */
  setBestiaryPin(accountId: number, monster: number, pinned: boolean): Promise<void>;
  /** The searches an account saved on its Storage page, by name. */
  savedSearches(accountId: number): Promise<SavedSearch[]>;
  /** Saves a search's address under a name, in place of the one with that name. */
  saveSearch(accountId: number, name: string, address: string): Promise<void>;
  deleteSearch(accountId: number, name: string): Promise<void>;
  addMoves(accountId: number, moves: NewMove[]): Promise<void>;
  /** The account's waiting moves and its latest `limit` others, newest first. */
  moves(accountId: number, limit: number): Promise<ItemMove[]>;
  /** Takes back a move that's still waiting, or what's left of it once some has moved, and returns whether it did. */
  cancelMove(accountId: number, id: number): Promise<boolean>;
  /** The account's latest `limit` sales of the last `hours` with something left to buy back, newest first. */
  itemSales(accountId: number, hours: number, limit: number): Promise<ItemMove[]>;
  /** The items on the account's junk list. */
  junk(accountId: number): Promise<number[]>;
  /** Puts items on the account's junk list or takes them off. */
  setJunk(accountId: number, itemIds: number[], listed: boolean): Promise<void>;
  /** How the account likes to sell, or null before it has sold anything or picked a price. */
  sellChoice(accountId: number): Promise<SellChoice | null>;
  setSellChoice(accountId: number, choice: SellChoice): Promise<void>;
  itemLocks(accountId: number): Promise<ItemLock[]>;
  setItemLock(accountId: number, lock: ItemLock, locked: boolean): Promise<void>;
  /** The account's tags, by name, and which items have them. */
  tags(accountId: number): Promise<Tag[]>;
  itemTags(accountId: number): Promise<ItemTag[]>;
  /** Makes a tag and returns its ID. */
  addTag(accountId: number, name: string, color: number): Promise<number>;
  changeTag(accountId: number, tag: Tag): Promise<void>;
  /** Deletes a tag and takes it off everything. */
  deleteTag(accountId: number, id: number): Promise<void>;
  /** Puts a tag on items or takes it off. */
  setItemTag(accountId: number, tagId: number, items: ItemLock[], tagged: boolean): Promise<void>;
  /** The account's sort rules, in the order they go by. */
  sortRules(accountId: number): Promise<SortRule[]>;
  /** Replaces the account's sort rules. */
  setSortRules(accountId: number, rules: SortRule[]): Promise<void>;
  /** Replaces what Quick Stash goes by for the account, or only the rows of `itemIds`. */
  setSortRows(accountId: number, rows: SortRow[], itemIds?: number[]): Promise<void>;
  /** Where those of the items that have a row for Quick Stash, or any copy of them, belong. */
  sortPlaces(accountId: number, itemIds: number[]): Promise<{ itemId: number; place: number }[]>;
  /** The accounts with a sort rule or a lock. */
  sortingAccounts(): Promise<number[]>;
  /** The rift maps the account marked as favorites, on the site or in the game, in the order it marked them. */
  riftFavorites(accountId: number): Promise<string[]>;
  /** Marks a rift map as the account's favorite, or takes the mark off; marking a marked one changes nothing. */
  setRiftFavorite(accountId: number, map: string, marked: boolean): Promise<void>;
  addWebRequest(accountId: number, charId: number, kind: WebRequest["kind"], arg: string): Promise<void>;
  /** The account's latest requests, newest first: at most `limit`, and every one still pending besides. */
  webRequests(accountId: number, limit: number): Promise<WebRequest[]>;
  /**
   * Takes back the character's request `id`, or all its requests when `id` is null, of one of `kinds`, if the game
   * hasn't applied it, and says how many it took back.
   */
  cancelWebRequests(accountId: number, charId: number, id: number | null, kinds: WebRequest["kind"][]): Promise<number>;
  /** The players' accounts that have cleared a Waystone, best tier first, then most guardian kills, at most `limit`. */
  waystoneRecords(limit: number): Promise<WaystoneRecord[]>;
  /** The players' totals, GM accounts left out. */
  serverCounts(): Promise<ServerCounts>;
  /** The account's records in each Venture it has any in, by Venture number. */
  accountVentures(accountId: number): Promise<VentureRecord[]>;
  /** The account's characters, in their order on the character select screen. */
  accountCharacters(accountId: number): Promise<AccountCharacter[]>;
  /** The items in a character's inventory or cart, if the character is the account's; else none. */
  characterItems(accountId: number, charId: number, where: "inventory" | "cart"): Promise<ItemStack[]>;
  /** How many times in a row refining each of these items, by unique ID, has failed (npc/custom/refiner.txt); one that
   * isn't listed has none. */
  refineFails(uniqueIds: string[]): Promise<Map<string, number>>;
  /** The highest gear step the account has re-forged to, by kind of slot (#ReforgeBest, as gearKind numbers them). */
  accountReforged(accountId: number): Promise<number[]>;
  /** The items in one of the account's storages, by the game's storage id: 0 (the default) for Kafra storage and 4 to
   * 13 for the lockers. */
  storageItems(accountId: number, storage?: number): Promise<ItemStack[]>;
  /** The account's lockers, by storage id: the one every account starts with, then those it bought. */
  accountLockers(accountId: number): Promise<Locker[]>;
  /** A character's Restock list, by item ID, if the character is the account's; else none. */
  restockList(accountId: number, charId: number): Promise<RestockEntry[]>;
  /** Replaces a character's Restock list, if the character is the account's. */
  saveRestock(accountId: number, charId: number, entries: RestockEntry[]): Promise<void>;
  /** The account's loot filters by name. An account that has none gets the default one, which picks everything up. */
  lootFilters(accountId: number): Promise<LootFilter[]>;
  /** Adds a loot filter and returns its id. */
  addLootFilter(accountId: number, name: string, settings: string): Promise<number>;
  /** Renames one of the account's loot filters, or changes its settings. The game loads what it plays by within seconds. */
  changeLootFilter(accountId: number, id: number, change: { name: string } | { settings: string }): Promise<void>;
  /** Makes one of the account's loot filters its default. */
  setDefaultLootFilter(accountId: number, id: number): Promise<void>;
  /** Deletes one of the account's loot filters, unless it's the default, which its characters then use. */
  deleteLootFilter(accountId: number, id: number): Promise<void>;
  /** Has the account's characters use its loot filters, by char_id. */
  useLootFilters(accountId: number, uses: Map<number, number>): Promise<void>;
  /** Every listing on sale at the Consignment Clerk, by seller, then oldest first. */
  marketListings(): Promise<Listing[]>;
  /** The character's listings on sale or back at the clerk, and its latest sales (at most `limit`, plus every one whose
   * zeny waits at the clerk), newest first, if the character is the account's; else none. */
  characterMarket(accountId: number, charId: number, limit: number): Promise<{ listings: Listing[]; sales: Sale[] }>;
  /** Takes the character's listing back to the clerk, if it's on sale, and says whether it did. */
  takeBackListing(accountId: number, charId: number, id: number): Promise<boolean>;
  /** Lowers the price of the character's listing to `price`, if it's on sale for more, and says whether it did. */
  lowerListingPrice(accountId: number, charId: number, id: number, price: number): Promise<boolean>;
  /** A character's skills with their levels, by skill ID, if the character is the account's; else none. */
  characterSkills(accountId: number, charId: number): Promise<Map<number, number>>;
  /** The quests in a character's quest log, if the character is the account's; else none. */
  characterQuests(accountId: number, charId: number): Promise<CharacterQuest[]>;
  /** The character's own number variables among `keys` that are set, if the character is the account's. */
  characterNumbers(accountId: number, charId: number, keys: string[]): Promise<Map<string, number>>;
  /** The lines of the character's TrainLog$, its tests in the Training Grounds, newest first, if it's the account's. */
  trainingLog(accountId: number, charId: number): Promise<string[]>;
  /** The account's number variables among `keys` that are set, each as its values by index (0 where unset). */
  accountNumbers(accountId: number, keys: string[]): Promise<Map<string, number[]>>;
  /** The account's plots in the Gathering Garden and the plants in its Almanac (#242). */
  accountGarden(accountId: number): Promise<GardenRecord>;
  /** The account's own garden's door and pot, if it has been opened, then those of the gardens it may visit. */
  gardenGates(accountId: number): Promise<GardenGate[]>;
  /** The last `most` remarks on the slate in that account's garden, newest first. */
  gardenSlate(accountId: number, most: number): Promise<SlateLine[]>;
  /** The character's number variables among `keys` that are set, each as its values by index (0 where unset), if the
   * character is the account's. */
  characterArrays(accountId: number, charId: number, keys: string[]): Promise<Map<string, number[]>>;
  /** The account's record of the monster, with the card luck of each card in `cards`. */
  monsterRecord(accountId: number, monsterId: number, cards: number[]): Promise<MonsterRecord>;
  /** A permanent global number variable's value ($<name>, in mapreg), as the map server last saved it, or 0. */
  serverNumber(name: string): Promise<number>;
  /** A permanent global text array's values ($<name>$, in mapreg), as the map server last saved them. */
  serverTexts(name: string): Promise<string[]>;
  /** Where the account has any of `itemIds`: storage, then its lockers, then its characters in
   * select-screen order. */
  itemHoldings(accountId: number, itemIds: number[]): Promise<ItemHolding[]>;
  /** The dead monsters from slow spawns on `maps`, the soonest back first. */
  respawnTimers(maps: string[]): Promise<RespawnTimer[]>;
  /** The account's progress in each act it has found any area of, by act. */
  accountActs(accountId: number): Promise<ActProgress[]>;
  accountWaystones(accountId: number): Promise<WaystoneProgress>;
}
