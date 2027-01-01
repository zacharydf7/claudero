import { md5Hex } from "../src/auth.ts";
import type { Attachment, NewFile } from "../src/files.ts";
import type { Comment, Issue, Kind, Status } from "../src/issues.ts";
import type {
  Account, AccountCharacter, ActProgress, Author, BestiaryEvent, CharacterQuest, ItemHolding, ItemLock, ItemMove,
  ItemStack, ItemTag, Listing, Locker, LootFilter, NewMove, OnlineCharacter, OwnParagonCharacter, RankEvent,
  RespawnTimer, RestockEntry, Sale, SavedSearch, SellChoice, ServerCounts, SortRow, SortRule, Store, Streak, Tag,
  VentureRecord, WaystoneProgress, WaystoneRecord, WebRequest,
} from "../src/store.ts";
import { monsterRecord } from "../src/drops.ts";
import type { GardenGate, GardenRecord, SlateLine } from "../src/garden.ts";
import { journalRecord, type AccountVariable, type JournalRecord } from "../src/journal.ts";
import { FIRST_LOCKER, FIRST_LOCKER_KINDS, LAST_LOCKER, LOCKER_MOST } from "../src/lockers.ts";

/** A place's stacks as the database gives them, each with its row and key. */
const rows = (stacks: ItemStack[]) => stacks.map((stack, i): ItemStack => ({ rowId: i + 1, key: [stack.itemId,
  Number(stack.identified), stack.refine, Number(stack.broken), stack.step, 0, 0, stack.uniqueId, ...stack.cards,
  ...stack.options.flat()].join(":"), ...stack }));

/** An in-memory Store for tests. */
export class MemoryStore implements Store {
  accounts: Account[] = [];
  issues: Issue[] = [];
  comments: Comment[] = [];
  files: (Attachment & { issueId: number; data: Uint8Array })[] = [];
  online: OnlineCharacter[] = [];
  /** Players' characters at Paragon, each with its account. */
  paragon: (OwnParagonCharacter & { accountId: number })[] = [];
  /** Accounts' Marks, by account id. */
  marks = new Map<number, number>();
  playMinutes = new Map<number, number>();
  /** Every web request, each with its account, oldest first. */
  requests: (WebRequest & { accountId: number })[] = [];
  /** The players' Waystone records, in any order. */
  waystones: WaystoneRecord[] = [];
  /** Accounts' Venture records, in any order. */
  ventures: (VentureRecord & { accountId: number })[] = [];
  /** Characters, each with its account, in their select-screen order. */
  characters: (AccountCharacter & { accountId: number })[] = [];
  /** Characters' quest logs and number variables, by character id. */
  quests = new Map<number, CharacterQuest[]>();
  skills = new Map<number, Map<number, number>>();
  numbers = new Map<number, Map<string, number>>();
  /** Characters' number variables by index, by character id. */
  characterArrayVars = new Map<number, Map<string, number[]>>();
  accountNumberVars = new Map<number, Map<string, number[]>>();
  gardens = new Map<number, GardenRecord>();
  /** Every open garden's door and pot, the accounts whose garden each account may visit, and the slates. */
  gates: GardenGate[] = [];
  gardenFriends = new Map<number, number[]>();
  slates = new Map<number, SlateLine[]>();
  /** Accounts' monster variables (#Drop_, #DropX_, #DropM_ and #Loot_<monster>, #BestSlain and #CardLuck), by account
   * id. */
  monsterVars = new Map<number, AccountVariable[]>();
  /** Permanent global number variables, by name without the $. */
  serverNumbers = new Map<string, number>();
  serverTextArrays = new Map<string, string[]>();
  respawns: RespawnTimer[] = [];
  /** The highest gear step re-forged to by kind of slot, by account. */
  reforged = new Map<number, number[]>();
  /** Failed refines in a row, by the item's unique ID. */
  fails = new Map<string, number>();
  /** Items in characters' inventories and carts, by character id. */
  inventories = new Map<number, ItemStack[]>();
  carts = new Map<number, ItemStack[]>();
  /** Items in accounts' storage, by account id. */
  storages = new Map<number, ItemStack[]>();
  /** Accounts' moves, oldest first, and the items they locked. */
  itemMoves: (ItemMove & { accountId: number })[] = [];
  locks: (ItemLock & { accountId: number })[] = [];
  junkLists = new Map<number, number[]>();
  sellChoices = new Map<number, SellChoice>();
  tagLists = new Map<number, Tag[]>();
  tagged = new Map<number, ItemTag[]>();
  rules = new Map<number, SortRule[]>();
  sortRows = new Map<number, SortRow[]>();
  /** Characters' Restock lists, by character id. */
  restocks = new Map<number, RestockEntry[]>();
  /** Every account's loot filters, and the one each character that has picked one uses, by character id. */
  filters: (Omit<LootFilter, "characters"> & { accountId: number })[] = [];
  filterUses = new Map<number, number>();
  /** The Consignment Clerk's listings on sale or back at the clerk, oldest first, and sales, oldest first, each with
   * its seller. */
  listings: Listing[] = [];
  sales: (Sale & { charId: number })[] = [];
  /** Items in accounts' other storages, by account id, then storage id less one: 4 to 13 for the lockers. */
  storageTabs = new Map<number, ItemStack[][]>();
  /** Accounts' lockers, by account id, without the first unless a test changes it. */
  lockers = new Map<number, Locker[]>();
  /** Accounts' act progress and own Waystone records, by account id. */
  acts = new Map<number, ActProgress[]>();
  ownWaystones = new Map<number, WaystoneProgress>();
  /** Accounts' bestiary and Map Stars records, and their characters' hunting streaks, by account id. */
  journals = new Map<number, JournalRecord>();
  streaks = new Map<number, Streak[]>();
  /** Accounts' bestiary progress, newest first, and pinned monsters, by account id. */
  bestiaryEvents = new Map<number, BestiaryEvent[]>();
  rankEvents = new Map<number, RankEvent[]>();
  pins = new Map<number, number[]>();
  searches = new Map<number, SavedSearch[]>();
  favorites = new Map<number, string[]>();
  private clock = Date.UTC(2026, 11, 1);

