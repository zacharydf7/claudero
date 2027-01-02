import mysql, { type Pool, type PoolConnection, type RowDataPacket } from "mysql2/promise";
import type { IssueWithComments } from "./digest.ts";
import type { Attachment, NewFile } from "./files.ts";
import type { Comment, Issue, Kind, Status } from "./issues.ts";
import { GM_GROUP } from "./auth.ts";
import type {
  Account, AccountCharacter, ActProgress, Author, BestiaryEvent, CharacterQuest, ItemHolding, ItemLock, ItemMove,
  ItemStack, ItemTag, Listing, Locker, LootFilter, MonsterRecord, MoveLine, NewMove, OnlineCharacter,
  OwnParagonCharacter, ParagonCharacter, RankEvent, RespawnTimer, RestockEntry, Sale, SavedSearch, SellChoice,
  ServerCounts, SortRow, SortRule, Store, Streak, Tag, VentureRecord, WaystoneProgress, WaystoneRecord, WebRequest,
} from "./store.ts";
import { monsterRecord } from "./drops.ts";
import type { GardenGate, GardenRecord, SlateLine } from "./garden.ts";
import { journalRecord, type JournalRecord } from "./journal.ts";
import { FIRST_LOCKER, FIRST_LOCKER_KINDS, GARDEN_CHEST, LAST_LOCKER, LOCKER_MOST, lockerDefaultName }
  from "./lockers.ts";

// The portal's own tables live beside rAthena's in the same database, prefixed with portal_.
const SCHEMA = [
  `CREATE TABLE IF NOT EXISTS portal_issue (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    kind ENUM('bug', 'feature') NOT NULL,
    title VARCHAR(200) NOT NULL,
    body TEXT NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'open',
    author_account_id INT UNSIGNED NULL,
    author_name VARCHAR(23) NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    KEY status_idx (status)
  ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci`,
  `CREATE TABLE IF NOT EXISTS portal_comment (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    issue_id INT UNSIGNED NOT NULL,
    author_account_id INT UNSIGNED NULL,
    author_name VARCHAR(23) NOT NULL,
    body TEXT NOT NULL,
    status_from VARCHAR(20) NULL,
    status_to VARCHAR(20) NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    KEY issue_idx (issue_id, id),
    CONSTRAINT portal_comment_issue_fk FOREIGN KEY (issue_id) REFERENCES portal_issue (id)
  ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci`,
  // Files attached to an item (comment_id NULL) or to one of its comments. The table's name dates from when it held
  // only images.
  `CREATE TABLE IF NOT EXISTS portal_image (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    issue_id INT UNSIGNED NOT NULL,
    comment_id INT UNSIGNED NULL,
    name VARCHAR(100) NOT NULL,
    content_type VARCHAR(100) NOT NULL,
    data MEDIUMBLOB NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    KEY issue_idx (issue_id, id),
    CONSTRAINT portal_image_issue_fk FOREIGN KEY (issue_id) REFERENCES portal_issue (id),
    CONSTRAINT portal_image_comment_fk FOREIGN KEY (comment_id) REFERENCES portal_comment (id)
  ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci`,
  // Widens content_type, which was VARCHAR(20) when only images could be attached.
  "ALTER TABLE portal_image MODIFY content_type VARCHAR(100) NOT NULL",
  // The monsters each account pinned to its Bestiary (#163), in the order pinned.
  `CREATE TABLE IF NOT EXISTS portal_bestiary_pin (
    account_id INT UNSIGNED NOT NULL,
    mob_id INT UNSIGNED NOT NULL,
    pinned_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    PRIMARY KEY (account_id, mob_id)
  ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci`,
  // The searches each account saved on its Storage page (#341).
  `CREATE TABLE IF NOT EXISTS portal_saved_search (
    account_id INT UNSIGNED NOT NULL,
    name VARCHAR(40) COLLATE utf8mb4_bin NOT NULL,
    address VARCHAR(500) NOT NULL,
    PRIMARY KEY (account_id, name)
  ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci`,
  // The items each account locked there, with copy '' for every copy of one.
  `CREATE TABLE IF NOT EXISTS portal_item_lock (
    account_id INT UNSIGNED NOT NULL,
    item_id INT UNSIGNED NOT NULL,
    copy VARCHAR(255) NOT NULL DEFAULT '',
    PRIMARY KEY (account_id, item_id, copy)
  ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci`,
  // The items on each account's junk list.
  `CREATE TABLE IF NOT EXISTS portal_junk (
    account_id INT UNSIGNED NOT NULL,
    item_id INT UNSIGNED NOT NULL,
    PRIMARY KEY (account_id, item_id)
  ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci`,
  // Each account's own tags, and the items or copies that have them, named as in portal_item_lock.
  `CREATE TABLE IF NOT EXISTS portal_tag (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    account_id INT UNSIGNED NOT NULL,
    name VARCHAR(24) NOT NULL,
    color TINYINT UNSIGNED NOT NULL,
    KEY account_id (account_id)
  ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci`,
  `CREATE TABLE IF NOT EXISTS portal_item_tag (
    account_id INT UNSIGNED NOT NULL,
    tag_id INT UNSIGNED NOT NULL,
    item_id INT UNSIGNED NOT NULL,
    copy VARCHAR(255) NOT NULL DEFAULT '',
    PRIMARY KEY (account_id, tag_id, item_id, copy)
  ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci`,
  // Each account's rules for where its items belong, in order, and what they come to for each item (SortRow in
  // store.ts), which npc/custom/stash.txt reads.
  `CREATE TABLE IF NOT EXISTS portal_sort_rule (
    account_id INT UNSIGNED NOT NULL,
    position TINYINT UNSIGNED NOT NULL,
    address VARCHAR(500) NOT NULL,
    place TINYINT NOT NULL,
    PRIMARY KEY (account_id, position)
  ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci`,
  `CREATE TABLE IF NOT EXISTS portal_sort (
    account_id INT UNSIGNED NOT NULL,
    item_id INT UNSIGNED NOT NULL,
    step TINYINT NOT NULL,
    copy VARCHAR(255) NOT NULL DEFAULT '',
    place TINYINT NOT NULL,
    PRIMARY KEY (account_id, item_id, step, copy)
  ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci`,
  // How each account likes to sell (SellChoice in store.ts).
  `CREATE TABLE IF NOT EXISTS portal_sell_choice (
    account_id INT UNSIGNED NOT NULL PRIMARY KEY,
    bank BOOLEAN NOT NULL,
    above INT UNSIGNED NOT NULL
  ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci`,
];

export interface DbConfig {
  host: string;
  port: number;
  user: string;
  password: string;
  database: string;
}

export function dbConfigFromEnv(env: NodeJS.ProcessEnv): DbConfig {
  return {
    host: env.DB_HOST ?? "127.0.0.1",
    port: Number(env.DB_PORT ?? 3306),
    user: env.DB_USER ?? "ragnarok",
    password: env.DB_PASSWORD ?? "ragnarok",
    database: env.DB_NAME ?? "ragnarok",
  };
}

/** The skill's ID. */
const MC_PUSHCART = 39;

// The bits of `char`.option the game sets while a character rides (src/map/status.hpp): a Peco Peco or a gryphon, a
// dragon in any of its colors, a warg or a Mado Gear.
const OPTION_RIDING = 0x20;
const OPTION_DRAGON = 0x07880000;
const OPTION_WUGRIDER = 0x00200000;
const OPTION_MADOGEAR = 0x00400000;
const MOUNTED_OPTIONS = OPTION_RIDING | OPTION_DRAGON | OPTION_WUGRIDER | OPTION_MADOGEAR;

// By the game's storage id: Kafra storage, then the lockers (npc/custom/lockers.txt makes them).
const STORAGE_TABLES: Record<number, string> = { 0: "storage", 4: "gear_locker", 5: "locker1", 6: "locker2",
  7: "locker3", 8: "locker4", 9: "locker5", 10: "locker6", 11: "locker7", 12: "locker8", 13: "locker9",
  [GARDEN_CHEST]: "locker10" };

/** The numbers of the bits set in a BIGINT. */
const setBits = (value: number | string) =>
  [...BigInt(value).toString(2)].reverse().flatMap((bit, n) => (bit === "1" ? [n] : []));

const toAccount = (row: RowDataPacket): Account => ({
  accountId: row.account_id,
  userid: row.userid,
  passwordHash: row.user_pass,
  sex: row.sex,
  groupId: row.group_id,
  state: row.state,
});

const toIssue = (row: RowDataPacket): Issue => ({
  id: row.id,
  kind: row.kind,
  title: row.title,
  body: row.body,
  status: row.status,
  authorName: row.author_name,
  createdAt: row.created_at,
  updatedAt: row.updated_at,
});

const toComment = (row: RowDataPacket): Comment => ({
  id: row.id,
  issueId: row.issue_id,
  authorName: row.author_name,
  body: row.body,
  statusFrom: row.status_from,
  statusTo: row.status_to,
  createdAt: row.created_at,
});

const toAttachment = (row: RowDataPacket): Attachment => ({
  id: row.id,
  commentId: row.comment_id,
  name: row.name,
  contentType: row.content_type,
});

/** An Ancient's extra bonus from the params of its last four options, a byte each (item_ancient in src/map/itemdb.cpp). */
export function ancientOf(row: { [param: `option_parm${number}`]: number | undefined }): [number, number] | undefined {
  const [low, high, valueLow, valueHigh] = [1, 2, 3, 4].map((i) => (row[`option_parm${i}`] ?? 0) & 255);
  const value = valueLow | valueHigh << 8;
  return low | high ? [low | high << 8, value > 32767 ? value - 65536 : value] : undefined;
}

// A row of rAthena's inventory, cart_inventory or storage table.
const toItemStack = (row: RowDataPacket): ItemStack => ({
  itemId: row.nameid,
  amount: row.amount,
  equip: row.equip,
  identified: row.identify !== 0,
  refine: row.refine,
  step: row.enchantgrade,
  broken: row.attribute !== 0,
  cards: [row.card0, row.card1, row.card2, row.card3],
  options: [0, 1, 2, 3, 4].filter((i) => row[`option_id${i}`])
    .map((i) => [row[`option_id${i}`], row[`option_val${i}`]] as [number, number]),
  ancient: ancientOf(row),
  uniqueId: row.unique_text,
  // Only the inventory table has a favorite column.
  favorite: Boolean(row.favorite),
  rental: row.expire_time !== 0,
  // The two marks its first bonus's param keeps (F_ItemLocks and F_MovedBonus in crafting.txt).
  locks: row.option_parm0 & 15,
  moved: (row.option_parm0 >> 4) - 1,
});

/** A row of a bag's, cart's or storage's table as the game's movestored takes it. */
export const stackKey = (row: Record<string, unknown>) => [row.nameid, row.identify, row.refine, row.attribute,
  row.enchantgrade, row.expire_time, row.bound, row.unique_text, row.card0, row.card1, row.card2, row.card3,
  ...[0, 1, 2, 3, 4].flatMap((i) => [row[`option_id${i}`], row[`option_val${i}`], row[`option_parm${i}`]])].join(":");

/** An account's moves, for MariaDbStore's queries to narrow. */
const ACCOUNT_MOVES = "SELECT id, char_id, undoes, bank, created, waits, done FROM web_move WHERE account_id = ?";

const toHeldStack = (row: RowDataPacket): ItemStack => ({ ...toItemStack(row), bound: row.bound, rowId: row.id,
  key: stackKey(row) });

// A listing with its seller's name and stall sign, in the columns toItemStack reads; consign has no equip, attribute,
// expire_time or unique_id, since only unequipped, unbroken, lasting items are listed and a bought one gets a new ID.
const LISTING_SELECT = "SELECT l.*, 0 AS equip, 0 AS attribute, 0 AS expire_time, '0' AS unique_text, "
  + "c.name AS seller, IFNULL(s.title, '') AS sign FROM consign l JOIN `char` c ON c.char_id = l.char_id "
  + "LEFT JOIN consign_stall s ON s.char_id = l.char_id";

const toListing = (row: RowDataPacket): Listing => ({
  id: row.id,
  charId: row.char_id,
  seller: row.seller,
  sign: row.sign,
  stack: toItemStack(row),
  price: row.price,
  expires: row.expires,
  onSale: row.state === 0,
});

// Number variables' rows, as each variable's values by index, with 0 where an index is unset.
function byIndex(rows: RowDataPacket[]) {
  const found = new Map<string, number[]>();
  for (const row of rows) {
    const values = found.get(row.key) ?? [];
    while (values.length < row.index) values.push(0);
    values[row.index] = Number(row.value);
    found.set(row.key, values);
  }
  return found;
}

async function insertFiles(connection: PoolConnection, issueId: number, commentId: number | null, files: NewFile[]) {
  for (const file of files) {
    await connection.execute(
      "INSERT INTO portal_image (issue_id, comment_id, name, content_type, data) VALUES (?, ?, ?, ?, ?)",
      [issueId, commentId, file.name, file.contentType, Buffer.from(file.data)]);
  }
}

const ACCOUNT_COLUMNS = "account_id, userid, user_pass, sex, group_id, state";

export class MariaDbStore implements Store {
  private readonly pool: Pool;

  constructor(config: DbConfig) {
    // timezone 'Z' with the database container on UTC keeps DATETIME values in UTC end to end.
    this.pool = mysql.createPool({ ...config, charset: "utf8mb4", timezone: "Z", connectionLimit: 5 });
  }

  async migrate(): Promise<void> {
    for (const statement of SCHEMA) await this.pool.query(statement);
  }

  async close(): Promise<void> {
    await this.pool.end();
  }

  async findAccountByUserid(userid: string): Promise<Account | null> {
    const [rows] = await this.pool.query<RowDataPacket[]>(
      `SELECT ${ACCOUNT_COLUMNS} FROM login WHERE userid = ? AND sex <> 'S'`, [userid]);
    return rows[0] ? toAccount(rows[0]) : null;
  }

  async findAccountById(accountId: number): Promise<Account | null> {
    const [rows] = await this.pool.query<RowDataPacket[]>(
      `SELECT ${ACCOUNT_COLUMNS} FROM login WHERE account_id = ? AND sex <> 'S'`, [accountId]);
    return rows[0] ? toAccount(rows[0]) : null;
  }

  async listPlayerAccounts(): Promise<Account[]> {
    const [rows] = await this.pool.query<RowDataPacket[]>(
      `SELECT ${ACCOUNT_COLUMNS} FROM login WHERE sex <> 'S' ORDER BY account_id`);
    return rows.map(toAccount);
  }

  // One statement, so two requests at once can't both create the userid: login has no unique key on it, and MyISAM
  // locks the table for the whole statement.
  async createAccount(userid: string, passwordHash: string, sex: "M" | "F", groupId: number): Promise<number | null> {
    const [result] = await this.pool.execute<mysql.ResultSetHeader>(
      `INSERT INTO login (userid, user_pass, sex, group_id) SELECT ?, ?, ?, ? FROM DUAL
       WHERE NOT EXISTS (SELECT 1 FROM login WHERE userid = ?)`, [userid, passwordHash, sex, groupId, userid]);
    return result.affectedRows ? result.insertId : null;
  }

  async setPasswordHash(accountId: number, passwordHash: string): Promise<void> {
    await this.pool.execute("UPDATE login SET user_pass = ? WHERE account_id = ?", [passwordHash, accountId]);
  }

  async listIssues(): Promise<Issue[]> {
    const [rows] = await this.pool.query<RowDataPacket[]>("SELECT * FROM portal_issue ORDER BY updated_at DESC, id DESC");
    return rows.map(toIssue);
  }

  async getIssue(id: number): Promise<IssueWithComments | null> {
    const [issues] = await this.pool.query<RowDataPacket[]>("SELECT * FROM portal_issue WHERE id = ?", [id]);
    if (!issues[0]) return null;
    const [comments] = await this.pool.query<RowDataPacket[]>(
      "SELECT * FROM portal_comment WHERE issue_id = ? ORDER BY id", [id]);
    const [files] = await this.pool.query<RowDataPacket[]>(
      "SELECT id, comment_id, name, content_type FROM portal_image WHERE issue_id = ? ORDER BY id", [id]);
    return { issue: toIssue(issues[0]), comments: comments.map(toComment), files: files.map(toAttachment) };
  }

  async createIssue(kind: Kind, title: string, body: string, author: Author, files: NewFile[]): Promise<number> {
    return this.transaction(async (connection) => {
      const [result] = await connection.execute<mysql.ResultSetHeader>(
        "INSERT INTO portal_issue (kind, title, body, author_account_id, author_name) VALUES (?, ?, ?, ?, ?)",
        [kind, title, body, author.accountId, author.name]);
      await insertFiles(connection, result.insertId, null, files);
      return result.insertId;
    });
  }