  addAccount(userid: string, password: string, extra: Partial<Account> = {}): Account {
    const account: Account = {
      accountId: 2000000 + this.accounts.length, userid, passwordHash: md5Hex(password), sex: "M", groupId: 0, state: 0, ...extra,
    };
    this.accounts.push(account);
    return account;
  }

  private tick(): Date {
    this.clock += 60_000;
    return new Date(this.clock);
  }

  async findAccountByUserid(userid: string) {
    return this.accounts.find((a) => a.userid === userid && a.sex !== "S") ?? null;
  }

  async findAccountById(accountId: number) {
    return this.accounts.find((a) => a.accountId === accountId && a.sex !== "S") ?? null;
  }

  async listPlayerAccounts() {
    return this.accounts.filter((a) => a.sex !== "S");
  }

  async createAccount(userid: string, passwordHash: string, sex: "M" | "F", groupId: number) {
    if (this.accounts.some((a) => a.userid === userid)) return null;
    const account = this.addAccount(userid, "", { sex, groupId });
    account.passwordHash = passwordHash;
    return account.accountId;
  }

  async setPasswordHash(accountId: number, passwordHash: string) {
    const account = this.accounts.find((a) => a.accountId === accountId);
    if (account) account.passwordHash = passwordHash;
  }

  async listIssues() {
    return [...this.issues].sort((a, b) => b.updatedAt.getTime() - a.updatedAt.getTime());
  }

  async getIssue(id: number) {
    const issue = this.issues.find((i) => i.id === id);
    const files = this.files.filter((f) => f.issueId === id)
      .map(({ id, commentId, name, contentType }) => ({ id, commentId, name, contentType }));
    return issue ? { issue, comments: this.comments.filter((c) => c.issueId === id), files } : null;
  }

  private addFiles(issueId: number, commentId: number | null, files: NewFile[]) {
    for (const { name, contentType, data } of files) {
      this.files.push({ id: this.files.length + 1, issueId, commentId, name, contentType, data });
    }
  }

  async createIssue(kind: Kind, title: string, body: string, author: Author, files: NewFile[]) {
    const at = this.tick();
    const issue: Issue = {
      id: this.issues.length + 1, kind, title, body, status: "open", authorName: author.name, createdAt: at, updatedAt: at,
    };
    this.issues.push(issue);
    this.addFiles(issue.id, null, files);
    return issue.id;
  }

  async addComment(issueId: number, author: Author, body: string, statusTo: Status | null, files: NewFile[]) {
    const issue = this.issues.find((i) => i.id === issueId);
    if (!issue) throw new Error(`Issue #${issueId} does not exist.`);
    const moved = statusTo !== null && statusTo !== issue.status;
    const at = this.tick();
    this.comments.push({
      id: this.comments.length + 1, issueId, authorName: author.name, body,
      statusFrom: moved ? issue.status : null, statusTo: moved ? statusTo : null, createdAt: at,
    });
    this.addFiles(issueId, this.comments.length, files);
    if (moved) issue.status = statusTo;
    issue.updatedAt = at;
  }

  async getFile(id: number) {
    const file = this.files.find((f) => f.id === id);
    return file ? { name: file.name, contentType: file.contentType, data: file.data } : null;
  }

  async onlineCharacters() {
    return this.online;
  }

  private byParagon() {
    return [...this.paragon].sort((a, b) => b.level - a.level || a.name.localeCompare(b.name));
  }

  async paragonLadder(limit: number) {
    return this.byParagon().filter((c) => c.level >= 1).slice(0, limit)
      .map(({ accountId: _, ...character }) => ({ ...character, ranks: [] }));
  }

  async accountParagon(accountId: number) {
    return this.byParagon().filter((c) => c.accountId === accountId).map(({ accountId: _, ...character }) => character);
  }

  async accountMarks(accountId: number) {
    return this.marks.get(accountId) ?? 0;
  }

  async accountPlayMinutes(accountId: number) {
    return this.playMinutes.get(accountId) ?? 0;
  }

  async accountJournal(accountId: number) {
    return this.journals.get(accountId) ?? journalRecord([]);
  }

  async accountStreaks(accountId: number) {
    return this.streaks.get(accountId) ?? [];
  }

  async bestiaryLog(accountId: number) {
    return this.bestiaryEvents.get(accountId) ?? [];
  }

  async rankLog(accountId: number, most: number) {
    return (this.rankEvents.get(accountId) ?? []).slice(0, most);
  }

  async bestiaryPins(accountId: number) {
    return this.pins.get(accountId) ?? [];
  }

  async setBestiaryPin(accountId: number, monster: number, pinned: boolean) {
    const pins = this.pins.get(accountId) ?? [];
    if (pinned !== pins.includes(monster)) {
      this.pins.set(accountId, pinned ? [...pins, monster] : pins.filter((id) => id !== monster));
    }
  }

  async savedSearches(accountId: number) {
    return (this.searches.get(accountId) ?? []).toSorted((a, b) => a.name.localeCompare(b.name));
  }

  async saveSearch(accountId: number, name: string, address: string) {
    await this.deleteSearch(accountId, name);
    this.searches.set(accountId, [...await this.savedSearches(accountId), { name, address }]);
  }

  async deleteSearch(accountId: number, name: string) {
    this.searches.set(accountId, (await this.savedSearches(accountId)).filter((saved) => saved.name !== name));
  }

  async addMoves(accountId: number, moves: NewMove[]) {
    for (const move of moves) {
      this.itemMoves.push({ ...move, accountId, id: this.itemMoves.length + 1, createdAt: new Date(0), doneAt: null,
        waits: 0, lines: move.lines.map((line) => ({ ...line, moved: null, reason: 0, price: 0, kept: 0 })) });
    }
  }