  async addComment(issueId: number, author: Author, body: string, statusTo: Status | null,
    files: NewFile[]): Promise<void> {
    await this.transaction(async (connection) => {
      const [rows] = await connection.query<RowDataPacket[]>(
        "SELECT status FROM portal_issue WHERE id = ? FOR UPDATE", [issueId]);
      if (!rows[0]) throw new Error(`Issue #${issueId} does not exist.`);
      const statusFrom: Status = rows[0].status;
      const moved = statusTo !== null && statusTo !== statusFrom;
      const [result] = await connection.execute<mysql.ResultSetHeader>(
        `INSERT INTO portal_comment (issue_id, author_account_id, author_name, body, status_from, status_to)
         VALUES (?, ?, ?, ?, ?, ?)`,
        [issueId, author.accountId, author.name, body, moved ? statusFrom : null, moved ? statusTo : null]);
      await insertFiles(connection, issueId, result.insertId, files);
      await connection.execute(
        "UPDATE portal_issue SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        [moved ? statusTo : statusFrom, issueId]);
    });
  }

  async getFile(id: number): Promise<{ name: string; contentType: string; data: Uint8Array } | null> {
    const [rows] = await this.pool.query<RowDataPacket[]>(
      "SELECT name, content_type, data FROM portal_image WHERE id = ?", [id]);
    return rows[0] ? { name: rows[0].name, contentType: rows[0].content_type, data: rows[0].data } : null;
  }

  private async transaction<T>(work: (connection: PoolConnection) => Promise<T>): Promise<T> {
    const connection = await this.pool.getConnection();
    try {
      await connection.beginTransaction();
      const result = await work(connection);
      await connection.commit();
      return result;
    } catch (error) {
      await connection.rollback();
      throw error;
    } finally {
      connection.release();
    }
  }

  async onlineCharacters(): Promise<OnlineCharacter[]> {
    const [rows] = await this.pool.query<RowDataPacket[]>(
      "SELECT c.name, c.class, c.base_level, c.job_level, c.last_map, r.value AS power FROM `char` c "
      + "LEFT JOIN char_reg_num r ON r.char_id = c.char_id AND r.`key` = 'Power' AND r.`index` = 0 "
      + "WHERE c.online = 1 ORDER BY c.name");
    return rows.map((row) => ({
      name: row.name, classId: row.class, baseLevel: row.base_level, jobLevel: row.job_level, map: row.last_map,
      power: row.power === null ? null : Number(row.power),
    }));
  }

  // Characters with their Paragon level (0 when the variable is unset) and power, highest Paragon level first, then
  // highest base level. `where` picks them, with `values` for its ?s, and `limit` caps how many.
  private async paragonRows(where: string, values: unknown[], limit?: number)
    : Promise<(ParagonCharacter & { charId: number; online: boolean })[]> {
    const variable = (alias: string, key: string) =>
      `LEFT JOIN char_reg_num ${alias} ON ${alias}.char_id = c.char_id AND ${alias}.\`key\` = '${key}' `
      + `AND ${alias}.\`index\` = 0 `;
    const [rows] = await this.pool.query<RowDataPacket[]>(
      "SELECT c.char_id, c.name, c.class, c.online, lv.value AS level, pw.value AS power "
      + "FROM `char` c JOIN login l ON l.account_id = c.account_id "
      + variable("lv", "ParagonLv") + variable("po", "ParagonOn") + variable("pw", "Power") + `WHERE ${where} `
      + "ORDER BY COALESCE(lv.value, 0) DESC, c.base_level DESC, c.name"
      + (limit === undefined ? "" : " LIMIT ?"),
      limit === undefined ? values : [...values, limit]);
    return rows.map((row) => ({
      charId: row.char_id, online: row.online === 1, name: row.name, classId: row.class, level: Number(row.level ?? 0),
      power: row.power === null ? null : Number(row.power), ranks: [],
    }));
  }

  async paragonLadder(limit: number): Promise<ParagonCharacter[]> {
    const rows = await this.paragonRows("lv.value >= 1 AND po.value = 1 AND l.sex <> 'S' AND l.group_id < ?",
      [GM_GROUP], limit);
    return rows.map(({ charId: _, online: __, ...character }) => character);
  }

  async accountParagon(accountId: number): Promise<OwnParagonCharacter[]> {
    const rows = await this.paragonRows("c.account_id = ? AND po.value = 1", [accountId]);
    if (!rows.length) return [];
    const [variables] = await this.pool.query<RowDataPacket[]>(
      "SELECT char_id, `key`, `index`, value FROM char_reg_num "
      + "WHERE `key` IN ('ParagonRank', 'ParagonResets', 'ParagonPaid', 'ParagonWeek', 'ParagonKeys') "
      + "AND char_id IN (?)",
      [rows.map((row) => row.charId)]);
    return rows.map((row) => {
      const character: OwnParagonCharacter = { ...row, resets: 0, paid: 0, week: 0, keys: 0 };
      for (const v of variables.filter((v) => v.char_id === row.charId)) {
        if (v.key === "ParagonRank") character.ranks[v.index] = Number(v.value);
        else if (v.key === "ParagonResets") character.resets = Number(v.value);
        else if (v.key === "ParagonPaid") character.paid = Number(v.value);
        else if (v.key === "ParagonWeek") character.week = Number(v.value);
        else character.keys = Number(v.value);
      }
      return character;
    });
  }

  async accountMarks(accountId: number): Promise<number> {
    const [rows] = await this.pool.query<RowDataPacket[]>(
      "SELECT value FROM acc_reg_num WHERE account_id = ? AND `key` = '#CASHPOINTS' AND `index` = 0", [accountId]);
    return rows[0] ? Number(rows[0].value) : 0;
  }

  async accountPlayMinutes(accountId: number): Promise<number> {
    const [rows] = await this.pool.query<RowDataPacket[]>(
      "SELECT value FROM acc_reg_num WHERE account_id = ? AND `key` = '#PlayMinutes' AND `index` = 0", [accountId]);
    return rows[0] ? Number(rows[0].value) : 0;
  }

  async accountJournal(accountId: number): Promise<JournalRecord> {
    const [[rows], [done]] = await Promise.all([this.pool.query<RowDataPacket[]>(
      "SELECT `key`, `index`, value FROM acc_reg_num WHERE account_id = ? AND (`key` IN ('#BestKill', '#BestFound', "
      + "'#BestMastered', '#ReckonBest') OR `key` LIKE '#BestDevoted\\_%' OR `key` LIKE '#Star%')", [accountId]),
    this.pool.query<RowDataPacket[]>("SELECT q.char_id, q.quest_id FROM quest q JOIN `char` c ON c.char_id = q.char_id "
      + "WHERE c.account_id = ? AND q.state = '2'", [accountId])]);
    const quests = new Map<number, Set<number>>();
    for (const { char_id, quest_id } of done) {
      if (!quests.has(char_id)) quests.set(char_id, new Set());
      quests.get(char_id)!.add(Number(quest_id));
    }
    return journalRecord(rows.map((row) => ({ key: row.key, index: Number(row.index), value: Number(row.value) })),
      [...quests.values()]);
  }

  // The game makes bestiary_log when the map server starts (npc/custom/bestiary.txt).
  async bestiaryLog(accountId: number): Promise<BestiaryEvent[]> {
    const [rows] = await this.pool.query<RowDataPacket[]>(
      "SELECT `time`, char_name, mob_id, tier, map FROM bestiary_log WHERE account_id = ? ORDER BY id DESC",
      [accountId]);
    return rows.map((row) => ({ at: row.time, character: row.char_name, monster: Number(row.mob_id),
      tier: Number(row.tier), map: row.map }));
  }

  // The game makes rank_log when the map server starts (npc/custom/collections.txt).
  async rankLog(accountId: number, most: number): Promise<RankEvent[]> {
    const [rows] = await this.pool.query<RowDataPacket[]>("SELECT nameid, copies, knots, dust, old_rank, new_rank, "
      + "created FROM rank_log WHERE account_id = ? ORDER BY id DESC LIMIT ?", [accountId, most]);
    return rows.map((row) => ({ at: row.created, item: Number(row.nameid), copies: Number(row.copies),
      knots: Number(row.knots), dust: Number(row.dust), from: Number(row.old_rank), to: Number(row.new_rank) }));
  }

  async bestiaryPins(accountId: number): Promise<number[]> {
    const [rows] = await this.pool.query<RowDataPacket[]>(
      "SELECT mob_id FROM portal_bestiary_pin WHERE account_id = ? ORDER BY pinned_at, mob_id", [accountId]);
    return rows.map((row) => Number(row.mob_id));
  }

  async setBestiaryPin(accountId: number, monster: number, pinned: boolean): Promise<void> {
    await this.pool.query(pinned
      ? "INSERT IGNORE INTO portal_bestiary_pin (account_id, mob_id) VALUES (?, ?)"
      : "DELETE FROM portal_bestiary_pin WHERE account_id = ? AND mob_id = ?", [accountId, monster]);
  }

  async savedSearches(accountId: number): Promise<SavedSearch[]> {
    const [rows] = await this.pool.query<RowDataPacket[]>(
      "SELECT name, address FROM portal_saved_search WHERE account_id = ? ORDER BY name COLLATE utf8mb4_unicode_ci",
      [accountId]);
    return rows.map(({ name, address }) => ({ name, address }));
  }

  async saveSearch(accountId: number, name: string, address: string): Promise<void> {
    await this.pool.query("REPLACE INTO portal_saved_search (account_id, name, address) VALUES (?, ?, ?)",
      [accountId, name, address]);
  }

  async deleteSearch(accountId: number, name: string): Promise<void> {
    await this.pool.query("DELETE FROM portal_saved_search WHERE account_id = ? AND name = ?", [accountId, name]);
  }

  // npc/custom/moves.txt creates web_move and web_move_item and makes the moves.
  async addMoves(accountId: number, moves: NewMove[]): Promise<void> {
    await this.transaction(async (connection) => {
      for (const { charId, undoes, bank, lines } of moves) {
        const [{ insertId }] = await connection.query<mysql.ResultSetHeader>(
          "INSERT INTO web_move (account_id, char_id, undoes, bank) VALUES (?, ?, ?, ?)",
          [accountId, charId, undoes, bank]);
        await connection.query("INSERT INTO web_move_item (move, line, `from`, `to`, stack, amount) VALUES ?",
          [lines.map(({ line, from, to, stack, amount }) => [insertId, line, from, to, stack, amount])]);
      }
    });
  }

  async moves(accountId: number, limit: number): Promise<ItemMove[]> {
    const [rows] = await this.pool.query<RowDataPacket[]>(`(${ACCOUNT_MOVES} AND state = 0) UNION `
      + `(${ACCOUNT_MOVES} AND state = 1 ORDER BY id DESC LIMIT ?) ORDER BY id DESC`, [accountId, accountId, limit]);
    return this.withLines(rows);
  }

  async itemSales(accountId: number, hours: number, limit: number): Promise<ItemMove[]> {
    const [rows] = await this.pool.query<RowDataPacket[]>(`${ACCOUNT_MOVES} AND done > NOW() - INTERVAL ? HOUR `
      + "AND EXISTS (SELECT 1 FROM web_move_item i WHERE i.move = web_move.id AND i.kept > 0) ORDER BY id DESC LIMIT ?",
      [accountId, hours, limit]);
    return this.withLines(rows);
  }

  /** The moves of web_move's `rows`, with their stacks. */
  private async withLines(rows: RowDataPacket[]): Promise<ItemMove[]> {
    if (!rows.length) return [];
    const [items] = await this.pool.query<RowDataPacket[]>("SELECT move, line, `from`, `to`, stack, amount, moved, "
      + "reason, price, kept FROM web_move_item WHERE move IN (?) ORDER BY move, line", [rows.map(({ id }) => id)]);
    const lines = Map.groupBy(items, ({ move }) => move);
    return rows.map((row) => ({ id: row.id, charId: row.char_id, undoes: row.undoes, bank: !!row.bank,
      createdAt: row.created, waits: row.waits, doneAt: row.done, lines: (lines.get(row.id) ?? []).map(
        ({ line, from, to, stack, amount, moved, reason, price, kept }): MoveLine =>
          ({ line, from, to, stack, amount, moved, reason, price, kept })) }));
  }

  async cancelMove(accountId: number, id: number): Promise<boolean> {
    return this.transaction(async (connection) => {
      const [moves] = await connection.query<RowDataPacket[]>(
        "SELECT id FROM web_move WHERE account_id = ? AND id = ? AND state = 0 FOR UPDATE", [accountId, id]);
      if (!moves.length) return false;
      await connection.query("DELETE FROM web_move_item WHERE move = ? AND moved IS NULL", [id]);
      const [[{ left }]] = await connection.query<RowDataPacket[]>(
        "SELECT COUNT(*) AS `left` FROM web_move_item WHERE move = ?", [id]);
      await connection.query(left ? "UPDATE web_move SET state = 1, done = NOW() WHERE id = ?"
        : "DELETE FROM web_move WHERE id = ?", [id]);
      return true;
    });
  }

  async junk(accountId: number): Promise<number[]> {
    const [rows] = await this.pool.query<RowDataPacket[]>("SELECT item_id FROM portal_junk WHERE account_id = ?",
      [accountId]);
    return rows.map((row) => row.item_id);
  }

  async setJunk(accountId: number, itemIds: number[], listed: boolean): Promise<void> {
    if (!itemIds.length) return;
    await (listed ? this.pool.query("INSERT IGNORE INTO portal_junk (account_id, item_id) VALUES ?",
      [itemIds.map((id) => [accountId, id])])
      : this.pool.query("DELETE FROM portal_junk WHERE account_id = ? AND item_id IN (?)", [accountId, itemIds]));
  }

  async sellChoice(accountId: number): Promise<SellChoice | null> {
    const [[row]] = await this.pool.query<RowDataPacket[]>(
      "SELECT bank, above FROM portal_sell_choice WHERE account_id = ?", [accountId]);
    return row ? { bank: !!row.bank, above: row.above } : null;
  }

  async setSellChoice(accountId: number, { bank, above }: SellChoice): Promise<void> {
    await this.pool.query("REPLACE INTO portal_sell_choice (account_id, bank, above) VALUES (?, ?, ?)",
      [accountId, bank, above]);
  }

  async itemLocks(accountId: number): Promise<ItemLock[]> {
    const [rows] = await this.pool.query<RowDataPacket[]>("SELECT item_id, copy FROM portal_item_lock "
      + "WHERE account_id = ?", [accountId]);
    return rows.map((row) => ({ itemId: row.item_id, copy: row.copy }));
  }

  async setItemLock(accountId: number, { itemId, copy }: ItemLock, locked: boolean): Promise<void> {
    await this.pool.query(locked ? "REPLACE INTO portal_item_lock (account_id, item_id, copy) VALUES (?, ?, ?)"
      : "DELETE FROM portal_item_lock WHERE account_id = ? AND item_id = ? AND copy = ?", [accountId, itemId, copy]);
  }

  async tags(accountId: number): Promise<Tag[]> {
    const [rows] = await this.pool.query<RowDataPacket[]>(
      "SELECT id, name, color FROM portal_tag WHERE account_id = ? ORDER BY name", [accountId]);
    return rows.map(({ id, name, color }) => ({ id, name, color }));
  }

  async itemTags(accountId: number): Promise<ItemTag[]> {
    const [rows] = await this.pool.query<RowDataPacket[]>("SELECT tag_id, item_id, copy FROM portal_item_tag "
      + "WHERE account_id = ?", [accountId]);
    return rows.map((row) => ({ tagId: row.tag_id, itemId: row.item_id, copy: row.copy }));
  }

  async addTag(accountId: number, name: string, color: number): Promise<number> {
    const [result] = await this.pool.query<mysql.ResultSetHeader>(
      "INSERT INTO portal_tag (account_id, name, color) VALUES (?, ?, ?)", [accountId, name, color]);
    return result.insertId;
  }

  async changeTag(accountId: number, { id, name, color }: Tag): Promise<void> {
    await this.pool.query("UPDATE portal_tag SET name = ?, color = ? WHERE account_id = ? AND id = ?",
      [name, color, accountId, id]);
  }

  async deleteTag(accountId: number, id: number): Promise<void> {
    await this.pool.query("DELETE FROM portal_item_tag WHERE account_id = ? AND tag_id = ?", [accountId, id]);
    await this.pool.query("DELETE FROM portal_tag WHERE account_id = ? AND id = ?", [accountId, id]);
  }

  async setItemTag(accountId: number, tagId: number, items: ItemLock[], tagged: boolean): Promise<void> {
    if (!items.length) return;
    await (tagged ? this.pool.query("REPLACE INTO portal_item_tag (account_id, tag_id, item_id, copy) VALUES ?",
      [items.map(({ itemId, copy }) => [accountId, tagId, itemId, copy])])
      : this.pool.query("DELETE FROM portal_item_tag WHERE account_id = ? AND tag_id = ? AND (item_id, copy) IN (?)",
        [accountId, tagId, items.map(({ itemId, copy }) => [itemId, copy])]));
  }

  async sortRules(accountId: number): Promise<SortRule[]> {
    const [rows] = await this.pool.query<RowDataPacket[]>("SELECT address, place FROM portal_sort_rule "
      + "WHERE account_id = ? ORDER BY position", [accountId]);
    return rows.map(({ address, place }) => ({ address, place }));
  }

  async setSortRules(accountId: number, rules: SortRule[]): Promise<void> {
    await this.replaceRows("portal_sort_rule (account_id, position, address, place)", accountId,
      rules.map(({ address, place }, i) => [accountId, i, address, place]));
  }

  async setSortRows(accountId: number, rows: SortRow[], itemIds?: number[]): Promise<void> {
    await this.replaceRows("portal_sort (account_id, item_id, step, copy, place)", accountId,
      rows.map(({ itemId, step, copy, place }) => [accountId, itemId, step, copy, place]), itemIds);
  }

  async sortPlaces(accountId: number, itemIds: number[]): Promise<{ itemId: number; place: number }[]> {
    if (!itemIds.length) return [];
    const [rows] = await this.pool.query<RowDataPacket[]>("SELECT DISTINCT item_id, place FROM portal_sort "
      + "WHERE account_id = ? AND item_id IN (?)", [accountId, itemIds]);
    return rows.map((row) => ({ itemId: row.item_id, place: row.place }));
  }

  /** Replaces all of an account's rows in a table of its own, given as "<name> (<columns>)", or those of `itemIds`. */
  private async replaceRows(table: string, accountId: number, rows: unknown[][], itemIds?: number[]): Promise<void> {
    await this.transaction(async (connection) => {
      await connection.query(`DELETE FROM ${table.split(" ")[0]} WHERE account_id = ?${
        itemIds ? " AND item_id IN (?)" : ""}`, [accountId, itemIds]);
      if (rows.length) await connection.query(`INSERT INTO ${table} VALUES ?`, [rows]);
    });
  }

  async sortingAccounts(): Promise<number[]> {
    const [rows] = await this.pool.query<RowDataPacket[]>("SELECT account_id FROM portal_sort_rule UNION "
      + "SELECT account_id FROM portal_item_lock");
    return rows.map((row) => row.account_id);
  }

  // npc/custom/rift_search.txt creates rift_favorite and changes it as well.
  async riftFavorites(accountId: number): Promise<string[]> {
    const [rows] = await this.pool.query<RowDataPacket[]>(
      "SELECT map FROM rift_favorite WHERE account_id = ? ORDER BY added, map", [accountId]);
    return rows.map((row) => String(row.map));
  }

  async setRiftFavorite(accountId: number, map: string, marked: boolean): Promise<void> {
    await this.pool.query(marked ? "INSERT IGNORE INTO rift_favorite (account_id, map) VALUES (?, ?)"
      : "DELETE FROM rift_favorite WHERE account_id = ? AND map = ?", [accountId, map]);
  }

  async accountStreaks(accountId: number): Promise<Streak[]> {
    const [rows] = await this.pool.query<RowDataPacket[]>(
      "SELECT c.name, c.online, m.value AS map, k.value AS kills, l.value AS last, o.value AS off FROM `char` c "
      + "JOIN char_reg_str m ON m.char_id = c.char_id AND m.`key` = 'StreakMap$' "
      + "JOIN char_reg_num l ON l.char_id = c.char_id AND l.`key` = 'StreakLast' AND l.`index` = m.`index` "
      + "LEFT JOIN char_reg_num k ON k.char_id = c.char_id AND k.`key` = 'StreakKills' AND k.`index` = m.`index` "
      + "LEFT JOIN char_reg_num o ON o.char_id = c.char_id AND o.`key` = 'StreakOff' AND o.`index` = 0 "
      + "WHERE c.account_id = ? ORDER BY l.value DESC", [accountId]);
    return rows.map((row) => ({ name: row.name, map: row.map, kills: Number(row.kills ?? 0),
      last: new Date(Number(row.last) * 1000), loggedOut: row.off ? new Date(Number(row.off) * 1000) : null,
      online: Number(row.online) > 0 }));
  }

  // npc/custom/webrequests.txt creates web_request and applies its rows.
  async addWebRequest(accountId: number, charId: number, kind: WebRequest["kind"], arg: string): Promise<void> {
    await this.pool.query("INSERT INTO web_request (account_id, char_id, kind, arg) VALUES (?, ?, ?, ?)",
      [accountId, charId, kind, arg]);
  }

  async webRequests(accountId: number, limit: number): Promise<WebRequest[]> {
    const ofAccount = "SELECT id, char_id, kind, arg, created, state, message, done FROM web_request "
      + "WHERE account_id = ?";
    const [rows] = await this.pool.query<RowDataPacket[]>(`(${ofAccount} AND state = 0) UNION `
      + `(${ofAccount} ORDER BY id DESC LIMIT ?) ORDER BY id DESC`, [accountId, accountId, limit]);
    const states = ["pending", "done", "refused"] as const;
    return rows.map((row) => ({ id: row.id, charId: row.char_id, kind: row.kind, arg: row.arg, createdAt: row.created,
      state: states[row.state] ?? "refused", message: row.message, doneAt: row.done }));
  }

  async cancelWebRequests(accountId: number, charId: number, id: number | null,
    kinds: WebRequest["kind"][]): Promise<number> {
    const [result] = await this.pool.query<mysql.ResultSetHeader>(
      "DELETE FROM web_request WHERE account_id = ? AND char_id = ? AND kind IN (?) AND state = 0"
      + (id === null ? "" : " AND id = ?"), id === null ? [accountId, charId, kinds] : [accountId, charId, kinds, id]);
    return result.affectedRows;
  }

  async accountVentures(accountId: number): Promise<VentureRecord[]> {
    const [rows] = await this.pool.query<RowDataPacket[]>(
      "SELECT `key`, value FROM acc_reg_num WHERE account_id = ? AND `index` = 0 AND `key` LIKE '#Ven%'", [accountId]);
    const fields = { Stars: "stars", Clears: "clears", Best: "bestTime", Emp: "bestTier" } as const;
    const records = new Map<number, VentureRecord>();
    for (const row of rows) {
      const match = /^#Ven(\d+)(Stars|Clears|Best|Emp)$/.exec(row.key);
      if (!match) continue;
      const venture = Number(match[1]);
      const record = records.get(venture) ?? { venture, stars: 0, clears: 0, bestTime: 0, bestTier: 0 };
      record[fields[match[2] as keyof typeof fields]] = Number(row.value);
      records.set(venture, record);
    }
    return [...records.values()].sort((a, b) => a.venture - b.venture);
  }

  async accountCharacters(accountId: number): Promise<AccountCharacter[]> {
    const [rows] = await this.pool.query<RowDataPacket[]>(
      "SELECT c.*, r.value AS power, p.value AS play_minutes, j.value AS change_level, s.value AS strokes, "
      + "a.value AS top_level, l.value AS legacy, "
      + `EXISTS (SELECT 1 FROM skill k WHERE k.char_id = c.char_id AND k.id = ${MC_PUSHCART}) AS pushcart `
      + "FROM `char` c "
      + "LEFT JOIN char_reg_num r ON r.char_id = c.char_id AND r.`key` = 'Power' AND r.`index` = 0 "
      + "LEFT JOIN char_reg_num p ON p.char_id = c.char_id AND p.`key` = 'PlayMinutes' AND p.`index` = 0 "
      + "LEFT JOIN char_reg_num j ON j.char_id = c.char_id AND j.`key` = 'jobchange_level' AND j.`index` = 0 "
      + "LEFT JOIN char_reg_num s ON s.char_id = c.char_id AND s.`key` = 'A5Strokes' AND s.`index` = 0 "
      + "LEFT JOIN acc_reg_num a ON a.account_id = c.account_id AND a.`key` = '#TopLevel' AND a.`index` = 0 "
      + "LEFT JOIN acc_reg_num l ON l.account_id = c.account_id AND l.`key` = '#LegacyLv' AND l.`index` = 0 "
      + "WHERE c.account_id = ? ORDER BY c.char_num", [accountId]);
    return rows.map((row) => ({
      charId: row.char_id, name: row.name, classId: row.class, baseLevel: row.base_level, jobLevel: row.job_level,
      zeny: row.zeny, map: row.last_map, online: row.online === 1, power: row.power === null ? null : Number(row.power),
      stats: [row.str, row.agi, row.vit, row.int, row.dex, row.luk],
      traits: [row.pow, row.sta, row.wis, row.spl, row.con, row.crt], maxHp: row.max_hp, maxSp: row.max_sp,
      statusPoints: row.status_point, traitPoints: row.trait_point, skillPoints: row.skill_point,
      changeLevel: Number(row.change_level ?? 0), strokes: Number(row.strokes ?? 0),
      bagSlots: row.inventory_slots, pushcart: row.pushcart === 1, playMinutes: Number(row.play_minutes ?? 0),
      baseExp: Number(row.base_exp), jobExp: Number(row.job_exp),
      topLevel: Number(row.top_level ?? 0), legacy: Number(row.legacy ?? 0),
      look: { sex: row.sex, hair: row.hair, hairColor: row.hair_color, clothesColor: row.clothes_color,
        riding: (row.option & MOUNTED_OPTIONS) !== 0, top: row.head_top, middle: row.head_mid, bottom: row.head_bottom },
    }));
  }

  async characterItems(accountId: number, charId: number, where: "inventory" | "cart"): Promise<ItemStack[]> {
    const [rows] = await this.pool.query<RowDataPacket[]>(
      `SELECT i.*, CAST(i.unique_id AS CHAR) AS unique_text FROM ${where === "cart" ? "cart_inventory" : "inventory"} `
      + "i "
      + "JOIN `char` c ON c.char_id = i.char_id WHERE i.char_id = ? AND c.account_id = ? ORDER BY i.id",
      [charId, accountId]);
    return rows.map(toHeldStack);
  }

  async refineFails(uniqueIds: string[]): Promise<Map<string, number>> {
    if (!uniqueIds.length) return new Map();
    const [rows] = await this.pool.query<RowDataPacket[]>(
      "SELECT CAST(unique_id AS CHAR) AS unique_text, fails FROM refine_fail WHERE unique_id IN (?)", [uniqueIds]);
    return new Map(rows.map((row) => [row.unique_text, row.fails]));
  }

  async accountReforged(accountId: number): Promise<number[]> {
    const [rows] = await this.pool.query<RowDataPacket[]>(
      "SELECT `index`, value FROM acc_reg_num WHERE account_id = ? AND `key` = '#ReforgeBest'", [accountId]);
    const best: number[] = [];
    for (const row of rows) best[row.index] = Number(row.value);
    return best;
  }

  async storageItems(accountId: number, storage = 0): Promise<ItemStack[]> {
    const table = STORAGE_TABLES[storage];
    const [rows] = await this.pool.query<RowDataPacket[]>(
      `SELECT *, CAST(unique_id AS CHAR) AS unique_text FROM ${table} WHERE account_id = ? ORDER BY id`, [accountId]);
    return rows.map(toHeldStack);
  }

  async accountLockers(accountId: number): Promise<Locker[]> {
    const ids = [...Array.from({ length: LAST_LOCKER - FIRST_LOCKER + 1 }, (_, i) => FIRST_LOCKER + i), GARDEN_CHEST];
    const [[numbers], [names]] = await Promise.all([
      this.pool.query<RowDataPacket[]>("SELECT `key`, value FROM acc_reg_num WHERE account_id = ? AND `index` = 0 "
        + "AND `key` IN (?)", [accountId, ids.flatMap((id) => [`#LockerSlots${id}`, `#LockerTakes${id}`])]),
      this.pool.query<RowDataPacket[]>("SELECT `key`, value FROM acc_reg_str WHERE account_id = ? AND `index` = 0 "
        + "AND `key` IN (?)", [accountId, ids.map((id) => `#LockerName${id}$`)])]);
    const value = new Map<string, string>([...numbers, ...names].map((row) => [row.key, String(row.value)]));
    // The game sets the first locker up at the account's next login.
    if (!value.has(`#LockerSlots${FIRST_LOCKER}`)) {
      value.set(`#LockerSlots${FIRST_LOCKER}`, String(LOCKER_MOST));
      value.set(`#LockerTakes${FIRST_LOCKER}`, String(FIRST_LOCKER_KINDS));
    }
    return ids.filter((id) => Number(value.get(`#LockerSlots${id}`) ?? 0) > 0).map((id) => ({ id,
      name: value.get(`#LockerName${id}$`) ?? lockerDefaultName(id), slots: Number(value.get(`#LockerSlots${id}`)),
      kinds: Number(value.get(`#LockerTakes${id}`) ?? 0) }));
  }

  // npc/custom/consign.txt creates consign, consign_sale and consign_stall.
  async marketListings(): Promise<Listing[]> {
    const [rows] = await this.pool.query<RowDataPacket[]>(`${LISTING_SELECT} WHERE l.state = 0 ORDER BY c.name, l.id`);
    return rows.map(toListing);
  }

  async characterMarket(accountId: number, charId: number, limit: number) {
    const [[listings], [sales]] = await Promise.all([
      this.pool.query<RowDataPacket[]>(`${LISTING_SELECT} WHERE l.char_id = ? AND c.account_id = ? AND l.state < 2 `
        + "ORDER BY l.id", [charId, accountId]),
      this.pool.query<RowDataPacket[]>("SELECT s.nameid, s.amount, s.zeny, s.buyer, s.sold, s.paid FROM consign_sale s "
        + "JOIN `char` c ON c.char_id = s.char_id WHERE s.char_id = ? AND c.account_id = ? AND (s.paid = 0 OR s.id IN "
        + "(SELECT id FROM (SELECT id FROM consign_sale WHERE char_id = ? ORDER BY id DESC LIMIT ?) latest)) "
        + "ORDER BY s.id DESC", [charId, accountId, charId, limit])]);
    return {
      listings: listings.map(toListing),
      sales: sales.map((row): Sale => ({ itemId: row.nameid, amount: row.amount, zeny: row.zeny, buyer: row.buyer,
        sold: row.sold, waiting: row.paid === 0 })),
    };
  }

  // The game claims a listing with an UPDATE that checks its state and price, so these can't undo a sale.
  async takeBackListing(accountId: number, charId: number, id: number) {
    const [result] = await this.pool.query<mysql.ResultSetHeader>("UPDATE consign l JOIN `char` c "
      + "ON c.char_id = l.char_id SET l.state = 1 WHERE l.id = ? AND l.char_id = ? AND c.account_id = ? "
      + "AND l.state = 0", [id, charId, accountId]);
    return result.affectedRows > 0;
  }

  async lowerListingPrice(accountId: number, charId: number, id: number, price: number) {
    const [result] = await this.pool.query<mysql.ResultSetHeader>("UPDATE consign l JOIN `char` c "
      + "ON c.char_id = l.char_id SET l.price = ? WHERE l.id = ? AND l.char_id = ? AND c.account_id = ? "
      + "AND l.state = 0 AND l.price > ?", [price, id, charId, accountId, price]);
    return result.affectedRows > 0;
  }

  // npc/custom/stash.txt creates restock.
  async restockList(accountId: number, charId: number): Promise<RestockEntry[]> {
    const [rows] = await this.pool.query<RowDataPacket[]>(
      "SELECT r.nameid, r.amount FROM restock r JOIN `char` c ON c.char_id = r.char_id "
      + "WHERE r.char_id = ? AND c.account_id = ? ORDER BY r.nameid", [charId, accountId]);
    return rows.map((row) => ({ itemId: Number(row.nameid), amount: Number(row.amount) }));
  }

  async saveRestock(accountId: number, charId: number, entries: RestockEntry[]): Promise<void> {
    await this.transaction(async (connection) => {
      const [owned] = await connection.query<RowDataPacket[]>(
        "SELECT 1 FROM `char` WHERE char_id = ? AND account_id = ?", [charId, accountId]);
      if (!owned.length) return;
      await connection.query("DELETE FROM restock WHERE char_id = ?", [charId]);
      if (entries.length) {
        await connection.query("INSERT INTO restock (char_id, nameid, amount) VALUES ?",
          [entries.map((entry) => [charId, entry.itemId, entry.amount])]);
      }
    });
  }

  // npc/custom/commands.txt creates loot_filter and loot_filter_use, and reads a character's filter again once it's marked
  // stale. Its F_LootLoad makes the same default filter.
  async lootFilters(accountId: number): Promise<LootFilter[]> {
    await this.pool.query("INSERT IGNORE INTO loot_filter (account_id, name, is_default, settings) "
      + "SELECT ?, 'Basic', 1, '' FROM DUAL WHERE NOT EXISTS "
      + "(SELECT 1 FROM loot_filter WHERE account_id = ? AND is_default = 1)", [accountId, accountId]);
    const [[filters], [uses]] = await Promise.all([
      this.pool.query<RowDataPacket[]>("SELECT * FROM loot_filter WHERE account_id = ? ORDER BY name", [accountId]),
      this.pool.query<RowDataPacket[]>("SELECT c.char_id, u.filter_id FROM `char` c "
        + "LEFT JOIN loot_filter_use u ON u.char_id = c.char_id WHERE c.account_id = ?", [accountId])]);
    // A character that hasn't logged in yet has no filter, and will get the default.
    return filters.map((row) => ({ id: row.id, name: row.name, isDefault: row.is_default === 1, settings: row.settings,
      characters: uses.filter((use) => use.filter_id === row.id || (use.filter_id === null && row.is_default === 1))
        .map((use) => use.char_id) }));
  }

  async addLootFilter(accountId: number, name: string, settings: string): Promise<number> {
    const [result] = await this.pool.query<mysql.ResultSetHeader>(
      "INSERT INTO loot_filter (account_id, name, settings) VALUES (?, ?, ?)", [accountId, name, settings]);
    return result.insertId;
  }

  async changeLootFilter(accountId: number, id: number, change: { name: string } | { settings: string }): Promise<void> {
    await this.pool.query("UPDATE loot_filter SET ? WHERE id = ? AND account_id = ?", [change, id, accountId]);
    await this.pool.query("UPDATE loot_filter_use SET stale = 1 WHERE filter_id = ?", [id]);
  }

  async setDefaultLootFilter(accountId: number, id: number): Promise<void> {
    await this.pool.query("UPDATE loot_filter SET is_default = (id = ?) WHERE account_id = ?", [id, accountId]);
  }

  async deleteLootFilter(accountId: number, id: number): Promise<void> {
    await this.transaction(async (connection) => {
      const [result] = await connection.query<mysql.ResultSetHeader>(
        "DELETE FROM loot_filter WHERE id = ? AND account_id = ? AND is_default = 0", [id, accountId]);
      if (!result.affectedRows) return;
      await connection.query("UPDATE loot_filter_use u JOIN loot_filter f ON f.account_id = ? AND f.is_default = 1 "
        + "SET u.filter_id = f.id, u.stale = 1 WHERE u.filter_id = ?", [accountId, id]);
    });
  }

  async useLootFilters(accountId: number, uses: Map<number, number>): Promise<void> {
    for (const [charId, filterId] of uses) {
      await this.pool.query("INSERT INTO loot_filter_use (char_id, filter_id, stale) SELECT c.char_id, f.id, 1 "
        + "FROM `char` c JOIN loot_filter f ON f.account_id = c.account_id "
        + "WHERE c.account_id = ? AND c.char_id = ? AND f.id = ? "
        + "ON DUPLICATE KEY UPDATE filter_id = f.id, stale = 1", [accountId, charId, filterId]);
    }
  }

  async characterSkills(accountId: number, charId: number): Promise<Map<number, number>> {
    const [rows] = await this.pool.query<RowDataPacket[]>(
      "SELECT s.id, s.lv FROM skill s JOIN `char` c ON c.char_id = s.char_id WHERE s.char_id = ? AND c.account_id = ?",
      [charId, accountId]);
    return new Map(rows.map((row) => [Number(row.id), Number(row.lv)]));
  }

  async characterQuests(accountId: number, charId: number): Promise<CharacterQuest[]> {
    const [rows] = await this.pool.query<RowDataPacket[]>(
      "SELECT q.quest_id, q.state, q.count1, q.count2, q.count3 FROM quest q JOIN `char` c ON c.char_id = q.char_id "
      + "WHERE q.char_id = ? AND c.account_id = ?", [charId, accountId]);
    return rows.map((row) => ({ questId: row.quest_id, state: Number(row.state),
      counts: [row.count1, row.count2, row.count3] }));
  }

  async characterNumbers(accountId: number, charId: number, keys: string[]): Promise<Map<string, number>> {
    if (!keys.length) return new Map();
    const [rows] = await this.pool.query<RowDataPacket[]>(
      "SELECT r.`key`, r.value FROM char_reg_num r JOIN `char` c ON c.char_id = r.char_id "
      + "WHERE r.char_id = ? AND c.account_id = ? AND r.`index` = 0 AND r.`key` IN (?)", [charId, accountId, keys]);
    return new Map(rows.map((row) => [row.key, Number(row.value)]));
  }

  async trainingLog(accountId: number, charId: number): Promise<string[]> {
    const [rows] = await this.pool.query<RowDataPacket[]>(
      "SELECT r.value FROM char_reg_str r JOIN `char` c ON c.char_id = r.char_id "
      + "WHERE r.char_id = ? AND c.account_id = ? AND r.`key` = 'TrainLog$' ORDER BY r.`index`", [charId, accountId]);
    return rows.map((row) => row.value);
  }

  async accountNumbers(accountId: number, keys: string[]): Promise<Map<string, number[]>> {
    const [rows] = await this.pool.query<RowDataPacket[]>(
      "SELECT `key`, `index`, value FROM acc_reg_num WHERE account_id = ? AND `key` IN (?)", [accountId, keys]);
    return byIndex(rows);
  }

  // npc/custom/visiting.txt creates garden_gate and garden_slate. Its F_VisitSql has the same rule for who may visit.
  async gardenGates(accountId: number): Promise<GardenGate[]> {
    const [rows] = await this.pool.query<RowDataPacket[]>("SELECT g.*, c.char_id, c.name FROM garden_gate g "
      + "JOIN `char` c ON c.char_id = (SELECT char_id FROM `char` WHERE account_id = g.account_id "
      + "ORDER BY base_level DESC, char_id LIMIT 1) WHERE g.account_id = ? OR g.door = 1 OR (g.door = 0 AND EXISTS (SELECT 1 FROM `char` o JOIN `char` v ON "
      + "v.account_id = ? LEFT JOIN friends f ON f.char_id = o.char_id AND f.friend_id = v.char_id WHERE "
      + "o.account_id = g.account_id AND (f.friend_id IS NOT NULL OR (o.party_id > 0 AND o.party_id = v.party_id) OR "
      + "(o.guild_id > 0 AND o.guild_id = v.guild_id)))) ORDER BY g.account_id = ? DESC, g.account_id LIMIT 100",
    [accountId, accountId, accountId]);
    return rows.map((r) => ({ account: r.account_id, owner: { id: r.char_id, name: r.name }, door: r.door, plant: r.plant,
      ripe: r.ripe, guest: r.guest, guestId: r.guest_id }));
  }

  async gardenSlate(accountId: number, most: number): Promise<SlateLine[]> {
    const [rows] = await this.pool.query<RowDataPacket[]>(
      "SELECT guest, remark FROM garden_slate WHERE account_id = ? ORDER BY at DESC LIMIT ?", [accountId, most]);
    return rows.map((r) => ({ guest: r.guest, remark: r.remark }));
  }

  // npc/custom/garden.txt creates garden_plot and garden_plant, and garden_giants.txt garden_giant.
  async accountGarden(accountId: number): Promise<GardenRecord> {
    const [[plots], [plants], [giants], [coal]] = await Promise.all([
      this.pool.query<RowDataPacket[]>("SELECT * FROM garden_plot WHERE account_id = ? ORDER BY plot", [accountId]),
      this.pool.query<RowDataPacket[]>("SELECT * FROM garden_plant WHERE account_id = ? ORDER BY plant", [accountId]),
      this.pool.query<RowDataPacket[]>("SELECT t.plant, t.best, t.mine, (SELECT c.name FROM garden_giant g JOIN `char` c "
        + "ON c.char_id = g.char_id WHERE g.plant = t.plant AND g.size = t.best LIMIT 1) AS `by` FROM (SELECT plant, "
        + "MAX(size) AS best, MAX(IF(account_id = ?, size, 0)) AS mine FROM garden_giant GROUP BY plant) t", [accountId]),
      this.pool.query<RowDataPacket[]>(`SELECT amount FROM ${STORAGE_TABLES[GARDEN_CHEST]} WHERE account_id = ? AND nameid = 1003`,
        [accountId])]);
    return {
      chestCoal: coal[0]?.amount ?? 0,
      plots: plots.map((row) => ({ plot: row.plot, plant: row.plant, compost: row.compost, ripe: row.ripe,
        rest: row.rest, water: row.water > 0, beside: setBits(row.beside), lastPlant: row.last_plant,
        lastCompost: row.last_compost, tended: row.tended })),
      plants: plants.map((row) => ({ plant: row.plant, known: row.known, notBeside: row.not_beside,
        notCompost: row.not_compost, notRest: row.not_rest, harvests: row.harvests, perfect: row.perfect })),
      giants: giants.map((row) => ({ plant: row.plant, mine: Number(row.mine), best: row.best, by: row.by })),
    };
  }

  async characterArrays(accountId: number, charId: number, keys: string[]): Promise<Map<string, number[]>> {
    const [rows] = await this.pool.query<RowDataPacket[]>(
      "SELECT r.`key`, r.`index`, r.value FROM char_reg_num r JOIN `char` c ON c.char_id = r.char_id "
      + "WHERE r.char_id = ? AND c.account_id = ? AND r.`key` IN (?)", [charId, accountId, keys]);
    return byIndex(rows);
  }

  async monsterRecord(accountId: number, monsterId: number, cards: number[]): Promise<MonsterRecord> {
    const [rows] = await this.pool.query<RowDataPacket[]>(
      "SELECT `key`, `index`, value FROM acc_reg_num WHERE account_id = ? AND (`key` IN (?, ?, ?, ?) "
      + "OR (`key` = '#BestSlain' AND `index` = ?) OR (`key` = '#CardLuck' AND `index` IN (?)))",
      [accountId, `#Drop_${monsterId}`, `#DropX_${monsterId}`, `#DropM_${monsterId}`, `#Loot_${monsterId}`, monsterId,
        cards.length ? cards : [0]]);
    return monsterRecord(monsterId, rows.map((row) => ({ key: row.key, index: Number(row.index),
      value: Number(row.value) })));
  }

  async serverNumber(name: string): Promise<number> {
    const [rows] = await this.pool.query<RowDataPacket[]>(
      "SELECT value FROM mapreg WHERE varname = ? AND `index` = 0", [`$${name}`]);
    return rows[0] ? Number(rows[0].value) || 0 : 0;
  }

  async serverTexts(name: string): Promise<string[]> {
    const [rows] = await this.pool.query<RowDataPacket[]>("SELECT value FROM mapreg WHERE varname = ?", [`$${name}$`]);
    return rows.map((row) => String(row.value));
  }

  async itemHoldings(accountId: number, itemIds: number[]): Promise<ItemHolding[]> {
    if (!itemIds.length) return [];
    const kept = ([id, table]: [string, string]) =>
      `SELECT nameid, '${id === "0" ? "storage" : "locker"}' AS place, ${id} AS tab, NULL AS name, `
      + `NULL AS slot, SUM(amount) AS amount, 0 AS equipped FROM ${table} WHERE account_id = ? AND nameid IN (?) `
      + "GROUP BY nameid";
    const carried = (place: string, table: string) =>
      `SELECT i.nameid, '${place}' AS place, 0 AS tab, c.name, c.char_num AS slot, SUM(i.amount) AS amount, `
      + `SUM(IF(i.equip <> 0, i.amount, 0)) AS equipped FROM ${table} i JOIN \`char\` c ON c.char_id = i.char_id `
      + "WHERE c.account_id = ? AND i.nameid IN (?) GROUP BY c.char_id, i.nameid";
    const queries = [...Object.entries(STORAGE_TABLES).map(kept), carried("inventory", "inventory"),
      carried("cart", "cart_inventory")];
    const [[rows], lockers] = await Promise.all([this.pool.query<RowDataPacket[]>(
      `${queries.join(" UNION ALL ")} ORDER BY slot, FIELD(place, 'storage', 'locker', 'inventory', 'cart'), tab`,
      queries.flatMap(() => [accountId, itemIds])), this.accountLockers(accountId)]);
    return rows.filter((row) => Number(row.amount) > 0).map((row) => {
      const tab = Number(row.tab);
      return { itemId: Number(row.nameid), place: row.place, tab, character: row.name, amount: Number(row.amount),
        equipped: Number(row.equipped), ...row.place === "locker"
          ? { locker: lockers.find((locker) => locker.id === tab)?.name ?? lockerDefaultName(tab) } : {} };
    });
  }

  async respawnTimers(maps: string[]): Promise<RespawnTimer[]> {
    if (!maps.length) return [];
    const [rows] = await this.pool.query<RowDataPacket[]>(
      "SELECT map, mob_id, respawn_at FROM respawn_timer WHERE map IN (?) ORDER BY respawn_at", [maps]);
    return rows.map((row) => ({ map: row.map, mobId: row.mob_id, respawnAt: new Date(Number(row.respawn_at) * 1000) }));
  }

  async accountActs(accountId: number): Promise<ActProgress[]> {
    const [rows] = await this.pool.query<RowDataPacket[]>(
      "SELECT `key`, value FROM acc_reg_num WHERE account_id = ? AND `index` = 0 AND `key` LIKE '#A%'", [accountId]);
    const acts = new Map<number, ActProgress>();
    for (const row of rows) {
      const match = /^#A(\d+)(Reached|Waypoints)$/.exec(row.key);
      if (!match) continue;
      const act = Number(match[1]);
      const progress = acts.get(act) ?? { act, reached: 0, waypoints: 0 };
      progress[match[2] === "Reached" ? "reached" : "waypoints"] = Number(row.value);
      acts.set(act, progress);
    }
    return [...acts.values()].filter((progress) => progress.reached).sort((a, b) => a.act - b.act);
  }

  async accountWaystones(accountId: number): Promise<WaystoneProgress> {
    const [rows] = await this.pool.query<RowDataPacket[]>(
      "SELECT `key`, value FROM acc_reg_num WHERE account_id = ? AND `index` = 0 "
      + "AND `key` IN ('#WayBest', '#WayGuardian', '#WayHellGuardian', '#WayInfernoGuardian', '#WayHavocGuardian', "
      + "'#WayStrifeGuardian', '#WayRevisionGuardian', '#WayLimboGuardian', '#WayOblivionGuardian', "
      + "'#WayRagnarokGuardian', '#Fortune', '#FortuneDay', '#FortuneSave')",
      [accountId]);
    const value = (key: string) => Number(rows.find((row) => row.key === key)?.value ?? 0);
    return { bestTier: value("#WayBest"), guardianKills: value("#WayGuardian"), hellKills: value("#WayHellGuardian"),
      infernoKills: value("#WayInfernoGuardian"), havocKills: value("#WayHavocGuardian"),
      strifeKills: value("#WayStrifeGuardian"), revisionKills: value("#WayRevisionGuardian"),
      limboKills: value("#WayLimboGuardian"), oblivionKills: value("#WayOblivionGuardian"),
      ragnarokKills: value("#WayRagnarokGuardian"),
      fortune: { charges: value("#Fortune"), day: value("#FortuneDay"), saved: value("#FortuneSave") > 0 } };
  }

  async serverCounts(): Promise<ServerCounts> {
    const players = "SELECT account_id FROM login WHERE sex <> 'S' AND group_id < ?";
    const [[row]] = await this.pool.query<RowDataPacket[]>(
      `SELECT (SELECT COUNT(*) FROM (${players}) p) AS accounts, `
      + `(SELECT COUNT(*) FROM \`char\` WHERE account_id IN (${players})) AS characters, `
      + "(SELECT COALESCE(SUM(value), 0) FROM acc_reg_num WHERE `key` REGEXP '^#Ven[0-9]+Clears$' AND `index` = 0 "
      + `AND account_id IN (${players})) AS clears`, [GM_GROUP, GM_GROUP, GM_GROUP]);
    return { accounts: Number(row.accounts), characters: Number(row.characters), ventureClears: Number(row.clears) };
  }

  async waystoneRecords(limit: number): Promise<WaystoneRecord[]> {
    const [records] = await this.pool.query<RowDataPacket[]>(
      "SELECT b.account_id, b.value AS best, COALESCE(g.value, 0) AS kills, COALESCE(h.value, 0) AS hell, "
      + "COALESCE(i.value, 0) AS inferno, COALESCE(v.value, 0) AS havoc, COALESCE(s.value, 0) AS strife, "
      + "COALESCE(r.value, 0) AS revision, COALESCE(m.value, 0) AS limbo, COALESCE(o.value, 0) AS oblivion, "
      + "COALESCE(a.value, 0) AS ragnarok "
      + "FROM acc_reg_num b JOIN login l ON l.account_id = b.account_id "
      + "LEFT JOIN acc_reg_num g ON g.account_id = b.account_id AND g.`key` = '#WayGuardian' AND g.`index` = 0 "
      + "LEFT JOIN acc_reg_num h ON h.account_id = b.account_id AND h.`key` = '#WayHellGuardian' AND h.`index` = 0 "
      + "LEFT JOIN acc_reg_num i ON i.account_id = b.account_id AND i.`key` = '#WayInfernoGuardian' AND i.`index` = 0 "
      + "LEFT JOIN acc_reg_num v ON v.account_id = b.account_id AND v.`key` = '#WayHavocGuardian' AND v.`index` = 0 "
      + "LEFT JOIN acc_reg_num s ON s.account_id = b.account_id AND s.`key` = '#WayStrifeGuardian' AND s.`index` = 0 "
      + "LEFT JOIN acc_reg_num r ON r.account_id = b.account_id AND r.`key` = '#WayRevisionGuardian' "
      + "AND r.`index` = 0 "
      + "LEFT JOIN acc_reg_num m ON m.account_id = b.account_id AND m.`key` = '#WayLimboGuardian' AND m.`index` = 0 "
      + "LEFT JOIN acc_reg_num o ON o.account_id = b.account_id AND o.`key` = '#WayOblivionGuardian' "
      + "AND o.`index` = 0 "
      + "LEFT JOIN acc_reg_num a ON a.account_id = b.account_id AND a.`key` = '#WayRagnarokGuardian' "
      + "AND a.`index` = 0 "
      + "WHERE b.`key` = '#WayBest' AND b.`index` = 0 AND b.value > 0 AND l.sex <> 'S' AND l.group_id < ? "
      + "ORDER BY best DESC, ragnarok DESC, oblivion DESC, limbo DESC, revision DESC, strife DESC, havoc DESC, "
      + "inferno DESC, hell DESC, kills DESC, b.account_id LIMIT ?",
      [GM_GROUP, limit]);
    if (!records.length) return [];
    // Each account goes by its character with the most Paragon levels, then the highest base level.
    const [characters] = await this.pool.query<RowDataPacket[]>(
      "SELECT c.account_id, c.name, c.class FROM `char` c "
      + "LEFT JOIN char_reg_num p ON p.char_id = c.char_id AND p.`key` = 'ParagonLv' AND p.`index` = 0 "
      + "WHERE c.account_id IN (?) ORDER BY COALESCE(p.value, 0) DESC, c.base_level DESC, c.char_id",
      [records.map((record) => record.account_id)]);
    return records.flatMap((record) => {
      const character = characters.find((c) => c.account_id === record.account_id);
      return character
        ? [{ name: character.name, classId: character.class, bestTier: Number(record.best),
          guardianKills: Number(record.kills), hellKills: Number(record.hell),
          infernoKills: Number(record.inferno), havocKills: Number(record.havoc),
          strifeKills: Number(record.strife), revisionKills: Number(record.revision),
          limboKills: Number(record.limbo), oblivionKills: Number(record.oblivion),
          ragnarokKills: Number(record.ragnarok) }]
        : [];
    });
  }
}