  async moves(accountId: number, limit: number) {
    const own = this.itemMoves.filter((move) => move.accountId === accountId).toReversed();
    const latest = own.filter(({ doneAt }) => doneAt).slice(0, limit);
    return own.filter((move) => !move.doneAt || latest.includes(move));
  }

  async cancelMove(accountId: number, id: number) {
    const move = this.itemMoves.find((one) => one.accountId === accountId && one.id === id && !one.doneAt);
    if (!move) return false;
    move.lines = move.lines.filter(({ moved }) => moved !== null);
    move.doneAt = new Date();
    if (!move.lines.length) this.itemMoves = this.itemMoves.filter((one) => one !== move);
    return true;
  }

  async itemSales(accountId: number, hours: number, limit: number) {
    const since = Date.now() - hours * 3_600_000;
    return this.itemMoves.filter((move) => move.accountId === accountId && move.doneAt && move.doneAt.getTime() > since
      && move.lines.some(({ kept }) => kept)).toReversed().slice(0, limit);
  }

  async junk(accountId: number) {
    return this.junkLists.get(accountId) ?? [];
  }

  async setJunk(accountId: number, itemIds: number[], listed: boolean) {
    const others = (await this.junk(accountId)).filter((id) => !itemIds.includes(id));
    this.junkLists.set(accountId, listed ? [...others, ...itemIds] : others);
  }

  async sellChoice(accountId: number) {
    return this.sellChoices.get(accountId) ?? null;
  }

  async setSellChoice(accountId: number, choice: SellChoice) {
    this.sellChoices.set(accountId, choice);
  }

  async itemLocks(accountId: number) {
    return this.locks.filter((lock) => lock.accountId === accountId);
  }

  async setItemLock(accountId: number, { itemId, copy }: ItemLock, locked: boolean) {
    this.locks = this.locks.filter((lock) => lock.accountId !== accountId || lock.itemId !== itemId
      || lock.copy !== copy);
    if (locked) this.locks.push({ accountId, itemId, copy });
  }

  async tags(accountId: number) {
    return (this.tagLists.get(accountId) ?? []).toSorted((a, b) => a.name.localeCompare(b.name));
  }

  async itemTags(accountId: number) {
    return this.tagged.get(accountId) ?? [];
  }

  async addTag(accountId: number, name: string, color: number) {
    const tags = this.tagLists.get(accountId) ?? [], id = Math.max(0, ...tags.map((tag) => tag.id)) + 1;
    this.tagLists.set(accountId, [...tags, { id, name, color }]);
    return id;
  }

  async changeTag(accountId: number, tag: Tag) {
    this.tagLists.set(accountId, this.tagLists.get(accountId)!.map((one) => (one.id === tag.id ? tag : one)));
  }

  async deleteTag(accountId: number, id: number) {
    this.tagLists.set(accountId, (await this.tags(accountId)).filter((tag) => tag.id !== id));
    this.tagged.set(accountId, (await this.itemTags(accountId)).filter(({ tagId }) => tagId !== id));
  }

  async setItemTag(accountId: number, tagId: number, items: ItemLock[], tagged: boolean) {
    const others = (await this.itemTags(accountId)).filter((one) => one.tagId !== tagId
      || !items.some(({ itemId, copy }) => one.itemId === itemId && one.copy === copy));
    this.tagged.set(accountId, tagged ? [...others, ...items.map((item) => ({ ...item, tagId }))] : others);
  }

  async sortRules(accountId: number) {
    return this.rules.get(accountId) ?? [];
  }

  async setSortRules(accountId: number, rules: SortRule[]) {
    this.rules.set(accountId, rules);
  }

  async setSortRows(accountId: number, rows: SortRow[], itemIds?: number[]) {
    const others = itemIds ? (this.sortRows.get(accountId) ?? []).filter(({ itemId }) => !itemIds.includes(itemId)) : [];
    this.sortRows.set(accountId, [...others, ...rows]);
  }

  async sortPlaces(accountId: number, itemIds: number[]) {
    return (this.sortRows.get(accountId) ?? []).filter(({ itemId }) => itemIds.includes(itemId));
  }

  async sortingAccounts() {
    return [...new Set([...this.rules.keys(), ...this.locks.map(({ accountId }) => accountId)])];
  }

  async riftFavorites(accountId: number) {
    return this.favorites.get(accountId) ?? [];
  }

  async setRiftFavorite(accountId: number, map: string, marked: boolean) {
    const others = (await this.riftFavorites(accountId)).filter((name) => name !== map);
    this.favorites.set(accountId, marked ? [...others, map] : others);
  }

  async addWebRequest(accountId: number, charId: number, kind: WebRequest["kind"], arg: string) {
    this.requests.push({ id: (this.requests.at(-1)?.id ?? 0) + 1, accountId, charId, kind, arg, createdAt: this.tick(),
      state: "pending", message: "", doneAt: null });
  }

  async webRequests(accountId: number, limit: number) {
    return this.requests.filter((r) => r.accountId === accountId).reverse()
      .filter((r, i) => i < limit || r.state === "pending").map(({ accountId: _, ...request }) => request);
  }

  async cancelWebRequests(accountId: number, charId: number, id: number | null, kinds: WebRequest["kind"][]) {
    const before = this.requests.length;
    this.requests = this.requests.filter((r) => r.accountId !== accountId || r.charId !== charId
      || !kinds.includes(r.kind) || r.state !== "pending" || (id !== null && r.id !== id));
    return before - this.requests.length;
  }

  async accountVentures(accountId: number) {
    return this.ventures.filter((r) => r.accountId === accountId).sort((a, b) => a.venture - b.venture)
      .map(({ accountId: _, ...record }) => record);
  }

  async accountCharacters(accountId: number) {
    return this.characters.filter((c) => c.accountId === accountId).map(({ accountId: _, ...character }) => character);
  }

  async characterItems(accountId: number, charId: number, where: "inventory" | "cart") {
    if (!this.characters.some((c) => c.accountId === accountId && c.charId === charId)) return [];
    return rows((where === "cart" ? this.carts : this.inventories).get(charId) ?? []);
  }

  async refineFails(uniqueIds: string[]) {
    return new Map([...this.fails].filter(([uniqueId]) => uniqueIds.includes(uniqueId)));
  }

  async accountReforged(accountId: number) {
    return this.reforged.get(accountId) ?? [];
  }

  async storageItems(accountId: number, storage = 0) {
    return rows((storage ? this.storageTabs.get(accountId)?.[storage - 1] : this.storages.get(accountId)) ?? []);
  }

  async accountLockers(accountId: number) {
    const lockers = this.lockers.get(accountId) ?? [];
    return lockers.some((locker) => locker.id === FIRST_LOCKER) ? lockers
      : [{ id: FIRST_LOCKER, name: "Gear Locker", slots: LOCKER_MOST, kinds: FIRST_LOCKER_KINDS }, ...lockers];
  }

  async restockList(accountId: number, charId: number) {
    if (!this.characters.some((c) => c.accountId === accountId && c.charId === charId)) return [];
    return [...this.restocks.get(charId) ?? []].sort((a, b) => a.itemId - b.itemId);
  }

  async lootFilters(accountId: number) {
    const own = this.filters.filter((filter) => filter.accountId === accountId);
    if (!own.some((filter) => filter.isDefault)) {
      own.push({ accountId, id: this.filters.length + 1, name: "Basic", isDefault: true, settings: "" });
      this.filters.push(own.at(-1)!);
    }
    const ids = this.characters.filter((c) => c.accountId === accountId).map((c) => c.charId);
    const fallback = own.find((filter) => filter.isDefault)!.id;
    return own.sort((a, b) => a.name.localeCompare(b.name)).map(({ accountId: _, ...filter }): LootFilter =>
      ({ ...filter, characters: ids.filter((id) => (this.filterUses.get(id) ?? fallback) === filter.id) }));
  }

  async addLootFilter(accountId: number, name: string, settings: string) {
    const id = this.filters.length + 1;
    this.filters.push({ accountId, id, name, isDefault: false, settings });
    return id;
  }

  async changeLootFilter(accountId: number, id: number, change: { name: string } | { settings: string }) {
    Object.assign(this.filters.find((filter) => filter.accountId === accountId && filter.id === id) ?? {}, change);
  }

  async setDefaultLootFilter(accountId: number, id: number) {
    for (const filter of this.filters) if (filter.accountId === accountId) filter.isDefault = filter.id === id;
  }

  async deleteLootFilter(accountId: number, id: number) {
    this.filters = this.filters.filter((filter) => filter.accountId !== accountId || filter.id !== id);
    for (const [charId, used] of this.filterUses) if (used === id) this.filterUses.delete(charId);
  }

  async useLootFilters(accountId: number, uses: Map<number, number>) {
    for (const [charId, id] of uses) {
      if (this.characters.some((c) => c.accountId === accountId && c.charId === charId)
        && this.filters.some((filter) => filter.accountId === accountId && filter.id === id)) this.filterUses.set(charId, id);
    }
  }

  async saveRestock(accountId: number, charId: number, entries: RestockEntry[]) {
    if (this.characters.some((c) => c.accountId === accountId && c.charId === charId)) this.restocks.set(charId, entries);
  }

  async marketListings() {
    return this.listings.filter((l) => l.onSale).sort((a, b) => a.seller.localeCompare(b.seller));
  }

  async characterMarket(accountId: number, charId: number, limit: number) {
    if (!this.characters.some((c) => c.accountId === accountId && c.charId === charId)) {
      return { listings: [], sales: [] };
    }
    const sales = this.sales.filter((s) => s.charId === charId).reverse();
    return {
      listings: this.listings.filter((l) => l.charId === charId),
      sales: sales.filter((s, i) => s.waiting || i < limit).map(({ charId: _, ...sale }) => sale),
    };
  }

  private ownListing(accountId: number, charId: number, id: number) {
    return this.characters.some((c) => c.accountId === accountId && c.charId === charId)
      ? this.listings.find((l) => l.id === id && l.charId === charId && l.onSale) : undefined;
  }

  async takeBackListing(accountId: number, charId: number, id: number) {
    const listing = this.ownListing(accountId, charId, id);
    if (listing) listing.onSale = false;
    return !!listing;
  }

  async lowerListingPrice(accountId: number, charId: number, id: number, price: number) {
    const listing = this.ownListing(accountId, charId, id);
    if (!listing || listing.price <= price) return false;
    listing.price = price;
    return true;
  }

  async characterSkills(accountId: number, charId: number) {
    if (!this.characters.some((c) => c.accountId === accountId && c.charId === charId)) return new Map();
    return this.skills.get(charId) ?? new Map();
  }

  async characterQuests(accountId: number, charId: number) {
    if (!this.characters.some((c) => c.accountId === accountId && c.charId === charId)) return [];
    return this.quests.get(charId) ?? [];
  }

  async gardenGates(accountId: number) {
    const open = this.gates.filter((gate) => gate.account !== accountId && (gate.door === 1
      || (gate.door === 0 && this.gardenFriends.get(accountId)?.includes(gate.account))));
    return [...this.gates.filter((gate) => gate.account === accountId), ...open];
  }

  async gardenSlate(accountId: number, most: number) {
    return (this.slates.get(accountId) ?? []).slice(0, most);
  }

  async accountGarden(accountId: number) {
    return this.gardens.get(accountId) ?? { plots: [], plants: [], giants: [], chestCoal: 0 };
  }

  async accountNumbers(accountId: number, keys: string[]) {
    return new Map([...this.accountNumberVars.get(accountId) ?? []].filter(([key]) => keys.includes(key)));
  }

  async characterNumbers(accountId: number, charId: number, keys: string[]) {
    if (!this.characters.some((c) => c.accountId === accountId && c.charId === charId)) return new Map();
    return new Map([...this.numbers.get(charId) ?? []].filter(([key]) => keys.includes(key)));
  }

  trainingLogs = new Map<number, string[]>();

  async trainingLog(accountId: number, charId: number) {
    return this.characters.some((c) => c.accountId === accountId && c.charId === charId)
      ? this.trainingLogs.get(charId) ?? [] : [];
  }

  async characterArrays(accountId: number, charId: number, keys: string[]) {
    if (!this.characters.some((c) => c.accountId === accountId && c.charId === charId)) return new Map();
    return new Map([...this.characterArrayVars.get(charId) ?? []].filter(([key]) => keys.includes(key)));
  }

  async monsterRecord(accountId: number, monsterId: number, cards: number[]) {
    return monsterRecord(monsterId, (this.monsterVars.get(accountId) ?? [])
      .filter((v) => v.key !== "#CardLuck" || cards.includes(v.index)));
  }

  async serverNumber(name: string) {
    return this.serverNumbers.get(name) ?? 0;
  }

  async serverTexts(name: string) {
    return this.serverTextArrays.get(name) ?? [];
  }

  async itemHoldings(accountId: number, itemIds: number[]) {
    const lockers = await this.accountLockers(accountId);
    const holdings = itemIds.flatMap((itemId): ItemHolding[] => {
      const total = (stacks: ItemStack[] | undefined, worn = false) => (stacks ?? [])
        .filter((stack) => stack.itemId === itemId && (!worn || stack.equip))
        .reduce((sum, stack) => sum + stack.amount, 0);
      return [
        { itemId, place: "storage", tab: 0, character: null, amount: total(this.storages.get(accountId)), equipped: 0 },
        ...Array.from({ length: LAST_LOCKER - FIRST_LOCKER + 1 }, (_, i) => FIRST_LOCKER + i).map((tab): ItemHolding => {
          const locker = lockers.find((l) => l.id === tab)?.name;
          return { itemId, place: "locker", tab, character: null,
            amount: total(this.storageTabs.get(accountId)?.[tab - 1]), equipped: 0, ...locker ? { locker } : {} };
        }),
        ...this.characters.filter((c) => c.accountId === accountId).flatMap((c) => [
          { itemId, place: "inventory" as const, tab: 0, character: c.name,
            amount: total(this.inventories.get(c.charId)), equipped: total(this.inventories.get(c.charId), true) },
          { itemId, place: "cart" as const, tab: 0, character: c.name, amount: total(this.carts.get(c.charId)),
            equipped: 0 }])];
    });
    return holdings.filter((holding) => holding.amount > 0);
  }

  async respawnTimers(maps: string[]) {
    return this.respawns.filter((timer) => maps.includes(timer.map))
      .sort((a, b) => a.respawnAt.getTime() - b.respawnAt.getTime());
  }

  async accountActs(accountId: number) {
    return this.acts.get(accountId) ?? [];
  }

  async accountWaystones(accountId: number) {
    return this.ownWaystones.get(accountId) ?? { bestTier: 0, guardianKills: 0, hellKills: 0, infernoKills: 0,
      havocKills: 0, strifeKills: 0, revisionKills: 0, limboKills: 0, oblivionKills: 0, ragnarokKills: 0,
      fortune: { charges: 0, day: 0, saved: false } };
  }

  async serverCounts(): Promise<ServerCounts> {
    const players = new Set(this.accounts.filter((a) => a.sex !== "S").map((a) => a.accountId));
    return { accounts: players.size, characters: this.characters.filter((c) => players.has(c.accountId)).length,
      ventureClears: this.ventures.filter((r) => players.has(r.accountId)).reduce((sum, r) => sum + r.clears, 0) };
  }

  async waystoneRecords(limit: number) {
    return [...this.waystones].sort((a, b) => b.bestTier - a.bestTier || b.ragnarokKills - a.ragnarokKills || b.oblivionKills - a.oblivionKills
      || b.limboKills - a.limboKills
      || b.revisionKills - a.revisionKills || b.strifeKills - a.strifeKills
      || b.havocKills - a.havocKills || b.infernoKills - a.infernoKills || b.hellKills - a.hellKills
      || b.guardianKills - a.guardianKills)
      .slice(0, limit);
  }
}
