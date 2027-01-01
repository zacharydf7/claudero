import { fileURLToPath } from "node:url";
import { serveStatic } from "@hono/node-server/serve-static";
import { Hono, type Context, type MiddlewareHandler } from "hono";
import { bodyLimit } from "hono/body-limit";
import { deleteCookie, getSignedCookie, setSignedCookie } from "hono/cookie";
import { csrf } from "hono/csrf";
import {
  characterPage, charactersPage, currentCrate, learnConfirmPage, resetConfirmPage, resetPrice,
  restockCopyPage, shown as visibleStacks, STAT_NAMES, STAT_STEPS,
} from "./accountViews.ts";
import { albumCardId, albumCards, albumCopies, albumRequest, cardRank, setCards, sparesTaken } from "./album.ts";
import type { BonusData } from "./bonuses.ts";
import { type BuildGuide, buildMentions, pickBuilds, STAGES, type StageKey, type Style, STYLES } from "./buildGuides.ts";
import { type BuildData, buildPage, buildsPage, capsPage, withBuilds } from "./buildGuideViews.ts";
import { bonusesPage } from "./bonusesViews.ts";
import { buildCheckPage } from "./buildViews.ts";
import { buildCheck } from "./calc/check.ts";
import { Game } from "./calc/game.ts";
import { savedAccountLayer } from "./calc/status.ts";
import { collectionItems, inCollection, rankLines, setOf, shownCopy } from "./collection.ts";
import { collectionPage, rankTable } from "./collectionViews.ts";
import { COMMUNITY_PLAYERS, communityPage } from "./communityViews.ts";
import {
  attunedFrom, canKnot, canRank, catalystKey, craftChoices, craftOffer, craftTrade, fuseChoices, haveIn, isCrafting,
  isTrade, knotKey, materialIds, mergePlan, mergeRequests, type OwnedCopy, ownedCopies, POOLS, pullCost,
  reforgeReview, refineTry, salvageAll, salvageYield, spareKey, type CraftingData, uniqueRank,
} from "./crafting.ts";
import {
  corruptConfirmPage, craftingPage, fuseConfirmPage, fuseValue, pullConfirmPage, salvageConfirmPage, type BenchView,
} from "./craftingViews.ts";
import { BOARD_KEYS, type ActRespawn, type ActsData, logWithFeatures } from "./acts.ts";
import { actsPage, listedRespawns, PAGE_ACT } from "./actsViews.ts";
import { QUEST_SHOWS, questsPage, questZones } from "./questsViews.ts";
import { CALENDAR, calendarEvents, eventState, type EventsData } from "./events.ts";
import { eventsPage, gameDay } from "./eventsViews.ts";
import type { AdventureData } from "./adventures.ts";
import { searchByName, type Database, type DbMonster } from "./database.ts";
import { databasePick, searchDatabase } from "./databaseSearch.ts";
import { monsterYou } from "./drops.ts";
import type { ItemUses } from "./items.ts";
import type { Obtainable } from "./obtainable.ts";
import {
  ENDGAME_TIER, findUniques, foundSynergies, shadowSetRows, synergyKey, UNIQUE_TIERS, type UniqueData, uniquePrice,
} from "./uniques.ts";
import {
  inPick, isRankRequest, MERGE_KEEPS, uniqueBuyPage, uniqueCopiesPage, uniqueHistoryPage, uniqueMergePage,
  uniqueRankPage, uniquesPage,
} from "./uniquesViews.ts";
import { databasePage, itemPage, mapPage, monsterPage } from "./databaseViews.ts";
import {
  decodeSession, encodeSession, FailedLoginLimiter, generatePassword, GM_GROUP, md5Hex, passwordMatches,
  passwordProblem, sessionIsValid, SESSION_MAX_AGE_SECONDS, useridProblem,
} from "./auth.ts";
import type { ListDownloads } from "./downloads.ts";
import { isImage, MAX_FILE_BYTES, MAX_FILE_MB, MAX_FILES, parseFiles } from "./files.ts";
import type { HuntData } from "./hunt.ts";
import { GUIDE_OPENS, type Guide } from "./guides.ts";
import { trainingCard, trainingTests } from "./training.ts";
import { trovesOpened } from "./troves.ts";
import { WIKI_KINDS, type WikiKind, type WikiPage } from "./wiki.ts";
import { indexWiki } from "./wikiIndex.ts";
import { withMentions, wikiIndexPage, wikiPage } from "./wikiViews.ts";
import { parseNewComment, parseNewIssue } from "./issues.ts";
import {
  barrowRounds, compostLots, GARDEN_KEYS, type GardenData, gardenLevel, gardenOpen, type GardenRecord, gardenRequest,
  gardenState, gatheringHats, giantChance, trackRequest, visitRequest, visitsKnown,
} from "./garden.ts";
import { ALMANAC_PAGES, almanacTab, type AlmanacPage, type VisitView } from "./gardenViews.ts";
import { bitCount, type JournalData } from "./journal.ts";
import {
  bestiaryAreas, binderPanel, CODEX_KINDS, CODEX_SORTS, CODEX_STATES, elsewhereKeys, JOURNAL_SHOWS, JOURNAL_TABS,
  journalFrame, journalPage, PIN_LIMIT, type AlbumView, type FeatureTab, type JournalTab,
} from "./journalViews.ts";
import { GARDEN_CHEST, LOCKER_MARKS, lockerRequest, nextLocker, VALUABLES } from "./lockers.ts";
import {
  CART_SLOTS, findStacks, type Held, heldStacks, KAFRA_SLOTS, neededItems, pickAddress, pickIn, type Place,
  SAVED_MOST, storagePick,
} from "./storage.ts";
import { storagePage } from "./storageViews.ts";
import {
  canMove, copyName, isBeingMade, isBuyback, isMoving, isSale, isUndone, LATEST_MOVES, lockOf, PAST_MOVES, type Picked,
  planMove, stackName, undoOf,
} from "./moves.ts";
import { movesPage, type NoRoom } from "./movesViews.ts";
import {
  buyBack, BUYBACK_HOURS, BUYBACK_SALES, MAX_ZENY, planSale, SALE_MOST, salesOf, SELL_CHOICE, soldLines,
} from "./selling.ts";
import { salePage, sellingPage } from "./sellingViews.ts";
import {
  canRule, planGather, planId, planSort, ruleAddress, ruleFinder, RULES_MOST, ruleText, saveSortRows, sortMoves,
  TAG_COLORS, tagName, TAGS_MOST,
} from "./sorting.ts";
import { cleanupPage, sortingPage } from "./sortingViews.ts";
import type { LooksData } from "./looks.ts";
import { EQUIP_BITS } from "./calc/character.ts";
import type { Runs } from "./calc/runs.ts";
import { ATLAS_KINDS, type AtlasData, atlasKeys, atlasOffer, atlasProgress, treeAfter } from "./atlas.ts";
import { atlasPage } from "./atlasViews.ts";
import {
  firstKeystone, pageAfter, runeOpen, YOUR_PAGE_KINDS, YOUR_PAGE_QUEST, type YourPageData, yourPageOpen,
} from "./yourPage.ts";
import { yourPagePage } from "./yourPageViews.ts";
import { bootsUpgrades, CANDY_CANE, isBoots, isRelicTrade, MAX_RELIC_TRADE, type RelicInstance } from "./relics.ts";
import { relicsPage } from "./relicsViews.ts";
import { HALL_KEYS, type HallData, hallBests, hallOpen, hallRecord } from "./hall.ts";
import { hallTab } from "./hallViews.ts";
import { ROOT_KEYS, type RootData, rootDepths, rootOpen, rootRecord } from "./root.ts";
import { rootTab } from "./rootViews.ts";
import { FEATURED_KEY, FEATURED_WEEK_KEY, REACH_KEY, type RiftData, riftReach, riftSearch, riftsOpen, riftThemes } from "./rifts.ts";
import { collectionsPage, mapCollections, riftsHref, riftsTab } from "./riftsViews.ts";
import { ITEM_DO, loadLootItems, lootFilterName, lootSettingsChange, lootSettingsText, MAX_LOOT_FILTERS,
  parseLootSettings } from "./lootFilter.ts";
import { lootFilterCard, lootFilterDeletePage, lootFilterPage, lootFiltersPage, lootKeepGroups,
  type LootSearch } from "./lootFilterViews.ts";
import { marketCard, marketPage, SALES_SHOWN } from "./marketViews.ts";
import { morningsGiven, MORROW_NUMBERS } from "./morrow.ts";
import { DRAWING_NUMBERS, drawingsBeaten } from "./asMeant.ts";
import type { ParagonData } from "./paragon.ts";
import { PARAGON_HEAD, paragonCard, paragonPage } from "./paragonViews.ts";
import type { Probe, ServerState } from "./probe.ts";
import { restockable, restockChange, restockPurchases, restockShown, restockSources } from "./restock.ts";
import { type SkillData, skillPlan, skillTrees } from "./skills.ts";
import type {
  Account, AccountCharacter, ItemMove, ItemStack, Locker, SortRule, Store, WebRequest,
} from "./store.ts";
import type { ReadUpdates } from "./updates.ts";
import {
  accountPage, adventuresPage, boardPage, count, downloadPage, guideIndexPage, guidePage, homePage,
  issuePage, layout, loginPage, messagePage, newAccountPage, newIssuePage, recordsPage, updatesPage, welcomePage,
} from "./views.ts";

export interface AppOptions {
  store: Store;
  probe: Probe;
  /** The files Caddy serves under /downloads/ to signed-in players. */
  listDownloads: ListDownloads;
  /** The recent releases and roadmap that deploy/update.sh writes on each deploy. */
  readUpdates: ReadUpdates;
  /** The hunt planner's items, from hunt.json. */
  hunt: HuntData;
  /** The Database pages' items, monsters and maps, from database.json. */
  database: Database;
  /** What uses each item and where it comes from, from items.json. */
  itemUses: ItemUses;
  /** The Ventures, from adventures.json. */
  adventures: AdventureData;
  /** The Paragon board, from paragon.json. */
  paragon: ParagonData;
  /** The bestiary's monsters and the maps with stars, from bestiary.json and stars.json. */
  journal: JournalData;
  /** The Gathering Garden's plants and rules, from garden.json. */
  garden: GardenData;
  /** The World Root's grounds and letters, from root.json. */
  root: RootData;
  /** The Proving Hall's trials, from hall.json. */
  hall: HallData;
  rifts: RiftData;
  /** Each act's quests, from acts.json. */
  acts: ActsData;
  /** The calendar events' quests, slow spawns and album sets, from events.json. */
  events: EventsData;
  /** The monsters and items players can't come across, and the events' own, from obtainable.json. */
  obtainable: Obtainable;
  /** The crafting hub's materials, bonus families and refining table, from crafting.json. */
  crafting: CraftingData;
  /** The texts of the account's lasting bonuses, from bonuses.json. */
  bonuses: BonusData;
  /** Each job's skill trees, job bonus and stat cap, from skills.json. */
  skills: SkillData;
  /** Where each piece of a character's look sits, from looks.json. */
  looks: LooksData;
  /** Each Memory Instance's relic exchange, from relics.json. */
  relics: RelicInstance[];
  /** The Atlas tree, from atlas.json. */
  atlas: AtlasData;
  /** The keystones and runes of the fourth classes' own pages, from yourPage.json. */
  yourPage: YourPageData;
  /** Every unique's tier, skills and price, from uniques.json. */
  uniques: UniqueData;
  /** How long runs take, from calc/runs.json. */
  runs: Runs;
  /** The player guides, from src/guides. */
  guides: Guide[];
  /** The Wiki's pages, from src/wiki. */
  wiki: WikiPage[];
  /** The build guides, from src/builds. */
  builds: BuildGuide[];
  serverName: string;
  /** Signs the session cookie. */
  secret: string;
  /** The address browsers use (e.g. https://1-2-3-4.sslip.io); form posts from any other origin are refused. */
  publicOrigin?: string;
  /** Seconds since the epoch; injectable for tests. */
  now?: () => number;
  limiter?: FailedLoginLimiter;
}

/** `account` is set when the request carries a valid session, on every page. */
type Env = { Variables: { account: Account | undefined } };

const SESSION_COOKIE = "session";
/**
 * How long pages share one probe of the game servers. Each probe connects to all three, and rAthena refuses an address
 * that connects more than five times within three seconds (ddos_count in conf/packet_athena.conf).
 */
const PROBE_SECONDS = 15;
/** The most characters and accounts each list on the records page shows. */
const RECORDS_SHOWN = 50;
/** The latest web requests the Paragon page reads, for all the account's characters together. */
const REQUESTS_READ = 30;
/** A character can have this many requests waiting for the game at once: enough to spend a few points one by one. */
const MAX_PENDING = 20;
/** How many ranks the history on the Uniques page goes back. */
const RANK_EVENTS = 200;
/** The quest to beat the Valkyrie Queen, which opens the third-class areas and re-forging. */
const VALKYRIE_QUEST = 90404;
/** How often a page with a request waiting for the game reloads in a browser without scripts, in seconds. */
const PENDING_REFRESH_SECONDS = 3;
/** The requests the Paragon page sends, shows and takes back. A character's other requests, such as shard trades,
 * are left to their own pages. */
const PARAGON_KINDS: WebRequest["kind"][] = ["ParagonSpend", "ParagonReset", "ParagonKey"];
/** The requests the Storage page sends, shows and takes back. */
const LOCKER_REQUESTS: WebRequest["kind"][] = ["LockerBuy", "LockerGrow", "LockerName", "LockerKinds"];
/** The requests the character page sends, shows and takes back. */
const TRAINING_KINDS: WebRequest["kind"][] = ["Reset", "StatUp", "SkillUp", "SkillPlan", "RestockBuy", "Repair",
  "Crate"];
/** The requests the Journal's Album tab sends, shows and takes back. */
const ALBUM_KINDS: WebRequest["kind"][] = ["AlbumRegister", "AlbumRank", "AlbumTrade", "AlbumSalvage"];
/** The requests the Almanac's garden page sends, shows and takes back. */
const GARDEN_KINDS: WebRequest["kind"][] = ["Garden"];
/** The game saves a character just after it marks a request done, so the page reloads this long after. */
const SAVING_SECONDS = 5;
/** How long the Rifts tab shows what came of a "Go there". The game refuses one that's a minute old (F_WebRiftGo). */
const RIFT_GO_SECONDS = 60;

export function createApp(options: AppOptions): Hono<Env> {
  const {
    store, probe, listDownloads, readUpdates, hunt, database, itemUses, adventures, paragon, journal, garden, root, hall,
    rifts, acts, events, obtainable, crafting, bonuses, skills, looks, relics, atlas, yourPage, uniques, runs, guides, wiki,
    builds, serverName, secret,
  } = options;
  const now = options.now ?? (() => Math.floor(Date.now() / 1000));
  const originals = new Map(crafting.originals);
  const copies = albumCopies(bonuses.album, crafting.originals);
  const elites = new Set([...copies.values()].filter((copy) => copy.rank === 5).map((copy) => copy.card));
  const keepGroups = lootKeepGroups(database, crafting.families);
  const lootItems = loadLootItems(database);
  const limiter = options.limiter ?? new FailedLoginLimiter();
  const app = new Hono<Env>();

  const page = (c: Context<Env>, title: string, content: unknown, status: 200 | 400 | 404 | 413 | 429 = 200,
    refreshSeconds = 0, head: unknown = null) => c.html(layout(serverName, title, c.get("account")?.userid ?? null,
    content, c.req.path, refreshSeconds, head), status);

  // Caddy is the only client of this app and sets X-Forwarded-For to the real client address.
  const clientAddress = (c: Context) => c.req.header("x-forwarded-for")?.split(",")[0].trim() || "local";

  let probed: { at: number; servers: Promise<ServerState[]> } | null = null;
  const serverStates = () => {
    if (!probed || now() - probed.at >= PROBE_SECONDS) probed = { at: now(), servers: probe() };
    return probed.servers;
  };

  const startSession = (c: Context, accountId: number, passwordHash: string) =>
    setSignedCookie(c, SESSION_COOKIE, encodeSession(accountId, passwordHash, now()), secret, {
      httpOnly: true, secure: true, sameSite: "Lax", path: "/", maxAge: SESSION_MAX_AGE_SECONDS,
    });

  // The site's own pictures, in src/static.
  app.use("/static/*", async (c, next) => {
    await next();
    if (c.res.ok) c.header("Cache-Control", "public, max-age=86400");
  }, serveStatic({ root: fileURLToPath(new URL(".", import.meta.url)) }));
  app.use(csrf(options.publicOrigin ? { origin: options.publicOrigin } : undefined));

  app.get("/healthz", (c) => c.text("ok"));

  // Every page knows the signed-in account, if any. The pages after the public ones below are for signed-in players.
  app.use(async (c, next) => {
    const cookie = await getSignedCookie(c, secret, SESSION_COOKIE);
    const session = typeof cookie === "string" ? decodeSession(cookie) : null;
    const account = session ? await store.findAccountById(session.accountId) : null;
    if (session && account && account.state === 0 && sessionIsValid(session, account.passwordHash, now())) {
      c.set("account", account);
    }
    await next();
  });

  /** The signed-in account, on a page after the public ones. */
  const me = (c: Context<Env>) => c.get("account") as Account;

  app.get("/login", (c) => page(c, "Sign in", loginPage(null)));

  app.post("/login", async (c) => {
    const form = await c.req.parseBody();
    const userid = typeof form.userid === "string" ? form.userid.trim() : "";
    const password = typeof form.password === "string" ? form.password : "";
    const address = clientAddress(c);
    if (limiter.isBlocked(address, Date.now())) {
      return page(c, "Sign in", loginPage("Too many failed attempts. Try again in 15 minutes.", userid), 429);
    }
    const account = userid ? await store.findAccountByUserid(userid) : null;
    if (!account || account.state !== 0 || !passwordMatches(password, account.passwordHash)) {
      limiter.recordFailure(address, Date.now());
      return page(c, "Sign in", loginPage("Wrong username or password.", userid), 400);
    }
    limiter.clear(address);
    await startSession(c, account.accountId, account.passwordHash);
    return c.redirect("/");
  });

  app.post("/logout", (c) => {
    deleteCookie(c, SESSION_COOKIE, { path: "/", secure: true });
    return c.redirect("/login");
  });

  // Open to everyone.
  app.get("/", async (c) => {
    const account = c.get("account");
    const [servers, online] = await Promise.all([serverStates(), store.onlineCharacters()]);
    if (!account) return page(c, "Welcome", welcomePage(serverName, servers, online.length));
    const [updates, issues] = await Promise.all([readUpdates(), store.listIssues()]);
    return page(c, "Home", homePage(serverName, account.userid, servers, online, updates, issues,
      calendarEvents(events, now()), now()));
  });

  // The hunt planner's old address: its details are on each item's database page now (#145).
  app.get("/hunt", (c) => {
    const search = (c.req.query("q") ?? "").trim();
    const found = search ? searchByName(hunt.items, search) : [];
    const exact = found.find((entry) => entry.name.toLowerCase() === search.toLowerCase());
    const one = exact ?? (found.length === 1 ? found[0] : undefined);
    return c.redirect(one ? `/database/items/${one.id}` : search ? `/database?q=${encodeURIComponent(search)}`
      : "/database", 301);
  });

  app.get("/database", (c) => {
    const pick = databasePick((name) => c.req.query(name));
    const found = searchDatabase(database, pick, (kind, id) => obtainable.isHidden(kind, id), originals);
    return page(c, "Database", databasePage(database, pick, found, (kind, id) => obtainable.seen(kind, id, now())));
  });

  // Signed in, an item's page also says where the account keeps any of it.
  app.get("/database/items/:id", async (c) => {
    const item = database.item.get(Number(c.req.param("id")));
    if (!item) return page(c, "Not found", messagePage("Not found", "There's no item with that ID."), 404);
    const account = c.get("account");
    // Search leaves out an item's copies under the same name (searchDatabase), so its page counts them too.
    const copyIds = crafting.originals.filter(([copy, original]) => original === item.id
      && database.item.get(copy)?.name === item.name).map(([copy]) => copy);
    const holdings = account ? await store.itemHoldings(account.accountId, [item.id, ...copyIds]) : null;
    const found = hunt.items.find((entry) => entry.id === item.id);
    const href = `/database/items/${item.id}`;
    return page(c, item.name, withBuilds(withMentions(itemPage(database, itemUses, item, found, holdings,
      obtainable.seen("items", item.id, now()), crafting.randomGear.find(({ items }) => items.includes(item.id)),
      database.item.get(attunedFrom(crafting, item.id) ?? 0),
      bonuses.album.sets.find((set) => setCards(set).includes(item.id))), wikiIndex, href), builtWith.get(href)));
  });

  const wholeNumber = (value: unknown) => (typeof value === "string" && /^\d+$/.test(value) ? Number(value) : null);

  // The account's character a page asks for with ?char=, else one in the game, else the first.
  const chosenCharacter = (c: Context<Env>, characters: AccountCharacter[]) => {
    const asked = wholeNumber(c.req.query("char"));
    return characters.find((ch) => ch.charId === asked) ?? characters.find((ch) => ch.online) ?? characters[0] ?? null;
  };

  // The account's kills and drops of a monster, and one character's chances at its drops on the ?map= asked for.
  const accountMonster = async (c: Context<Env>, accountId: number, monster: DbMonster) => {
    const cards = monster.drops.map(([id]) => id).filter((id) => database.item.get(id)?.type === "Card");
    const [characters, journalRecord, record, streaks, shrineEnd] = await Promise.all([
      store.accountCharacters(accountId), store.accountJournal(accountId), store.monsterRecord(accountId, monster.id,
        cards), store.accountStreaks(accountId), store.serverNumber("ShrineDropEnd")]);
    const character = chosenCharacter(c, characters);
    const finds = character ? await store.characterArrays(accountId, character.charId, ["DropFind", "LootFind"])
      : new Map<string, number[]>();
    return monsterYou(database, monster, { journal, journalRecord, record, streaks, characters, character,
      dropFind: finds.get("DropFind") ?? [], lootFind: finds.get("LootFind")?.[0] ?? 0,
      askedMap: c.req.query("map") ?? null, shrineEnd, nowSeconds: now() });
  };

  const featuredRifts = async () => riftThemes(await store.serverTexts(FEATURED_KEY),
    await store.serverNumber(FEATURED_WEEK_KEY), now() * 1000);

  // The acts' and events' slow spawns that `match`, with the timers of their dead monsters and the featured maps.
  const slowSpawns = async (match: (spawn: ActRespawn) => boolean) => {
    const spawns = [...acts.acts.flatMap((a) => a.respawns), ...events.events.flatMap((e) => e.respawns)].filter(match);
    const [timers, themes] = await Promise.all([store.respawnTimers([...new Set(spawns.map((s) => s.map))]),
      featuredRifts()]);
    return { spawns, timers, themes };
  };

  // Signed in, a monster's page also shows the account's kills and drops of it, and a character's chances.
  app.get("/database/monsters/:id", async (c) => {
    const monster = database.monster.get(Number(c.req.param("id")));
    if (!monster) return page(c, "Not found", messagePage("Not found", "There's no monster with that ID."), 404);
    const account = c.get("account");
    const href = `/database/monsters/${monster.id}`;
    return page(c, monster.name, withBuilds(withMentions(monsterPage(database, monster,
      account ? await accountMonster(c, account.accountId, monster) : null,
      obtainable.seen("monsters", monster.id, now()), await slowSpawns((spawn) => spawn.mob === monster.id)),
      wikiIndex, href), builtWith.get(href)));
  });

  app.get("/database/maps/:map", async (c) => {
    const place = database.place.get(c.req.param("map"));
    if (!place) return page(c, "Not found", messagePage("Not found", "No monsters spawn on a map by that name."), 404);
    const account = c.get("account");
    const open = !!account && riftsOpen(await store.accountNumbers(account.accountId, TAB_KEYS));
    const href = `/database/maps/${place.map}`;
    return page(c, place.name, withBuilds(withMentions(mapPage(database, place,
      await slowSpawns((spawn) => spawn.map === place.map), mapCollections(database, bonuses.album, place, open)),
      wikiIndex, href), builtWith.get(href)));
  });

  app.get("/adventures", async (c) => {
    const account = c.get("account");
    return page(c, "Adventures", adventuresPage(adventures,
      account ? await store.accountVentures(account.accountId) : null, database));
  });

  /** The guides the visitor sees: all but the ones for features their account hasn't met yet. */
  const openGuides = async (c: Context<Env>) => {
    const account = c.get("account");
    const met = account ? await store.accountNumbers(account.accountId, Object.values(GUIDE_OPENS).map((o) => o.key))
      : new Map<string, number[]>();
    return guides.filter(({ slug }) => {
      const opens = GUIDE_OPENS[slug];
      if (!opens) return true;
      const value = met.get(opens.key)?.[0] ?? 0;
      return "bit" in opens ? (value & opens.bit) > 0 : value >= opens.from;
    });
  };
  app.get("/guide", async (c) => page(c, "Guide", guideIndexPage(await openGuides(c))));

  // Paragon is Ascendancy to players since #184; old links still land.
  app.get("/guide/paragon", (c) => c.redirect("/guide/ascendancy", 301));

  const builtWith = buildMentions(builds, database, skills);
  // The game's data for the calculator loads with the first page that needs it.
  const buildData = (): BuildData => ({ game: Game.load(), database, skills, crafting, itemUses,
    hiddenMonster: (id) => obtainable.isHidden("monsters", id) });
  const known = <T extends string>(names: Record<T, unknown>, value = "") =>
    Object.hasOwn(names, value) ? value as T : null;
  app.get("/guide/builds", (c) => {
    const pick = { classId: wholeNumber(c.req.query("class")), stage: known<StageKey>(STAGES, c.req.query("stage")),
      style: known<Style>(STYLES, c.req.query("style")), search: (c.req.query("q") ?? "").trim().slice(0, 60) };
    return page(c, "Builds", buildsPage(builds, pick, pickBuilds(builds, pick, database, skills)));
  });
  app.get("/guide/builds/:slug", (c) => {
    const guide = builds.find(({ slug }) => slug === c.req.param("slug"));
    if (!guide) return page(c, "Not found", messagePage("Not found", "There's no build by that name."), 404);
    return page(c, guide.name, buildPage(guide, known<StageKey>(STAGES, c.req.query("stage")), buildData()));
  });
  app.get("/guide/caps", (c) => page(c, "Limits", capsPage(buildData())));

  app.get("/guide/:slug", async (c) => {
    const guide = (await openGuides(c)).find((g) => g.slug === c.req.param("slug"));
    if (!guide) return page(c, "Not found", messagePage("Not found", "There's no guide by that name."), 404);
    const numbers = (keys: string[]) => store.accountNumbers(c.get("account")!.accountId, keys);
    const troves = guide.slug === "troves" && (await numbers(["#Troves"])).get("#Troves");
    const record = troves ? trovesOpened(troves) : guide.slug === "morrow" ? morningsGiven(await numbers(MORROW_NUMBERS))
      : guide.slug === "as-meant" ? drawingsBeaten(await numbers(DRAWING_NUMBERS)) : "";
    return page(c, guide.title, guidePage(guide, wiki.some(({ slug }) => slug === guide.slug), record));
  });

  const wikiIndex = indexWiki(wiki, guides, database, acts, journal.bestiary);
  app.get("/wiki", (c) => {
    const [act, kind] = [wholeNumber(c.req.query("act")), c.req.query("kind") ?? ""];
    return page(c, "Wiki", wikiIndexPage(wikiIndex, database, { act: database.acts.some((a) => a.act === act) ? act : null,
      kind: Object.hasOwn(WIKI_KINDS, kind) ? kind as WikiKind : null, search: (c.req.query("q") ?? "").trim().slice(0, 60) }));
  });
  app.get("/wiki/:slug", (c) => {
    const entry = wikiIndex.pages.find(({ slug }) => slug === c.req.param("slug"));
    if (!entry) return page(c, "Not found", messagePage("Not found", "There's no wiki page by that name."), 404);
    return page(c, entry.title, wikiPage(entry, wikiIndex, database));
  });

  // The pick of three waiting for a character's choice (F_CraftApply), or null.
  const waitingOffer = async (accountId: number, charId: number) =>
    craftOffer((await store.characterArrays(accountId, charId, ["CraftOffer"])).get("CraftOffer"));

  // The crafting page, after a refused request with its `error`. The bonus table's gear, tier and catalyst come from
  // the query, each falling back to the first, and so do the workbench's item, job and tab unless `back` gives them.
  // Signed in, the page also counts the account's materials and shows a character's gear and crafting requests
  // (`charId`, else ?char=). While that character is online and a request is settling, the page reloads until the game
  // has saved it.
  const showCrafting = async (c: Context<Env>, charId: number | null = null, error: string | null = null,
    back: Partial<BenchView> = {}) => {
    const account = c.get("account");
    const view = { gear: wholeNumber(c.req.query("gear")), job: c.req.query("job") ?? null,
      tab: c.req.query("tab") ?? null, ...back };
    const pool = wholeNumber(c.req.query("pool")) ?? 0;
    const tier = wholeNumber(c.req.query("tier")) ?? 1;
    const asked = c.req.query("catalyst");
    const catalyst = asked === "offering" ? "offering" as const
      : crafting.catalysts.find(([id]) => String(id) === asked)?.[0] ?? null;
    const secondAsked = c.req.query("second");
    const second = secondAsked === "same" && catalyst !== "offering" ? catalyst
      : crafting.catalysts.find(([id]) => String(id) === secondAsked)?.[0] ?? null;
    const pick = { pool: pool < POOLS.length ? pool : 0, tier: tier >= 1 && tier <= 6 ? tier : 1, catalyst, second };
    if (!account) return page(c, "Crafting", craftingPage(crafting, database, pick, null, null, view));
    const [holdings, characters, requests, marks] = await Promise.all([
      store.itemHoldings(account.accountId, materialIds(crafting)), store.accountCharacters(account.accountId),
      store.webRequests(account.accountId, REQUESTS_READ), store.accountMarks(account.accountId)]);
    const character = characters.find((ch) => ch.charId === charId) ?? chosenCharacter(c, characters);
    const inventory = character ? await store.characterItems(account.accountId, character.charId, "inventory") : [];
    const [fails, quests, best, offer, { ranks }] = await Promise.all([
      store.refineFails(inventory.filter((s) => s.equip).map((s) => s.uniqueId)),
      character ? store.characterQuests(account.accountId, character.charId) : [],
      store.accountReforged(account.accountId), character ? waitingOffer(account.accountId, character.charId) : null,
      uniqueRanks(account.accountId)]);
    const forge = { opened: quests.some((q) => q.questId === VALKYRIE_QUEST && q.state === 2), best };
    const mine = requests.filter((r) => isCrafting(r.kind) && r.charId === character?.charId);
    // A refused post's page stays put, since reloading it would post again.
    const reload = !error && character?.online && mine.some(settling) ? PENDING_REFRESH_SECONDS : 0;
    return page(c, "Crafting", craftingPage(crafting, database, pick, holdings,
      { characters, character, inventory, requests: mine, fails, forge, marks, ranks, looks, offer },
      view, reload, error),
    error ? 400 : 200, reload);
  };

  app.get("/crafting", (c) => showCrafting(c));

  /** Whether Candy Canes trade for Shard Dust: while Santa's shop is closed. */
  const canesTrade = () => !eventState(CALENDAR.christmas.month, now()).running;

  /** The Temporal Boots a character wears, which Old Glast Heim's guide upgrades. */
  const wornBoots = async (accountId: number, character: AccountCharacter | undefined | null) => {
    const ladder = relics.find((instance) => instance.boots)?.boots;
    if (!character || !ladder) return null;
    return (await store.characterItems(accountId, character.charId, "inventory"))
      .find((s) => s.equip & EQUIP_BITS.EQI_SHOES && isBoots(ladder, s.itemId)) ?? null;
  };

  // The relic exchange, after a refused request with its `error`; `charId` or ?char= picks the character that trades.
  // It reloads as the crafting page does.
  const showRelics = async (c: Context<Env>, charId: number | null = null, error: string | null = null) => {
    const account = c.get("account");
    if (!account) return page(c, "Relics", relicsPage(relics, database, runs, null));
    const [holdings, characters, requests] = await Promise.all([
      store.itemHoldings(account.accountId, [CANDY_CANE.id, ...relics.flatMap((instance) => [
        ...instance.relics.map((relic) => relic.id), ...instance.rewards.flatMap((reward) => reward.base ?? [])])]),
      store.accountCharacters(account.accountId), store.webRequests(account.accountId, REQUESTS_READ)]);
    const character = characters.find((ch) => ch.charId === charId) ?? chosenCharacter(c, characters);
    const mine = requests.filter((r) => isRelicTrade(r.kind) && r.charId === character?.charId);
    const reload = !error && character?.online && mine.some(settling) ? PENDING_REFRESH_SECONDS : 0;
    return page(c, "Relics", relicsPage(relics, database, runs, { holdings, characters, character, requests: mine,
      boots: await wornBoots(account.accountId, character), canes: canesTrade() }, reload, error), error ? 400 : 200, reload);
  };

  app.get("/relics", (c) => showRelics(c));

  /** The account's rank for each unique and set piece it has raised (#UniqueRank), and the copies it has given toward
   * the next one (#RankCopies). */
  const uniqueRanks = async (accountId: number) => {
    const numbers = await store.accountNumbers(accountId, ["#UniqueRank", "#RankCopies"]);
    return { ranks: numbers.get("#UniqueRank") ?? [], given: numbers.get("#RankCopies") ?? [] };
  };

  /** Kafra storage, the account's `lockers` and Garden Chest, and each character's bag and cart, with what's in them. */
  const accountPlaces = (accountId: number, characters: AccountCharacter[], lockers: Locker[]): Promise<Place[]> => {
    const place = async (id: string, kind: Place["kind"], name: string, slots: number, charId: number | null,
      stacks: Promise<ItemStack[]>): Promise<Place> => {
      const all = await stacks;
      return { id, kind, name, slots, used: all.length, charId, items: visibleStacks(all) };
    };
    return Promise.all([{ id: 0, name: "Kafra storage", slots: KAFRA_SLOTS }, ...lockers].map(({ id, name, slots }) =>
      place(String(id), "storage", name, slots, null, store.storageItems(accountId, id)))
      .concat(characters.flatMap((ch) => [
        place(`bag-${ch.charId}`, "bag", `${ch.name}'s bag`, ch.bagSlots, ch.charId,
          store.characterItems(accountId, ch.charId, "inventory")),
        place(`cart-${ch.charId}`, "cart", `${ch.name}'s cart`, CART_SLOTS, ch.charId,
          store.characterItems(accountId, ch.charId, "cart"))])));
  };

  /** The account's own character with an ID or, with none asked for, the one chosenCharacter picks, with the uniques and
   * set pieces the account has, wherever they are. */
  const loadCopies = async (c: Context<Env>, accountId: number, charId?: number | null) => {
    const [characters, { ranks, given }, lockers] = await Promise.all([store.accountCharacters(accountId),
      uniqueRanks(accountId), store.accountLockers(accountId)]);
    const character = charId === undefined ? chosenCharacter(c, characters)
      : characters.find((ch) => ch.charId === charId) ?? null;
    // In the order F_FindCopies searches: what the character carries, storage, then the other characters.
    const all = character ? await accountPlaces(accountId, characters, lockers) : [];
    const carried = (kind: Place["kind"], own: boolean) => all.filter((place) => place.kind === kind
      && (place.charId === character?.charId) === own);
    const places = [...carried("bag", true), ...carried("cart", true), ...all.filter(({ id, charId: carrier }) =>
      carrier === null && id !== String(GARDEN_CHEST)), ...carried("bag", false), ...carried("cart", false)]
      .map(({ name, items }) => ({ where: name, items }));
    const [knot] = crafting.rankKnots;
    const knots = character ? haveIn(await store.itemHoldings(accountId, [knot]), character)(knot) : 0;
    return { characters, character, knots, copies: ownedCopies(crafting, database, uniques, places, ranks, given),
      rank: (id: number) => uniqueRank(crafting, ranks, id) };
  };

  // Every unique, Celestial ones first shown: ?tier= (0 for all), ?class= (whose skills), ?wearer= and ?q= narrow the list.
  // Signed in, it also shows the synergies the account has found, and what it owns and its ranks, for a character to raise
  // (chosenCharacter).
  app.get("/uniques", async (c) => {
    const account = c.get("account");
    const tier = wholeNumber(c.req.query("tier")) ?? ENDGAME_TIER;
    const className = uniques.classes.find((name) => name === c.req.query("class")) ?? "";
    const wearer = uniques.wearers.find((name) => name === c.req.query("wearer")) ?? "";
    const pick = { tier: tier <= UNIQUE_TIERS.length ? tier : 0, className, wearer, search: (c.req.query("q") ?? "").trim() };
    const rows = findUniques(uniques, database, pick).filter(({ id }) => !obtainable.isHidden("items", id));
    // The shadow gear sets are all Celestial and support no class's skills, so they show with that tier's or every
    // tier's uniques unless a class's skills narrow the list.
    const shadow = !pick.className && [0, ENDGAME_TIER].includes(pick.tier)
      ? shadowSetRows(uniques, database, (id) => obtainable.isHidden("items", id), pick.search) : [];
    const requests = account ? (await store.webRequests(account.accountId, REQUESTS_READ))
      .filter((r) => r.state === "pending" && isRankRequest(r)) : [];
    return page(c, "Uniques", uniquesPage(uniques, database, pick, rows, shadow, account
      ? { requests, marks: await store.accountMarks(account.accountId), ...await loadCopies(c, account.accountId),
        synergies: foundSynergies(uniques, await store.accountNumbers(account.accountId,
          [...new Set(uniques.synergies.map(({ enabler }) => synergyKey(enabler)))])) } : null));
  });

  // Everything below requires a signed-in account.
  app.use(async (c, next) => (c.get("account") ? next() : c.redirect("/login")));

  // Caddy asks this before serving /downloads/*; reaching it means the session above was valid.
  app.get("/auth/check", (c) => c.body(null, 204));

  app.get("/market", async (c) =>
    page(c, "Market", marketPage(database, await store.marketListings(), (c.req.query("q") ?? "").trim(), now())));

  app.get("/download", async (c) => page(c, "Download", downloadPage(serverName, await listDownloads())));

  app.get("/updates", async (c) => {
    const [updates, issues] = await Promise.all([readUpdates(), store.listIssues()]);
    return page(c, "Updates", updatesPage(updates, issues.filter((issue) => issue.status === "awaiting_feedback")));
  });

  app.get("/community", async (c) => {
    const [updates, issues, ladder, waystones, counts] = await Promise.all([readUpdates(), store.listIssues(),
      store.paragonLadder(COMMUNITY_PLAYERS), store.waystoneRecords(COMMUNITY_PLAYERS), store.serverCounts()]);
    return page(c, "Community", communityPage({ updates, issues, events: calendarEvents(events, now()), ladder,
      waystones, counts, now: now() }));
  });

  app.get("/records", async (c) => {
    const [ladder, waystones] = await Promise.all([store.paragonLadder(RECORDS_SHOWN),
      store.waystoneRecords(RECORDS_SHOWN)]);
    return page(c, "Ranking", recordsPage(ladder, waystones));
  });

  // A request the game hasn't applied yet, or applied too recently to have saved.
  const justDone = (at: Date | null) => at !== null && now() - at.getTime() / 1000 < SAVING_SECONDS;
  const settling = (r: WebRequest) => r.state === "pending" || justDone(r.doneAt);

  // The account's characters at Paragon, its latest Paragon requests and Marks, and the online characters with a
  // request waiting or one just done: their boards change once the game applies and saves it.
  const loadParagon = async (accountId: number) => {
    const [characters, all, marks, numbers] = await Promise.all([store.accountParagon(accountId),
      store.webRequests(accountId, REQUESTS_READ), store.accountMarks(accountId),
      store.accountNumbers(accountId, ["#Features"])]);
    const requests = all.filter((r) => PARAGON_KINDS.includes(r.kind));
    const waiting = new Set(characters.filter((ch) => ch.online
      && requests.some((r) => r.charId === ch.charId && settling(r))).map((ch) => ch.charId));
    return { characters, requests, marks, waiting, page: yourPageOpen(numbers) };
  };

  // The Paragon page, after a refused request with its `error`. Its script fetches a waiting character's card again
  // until the change shows; without scripts, the page reloads instead.
  const showParagon = async (c: Context<Env>, error: string | null = null) => {
    const { characters, requests, marks, waiting, page: hasPage } = await loadParagon(me(c).accountId);
    return page(c, "Ascendancy", paragonPage(characters, paragon, requests, marks, now(), waiting, hasPage, error),
      error ? 400 : 200, waiting.size ? PENDING_REFRESH_SECONDS : 0, PARAGON_HEAD);
  };

  app.get("/ascendancy", (c) => showParagon(c));
  app.get("/paragon", (c) => c.redirect("/ascendancy", 301));

  // The Bonuses page for the character ?char= asks for, else one in the game, else the first.
  app.get("/bonuses", async (c) => {
    const { accountId } = me(c);
    const [characters, atParagon, numbers, bestiary, streaks] = await Promise.all([
      store.accountCharacters(accountId), store.accountParagon(accountId),
      store.accountNumbers(accountId, ["#LegacyLv", "#LegacyXP", "#LegacyClass", "#Mastery", "#Honor", "#CollUN", "#CollSN",
        "#CollCN", "#CollSets", "#MarkXP", "#AlbC", "#AlbSpare"]),
      store.accountJournal(accountId), store.accountStreaks(accountId)]);
    const character = chosenCharacter(c, characters);
    const [quests, own] = await Promise.all([
      character ? store.characterQuests(accountId, character.charId) : [],
      character ? store.characterNumbers(accountId, character.charId, ["JobTrained", "JobTrainedCls"])
        : new Map<string, number>()]);
    const first = (key: string) => numbers.get(key)?.[0] ?? 0;
    return page(c, "Bonuses", bonusesPage(bonuses, paragon, journal, { characters, character,
      paragon: atParagon.find((ch) => ch.charId === character?.charId) ?? null,
      legacy: { level: first("#LegacyLv"), xp: first("#LegacyXP"), classes: numbers.get("#LegacyClass") ?? [] },
      mastery: numbers.get("#Mastery") ?? [],
      honors: numbers.get("#Honor") ?? [], journal: bestiary, streaks, now: now(),
      collections: { uniques: first("#CollUN"), setItems: first("#CollSN"), cards: first("#CollCN"),
        sets: first("#CollSets") },
      marksmanXp: first("#MarkXP"), quests: new Set(quests.filter((q) => q.state === 2).map((q) => q.questId)),
      training: { trained: own.get("JobTrained") ?? 0, cls: own.get("JobTrainedCls") ?? 0 },
      album: { held: albumCards(bonuses.album, numbers.get("#AlbC") ?? [], events.cardRanges),
        rank: (card) => cardRank(bonuses.album, numbers.get("#AlbSpare") ?? [], events.cardRanges, card) },
      december: eventState(CALENDAR.christmas.month, now()).running }));
  });

  // One character's card, for the page's script.
  app.get("/ascendancy/:char/card", async (c) => {
    const charId = Number(c.req.param("char"));
    const { characters, requests, marks, waiting } = await loadParagon(me(c).accountId);
    const character = characters.find((ch) => ch.charId === charId);
    if (!character) return notFound(c);
    return c.html(paragonCard(character, paragon, requests.filter((r) => r.charId === charId), marks, now(),
      waiting.has(charId)));
  });

  // The account's card album for the Journal's Album tab, with the album's cards in its Kafra storage and lockers (as
  // F_AlbStock counts them) and its latest album requests, after a refused request's `error`. While a character is
  // online and a request is settling, the tab reloads until the game has saved it; a refused post's page stays put,
  // since reloading it would post again.
  const loadAlbum = async (accountId: number, error: string | null): Promise<AlbumView> => {
    const [numbers, lockers, requests, characters] = await Promise.all([
      store.accountNumbers(accountId, ["#AlbC", "#AlbSpare"]), store.accountLockers(accountId),
      store.webRequests(accountId, REQUESTS_READ), store.accountCharacters(accountId)]);
    const storages = [0, ...lockers.map(({ id }) => id).filter((id) => id !== GARDEN_CHEST)];
    const storage = (await Promise.all(storages.map((id) => store.storageItems(accountId, id)))).flat();
    const stored = new Map<number, number>();
    for (const stack of storage.filter((s) => s.itemId in bonuses.album.cards)) {
      stored.set(stack.itemId, (stored.get(stack.itemId) ?? 0) + stack.amount);
    }
    const storedCopies = new Map(storage.filter((s) => copies.has(s.itemId))
      .map((s) => [s.itemId, copies.get(s.itemId)!]));
    const spares = numbers.get("#AlbSpare") ?? [];
    const mine = requests.filter((r) => ALBUM_KINDS.includes(r.kind));
    const online = characters.some((ch) => ch.online);
    return { data: bonuses.album, held: albumCards(bonuses.album, numbers.get("#AlbC") ?? [], events.cardRanges),
      taken: (card) => sparesTaken(spares, events.cardRanges, card), stored, copies: storedCopies, elites,
      december: eventState(CALENDAR.christmas.month, now()).running, requests: mine, online, error,
      reloadSeconds: !error && online && mine.some(settling) ? PENDING_REFRESH_SECONDS : 0 };
  };

  // The monsters the account pinned that the bestiary still lists: one that left it no longer takes a slot.
  const listedPins = async (accountId: number) => (await store.bestiaryPins(accountId))
    .filter((id) => journal.bestiary.monsters.some((m) => m.id === id));

  const TAB_KEYS = [...GARDEN_KEYS, ...ROOT_KEYS, ...HALL_KEYS];
  const isFeature = (tab: JournalTab): tab is FeatureTab =>
    tab === "rifts" || tab === "almanac" || tab === "root" || tab === "hall";
  const openTabs = (numbers: Map<string, number[]>): FeatureTab[] =>
    [...riftsOpen(numbers) ? ["rifts" as const] : [], ...gardenOpen(numbers) ? ["almanac" as const] : [],
      ...rootOpen(numbers) ? ["root" as const] : [], ...hallOpen(numbers) ? ["hall" as const] : []];

  // The Journal's tabs, each narrowed to one act if `act` names one of its filters: 0 is the bestiary's monsters
  // outside the acts or the album's Christmas set, and from 6 on the Map Stars' other regions. `show`
  // picks which Map Stars maps show, and in what order, and `area` one area of the act for the Bestiary, or one group,
  // Memory Rift or rift map of the monsters outside the acts.
  // `card` (by default the address's) is the album card the binder opens on (#137). A refused album request shows the
  // Album tab with its `error`.
  const showJournal = async (c: Context<Env>, error: string | null = null,
    card = albumCardId(bonuses.album, c.req.query("card"))) => {
    const { accountId } = me(c);
    const open = openTabs(await store.accountNumbers(accountId, TAB_KEYS));
    const tab = error ? "album" : JOURNAL_TABS.filter((t) => !isFeature(t) || open.includes(t))
      .find((t) => t === c.req.query("tab")) ?? "bestiary";
    if (tab === "rifts") return c.req.query("view") === "collections" ? showCollections(c) : showRifts(c);
    if (tab === "almanac") return showAlmanac(c);
    if (tab === "root") return showRoot(c);
    if (tab === "hall") return showHall(c);
    const act = Number(c.req.query("act") ?? "-1");
    const acts = tab === "stars" ? Object.keys(journal.stars.regions).map(Number)
      : tab === "album" ? [0, ...bonuses.album.sets.map((set) => set.act)] : [0, 1, 2, 3, 4, 5, 6];
    const [record, streaks, album, log, pins] = await Promise.all([store.accountJournal(accountId),
      store.accountStreaks(accountId), tab === "album" ? loadAlbum(accountId, error) : undefined,
      tab === "bestiary" ? store.bestiaryLog(accountId) : [], tab === "bestiary" ? listedPins(accountId) : []]);
    const show = JOURNAL_SHOWS.find((s) => s.show === c.req.query("show"))?.show ?? "all";
    const chosen = acts.includes(act) ? act : null;
    const area = chosen === null ? null : (chosen === 0
      ? elsewhereKeys(journal, database)
      : bestiaryAreas(journal.bestiary, database, chosen).map((a) => a.map)).find((key) => key === c.req.query("area"))
      ?? null;
    const state = CODEX_STATES.find((s) => s.state === c.req.query("state"))?.state ?? "all";
    const kind = CODEX_KINDS.find((k) => k.kind === c.req.query("kind"))?.kind ?? "all";
    const sort = CODEX_SORTS.find((s) => s.sort === c.req.query("sort"))?.sort ?? "level";
    const search = (c.req.query("q") ?? "").trim();
    const monster = journal.bestiary.monsters.find((m) => String(m.id) === c.req.query("monster"))?.id ?? null;
    return page(c, "Journal", journalPage(journal, database, record, streaks, { tab, open, act: chosen, area,
      show, card, state, kind, search, sort, monster }, now(), { log, pins }, album), error ? 400 : 200, album?.reloadSeconds ?? 0);
  };

  // The account's garden as the Wheelbarrow has left it by now (barrowRounds).
  const gardenNow = (numbers: Map<string, number[]>, record: GardenRecord, characters: AccountCharacter[]) => {
    const state = gardenState(garden, numbers);
    const { plots, points, coal, picked } = barrowRounds(garden, record, state,
      gardenLevel(characters.map((ch) => ch.baseLevel)), now());
    return { ...state, record: { ...record, plots }, points, barrow: { ...state.barrow, coal }, picked };
  };

  // The account's own door, pot and slate, the gardens it may visit, and the one whose owner's ID is `garden`.
  const visitView = async (accountId: number, owner: number | null): Promise<VisitView> => {
    const gates = await store.gardenGates(accountId);
    const open = gates.filter((gate) => gate.account !== accountId);
    const gate = open.find((one) => one.owner.id === owner);
    const { slateMost } = garden.rules;
    const [slate, look] = await Promise.all([store.gardenSlate(accountId, slateMost), gate && Promise.all([
      store.accountGarden(gate.account), store.accountNumbers(gate.account, GARDEN_KEYS),
      store.gardenSlate(gate.account, slateMost)])]);
    return { own: gates.find((one) => one.account === accountId) ?? null, slate, open, garden: gate && look
      ? { gate, plots: look[0].plots, ...gardenState(garden, look[1]), slate: look[2] } : null };
  };

  // The Journal's Almanac tab (#242), once the account has finished The Under-Gardener: its plants, its garden, the plants
  // for one material, or its friends' gardens once it knows of them. A refused garden change shows its `error` on `from`.
  const showAlmanac = async (c: Context<Env>, error: string | null = null, from: AlmanacPage = "garden") => {
    const { accountId } = me(c);
    const [numbers, plots, characters, all, record, streaks] = await Promise.all([
      store.accountNumbers(accountId, TAB_KEYS), store.accountGarden(accountId), store.accountCharacters(accountId),
      store.webRequests(accountId, REQUESTS_READ), store.accountJournal(accountId), store.accountStreaks(accountId)]);
    if (!gardenOpen(numbers)) return c.redirect("/journal");
    const requests = all.filter((r) => GARDEN_KINDS.includes(r.kind));
    const reload = !error && characters.some((ch) => ch.online) && requests.some(settling) ? PENDING_REFRESH_SECONDS : 0;
    const visits = visitsKnown(numbers);
    const hats = gatheringHats(garden, numbers);
    const shown = error ? from : ALMANAC_PAGES
      .filter((p) => (p !== "friends" || visits) && (p !== "hats" || hats.length))
      .find((p) => p === c.req.query("view")) ?? "plants";
    const body = almanacTab({ page: shown, visitsKnown: visits, hats,
      visit: shown === "friends" ? await visitView(accountId, wholeNumber(c.req.query("garden"))) : null,
      data: garden, ...gardenNow(numbers, plots, characters), given: numbers.get("#GardenGiven")?.[0] ?? 0,
      misses: numbers.get("#CrossTries") ?? [], giantChance: giantChance(garden, numbers),
      characters, requests, error, plant: wholeNumber(c.req.query("plant")), item: wholeNumber(c.req.query("item")),
      now: now() }, database);
    return page(c, "Journal", journalFrame(journal, database, record, streaks, { tab: "almanac", open: openTabs(numbers) }, now(),
      body), error ? 400 : 200, reload);
  };

  // The Journal's World Root tab, once the account has finished Which Way Is Down.
  const showRoot = async (c: Context<Env>) => {
    const { accountId } = me(c);
    const [numbers, characters, record, streaks] = await Promise.all([store.accountNumbers(accountId, TAB_KEYS),
      store.accountCharacters(accountId), store.accountJournal(accountId), store.accountStreaks(accountId)]);
    const best = await Promise.all(characters.map(async ({ charId }) =>
      (await store.characterArrays(accountId, charId, ["RootBest"])).get("RootBest") ?? []));
    return page(c, "Journal", journalFrame(journal, database, record, streaks, { tab: "root", open: openTabs(numbers) },
      now(), rootTab(root, rootRecord(numbers), rootDepths(characters, best))));
  };

  // The Journal's Proving Hall tab, once the account has finished Roll Call.
  const showHall = async (c: Context<Env>) => {
    const { accountId } = me(c);
    const [numbers, characters, record, streaks] = await Promise.all([store.accountNumbers(accountId, TAB_KEYS),
      store.accountCharacters(accountId), store.accountJournal(accountId), store.accountStreaks(accountId)]);
    const best = await Promise.all(characters.map(async ({ charId }) =>
      (await store.characterArrays(accountId, charId, ["HallBest"])).get("HallBest")?.[0] ?? 0));
    return page(c, "Journal", journalFrame(journal, database, record, streaks, { tab: "hall", open: openTabs(numbers) },
      now(), hallTab(hall, hallRecord(hall, numbers), hallBests(characters, best))));
  };

  // The Journal's Rifts tab (#299), once the account has finished Something in Mind. A refused favorite or "Go there"
  // shows its `error` on the search it came from (`query`).
  const showRifts = async (c: Context<Env>, error: string | null = null, query = (c.req.query("q") ?? "").trim()) => {
    const { accountId } = me(c);
    const [numbers, characters, record, streaks, favorites, all, featured] = await Promise.all([
      store.accountNumbers(accountId, TAB_KEYS), store.accountCharacters(accountId), store.accountJournal(accountId),
      store.accountStreaks(accountId), store.riftFavorites(accountId), store.webRequests(accountId, REQUESTS_READ),
      featuredRifts()]);
    const online = characters.find((ch) => ch.online) ?? null;
    const request = online && all.find((r) => r.kind === "RiftGo" && r.charId === online.charId);
    const last = request && now() - request.createdAt.getTime() / 1000 < RIFT_GO_SECONDS ? request : null;
    // Whom the maps are for: the character that's in the game, or the highest one
    const who = online ?? characters.toSorted((a, b) => b.baseLevel - a.baseLevel)[0];
    const reach = riftReach(who ? await store.characterArrays(accountId, who.charId, [REACH_KEY]) : new Map());
    const reload = !error && last && settling(last) ? PENDING_REFRESH_SECONDS : 0;
    return page(c, "Journal", journalFrame(journal, database, record, streaks, { tab: "rifts", open: openTabs(numbers) },
      now(), riftsTab(rifts, database, { query, reach, featured, online, last, error, all: c.req.query("all") === "1",
        found: riftSearch(rifts, database, query, { level: who?.baseLevel ?? 1, reach, featured }, now() * 1000),
        favorites: favorites.filter((map) => map in rifts.maps) })),
      error ? 400 : 200, reload);
  };

  // The Rifts tab's page with the Rift Collections (#331), opened at the ?set= asked for.
  const showCollections = async (c: Context<Env>) => {
    const { accountId } = me(c);
    const [numbers, record, streaks] = await Promise.all([store.accountNumbers(accountId, [...TAB_KEYS, "#AlbC"]),
      store.accountJournal(accountId), store.accountStreaks(accountId)]);
    const held = albumCards(bonuses.album, numbers.get("#AlbC") ?? [], events.cardRanges);
    return page(c, "Journal", journalFrame(journal, database, record, streaks, { tab: "rifts", open: openTabs(numbers) },
      now(), collectionsPage(rifts, database, bonuses.album, held, c.req.query("set") ?? "")));
  };

  // A button on a map of the Rifts tab: it marks a favorite or takes the mark off, or sends the character that's in the
  // game there.
  app.post("/journal/rifts/:do{favorite|go}", async (c) => {
    const { accountId } = me(c);
    const form = await c.req.parseBody();
    const map = String(form.map), query = String(form.q ?? "").trim();
    if (!riftsOpen(await store.accountNumbers(accountId, TAB_KEYS)) || !Object.hasOwn(rifts.maps, map)) return notFound(c);
    if (c.req.param("do") === "favorite") {
      if (form.on && (await store.riftFavorites(accountId)).length >= rifts.favorites) {
        return showRifts(c, `You have ${rifts.favorites} favorites, the most you can keep. Take one off first.`, query);
      }
      await store.setRiftFavorite(accountId, map, !!form.on);
      return c.redirect(riftsHref(query));
    }
    const online = (await store.accountCharacters(accountId)).find((ch) => ch.online);
    if (!online) return showRifts(c, "None of your characters is in the game.", query);
    await store.cancelWebRequests(accountId, online.charId, null, ["RiftGo"]);
    await store.addWebRequest(accountId, online.charId, "RiftGo", `${map} ${Math.floor(now())}`);
    return c.redirect(riftsHref(query));
  });

  app.get("/journal", (c) => showJournal(c));

  // A button on the garden page: the game plants, waters, picks, lets a plant rest or changes the Wheelbarrow's work, or
  // on the visiting page: it plants in a friend's guest pot, empties the account's own or changes who may visit, or on the
  // gathering page: it changes what a hat looks for.
  app.post("/journal/garden", async (c) => {
    const { accountId } = me(c);
    const [form, numbers, saved, characters, all] = await Promise.all([c.req.parseBody(),
      store.accountNumbers(accountId, GARDEN_KEYS), store.accountGarden(accountId), store.accountCharacters(accountId),
      store.webRequests(accountId, REQUESTS_READ)]);
    if (!gardenOpen(numbers)) return notFound(c);
    const { record, points, bench } = gardenNow(numbers, saved, characters);
    const lots = compostLots(garden, points);
    const from = ["pot", "empty", "door"].includes(String(form.do)) ? "friends" : form.do === "track" ? "hats" : "garden";
    const hats = gatheringHats(garden, numbers);
    if (from === "friends" && !visitsKnown(numbers) || from === "hats" && !hats.length) return notFound(c);
    const request = from === "hats" ? trackRequest(hats, form)
      : from === "garden" ? gardenRequest(garden, record, bench, lots, form, now())
      : visitRequest(garden, record, (await store.gardenGates(accountId)).filter((gate) => gate.account !== accountId),
        lots, form, now());
    if (typeof request === "string") return showAlmanac(c, request, from);
    const pending = all.filter((r) => r.kind === "Garden" && r.state === "pending");
    if (pending.length >= MAX_PENDING) {
      return showAlmanac(c, `You have ${pending.length} garden changes waiting for the game. Take some back, or try `
        + "again once they're applied.", from);
    }
    if (!pending.some((r) => r.arg === request.arg)) await store.addWebRequest(accountId, 0, request.kind, request.arg);
    return c.redirect(`/journal?tab=almanac&view=${from}#requests`);
  });

  // Takes back a waiting garden change. While a character is online, the game applies them within seconds.
  app.post("/journal/garden/cancel", async (c) => {
    const { accountId } = me(c);
    const id = wholeNumber((await c.req.parseBody()).request);
    if ((await store.accountCharacters(accountId)).some((ch) => ch.online)) {
      return showAlmanac(c, "One of your characters is online, so the game is already applying your garden changes and "
        + "they can't be taken back.");
    }
    if (id === null || !await store.cancelWebRequests(accountId, 0, id, GARDEN_KINDS)) {
      return showAlmanac(c, "That change isn't waiting anymore. Reload the page to see where it stands.");
    }
    return c.redirect("/journal?tab=almanac&view=garden#requests");
  });

  // Pins a monster to the Bestiary's front page, up to PIN_LIMIT, or unpins it (#163), then goes back to the Journal
  // page in `back`.
  app.post("/journal/pin", async (c) => {
    const { accountId } = me(c);
    const form = await c.req.parseBody();
    const back = typeof form.back === "string" && /^\/journal\?[\w&=%.~!*'()-]*$/.test(form.back) ? form.back
      : "/journal?tab=bestiary";
    const monster = journal.bestiary.monsters.find((m) => String(m.id) === form.monster)?.id;
    if (monster === undefined) return notFound(c);
    const pin = form.pin === "1";
    if (!pin || (await listedPins(accountId)).length < PIN_LIMIT) {
      await store.setBestiaryPin(accountId, monster, pin);
    }
    return c.redirect(`${back}#monster`);
  });

  // The binder's panel for one album card (#137), for the page's script.
  app.get("/journal/album/card/:card", async (c) => {
    const card = albumCardId(bonuses.album, c.req.param("card"));
    if (card === null) return notFound(c);
    return c.html(binderPanel(await loadAlbum(me(c).accountId, null), database, card));
  });

  // An Album tab button: the game registers, ranks up, trades or salvages with the cards in the account's Kafra
  // storage and lockers. A button in the binder's panel names its card in `back`, so the page comes back to it (#137).
  app.post("/journal/album", async (c) => {
    const { accountId } = me(c);
    const form = await c.req.parseBody();
    const back = albumCardId(bonuses.album, form.back);
    const request = albumRequest(bonuses.album, copies, form);
    if (!request) return showJournal(c, "That album request isn't valid. Reload the page and try again.", back);
    const pending = (await store.webRequests(accountId, REQUESTS_READ))
      .filter((r) => ALBUM_KINDS.includes(r.kind) && r.state === "pending").length;
    if (pending >= MAX_PENDING) {
      return showJournal(c, `You have ${pending} album requests waiting for the game. Take some back, or try again `
        + "once they're applied.", back);
    }
    await store.addWebRequest(accountId, 0, request.kind, request.arg);
    return c.redirect(back === null ? "/journal?tab=album#album" : `/journal?tab=album&card=${back}#binder`);
  });

  // Takes back a waiting album request. While a character is online, the game applies them within seconds.
  app.post("/journal/album/cancel", async (c) => {
    const { accountId } = me(c);
    const id = wholeNumber((await c.req.parseBody()).request);
    if ((await store.accountCharacters(accountId)).some((ch) => ch.online)) {
      return showJournal(c, "One of your characters is online, so the game is already applying your album requests "
        + "and they can't be taken back.");
    }
    if (id === null || !await store.cancelWebRequests(accountId, 0, id, ALBUM_KINDS)) {
      return showJournal(c, "That request isn't waiting anymore. Reload the page to see where it stands.");
    }
    return c.redirect("/journal?tab=album#album");
  });

  app.get("/characters", async (c) => {
    const { accountId } = me(c);
    const [characters, acts, ventures, waystones, marks, playMinutes] = await Promise.all([
      store.accountCharacters(accountId), store.accountActs(accountId), store.accountVentures(accountId),
      store.accountWaystones(accountId), store.accountMarks(accountId), store.accountPlayMinutes(accountId)]);
    return page(c, "Characters", charactersPage(characters,
      { acts, ventures, ventureCount: adventures.ventures.length,
        starCount: adventures.ventures.reduce((sum, venture) => sum + venture.stars.length, 0), waystones, marks,
        playMinutes },
      database, looks, skills, now()));
  });

  // The account's loot filters. The game reads them itself, so nothing here waits for it.
  const showLootFilters = async (c: Context<Env>, error: string | null = null) => {
    const { accountId } = me(c);
    const [filters, characters] = await Promise.all([store.lootFilters(accountId), store.accountCharacters(accountId)]);
    return page(c, "Loot filters", lootFiltersPage(filters, characters, error), error ? 400 : 200);
  };

  app.get("/lootfilters", (c) => showLootFilters(c));

  // Makes a filter: one that picks everything up, or a copy of the filter `from` names.
  app.post("/lootfilters", async (c) => {
    const { accountId } = me(c);
    const form = await c.req.parseBody();
    const filters = await store.lootFilters(accountId);
    if (filters.length >= MAX_LOOT_FILTERS) {
      return showLootFilters(c, `You can have ${MAX_LOOT_FILTERS} filters at most.`);
    }
    const named = lootFilterName(form.name, filters);
    if (typeof named === "string") return showLootFilters(c, named);
    const from = filters.find((filter) => filter.id === Number(form.from));
    return c.redirect(`/lootfilters/${await store.addLootFilter(accountId, named.name, from?.settings ?? "")}`);
  });

  // Has characters use filters: every one on the Loot filters page, or one from its own page, which `back` names.
  app.post("/lootfilters/use", async (c) => {
    const form = await c.req.parseBody();
    const uses = Object.entries(form).flatMap(([field, value]): [number, number][] => {
      const charId = /^filter-(\d+)$/.exec(field)?.[1];
      return charId ? [[Number(charId), Number(value)]] : [];
    });
    await store.useLootFilters(me(c).accountId, new Map(uses));
    return c.redirect(wholeNumber(form.back) ? `/characters/${form.back}#lootfilter` : "/lootfilters#characters");
  });

  // What a filter's page searches for, from its address or one of its forms.
  const lootSearch = ({ item, bonus, as }: Record<string, unknown>): LootSearch => ({
    item: typeof item === "string" ? item : "", bonus: typeof bonus === "string" ? bonus : "",
    as: typeof as === "string" && as in ITEM_DO ? Number(as) : undefined });

  // A filter's page. After a change it refused, `form` is that change and `message` says why.
  const showLootFilter = async (c: Context<Env>, refused?: { form: Record<string, unknown>; message: string }) => {
    const { accountId } = me(c);
    const [filters, characters] = await Promise.all([store.lootFilters(accountId), store.accountCharacters(accountId)]);
    const filter = filters.find(({ id }) => id === Number(c.req.param("filter")));
    if (!filter) return notFound(c);
    return page(c, filter.name, lootFilterPage(filter, characters, database, keepGroups, lootItems,
      lootSearch(refused?.form ?? c.req.query()),
      refused ? { form: String(refused.form.do), message: refused.message } : null), refused ? 400 : 200);
  };

  app.get("/lootfilters/:filter", (c) => showLootFilter(c));

  // The forms on a filter's page: its name, making it the default, deleting it, which asks first, and its settings
  // (lootSettingsChange).
  app.post("/lootfilters/:filter", async (c) => {
    const { accountId } = me(c);
    const form = await c.req.parseBody();
    const filters = await store.lootFilters(accountId);
    const filter = filters.find(({ id }) => id === Number(c.req.param("filter")));
    if (!filter) return notFound(c);
    if (form.do === "delete") {
      if (filter.isDefault) {
        return showLootFilter(c, { form, message: "Make another filter the default before you delete this one." });
      }
      if (form.confirm !== "1") {
        return page(c, "Delete a loot filter", lootFilterDeletePage(filter, await store.accountCharacters(accountId),
          filters.find(({ isDefault }) => isDefault)!));
      }
      await store.deleteLootFilter(accountId, filter.id);
      return c.redirect("/lootfilters");
    }
    if (form.do === "default") await store.setDefaultLootFilter(accountId, filter.id);
    else if (form.do === "name") {
      const named = lootFilterName(form.name, filters, filter);
      if (typeof named === "string") return showLootFilter(c, { form, message: named });
      await store.changeLootFilter(accountId, filter.id, named);
    } else {
      const changed = lootSettingsChange(parseLootSettings(filter.settings), keepGroups, lootItems, form);
      if (typeof changed === "string") return showLootFilter(c, { form, message: changed });
      await store.changeLootFilter(accountId, filter.id, { settings: lootSettingsText(changed) });
    }
    // The search stays, for adding another item or bonus it found.
    const { item, bonus, as } = lootSearch(form);
    const search = new URLSearchParams(item ? { item, as: String(as ?? 1) } : bonus ? { bonus } : {});
    const card = ["gear", "items", "keep"].includes(String(form.do)) ? `#${form.do}` : "";
    return c.redirect(`/lootfilters/${filter.id}${search.size ? `?${search}` : ""}${card}`);
  });

  // The account's character the path names, if it has it.
  const pathCharacter = async (c: Context<Env>) => (await store.accountCharacters(me(c).accountId))
    .find((ch) => ch.charId === Number(c.req.param("char")));

  // A character's page, after a refused change with its `error`. An online character's page reloads while a change
  // sent from it waits for the game or has just been applied.
  const showCharacter = async (c: Context<Env>, error: string | null = null) => {
    const { accountId } = me(c);
    const character = await pathCharacter(c);
    if (!character) return notFound(c);
    const { charId } = character;
    const [inventory, cart, learned, all, restock, storage, lockers, numbers, market, lootFilters,
      trained] = await Promise.all([
      store.characterItems(accountId, charId, "inventory"), store.characterItems(accountId, charId, "cart"),
      store.characterSkills(accountId, charId), store.webRequests(accountId, REQUESTS_READ),
      store.restockList(accountId, charId), store.storageItems(accountId), store.accountLockers(accountId),
      store.characterNumbers(accountId, charId, ["RestockBuy", "RunCrate"]),
      store.characterMarket(accountId, charId, SALES_SHOWN), store.lootFilters(accountId),
      store.trainingLog(accountId, charId)]);
    const inLockers = await Promise.all(lockers.map(async ({ id, kinds }) =>
      ({ id, kinds, stored: await store.storageItems(accountId, id) })));
    const sorted = await store.sortPlaces(accountId, inLockers.flatMap(({ stored }) => stored.map((one) => one.itemId)));
    const requests = all.filter((r) => TRAINING_KINDS.includes(r.kind) && r.charId === charId);
    const reload = !error && character.online && requests.some(settling) ? PENDING_REFRESH_SECONDS : 0;
    return page(c, character.name, characterPage(character, inventory, cart, database, skills, learned, looks,
      requests, error, restock, restockSources(database, storage, inLockers, sorted),
      numbers.get("RestockBuy") === 1 ? restockPurchases(database, itemUses, restock) : null,
      lootFilterCard(character, lootFilters),
      { trade: currentCrate(numbers.get("RunCrate") ?? 0, requests), trades: itemUses.trades },
      marketCard(character, database, market.listings, market.sales, now()), trainingCard(trainingTests(trained)),
      c.req.query("skills")),
      error ? 400 : 200, reload);
  };

  app.get("/characters/:char", (c) => showCharacter(c));

  // The build check: the character's power and bonuses against its band's window, benchmarks and caps.
  app.get("/characters/:char/build", async (c) => {
    const character = await pathCharacter(c);
    if (!character) return notFound(c);
    const { accountId } = me(c);
    const [items, learned, numbers, arrays, account] = await Promise.all([
      store.characterItems(accountId, character.charId, "inventory"), store.characterSkills(accountId, character.charId),
      store.characterNumbers(accountId, character.charId, ["JobTrained"]),
      store.characterArrays(accountId, character.charId, ["AccountLayer"]),
      store.accountNumbers(accountId, ["#Mastery", "#UniqueRank"])]);
    const game = Game.load();
    const check = buildCheck(game, { ...character, items, skills: learned, jobTrained: numbers.get("JobTrained") ?? 0,
      mastery: account.get("#Mastery") ?? [], uniqueRanks: account.get("#UniqueRank") ?? [],
      account: savedAccountLayer(arrays.get("AccountLayer")) });
    return page(c, `${character.name}'s build`, buildCheckPage(game, character, check, database.mapNames));
  });

  // Sends a stat, skill or reset change for the character, unless it already has MAX_PENDING waiting.
  const sendTraining = async (c: Context<Env>, character: AccountCharacter, kind: WebRequest["kind"], arg: string) => {
    const { accountId } = me(c);
    const pending = (await store.webRequests(accountId, REQUESTS_READ)).filter((r) => TRAINING_KINDS.includes(r.kind)
      && r.charId === character.charId && r.state === "pending").length;
    if (pending >= MAX_PENDING) {
      return showCharacter(c, `${character.name} has ${pending} changes waiting for the game. Take some back, or try `
        + "again once they're applied.");
    }
    await store.addWebRequest(accountId, character.charId, kind, arg);
    return c.redirect(`/characters/${character.charId}#requests`);
  };

  // A stat's Raise button: the game raises it as the status window does, as far as the points and the cap allow.
  app.post("/characters/:char/stat", async (c) => {
    const character = await pathCharacter(c);
    if (!character) return notFound(c);
    const form = await c.req.parseBody();
    const [stat, amount] = [form.stat, form.amount].map(wholeNumber);
    if (stat === null || stat >= STAT_NAMES.length || amount === null || !STAT_STEPS.includes(amount)) {
      return showCharacter(c, "That stat change isn't valid. Reload the page and try again.");
    }
    return sendTraining(c, character, "StatUp", `${stat},${amount}`);
  });

  // A skill's Raise button: the game raises it as the skill window does.
  app.post("/characters/:char/skill", async (c) => {
    const character = await pathCharacter(c);
    if (!character) return notFound(c);
    const id = wholeNumber((await c.req.parseBody()).skill);
    const learned = await store.characterSkills(me(c).accountId, character.charId);
    const skill = skillTrees(skills, character, learned).trees.flatMap((tree) => tree.skills)
      .find((s) => s.id === id);
    if (!skill?.raisable) return showCharacter(c, "That skill can't be raised now. Reload the page and try again.");
    return sendTraining(c, character, "SkillUp", String(skill.id));
  });

  // A skill in the skill tree: a page that shows the skills learning it to the level asked (the next, at first) raises,
  // then the game raises them, as far as the points it then has allow.
  const learning = async (c: Context<Env>, character: AccountCharacter, skillId: number | null,
    level: number | null) => {
    const learned = await store.characterSkills(me(c).accountId, character.charId);
    const skill = skillTrees(skills, character, learned).trees.flatMap((tree) => tree.skills)
      .find((s) => s.id === skillId);
    const to = level ?? (skill?.level ?? 0) + 1;
    return { learned, skill, to, plan: skillPlan(skills, character, learned, skillId ?? 0, to) };
  };

  app.get("/characters/:char/learn", async (c) => {
    const character = await pathCharacter(c);
    if (!character) return notFound(c);
    const { learned, skill, to, plan } = await learning(c, character, wholeNumber(c.req.query("skill")),
      wholeNumber(c.req.query("level")));
    if ("error" in plan) return showCharacter(c, plan.error);
    return page(c, `Learn ${skill!.name}`, learnConfirmPage(character, skills, learned, skill!, to, plan));
  });

  app.post("/characters/:char/learn", async (c) => {
    const character = await pathCharacter(c);
    if (!character) return notFound(c);
    const form = await c.req.parseBody();
    const { plan } = await learning(c, character, wholeNumber(form.skill), wholeNumber(form.level));
    if (!("steps" in plan)) return showCharacter(c, plan.error);
    return sendTraining(c, character, "SkillPlan", plan.steps.map((step) => `${step.id}:${step.to}`).join(","));
  });

  // A Reset button: first a page that asks, then the game resets as the Job Master does, for the price the page
  // showed.
  app.post("/characters/:char/reset", async (c) => {
    const character = await pathCharacter(c);
    if (!character) return notFound(c);
    const form = await c.req.parseBody();
    const pick = wholeNumber(form.pick);
    if (pick === null || pick < 1 || pick > 3) {
      return showCharacter(c, "That reset isn't valid. Reload the page and try again.");
    }
    const price = resetPrice(skills, character, pick);
    if (character.zeny < price) {
      return showCharacter(c, `That reset costs ${count(price)} zeny, and ${character.name} has `
        + `${count(character.zeny)}.`);
    }
    if (form.confirm !== "1") return page(c, "Reset", resetConfirmPage(skills, character, pick));
    if (wholeNumber(form.price) !== price) {
      return showCharacter(c, `That reset costs ${count(price)} zeny now. Check the price and try again.`);
    }
    return sendTraining(c, character, "Reset", `${pick},${price}`);
  });

  // The Repair button, which repairs what the Artisan would: all the broken gear the character carries.
  app.post("/characters/:char/repair", async (c) => {
    const character = await pathCharacter(c);
    return character ? sendTraining(c, character, "Repair", "") : notFound(c);
  });

  // The Restock card's forms (restockChange), with a page that asks before a copy replaces the list. The game reads
  // the list each time the character restocks.
  app.post("/characters/:char/restock", async (c) => {
    const character = await pathCharacter(c);
    if (!character) return notFound(c);
    const { accountId } = me(c);
    const { charId } = character;
    const form = await c.req.parseBody();
    // RestockBuy is a character variable, which the game keeps in memory while the character is online.
    if (form.do === "buy") return sendTraining(c, character, "RestockBuy", form.buy === "1" ? "1" : "0");
    const [list, inventory] = await Promise.all([store.restockList(accountId, charId),
      store.characterItems(accountId, charId, "inventory")]);
    const changed = restockChange(database, list, inventory, character.name, form);
    if (typeof changed === "string") return showCharacter(c, changed);
    if (form.do === "copy" && (form.confirm !== "1" || form.shown !== restockShown(changed))) {
      return page(c, "Restock", restockCopyPage(character, database, changed, form.confirm === "1"));
    }
    await store.saveRestock(accountId, charId, changed);
    return c.redirect(`/characters/${charId}#restock`);
  });

  // The Materials crate card's form: the trade the character's runs give a crate for, 0 for none.
  app.post("/characters/:char/crate", async (c) => {
    const character = await pathCharacter(c);
    if (!character) return notFound(c);
    const trade = wholeNumber((await c.req.parseBody()).trade);
    if (trade === null || trade > itemUses.trades.length) {
      return showCharacter(c, "That crate isn't valid. Reload the page and try again.");
    }
    await store.cancelWebRequests(me(c).accountId, character.charId, null, ["Crate"]);
    return sendTraining(c, character, "Crate", String(trade));
  });

  // The Market stall card's forms: take a listing back to the clerk, or lower its price. The game claims a listing
  // only while it's on sale at the price its buyer saw, so neither can undo a sale.
  app.post("/characters/:char/market", async (c) => {
    const character = await pathCharacter(c);
    if (!character) return notFound(c);
    const form = await c.req.parseBody();
    const [id, price] = [form.listing, form.price].map(wholeNumber);
    if (id === null) return showCharacter(c, "That listing isn't valid. Reload the page and try again.");
    if (form.do === "back") {
      if (!await store.takeBackListing(me(c).accountId, character.charId, id)) {
        return showCharacter(c, "That listing isn't on sale anymore. Reload the page to see where it stands.");
      }
    } else if (price === null || price < 1) {
      return showCharacter(c, "Prices are whole numbers of zeny, 1 or more.");
    } else if (!await store.lowerListingPrice(me(c).accountId, character.charId, id, price)) {
      return showCharacter(c, "That listing isn't on sale anymore, or the new price isn't below its current one. To "
        + "raise a price, see the Consignment Clerk.");
    }
    return c.redirect(`/characters/${character.charId}#market`);
  });

  app.post("/characters/:char/cancel", async (c) => {
    const character = await pathCharacter(c);
    if (!character) return notFound(c);
    if (character.online) {
      return showCharacter(c, `${character.name} is online, so the game is already applying that change and it `
        + "can't be taken back.");
    }
    const id = wholeNumber((await c.req.parseBody()).request);
    if (id === null || !await store.cancelWebRequests(me(c).accountId, character.charId, id, TRAINING_KINDS)) {
      return showCharacter(c, "That change isn't waiting anymore. Reload the page to see where it stands.");
    }
    return c.redirect(`/characters/${character.charId}#requests`);
  });

  // The act a page asks for, else the one the character is in, else Act 1.
  const chosenAct = (c: Context<Env>, character: AccountCharacter | null) => {
    const inAct = Number(/^a(\d)_/.exec(character?.map ?? "")?.[1] ?? 1);
    return acts.acts.find((a) => a.act === wholeNumber(c.req.query("act")))?.act
      ?? acts.acts.find((a) => a.act === inAct)?.act ?? 1;
  };

  // The quests of an act (chosenAct) or every act, for one of the account's characters (chosenCharacter).
  app.get("/quests", async (c) => {
    const { accountId } = me(c);
    const characters = await store.accountCharacters(accountId);
    const character = chosenCharacter(c, characters);
    const act = c.req.query("act") === "all" ? null : chosenAct(c, character);
    const listed = acts.acts.filter((a) => act === null || a.act === act);
    const counters = listed.flatMap((a) => a.quests.flatMap((quest) => quest.counters.map((n) => n.var)));
    const dailies = listed.flatMap((a) => a.quests.flatMap((quest) => quest.daily ? [{ ...quest, day: quest.daily }] : []));
    const [entries, numbers, board, carried, stored, features] = await Promise.all([
      character ? store.characterQuests(accountId, character.charId) : [],
      character ? store.characterNumbers(accountId, character.charId, [...counters,
        ...dailies.map((quest) => quest.day)]) : new Map<string, number>(),
      character ? store.characterArrays(accountId, character.charId, BOARD_KEYS) : new Map<string, number[]>(),
      character ? store.characterItems(accountId, character.charId, "inventory") : [],
      store.storageItems(accountId), store.accountNumbers(accountId, ["#Features", "#ActsWritten"])]);
    // The bounty boards offer a new bounty on a new day (act1_side.txt, mirage_oasis.txt), so the old one is gone.
    const renewed = new Set(dailies.filter((quest) => numbers.get(quest.day) !== gameDay(now()))
      .map((quest) => quest.id));
    const log = logWithFeatures(listed.flatMap((a) => a.quests), entries, features.get("#Features")?.[0] ?? 0)
      .filter((entry) => entry.state !== 2 || !renewed.has(entry.questId));
    const zone = act === null ? null
      : questZones(listed[0], database).find((z) => z.zone === c.req.query("zone"))?.zone ?? null;
    const show = QUEST_SHOWS.find((s) => character && s.show === c.req.query("show"))?.show ?? "all";
    return page(c, "Quests", questsPage(acts, database, { act, zone, show, query: (c.req.query("q") ?? "").trim()
      .slice(0, 60), walkthroughs: wikiIndex.quests, characters, character, log, numbers, board, carried, stored,
      written: features.get("#ActsWritten")?.[0] ?? 0 }));
  });

  // How far one of the account's characters (chosenCharacter) has come in an act (chosenAct).
  app.get("/acts", async (c) => {
    const { accountId } = me(c);
    const characters = await store.accountCharacters(accountId);
    const character = chosenCharacter(c, characters);
    const act = chosenAct(c, character);
    const allActs = c.req.query("respawns") === "all";
    const spawnMaps = acts.acts.filter((a) => allActs || a.act === act)
      .flatMap((a) => listedRespawns(a.respawns, database).map((r) => r.map));
    const [entries, numbers, progress, respawns, themes] = await Promise.all([
      character ? store.characterQuests(accountId, character.charId) : [],
      store.accountNumbers(accountId, ["#Features", "#A6Pen"]), store.accountActs(accountId),
      store.respawnTimers([...new Set(spawnMaps)]), featuredRifts()]);
    const log = logWithFeatures(acts.acts.flatMap((a) => a.quests), entries, numbers.get("#Features")?.[0] ?? 0);
    const lines = act === PAGE_ACT && numbers.get("#A6Pen")?.[0] ? await store.serverTexts("A6Page") : null;
    return page(c, "Acts", actsPage(acts, database, { act, characters, character, log, progress, allActs, respawns,
      themes, lines }));
  });

  // The calendar events, with one of the account's characters' progress (chosenCharacter) and the account's.
  app.get("/events", async (c) => {
    const { accountId } = me(c);
    const characters = await store.accountCharacters(accountId);
    const character = chosenCharacter(c, characters);
    const [log, carried, stored, accountNumbers, respawns, holdings] = await Promise.all([
      character ? store.characterQuests(accountId, character.charId) : [],
      character ? store.characterItems(accountId, character.charId, "inventory") : [],
      store.storageItems(accountId), store.accountNumbers(accountId, ["#XmasPresent", "#AlbC"]),
      store.respawnTimers(events.events.flatMap((event) => event.respawns.map((r) => r.map))),
      store.itemHoldings(accountId, Object.values(CALENDAR).flatMap((event) => event.ends))]);
    const kept = holdings.filter((holding) => !holding.character).map((holding) => holding.itemId);
    return page(c, "Events", eventsPage(events, database, { characters, character, log, numbers: new Map(), carried,
      stored, accountNumbers, respawns, kept }, now()));
  });

  // Whether the game is applying a request now: one of the account's characters is online, or the request's own
  // character, for a request one character pays for.
  const applyingFor = (characters: AccountCharacter[]) => (r: WebRequest) =>
    characters.some((ch) => ch.online && (!r.charId || ch.charId === r.charId));

  const needed = neededItems(itemUses, builds);

  /** The account's places with everything in them, its lockers, characters, junk list and tags, and its waiting moves
   * with the latest others. */
  const loadStorage = async (accountId: number) => {
    const [lockers, characters, moves, locks, junk, tags, itemTags] = await Promise.all([
      store.accountLockers(accountId), store.accountCharacters(accountId), store.moves(accountId, LATEST_MOVES),
      store.itemLocks(accountId), store.junk(accountId), store.tags(accountId), store.itemTags(accountId)]);
    const places = await accountPlaces(accountId, characters, lockers);
    return { lockers, characters, moves, places, junk, tags, held: heldStacks(crafting, database, places, { locks, junk,
      needed, waiting: moves.filter(({ doneAt }) => !doneAt), tags: itemTags }) };
  };

  // The Storage page as its address asks (storagePick), or for `asked`, or at the tab `tab`. After a refused change it
  // shows the `error` or how much room a move is `short` of; while a change is settling, the page reloads until the game
  // has saved it.
  const showStorage = async (c: Context<Env>, tab?: string, error: string | null = null,
    asked = storagePick((name) => c.req.query(name)), short: NoRoom | null = null) => {
    const { accountId } = me(c);
    const [{ lockers, characters, moves, places: all, held, tags }, sent, marks, saved, { ranks }] = await Promise.all([
      loadStorage(accountId), store.webRequests(accountId, REQUESTS_READ), store.accountMarks(accountId),
      store.savedSearches(accountId), uniqueRanks(accountId)]);
    const isPlace = (id: string) => all.some((place) => place.id === id);
    // A saved search can name a character that's gone, and a place beside itself or none is only in the way.
    const pick = { ...asked, tab: tab ?? asked.tab,
      wearer: characters.some((ch) => ch.charId === asked.wearer) ? asked.wearer : 0 };
    if (!isPlace(pick.beside) || pick.beside === pick.tab || !isPlace(pick.tab)) pick.beside = "";
    if (pick.tab && pick.tab !== "new" && !isPlace(pick.tab)) return notFound(c);
    // So is an empty cart, unless it's asked for or the character can have one.
    const places = all.filter(({ id, kind, used, charId }) => kind !== "cart" || used || id === pick.tab
      || id === pick.beside || characters.some((ch) => ch.charId === charId && ch.pushcart));
    const requests = sent.filter((r) => LOCKER_REQUESTS.includes(r.kind));
    const applying = applyingFor(characters);
    const reload = !error && !short && (requests.some((r) => applying(r) && settling(r))
      || moves.some((move) => isBeingMade(move, characters) || justDone(move.doneAt))) ? PENDING_REFRESH_SECONDS : 0;
    const found = pick.beside ? [pick.tab, pick.beside].flatMap((id) =>
      findStacks(database, held, { ...pick, tab: id }, characters, builds))
      : findStacks(database, held, pick, characters, builds);
    return page(c, "Storage", storagePage({ pick, places, held, found, saved, tags, builds, lockers, marks, characters,
      moves, chosen: chosenCharacter(c, characters), rank: (id) => uniqueRank(crafting, ranks, id), requests, applying,
      error, short, reloadSeconds: reload }, database), error || short ? 400 : 200, reload);
  };

  app.get("/storage", (c) => showStorage(c));

  /** The stacks a form names (as stackName does), with how many of each in `amount-<stack>` or, for a single one,
   * `amount`. Those that are gone or can't move now are left out. */
  const namedStacks = (held: Held[], form: Record<string, unknown>, names: string[]): Picked[] => {
    const byName = new Map(held.map((one) => [stackName(one), one]));
    return names.flatMap((name) => {
      const one = byName.get(name);
      const amount = wholeNumber(form[`amount-${name}`] ?? (names.length === 1 ? form.amount : undefined));
      return one && canMove(one) ? [{ one, amount: Math.min(amount || one.stack.amount, one.stack.amount) }] : [];
    });
  };
  const fieldValues = (field: unknown) => [field ?? []].flat().map(String);
  const isGone = (names: string[], what: string) => `${names.length === 1 ? "That item isn't"
    : "Some of those items aren't"} there anymore or can't be moved right now, so nothing was ${what}. Choose again from `
    + "what's below.";
  const tooManyWait = (moves: ItemMove[]) => (moves.filter(({ doneAt }) => !doneAt).length >= MAX_PENDING
    ? `You have ${MAX_PENDING} moves and sales waiting for the game. Cancel some on the Storage page, or try again once `
      + "they're done." : null);

  // Moves what's ticked (namedStacks' `stack`), or `all` the search in `address` finds that isn't locked, to the place
  // `to`. The game makes it.
  app.post("/storage/move", async (c) => {
    const { accountId } = me(c);
    const form = await c.req.parseBody({ all: true });
    const pick = pickIn(form.address), address = pickAddress(pick, { page: pick.page, item: pick.item });
    const refuse = (error: string | null, short: NoRoom | null = null) => showStorage(c, undefined, error, pick, short);
    const { places, held, moves, characters } = await loadStorage(accountId);
    const target = places.find(({ id }) => id === form.to);
    if (!target) return refuse("Pick a place to move them to.");
    const wait = tooManyWait(moves);
    if (wait) return refuse(wait);
    const names = fieldValues(form.stack);
    // With two places side by side, all of the one that isn't the target.
    const all = pick.beside && target.id === pick.tab ? { ...pick, tab: pick.beside } : pick;
    const picked: Picked[] = form.all
      ? findStacks(database, held, all, characters, builds).filter(({ one }) => canMove(one) && !one.locked
        && one.place.id !== target.id).map(({ one }) => ({ one, amount: one.stack.amount }))
      : namedStacks(held, form, names);
    if (names.length && !form.all && picked.length < names.length) return refuse(isGone(names, "moved"));
    const plan = planMove(database, picked, target, !!form.fitting);
    if (typeof plan === "string") return refuse(plan);
    if (plan.needs > plan.free && !form.fitting) {
      return refuse(null, { target, needs: plan.needs, free: plan.free, address,
        stacks: picked.map(({ one, amount }) => [stackName(one), amount]) });
    }
    if (!plan.moves.length) return refuse(`${target.name} is full.`);
    await store.addMoves(accountId, plan.moves);
    return c.redirect(`${address}#requests`);
  });

  app.get("/storage/moves", async (c) => {
    const { accountId } = me(c);
    const [{ places, characters }, moves] = await Promise.all([loadStorage(accountId),
      store.moves(accountId, PAST_MOVES)]);
    return page(c, "Your moves and sales", movesPage(database, { moves, places, characters }));
  });

  // Asks whether to sell what's ticked, or `all` the search in `address` finds, and shows what it would bring in.
  app.post("/storage/sell", async (c) => {
    const { accountId } = me(c);
    const form = await c.req.parseBody({ all: true }), pick = pickIn(form.address);
    const refuse = (error: string) => showStorage(c, undefined, error, pick);
    const [{ held, characters }, saved] = await Promise.all([loadStorage(accountId), store.sellChoice(accountId)]);
    const choice = saved ?? SELL_CHOICE, names = fieldValues(form.stack);
    const picked = form.all ? findStacks(database, held, pick, characters, builds).filter(({ one }) => canMove(one))
      .map(({ one }) => ({ one, amount: one.stack.amount })) : namedStacks(held, form, names);
    if (!form.all && picked.length < names.length) return refuse(isGone(names, "sold"));
    if (!picked.length) return refuse("First tick the items you want to sell.");
    const plan = planSale(picked, choice.above, !!form.all), { sure, asks, locked, unsold } = plan;
    if (!sure.length && !asks.length && !plan.carded) {
      return refuse(!locked ? "Shops don't buy any of those."
        : unsold ? "Those are locked, or shops don't buy them." : "Those are locked. Unlock them first.");
    }
    const over = Math.max(0, sure.length + asks.length - SALE_MOST);
    plan.sure = sure.slice(0, SALE_MOST);
    plan.asks = asks.slice(0, SALE_MOST - plan.sure.length);
    return page(c, "Sell these?", salePage(database, { plan, choice, over, error: null,
      address: pickAddress(pick, { page: pick.page }) }));
  });

  // Lets an account's requests in one after the other, so a sale sent twice, or a lock on what's in it, finds it waiting.
  const turns = new Map<number, Promise<void>>();
  const inTurn: MiddlewareHandler<Env> = async (c, next) => {
    const { accountId } = me(c), turn = (turns.get(accountId) ?? Promise.resolve()).then(next, next);
    turns.set(accountId, turn);
    await turn;
    if (turns.get(accountId) === turn) turns.delete(accountId);
  };

  // Sells what the page before asked about: every `stack`, and each one that needs a second yes that's in `sure`.
  app.post("/storage/sell/confirm", inTurn, async (c) => {
    const { accountId } = me(c);
    const form = await c.req.parseBody({ all: true }), pick = pickIn(form.address);
    const refuse = (error: string) => showStorage(c, undefined, error, pick);
    const [{ held, moves }, saved] = await Promise.all([loadStorage(accountId), store.sellChoice(accountId)]);
    const choice = { ...saved ?? SELL_CHOICE, bank: form.bank === "1" }, address = pickAddress(pick, { page: pick.page });
    const sure = fieldValues(form.sure), names = [...new Set([...fieldValues(form.stack), ...sure])];
    const picked = namedStacks(held, form, names);
    if (picked.length < names.length) return refuse(isGone(names, "sold"));
    if (!picked.length) return refuse("Nothing was ticked, so nothing was sold.");
    const wait = tooManyWait(moves);
    if (wait) return refuse(wait);
    const plan = planSale(picked, choice.above, false);
    if (plan.locked || plan.unsold || plan.asks.some(({ one }) => !sure.includes(stackName(one)))
      || picked.length > SALE_MOST) {
      return page(c, "Sell these?", salePage(database, { plan, choice, over: 0, address,
        error: "Some of these changed after you opened this page, so nothing was sold yet. Check the list, tick what you "
          + "want again, and confirm." }), 400);
    }
    await store.setSellChoice(accountId, choice);
    if (form.junk) await store.setJunk(accountId, [...new Set(picked.map(({ one }) => one.original))], true);
    await store.addMoves(accountId, salesOf(picked, choice.bank));
    return c.redirect(`${address}#requests`);
  });

  // The junk list, when a sale asks again, and what can be bought back.
  const showSelling = async (c: Context<Env>, error: string | null = null) => {
    const { accountId } = me(c);
    const [{ held, junk, moves, places }, saved, sales] = await Promise.all([loadStorage(accountId),
      store.sellChoice(accountId), store.itemSales(accountId, BUYBACK_HOURS, BUYBACK_SALES)]);
    return page(c, "Selling", sellingPage(database, { junk, held, choice: saved ?? SELL_CHOICE, sales, places, error,
      waiting: moves.filter(({ doneAt }) => !doneAt), now: now() }), error ? 400 : 200);
  };

  app.get("/storage/selling", (c) => showSelling(c));

  // Puts an item on the junk list with `junk`, or takes it off, or puts every valuable on it with `valuables`.
  app.post("/storage/junk", async (c) => {
    const { accountId } = me(c);
    const form = await c.req.parseBody(), item = wholeNumber(form.item);
    if (form.valuables) await store.setJunk(accountId, [...VALUABLES], true);
    else if (item && database.item.has(item)) await store.setJunk(accountId, [item], !!form.junk);
    if (!form.address) return c.redirect("/storage/selling#junk");
    const pick = pickIn(form.address);
    return c.redirect(`${pickAddress(pick, { page: pick.page, item: pick.item })}#item`);
  });

  app.post("/storage/selling/above", async (c) => {
    const { accountId } = me(c);
    const above = wholeNumber(String((await c.req.parseBody()).above ?? "").replaceAll(",", "").trim());
    if (above === null || above > MAX_ZENY) return showSelling(c, "Give a price in zeny, such as 100000.");
    await store.setSellChoice(accountId, { ...await store.sellChoice(accountId) ?? SELL_CHOICE, above });
    return c.redirect("/storage/selling#junk");
  });

  // Buys a sale back, or one of its stacks (`buy` is the sale's number, or <sale>.<line>), to the place `to` or, without
  // one, to where it was.
  app.post("/storage/buyback", async (c) => {
    const { accountId } = me(c);
    const form = await c.req.parseBody(), [id, line] = String(form.buy ?? "").split(".");
    const [{ places, moves }, saved, sales] = await Promise.all([loadStorage(accountId), store.sellChoice(accountId),
      store.itemSales(accountId, BUYBACK_HOURS, BUYBACK_SALES)]);
    const wait = tooManyWait(moves);
    if (wait) return showSelling(c, wait);
    const sale = sales.find((one) => String(one.id) === id), target = places.find((place) => place.id === form.to);
    const lines = sale ? soldLines(sale, moves.filter(({ doneAt }) => !doneAt)).filter((one) => line === undefined
      || String(one.line) === line) : [];
    if (!lines.length || (form.to && !target) || target?.id === String(GARDEN_CHEST)) {
      return showSelling(c, "You can't buy that back anymore, or it's already on its way.");
    }
    const choice = { ...saved ?? SELL_CHOICE, bank: form.bank === "1" };
    await store.setSellChoice(accountId, choice);
    await store.addMoves(accountId, [buyBack(sale!, lines, target ?? null, choice.bank)]);
    return c.redirect("/storage#requests");
  });

  // Takes back a waiting move, unless the game is already making it.
  app.post("/storage/move/cancel", async (c) => {
    const { accountId } = me(c);
    const id = wholeNumber((await c.req.parseBody()).move);
    const [moves, characters] = await Promise.all([store.moves(accountId, 0), store.accountCharacters(accountId)]);
    const move = moves.find((one) => one.id === id);
    if (move && isBeingMade(move, characters)) {
      return showStorage(c, "", isSale(move) ? "The game is already making that sale. You can buy the items back once "
        + "it's done." : isBuyback(move) ? "The game is already making that buyback, so you can't cancel it "
        + "anymore." : "The game is already making that move. You can undo it once it's done.");
    }
    if (!move || !await store.cancelMove(accountId, move.id)) {
      return showStorage(c, "", "That isn't waiting anymore. Reload the page to see how it went.");
    }
    return c.redirect("/storage#requests");
  });

  // Sends what a finished move moved back to where it came from.
  app.post("/storage/move/undo", async (c) => {
    const { accountId } = me(c);
    const id = wholeNumber((await c.req.parseBody()).move), moves = await store.moves(accountId, PAST_MOVES);
    const move = moves.find((one) => one.id === id && one.doneAt), back = move && undoOf(move);
    if (!back || isUndone(move, moves)) {
      return showStorage(c, "", "That move can't be undone, or already has been.");
    }
    await store.addMoves(accountId, [back]);
    return c.redirect("/storage#requests");
  });

  // Locks a stack's item: `copies` is "every" for all of them, "this" for the one copy or "" to unlock it.
  app.post("/storage/lock", inTurn, async (c) => {
    const { accountId } = me(c);
    const form = await c.req.parseBody(), pick = pickIn(form.address);
    const { held, moves } = await loadStorage(accountId), one = held.find((each) => stackName(each) === form.stack);
    if (!one) return showStorage(c, undefined, "That item isn't there anymore.", { ...pick, item: "" });
    const lock = { itemId: one.original, copy: (form.copies || one.locked) === "this" ? copyName(one.stack) : "" };
    const sales = moves.filter((move) => !move.doneAt && isSale(move));
    if (form.copies && held.some(({ original, place, stack }) => lockOf([lock], original, stack)
      && isMoving(sales, place, stack))) {
      return showStorage(c, undefined, "A copy of this item is in a sale that's still waiting. Cancel the sale, or try "
        + "again once it's done.", pick);
    }
    await store.setItemLock(accountId, lock, !!form.copies);
    await resort(accountId, [one.original]);
    return c.redirect(`${pickAddress(pick, { page: pick.page, item: pick.item })}#item`);
  });

  /** Tells Quick Stash what an account's rules, locks and tags come to now, or only those of the `changed` originals. */
  const resort = (accountId: number, changed?: number[]) =>
    saveSortRows(store, crafting, database, builds, accountId, changed);

  // Tags what's ticked with `name`, which makes a tag if there's none of that name: gear just those copies and anything
  // else every copy, or as `copies` says, "this" or "every". With `off`, a tag's ID, it takes that tag off.
  app.post("/storage/tag", inTurn, async (c) => {
    const { accountId } = me(c);
    const form = await c.req.parseBody({ all: true }), pick = pickIn(form.address), names = fieldValues(form.stack);
    const refuse = (error: string) => showStorage(c, undefined, error, pick);
    const { held, tags } = await loadStorage(accountId), picked = held.filter((one) => names.includes(stackName(one)));
    if (!picked.length) return refuse(names.length ? "That item isn't there anymore." : "First tick the items to tag.");
    const off = wholeNumber(form.off), name = tagName(form.name);
    if (off) {
      await store.setItemTag(accountId, off, picked.flatMap(({ original, stack }) =>
        ["", copyName(stack)].map((copy) => ({ itemId: original, copy }))), false);
    } else {
      if (!name) return refuse("Give the tag a name of up to 24 letters.");
      const own = tags.find((tag) => tag.name.toLowerCase() === name.toLowerCase());
      if (!own && tags.length >= TAGS_MOST) {
        return refuse(`You can have up to ${TAGS_MOST} tags. Delete one on the Sorting page to make another.`);
      }
      const isOne = ({ stack }: Held) => (form.copies ? form.copies === "this" : !restockable(database, stack.itemId));
      await store.setItemTag(accountId, own?.id ?? await store.addTag(accountId, name,
        (tags.length + 1) % TAG_COLORS.length), picked.map((one) => ({ itemId: one.original,
        copy: isOne(one) ? copyName(one.stack) : "" })), true);
    }
    await resort(accountId, picked.map(({ original }) => original));
    return c.redirect(`${pickAddress(pick, { page: pick.page, item: pick.item })}${pick.item ? "#item" : ""}`);
  });

  // The account's rules and tags and, with ?preview=, what a sort would move, from the bags too with ?bags=.
  const sortWorld = async (accountId: number) => {
    const [all, rules] = await Promise.all([loadStorage(accountId), store.sortRules(accountId)]);
    return { ...all, rules, db: database, ruleOf: ruleFinder(database, builds, rules),
      textOf: ({ address }: SortRule) => ruleText(address, all.tags, builds) };
  };
  const sortPlan = async (accountId: number, world: Awaited<ReturnType<typeof sortWorld>>, bags: boolean) =>
    planSort(world, new Map(bags ? await Promise.all(world.characters.map(async ({ charId }) =>
      [charId, await store.restockList(accountId, charId)] as const)) : []));
  const showSorting = async (c: Context<Env>, error: string | null = null, preview = false, bags = false) => {
    const { accountId } = me(c), world = await sortWorld(accountId), { rules, tags, held, places, ruleOf } = world;
    const plan = preview ? await sortPlan(accountId, world, bags) : null;
    const first = held.map(ruleOf);
    return page(c, "Sorting", sortingPage(database, { rules, tags, builds, held, places, bags, error,
      covered: rules.map((rule) => first.filter((one) => one === rule).length),
      preview: plan && { plan, id: planId(plan) } }), error ? 400 : 200);
  };

  app.get("/storage/sorting", (c) => showSorting(c, null, !!c.req.query("preview"), !!c.req.query("bags")));

  const showCleanup = async (c: Context<Env>, error: string | null = null) => {
    const world = await sortWorld(me(c).accountId), { held, places, lockers, characters } = world;
    const plan = planGather(world);
    return page(c, "Clean up", cleanupPage(database, { held, places, lockers, gather: { plan, id: planId(plan) },
      chosen: chosenCharacter(c, characters), error }), error ? 400 : 200);
  };

  app.get("/storage/cleanup", (c) => showCleanup(c));

  // Makes the moves a preview showed, which its `plan` names: `what` is "sort", with `bags` from the bags too, or
  // "gather".
  app.post("/storage/sorting/go", inTurn, async (c) => {
    const { accountId } = me(c), form = await c.req.parseBody(), isSort = form.what === "sort", bags = !!form.bags;
    const world = await sortWorld(accountId), wait = tooManyWait(world.moves);
    const refuse = (error: string) => (isSort ? showSorting(c, error, true, bags) : showCleanup(c, error));
    if (wait) return refuse(wait);
    const plan = isSort ? await sortPlan(accountId, world, bags) : planGather(world);
    if (planId(plan) !== form.plan) {
      return refuse("Your items or rules have changed since, so nothing was moved. Here's what would move now.");
    }
    if (plan.goes.length) await store.addMoves(accountId, sortMoves(plan));
    return c.redirect("/storage#requests");
  });

  // Makes a rule of the search in `address`, which comes last, or gives the rule it is already another place.
  app.post("/storage/rule", inTurn, async (c) => {
    const { accountId } = me(c), form = await c.req.parseBody(), pick = pickIn(form.address);
    const [rules, lockers] = await Promise.all([store.sortRules(accountId), store.accountLockers(accountId)]);
    const address = ruleAddress(pick), place = rulePlace(form.to, lockers);
    if (!canRule(pick) || place === null) return showStorage(c, undefined, "Pick where these belong.", pick);
    if (address.length > 500) return showStorage(c, undefined, "That search is too long for a rule.", pick);
    const isNew = !rules.some((rule) => rule.address === address);
    if (isNew && rules.length >= RULES_MOST) {
      return showSorting(c, `You can have up to ${RULES_MOST} rules. Delete one to make another.`);
    }
    await store.setSortRules(accountId, isNew ? [...rules, { address, place }]
      : rules.map((rule) => (rule.address === address ? { address, place } : rule)));
    await resort(accountId);
    return c.redirect("/storage/sorting#rules");
  });

  /** The place a form wants for a rule: Kafra storage or one of the account's lockers, or null for any other. */
  const rulePlace = (to: unknown, lockers: Locker[]) => {
    const place = wholeNumber(to);
    return place === 0 || (place !== GARDEN_CHEST && lockers.some(({ id }) => id === place)) ? place : null;
  };

  // Changes a rule, which its address names: `do` is "up", "down", "delete" or "place", which gives it the place `to`.
  app.post("/storage/rules", inTurn, async (c) => {
    const { accountId } = me(c), form = await c.req.parseBody();
    const [rules, lockers] = await Promise.all([store.sortRules(accountId), store.accountLockers(accountId)]);
    const at = rules.findIndex(({ address }) => address === form.rule), place = rulePlace(form.to, lockers);
    if (at < 0) return showSorting(c, "That rule is already gone. Your current rules are below.");
    const [rule] = rules.splice(at, 1);
    if (form.do === "place") {
      if (place === null) return showSorting(c, "Pick where these belong.");
      rules.splice(at, 0, { ...rule, place });
    } else if (form.do !== "delete") rules.splice(Math.max(0, form.do === "up" ? at - 1 : at + 1), 0, rule);
    await store.setSortRules(accountId, rules);
    await resort(accountId);
    return c.redirect("/storage/sorting#rules");
  });

  // Renames and recolors a tag, or deletes it along with the rules for it.
  app.post("/storage/tags", inTurn, async (c) => {
    const { accountId } = me(c), form = await c.req.parseBody();
    const tags = await store.tags(accountId), tag = tags.find(({ id }) => id === wholeNumber(form.tag));
    if (!tag) return showSorting(c, "That tag is already gone. Your current tags are below.");
    if (form.do === "delete") {
      const rules = await store.sortRules(accountId);
      await store.setSortRules(accountId, rules.filter(({ address }) => pickIn(address).tag !== tag.id));
      await store.deleteTag(accountId, tag.id);
      await resort(accountId);
      return c.redirect("/storage/sorting#tags");
    }
    const name = tagName(form.name), color = wholeNumber(form.color) ?? tag.color;
    if (!name || color >= TAG_COLORS.length) return showSorting(c, "Give the tag a name of up to 24 letters.");
    if (tags.some((one) => one.id !== tag.id && one.name.toLowerCase() === name.toLowerCase())) {
      return showSorting(c, `You already have a tag named ${name}.`);
    }
    await store.changeTag(accountId, { id: tag.id, name, color });
    return c.redirect("/storage/sorting#tags");
  });

  // Saves a search on the Storage page under a name, in place of the one that had it.
  app.post("/storage/saved", async (c) => {
    const { accountId } = me(c);
    const { name, address } = await c.req.parseBody();
    const label = String(name ?? "").trim();
    if (!label || label.length > 40) return showStorage(c, "", "Give the search a name of up to 40 letters.");
    const to = pickAddress(pickIn(address));
    if (to.length > 500) return showStorage(c, "", "That search is too long to save.");
    const saved = await store.savedSearches(accountId);
    if (saved.length >= SAVED_MOST && !saved.some((one) => one.name === label)) {
      return showStorage(c, "", `You can save up to ${SAVED_MOST} searches. Delete one to save another.`);
    }
    await store.saveSearch(accountId, label, to);
    return c.redirect(to);
  });

  app.post("/storage/saved/delete", async (c) => {
    await store.deleteSearch(me(c).accountId, String((await c.req.parseBody()).name ?? ""));
    return c.redirect("/storage");
  });

  // The Buy button: the game takes the Marks and unlocks the account's next locker.
  app.post("/storage/buy", async (c) => {
    const { accountId } = me(c);
    const id = wholeNumber((await c.req.parseBody()).locker);
    const [lockers, requests, marks] = await Promise.all([store.accountLockers(accountId),
      store.webRequests(accountId, REQUESTS_READ), store.accountMarks(accountId)]);
    if (id === null || id !== nextLocker(lockers)) {
      return showStorage(c, "new", "You have that locker already. Reload the page to see your lockers.");
    }
    if (requests.some((r) => r.kind === "LockerBuy" && r.state === "pending")) {
      return showStorage(c, "new", "Your new locker is already waiting for the game.");
    }
    if (marks < LOCKER_MARKS) {
      return showStorage(c, "new", `A locker costs ${LOCKER_MARKS} Marks, and you have ${marks.toLocaleString("en-US")}.`);
    }
    await store.addWebRequest(accountId, 0, "LockerBuy", String(id));
    return c.redirect("/storage?tab=new#requests");
  });

  // A form on a locker's tab (lockerRequest): rename it, set what Quick Stash puts in it, or add slots.
  app.post("/storage/locker", async (c) => {
    const { accountId } = me(c);
    const form = await c.req.parseBody();
    const [lockers, all, characters] = await Promise.all([store.accountLockers(accountId),
      store.webRequests(accountId, REQUESTS_READ), store.accountCharacters(accountId)]);
    const locker = lockers.find((one) => one.id === wholeNumber(form.locker) && one.id !== GARDEN_CHEST);
    if (!locker) return showStorage(c, "", "You haven't bought that locker. Reload the page and try again.");
    const pending = all.filter((r) => LOCKER_REQUESTS.includes(r.kind) && r.state === "pending");
    if (pending.length >= MAX_PENDING) {
      return showStorage(c, String(locker.id), `You have ${pending.length} locker changes waiting for the game. `
        + "Take some back, or try again once they're applied.");
    }
    const request = lockerRequest(locker, form, characters, pending);
    if (typeof request === "string") return showStorage(c, String(locker.id), request);
    await store.addWebRequest(accountId, request.charId, request.kind, request.arg);
    return c.redirect(`/storage?tab=${locker.id}#requests`);
  });

  // Takes back a waiting locker change, unless the game is already applying it.
  app.post("/storage/cancel", async (c) => {
    const { accountId } = me(c);
    const id = wholeNumber((await c.req.parseBody()).request);
    const [all, characters] = await Promise.all([store.webRequests(accountId, REQUESTS_READ),
      store.accountCharacters(accountId)]);
    const request = all.find((r) => r.id === id && LOCKER_REQUESTS.includes(r.kind) && r.state === "pending");
    if (request && applyingFor(characters)(request)) {
      return showStorage(c, "", "The game is already applying that change, so it can't be taken back.");
    }
    if (!request || !await store.cancelWebRequests(accountId, request.charId, request.id, LOCKER_REQUESTS)) {
      return showStorage(c, "", "That change isn't waiting anymore. Reload the page to see where it stands.");
    }
    return c.redirect("/storage#requests");
  });

  // The Paragon board's buttons: the page's script sends X-Fetch and gets 204, or the refusal as text; a plain form
  // post gets the page back.
  const refuseParagon = (c: Context<Env>, error: string) =>
    c.req.header("X-Fetch") ? c.text(error, 400) : showParagon(c, error);
  const paragonDone = (c: Context<Env>, charId: number) =>
    c.req.header("X-Fetch") ? c.body(null, 204) : c.redirect(`/ascendancy#c${charId}`);

  // A button on a character's board: the request goes to the game, which checks it again and applies it.
  const sendParagon = async (c: Context<Env>, kind: WebRequest["kind"],
    arg: (form: Record<string, unknown>) => string | null, invalid: string) => {
    const { accountId } = me(c);
    const charId = Number(c.req.param("char"));
    const character = (await store.accountParagon(accountId)).find((ch) => ch.charId === charId);
    if (!character) return notFound(c);
    const value = arg(await c.req.parseBody());
    if (value === null) return refuseParagon(c, invalid);
    const pending = (await store.webRequests(accountId, REQUESTS_READ))
      .filter((r) => r.charId === charId && PARAGON_KINDS.includes(r.kind) && r.state === "pending").length;
    if (pending >= MAX_PENDING) {
      return refuseParagon(c, `${character.name} has ${pending} changes waiting for the game. Take some back, or try `
        + "again once they're applied.");
    }
    await store.addWebRequest(accountId, charId, kind, value);
    return paragonDone(c, charId);
  };

  app.post("/ascendancy/:char/spend", (c) => sendParagon(c, "ParagonSpend", (form) => {
    const node = wholeNumber(form.node);
    const points = wholeNumber(form.points);
    return node === null || points === null || node >= paragon.nodes.length || points < 1
      || points > paragon.nodes[node].max ? null : `${node},${points}`;
  }, "That isn't a node on the board."));

  app.post("/ascendancy/:char/key", (c) => sendParagon(c, "ParagonKey", (form) => {
    const key = wholeNumber(form.key);
    const take = wholeNumber(form.take);
    return key === null || take === null || key >= paragon.keystones.length || take > 1 ? null : `${key},${take}`;
  }, "That isn't a keystone."));

  app.post("/ascendancy/:char/reset", (c) => sendParagon(c, "ParagonReset", (form) => {
    const cost = wholeNumber(form.cost);
    return cost === null ? null : String(cost);
  }, "That reset isn't valid. Reload the page and try again."));

  // Takes back an offline character's waiting request, or all of them when the form names none. An online character's
  // are applied within seconds, so there's nothing left to take back.
  app.post("/ascendancy/:char/cancel", async (c) => {
    const { accountId } = me(c);
    const charId = Number(c.req.param("char"));
    const character = (await store.accountParagon(accountId)).find((ch) => ch.charId === charId);
    if (!character) return notFound(c);
    if (character.online) {
      return refuseParagon(c,
        `${character.name} is online now, so the game is already applying these changes and they can't be taken back.`);
    }
    const field = (await c.req.parseBody()).request;
    const id = field === undefined ? null : wholeNumber(field);
    if ((field !== undefined && id === null) || !await store.cancelWebRequests(accountId, charId, id, PARAGON_KINDS)) {
      return refuseParagon(c, "That change isn't waiting anymore. Reload the page to see where it stands.");
    }
    return paragonDone(c, charId);
  });

  // The Atlas tree, after a refused change with its `error`. While a character is online and a change is
  // settling, the page reloads until the game has saved it.
  const loadAtlasView = async (accountId: number) => {
    const [numbers, record, marks, all, characters] = await Promise.all([
      store.accountNumbers(accountId, atlasKeys(atlas)), store.accountJournal(accountId), store.accountMarks(accountId),
      store.webRequests(accountId, REQUESTS_READ), store.accountCharacters(accountId)]);
    const requests = all.filter((r) => ATLAS_KINDS.includes(r.kind));
    return { progress: atlasProgress(atlas, journal.stars, numbers, record), marks, requests,
      settling: requests.filter(settling), online: characters.some((ch) => ch.online) };
  };
  const showAtlas = async (c: Context<Env>, error: string | null = null) => {
    const view = await loadAtlasView(me(c).accountId);
    const reload = !error && view.online && view.settling.length ? PENDING_REFRESH_SECONDS : 0;
    return page(c, "Atlas tree", atlasPage(atlas, view, reload, error), error ? 400 : 200, reload);
  };

  app.get("/atlas", (c) => showAtlas(c));

  // A Take or Give back button: the change goes to the game, which checks it again and applies it.
  app.post("/atlas/change", async (c) => {
    const { accountId } = me(c);
    const form = await c.req.parseBody();
    const node = wholeNumber(form.node);
    const { progress, requests, settling: changing, marks } = await loadAtlasView(accountId);
    if (node === null || node >= atlas.nodes.length
      || atlasOffer(atlas, progress, treeAfter(progress.tree, changing), marks, node) !== form.kind) {
      return showAtlas(c, "The tree has changed since you opened the page. Check it and try again.");
    }
    const pending = requests.filter((r) => r.state === "pending").length;
    if (pending >= MAX_PENDING) {
      return showAtlas(c, `You have ${pending} changes waiting for the game. Take some back, or try again once they're `
        + "applied.");
    }
    await store.addWebRequest(accountId, 0, form.kind as WebRequest["kind"], String(node));
    return c.redirect("/atlas");
  });

  // Takes back a waiting change. While a character is online, the game applies them within seconds.
  app.post("/atlas/cancel", async (c) => {
    const { accountId } = me(c);
    const id = wholeNumber((await c.req.parseBody()).request);
    if ((await store.accountCharacters(accountId)).some((ch) => ch.online)) {
      return showAtlas(c, "One of your characters is online, so the game is already applying your changes and they "
        + "can't be taken back.");
    }
    if (id === null || !await store.cancelWebRequests(accountId, 0, id, ATLAS_KINDS)) {
      return showAtlas(c, "That change isn't waiting anymore. Reload the page to see where it stands.");
    }
    return c.redirect("/atlas");
  });

  // Your Page: the account's fourth-class characters and what their pages say, or null before its first page.
  const loadYourPages = async (accountId: number) => {
    const [numbers, all, characters] = await Promise.all([store.accountNumbers(accountId, ["#Features", "#HallFav"]),
      store.webRequests(accountId, REQUESTS_READ), store.accountCharacters(accountId)]);
    if (!yourPageOpen(numbers)) return null;
    const pages = await Promise.all(characters.filter((ch) => firstKeystone(yourPage, ch.classId)).map(async (character) => {
      const [quests, own] = await Promise.all([store.characterQuests(accountId, character.charId),
        store.characterNumbers(accountId, character.charId, ["PageKey", "PageRunes"])]);
      const requests = all.filter((r) => YOUR_PAGE_KINDS.includes(r.kind) && r.charId === character.charId);
      const written = quests.some((q) => q.questId === YOUR_PAGE_QUEST && q.state === 2);
      return { character, page: written ? { key: own.get("PageKey") ?? 0, runes: own.get("PageRunes") ?? 0 } : null, requests,
        settling: requests.filter(settling) };
    }));
    return { pages, favors: numbers.get("#HallFav")?.[0] ?? 0 };
  };

  // The page, after a refused change with its `error`. While an online character's change is settling, it reloads until the
  // game has saved it.
  const showYourPages = async (c: Context<Env>, error: string | null = null) => {
    const view = await loadYourPages(me(c).accountId);
    if (!view) return c.redirect("/ascendancy");
    const reload = !error && view.pages.some(({ character, settling }) => character.online && settling.length)
      ? PENDING_REFRESH_SECONDS : 0;
    return page(c, "Your Page", yourPagePage(yourPage, view.pages, view.favors, reload, error), error ? 400 : 200, reload);
  };

  app.get("/your-page", (c) => showYourPages(c));

  // A Write or Rub out button: the change goes to the game, which checks it again and applies it. `arg` works out what
  // the request asks for, or null when the page can't say that.
  const changePage = async (c: Context<Env>, kind: "PageKey" | "PageRune",
    arg: (form: Record<string, unknown>, at: { first: number; runes: number; favors: number }) => string | null) => {
    const { accountId } = me(c);
    const view = await loadYourPages(accountId);
    const charId = Number(c.req.param("char"));
    const own = view?.pages.find(({ character }) => character.charId === charId);
    if (!view || !own?.page) return notFound(c);
    const value = arg(await c.req.parseBody(), { first: firstKeystone(yourPage, own.character.classId)!,
      runes: pageAfter(own.page, own.settling).runes, favors: view.favors });
    if (value === null) return showYourPages(c, "The page has changed since you opened it. Check it and try again.");
    const pending = own.requests.filter((r) => r.state === "pending").length;
    if (pending >= MAX_PENDING) {
      return showYourPages(c, `${own.character.name} has ${pending} changes waiting for the game. Take some back, or try `
        + "again once they're applied.");
    }
    await store.addWebRequest(accountId, charId, kind, value);
    return c.redirect(`/your-page#c${charId}`);
  };

  app.post("/your-page/:char/key", (c) => changePage(c, "PageKey", (form, { first }) => {
    const key = wholeNumber(form.key);
    return key === first || key === first + 1 ? String(key) : null;
  }));

  app.post("/your-page/:char/rune", (c) => changePage(c, "PageRune", (form, { runes, favors }) => {
    const rune = wholeNumber(form.rune);
    const take = wholeNumber(form.take);
    if (rune === null || rune >= yourPage.runes.length || (take !== 0 && take !== 1)) return null;
    return take && (!runeOpen(yourPage.runes[rune], favors) || bitCount(runes | 1 << rune) > yourPage.most)
      ? null : `${rune},${take}`;
  }));

  // Takes back an offline character's waiting change. The game applies an online one's within seconds.
  app.post("/your-page/:char/cancel", async (c) => {
    const { accountId } = me(c);
    const character = await pathCharacter(c);
    if (!character) return notFound(c);
    if (character.online) {
      return showYourPages(c, `${character.name} is online now, so the game is already applying these changes and they can't `
        + "be taken back.");
    }
    const id = wholeNumber((await c.req.parseBody()).request);
    if (id === null || !await store.cancelWebRequests(accountId, character.charId, id, YOUR_PAGE_KINDS)) {
      return showYourPages(c, "That change isn't waiting anymore. Reload the page to see where it stands.");
    }
    return c.redirect(`/your-page#c${character.charId}`);
  });

  // Sends a crafting request for the character, or one for each of several args, unless the account already has
  // MAX_PENDING waiting, and goes back to the workbench's item and job or the tab it came from (`back`).
  const sendCrafting = async (c: Context<Env>, accountId: number, charId: number, kind: WebRequest["kind"],
    args: string | string[], back: Partial<BenchView>) => {
    const pending = (await store.webRequests(accountId, REQUESTS_READ))
      .filter((r) => isCrafting(r.kind) && r.state === "pending").length;
    if (pending >= MAX_PENDING) {
      return showCrafting(c, charId, `You have ${pending} crafting requests waiting for the game. Take some back, or `
        + "try again once they're applied.", back);
    }
    for (const arg of [args].flat()) await store.addWebRequest(accountId, charId, kind, arg);
    const query = Object.entries(back).flatMap(([name, value]) => (value === null ? [] : [`&${name}=${value}`]))
      .join("");
    return c.redirect(`/crafting?char=${charId}${query}#requests`);
  };

  // A Trade button: the game makes one of craftTrade's trades for the character.
  app.post("/crafting/trade", async (c) => {
    const { accountId } = me(c);
    const form = await c.req.parseBody();
    const charId = wholeNumber(form.char);
    const shard = wholeNumber(form.shard);
    const amount = wholeNumber(form.amount);
    const kind = typeof form.kind === "string" && isTrade(form.kind) ? form.kind : null;
    const character = (await store.accountCharacters(accountId)).find((ch) => ch.charId === charId);
    if (!character || !kind || shard === null || amount === null || !craftTrade(crafting, kind, shard, amount)) {
      return showCrafting(c, charId, "That trade isn't valid. Reload the page and try again.", { tab: "trade" });
    }
    return sendCrafting(c, accountId, character.charId, kind, `${shard},${amount}`,
      { tab: kind === "StoneMarks" ? "marks" : "trade" });
  });

  // An endgame unique or a shadow gear piece to buy with Marks: the page that asks, then the purchase.
  app.get("/uniques/buy", async (c) => {
    const { accountId } = me(c);
    const item = database.item.get(wholeNumber(c.req.query("item")) ?? 0);
    const price = item && uniquePrice(uniques, item.id);
    if (!item || price === undefined) return c.redirect("/uniques");
    const [characters, marks] = await Promise.all([store.accountCharacters(accountId), store.accountMarks(accountId)]);
    return page(c, "Uniques", uniqueBuyPage(item, price, marks, characters, chosenCharacter(c, characters)));
  });

  app.post("/uniques/buy", async (c) => {
    const { accountId } = me(c);
    const form = await c.req.parseBody();
    const [charId, item, price] = [form.char, form.item, form.price].map(wholeNumber);
    const character = (await store.accountCharacters(accountId)).find((ch) => ch.charId === charId);
    if (!character || price === null || uniquePrice(uniques, item) !== price) {
      return showCrafting(c, charId, "That purchase isn't valid. Reload the Uniques page and try again.", { tab: "marks" });
    }
    return sendCrafting(c, accountId, character.charId, "UniqueBuy", `${item},${price}`, { tab: "marks" });
  });

  /** What the key of a rank-up names: a copy to use up, or one whose item Deepwood Knots raise, with enough of them. */
  const findSpare = (copies: OwnedCopy[], knots: number, key: unknown) => {
    const byKnots = copies.find((copy) => canKnot(copy) && knots >= copy.knots && knotKey(copy) === key);
    const copy = byKnots ?? copies.find((spare) => canRank(spare) && spareKey(spare) === key);
    return copy && { copy, byKnots: !!byKnots };
  };

  // The account's copies of a unique or set piece (?item=), or the page that asks before one is used up (?spare=), then
  // the rank.
  app.get("/uniques/rank", async (c) => {
    const { accountId } = me(c);
    const { character, copies, knots } = await loadCopies(c, accountId, wholeNumber(c.req.query("char")));
    const ofItem = copies.filter(({ unique }) => unique === wholeNumber(c.req.query("item")));
    if (character && ofItem.length) {
      const { stack } = shownCopy(ofItem), rank = ofItem[0].rank - 1;
      return page(c, "Uniques", uniqueCopiesPage(database, character, ofItem, knots,
        rankTable(rankLines(crafting, database, stack, rank), rank, stack, ofItem.length,
          !!setOf(database.item.get(stack.itemId)))));
    }
    const spare = findSpare(copies, knots, c.req.query("spare"));
    if (!character || !spare) return c.redirect("/uniques");
    const have = haveIn(await store.itemHoldings(accountId, [crafting.materials.dust]), character);
    return page(c, "Uniques", uniqueRankPage(database, character, spare.copy, spare.byKnots, have(crafting.materials.dust)));
  });

  app.post("/uniques/rank", async (c) => {
    const { accountId } = me(c);
    const form = await c.req.parseBody();
    const charId = wholeNumber(form.char);
    const { character, copies, knots } = await loadCopies(c, accountId, charId);
    const spare = findSpare(copies, knots, form.spare);
    if (!character || !spare) {
      return showCrafting(c, charId, "That can't raise a rank anymore. Reload the Uniques page and try again.");
    }
    return sendCrafting(c, accountId, character.charId, "UniqueRank",
      spare.byKnots ? knotKey(spare.copy) : spareKey(spare.copy), {});
  });

  /** What a merge asks for: how many copies stay, and which items it's about. */
  const mergePick = (query: (name: string) => unknown) => {
    const [keep, tier] = [query("keep"), query("tier")].map(wholeNumber);
    const text = (name: string) => String(query(name) ?? "");
    return { keep: Math.min(Math.max(keep ?? 1, 1), MERGE_KEEPS), tier: tier ?? 0, slot: text("slot"), kind: text("kind"),
      wearer: text("wearer") };
  };

  /** What a merge would do now, for the account's character with an ID, or the one chosenCharacter picks. */
  const loadMerge = async (c: Context<Env>, pick: ReturnType<typeof mergePick>, charId?: number | null) => {
    const { accountId } = me(c);
    const { character, copies } = await loadCopies(c, accountId, charId);
    const dust = character
      ? haveIn(await store.itemHoldings(accountId, [crafting.materials.dust]), character)(crafting.materials.dust) : 0;
    return { character, copies, dust, plan: mergePlan(crafting, database,
      copies.filter((copy) => inPick(uniques, database, pick, copy)), pick.keep, dust) };
  };

  // Every spare copy at once: what it would come to, then the merge.
  app.get("/uniques/merge", async (c) => {
    const pick = mergePick((name) => c.req.query(name));
    const { character, copies, dust, plan } = await loadMerge(c, pick);
    if (!character) return c.redirect("/uniques");
    return page(c, "Uniques", uniqueMergePage(uniques, database, character, copies, pick, plan, dust));
  });

  app.post("/uniques/merge", async (c) => {
    const { accountId } = me(c);
    const form = await c.req.parseBody();
    const charId = wholeNumber(form.char);
    const pick = mergePick((name) => form[name]);
    const { character, plan } = await loadMerge(c, pick, charId);
    // The copies have to be as many as the page showed.
    if (!character || !plan.length || plan.reduce((sum, { used }) => sum + used, 0) !== wholeNumber(form.copies)) {
      return showCrafting(c, charId, "Your copies have changed since. Reload the merge page and look again.");
    }
    return sendCrafting(c, accountId, character.charId, "UniqueMerge", mergeRequests(plan, pick.keep), {});
  });

  // Every unique, set piece and Masterwork: ?show=, ?kind=, ?tier=, ?slot= and ?wearer= narrow the list.
  app.get("/uniques/collection", async (c) => {
    const { accountId } = me(c);
    const { character, copies, rank } = await loadCopies(c, accountId);
    const numbers = await store.accountNumbers(accountId, ["#CollU", "#CollS"]);
    const [unique, set] = ["#CollU", "#CollS"].map((key) => numbers.get(key) ?? []);
    const items = collectionItems(crafting, database, uniques, copies, rank, { unique, set },
      (id) => obtainable.isHidden("items", id));
    const text = (name: string) => c.req.query(name) ?? "";
    const pick = { show: text("show"), kind: text("kind"), tier: wholeNumber(text("tier")) ?? 0, slot: text("slot"),
      wearer: text("wearer") };
    return page(c, "Uniques", collectionPage(uniques, items, items.filter((item) => inCollection(uniques, pick, item)),
      pick, character));
  });

  app.get("/uniques/history", async (c) =>
    page(c, "Uniques", uniqueHistoryPage(database, await store.rankLog(me(c).accountId, RANK_EVENTS))));

  // A Refine button on a worn item: the game refines it as the Refiner does.
  app.post("/crafting/refine", async (c) => {
    const { accountId } = me(c);
    const form = await c.req.parseBody();
    const [charId, slots, item, level] = [form.char, form.slots, form.item, form.level].map(wholeNumber);
    const seal = form.seal === "1";
    const go = form.go === "1";
    const character = (await store.accountCharacters(accountId)).find((ch) => ch.charId === charId);
    const stack = character && (await store.characterItems(accountId, character.charId, "inventory")).find((s) =>
      s.equip !== 0 && s.equip === slots && s.itemId === item && s.refine === level && s.uniqueId === form.uid);
    const refine = stack && database.item.get(stack.itemId)?.refineable ? refineTry(crafting, stack.refine, go)
      : null;
    const back = { gear: slots, job: "refine" };
    if (!character || !stack || !refine) {
      return showCrafting(c, charId, "That refine isn't valid. Reload the page and try again.", back);
    }
    return sendCrafting(c, accountId, character.charId, "Refine",
      `${stack.equip},${stack.itemId},${stack.refine},${seal ? 1 : 0},${go ? 1 : 0},${stack.uniqueId}`, back);
  });

  // A Re-forge button on a worn item: the game takes it into the next third-class band as the Artisan does.
  app.post("/crafting/reforge", async (c) => {
    const { accountId } = me(c);
    const form = await c.req.parseBody();
    const [charId, slots, item, step, stones] = [form.char, form.slots, form.item, form.step, form.stones]
      .map(wholeNumber);
    const character = (await store.accountCharacters(accountId)).find((ch) => ch.charId === charId);
    const stack = character && (await store.characterItems(accountId, character.charId, "inventory")).find((s) =>
      s.equip !== 0 && s.equip === slots && s.itemId === item && s.uniqueId === form.uid);
    const review = stack && reforgeReview(crafting, database, stack, await store.accountReforged(accountId));
    const back = { gear: slots, job: "reforge" };
    if (!character || !stack || !review || review.to.step !== step || review.stones !== stones) {
      return showCrafting(c, charId, "That re-forge isn't valid. Reload the page and try again.", back);
    }
    return sendCrafting(c, accountId, character.charId, "Reforge",
      `${stack.equip},${stack.itemId},${stack.uniqueId},${step},${stones}`, back);
  });

  // A Move it button on a worn item: the game moves the bonus picked over from a carried item, which is gone for good, so
  // it first shows a page that asks.
  app.post("/crafting/fuse", async (c) => {
    const { accountId } = me(c);
    const form = await c.req.parseBody();
    const [charId, slots, item] = [form.char, form.slots, form.item].map(wholeNumber);
    const character = (await store.accountCharacters(accountId)).find((ch) => ch.charId === charId);
    const inventory = character ? await store.characterItems(accountId, character.charId, "inventory") : [];
    const stack = inventory.find((s) => s.equip !== 0 && s.equip === slots && s.itemId === item
      && s.uniqueId === form.uid);
    const choices = stack ? fuseChoices(crafting, database, stack, inventory) : null;
    const picked = choices?.sources.flatMap((source) => source.bonuses.map((bonus) => ({ source, bonus })))
      .find(({ source, bonus }) => fuseValue(source, bonus[0]) === form.bonus);
    const to = choices?.places.find(({ place }) => String(place) === form.to);
    const back = { gear: slots, job: "fuse" };
    if (!character || !stack || !choices || !picked || !to) {
      return showCrafting(c, charId, "That move isn't valid. Reload the page and try again.", back);
    }
    if (stack.options.flat().join(",") !== form.options) {
      return showCrafting(c, charId, `${character.name}'s gear changed since the page was shown. Check it and try `
        + "again.", back);
    }
    if (stack.options.some(([option], i) => i !== to.place && option === picked.bonus[0])) {
      return showCrafting(c, charId, "The item already has that bonus, so pick a different one.", back);
    }
    if (form.confirm !== "1") {
      return page(c, "Crafting", fuseConfirmPage(database, character, { stack, to, ...picked }, choices));
    }
    return sendCrafting(c, accountId, character.charId, "Fuse",
      [stack.equip, stack.itemId, stack.uniqueId, to.place, ...to.held ?? [0, 0], choices.price, form.bonus].join(), back);
  });

  // A card pull button on a worn item. A quick pull, which can crumble the cards, first shows a page
  // that asks.
  app.post("/crafting/pull", async (c) => {
    const { accountId } = me(c);
    const form = await c.req.parseBody();
    const [charId, slots, item] = [form.char, form.slots, form.item].map(wholeNumber);
    const safe = form.safe === "1";
    const character = (await store.accountCharacters(accountId)).find((ch) => ch.charId === charId);
    const stack = character && (await store.characterItems(accountId, character.charId, "inventory")).find((s) =>
      s.equip !== 0 && s.equip === slots && s.itemId === item && s.uniqueId === form.uid);
    const cost = character && stack ? pullCost(crafting, database, stack, character.baseLevel) : null;
    const back = { gear: slots, job: "pull" };
    if (!character || !stack || !cost) {
      return showCrafting(c, charId, "That card pull isn't valid. Reload the page and try again.", back);
    }
    if (form.quick !== String(cost.quick)) {
      return showCrafting(c, charId, "That pull's fee changed since the page was shown. Check the new fee and try "
        + "again.", back);
    }
    if (!safe && form.confirm !== "1") {
      return page(c, "Crafting", pullConfirmPage(crafting, database, character, stack, cost));
    }
    return sendCrafting(c, accountId, character.charId, "PullCards",
      `${stack.equip},${stack.itemId},${stack.uniqueId},${safe ? 1 : 0},${safe ? cost.safe : cost.quick}`, back);
  });

  // A shard button on a worn item: any of the Artificer's shards, with the bonus lock and catalysts picked beside it,
  // or three of one for a pick of three.
  // The form carries the item's bonuses and the prices it showed, so a change since is refused. A Corruption Shard
  // can't be undone, so it first shows a page that asks.
  app.post("/crafting/craft", async (c) => {
    const { accountId } = me(c);
    const form = await c.req.parseBody();
    const [charId, slots, item, shard] = [form.char, form.slots, form.item, form.shard].map(wholeNumber);
    const lock = form.lock === undefined || form.lock === "-1" ? -1 : wholeNumber(form.lock);
    const catalyst = form.catalyst === undefined ? "-1" : form.catalyst;
    const three = form.shards === "3";
    const character = (await store.accountCharacters(accountId)).find((ch) => ch.charId === charId);
    const [inventory, holdings] = character ? await Promise.all([
      store.characterItems(accountId, character.charId, "inventory"),
      store.itemHoldings(accountId, materialIds(crafting))]) : [[], []];
    const stack = inventory.find((s) => s.equip !== 0 && s.equip === slots && s.itemId === item
      && s.uniqueId === form.uid);
    const choices = character && stack ? craftChoices(crafting, database, stack, character.classId,
      haveIn(holdings, character)) : null;
    const back = { gear: slots, job: String(shard) };
    if (!character || !stack || !choices || shard === null || !choices.shards.includes(shard)
      || lock === null) {
      return showCrafting(c, charId, "That craft isn't valid. Reload the page and try again.", back);
    }
    if (await waitingOffer(accountId, character.charId)) {
      return showCrafting(c, charId, "The Artisan is still waiting for you to choose a bonus. Choose one, or none, "
        + "before you use another shard.", back);
    }
    if (stack.options.flat().join(",") !== form.options || String(choices.lockPrice ?? "") !== form.lockPrice
      || String(choices.offering ?? "") !== form.offerPrice) {
      return showCrafting(c, charId, `${character.name}'s gear or its prices changed since the page was shown. Check `
        + "them and try again.", back);
    }
    const [awakening, growth, ascension, turmoil, radiant, corruption] = crafting.materials.shards;
    const offering = String(crafting.catalysts.length);
    const adds = [awakening, growth, ascension, turmoil].includes(shard);
    if (lock >= 0 && (choices.lockPrice === null || lock >= stack.options.length
      || (shard !== turmoil && shard !== radiant))) {
      return showCrafting(c, charId, "A lock only works with a Turmoil or Radiant Shard. Pick No lock for the others.",
        back);
    }
    if (catalyst !== "-1" && !adds) {
      return showCrafting(c, charId, "Only a shard that adds or swaps a bonus takes a catalyst.", back);
    }
    if ((three && !adds) || (catalyst !== "-1" && !(catalyst === offering ? choices.offering !== null
      : choices.catalysts.some((choice) => catalystKey(choice) === catalyst)))) {
      return showCrafting(c, charId, "That craft isn't valid. Reload the page and try again.", back);
    }
    if (shard === corruption && form.confirm !== "1") {
      return page(c, "Crafting", corruptConfirmPage(crafting, database, character, stack, choices));
    }
    const zeny = (lock >= 0 ? choices.lockPrice ?? 0 : 0) + (catalyst === offering ? choices.offering ?? 0 : 0);
    return sendCrafting(c, accountId, character.charId, "Craft",
      [stack.equip, stack.itemId, stack.uniqueId, three ? `${shard}*3` : shard, lock, catalyst, zeny,
        ...stack.options.flat()].join(","), back);
  });

  // A bonus chosen from a pick of three, or none of them. The form carries the bonuses it showed.
  app.post("/crafting/keep", async (c) => {
    const { accountId } = me(c);
    const form = await c.req.parseBody();
    const [charId, pick] = [form.char, form.pick].map(wholeNumber);
    const character = (await store.accountCharacters(accountId)).find((ch) => ch.charId === charId);
    const offer = character ? await waitingOffer(accountId, character.charId) : null;
    if (!character || !offer || pick === null || pick > offer.bonuses.length
      || form.bonuses !== offer.bonuses.flat().join(",")) {
      return showCrafting(c, charId, "Those bonuses aren't waiting for a choice anymore.");
    }
    return sendCrafting(c, accountId, character.charId, "CraftKeep", [pick, ...offer.bonuses.flat()].join(","), {});
  });

  // A salvage button: everything carried with at most some bonuses, or one item. A salvage can't be undone, so it
  // first shows a page that asks.
  app.post("/crafting/salvage", async (c) => {
    const { accountId } = me(c);
    const form = await c.req.parseBody();
    const [charId, most, item] = [form.char, form.most, form.item].map(wholeNumber);
    const character = (await store.accountCharacters(accountId)).find((ch) => ch.charId === charId);
    const inventory = character ? await store.characterItems(accountId, character.charId, "inventory") : [];
    const all = most === null ? null : { most, ...salvageAll(crafting, database, inventory, most) };
    const stack = inventory.find((s) => s.itemId === item && s.options.flat().join(",") === form.options
      && salvageYield(crafting, database, s));
    const pick = all?.stacks.length ? all : stack ? { stack, dust: salvageYield(crafting, database, stack) } : null;
    const back = { tab: "salvage" };
    if (!character || !pick) {
      return showCrafting(c, charId, "That salvage isn't valid. Reload the page and try again.", back);
    }
    if ("most" in pick && (pick.stacks.length !== wholeNumber(form.items) || pick.dust !== wholeNumber(form.dust))) {
      return showCrafting(c, charId, "The items that salvage takes changed since the page was shown. Check the new "
        + "list and try again.", back);
    }
    if (form.confirm !== "1") return page(c, "Crafting", salvageConfirmPage(database, character, pick));
    return "most" in pick
      ? sendCrafting(c, accountId, character.charId, "Salvage", `${pick.most},${pick.stacks.length},${pick.dust}`, back)
      : sendCrafting(c, accountId, character.charId, "SalvageOne",
        [pick.stack.itemId, ...pick.stack.options.flat()].join(","), back);
  });

  // A Trade button on the Relics page: a reward, Shard Dust for some relics or Candy Canes, or an upgrade for the worn
  // Temporal Boots.
  app.post("/relics/trade", async (c) => {
    const { accountId } = me(c);
    const form = await c.req.parseBody();
    const [charId, item, amount] = [form.char, form.item, form.amount].map(wholeNumber);
    const character = (await store.accountCharacters(accountId)).find((ch) => ch.charId === charId);
    const ladder = relics.find((instance) => instance.boots)?.boots;
    const boots = form.kind === "RelicBoots" ? await wornBoots(accountId, character) : null;
    const enough = amount !== null && amount >= 1 && amount <= MAX_RELIC_TRADE;
    const canes = form.kind === "RelicDust" && item === CANDY_CANE.id;
    const arg = ladder && boots && form.uid === boots.uniqueId
      ? bootsUpgrades(ladder, boots).some(({ rung, pick }) => `${rung},${pick}` === form.upgrade)
        && `${boots.uniqueId},${form.upgrade}`
      : form.kind === "RelicBuy"
      ? relics.some((instance) => instance.rewards.some((reward) => reward.id === item)) && String(item)
      : canes ? enough && canesTrade() && String(amount)
      : form.kind === "RelicDust" && enough && relics.some((instance) => instance.relics.some((relic) => relic.id === item)) && `${item},${amount}`;
    if (!character || !arg) return showRelics(c, charId, "That trade isn't valid. Reload the page and try again.");
    const pending = (await store.webRequests(accountId, REQUESTS_READ))
      .filter((r) => isRelicTrade(r.kind) && r.state === "pending").length;
    if (pending >= MAX_PENDING) {
      return showRelics(c, charId, `You have ${pending} relic trades waiting for the game. Take some back, or try `
        + "again once they're applied.");
    }
    await store.addWebRequest(accountId, character.charId, canes ? "CaneDust" : form.kind as WebRequest["kind"], arg);
    return c.redirect(`/relics?char=${character.charId}#requests`);
  });

  app.post("/relics/cancel", async (c) => {
    const { accountId } = me(c);
    const id = wholeNumber((await c.req.parseBody()).request);
    const request = (await store.webRequests(accountId, REQUESTS_READ)).find((r) => r.id === id && isRelicTrade(r.kind));
    const character = (await store.accountCharacters(accountId)).find((ch) => ch.charId === request?.charId);
    if (character?.online) {
      return showRelics(c, character.charId, `${character.name} is online, so the game is already applying that trade `
        + "and it can't be taken back.");
    }
    if (!request || !await store.cancelWebRequests(accountId, request.charId, request.id, [request.kind])) {
      return showRelics(c, request?.charId ?? null, "That trade isn't waiting anymore. Reload the page to see where it "
        + "stands.");
    }
    return c.redirect(`/relics?char=${request.charId}#requests`);
  });

  // Takes back a waiting crafting request. While its character is online, the game applies them within seconds.
  app.post("/crafting/cancel", async (c) => {
    const { accountId } = me(c);
    const id = wholeNumber((await c.req.parseBody()).request);
    const request = (await store.webRequests(accountId, REQUESTS_READ))
      .find((r) => r.id === id && isCrafting(r.kind));
    const character = (await store.accountCharacters(accountId)).find((ch) => ch.charId === request?.charId);
    if (character?.online) {
      return showCrafting(c, character.charId, `${character.name} is online, so the game is already applying that `
        + "request and it can't be taken back.");
    }
    if (!request || !await store.cancelWebRequests(accountId, request.charId, request.id, [request.kind])) {
      return showCrafting(c, request?.charId ?? null, "That request isn't waiting anymore. Reload the page to see "
        + "where it stands.");
    }
    return c.redirect(`/crafting?char=${request.charId}#requests`);
  });

  app.get("/board", async (c) =>
    page(c, "Board", boardPage(await store.listIssues(), c.req.query("closed") === "1")));

  app.get("/issues/new", (c) => page(c, "New", newIssuePage(null)));

  // Item and comment posts can carry files: allow the most full-size files a post can have, plus 1 MB for the text.
  const uploadLimit = bodyLimit({
    maxSize: MAX_FILES * MAX_FILE_BYTES + 1024 * 1024,
    onError: (c) => page(c, "Too large", messagePage("Too large",
      `Attach at most ${MAX_FILES} files of ${MAX_FILE_MB} MB each.`), 413),
  });

  app.post("/issues", uploadLimit, async (c) => {
    const form = await c.req.parseBody({ all: true });
    const fail = (error: string) => page(c, "New", newIssuePage(error, form as Record<string, string>), 400);
    const input = parseNewIssue(form);
    if ("error" in input) return fail(input.error);
    const files = await parseFiles(form.files);
    if ("error" in files) return fail(files.error);
    const account = me(c);
    const id = await store.createIssue(input.kind, input.title, input.body,
      { accountId: account.accountId, name: account.userid }, files);
    return c.redirect(`/issues/${id}`);
  });

  const idParam = (c: Context) => {
    const id = Number(c.req.param("id"));
    return Number.isInteger(id) && id > 0 ? id : null;
  };

  app.get("/issues/:id", async (c) => {
    const id = idParam(c);
    const item = id ? await store.getIssue(id) : null;
    if (!item) return page(c, "Not found", messagePage("Not found", "That item doesn't exist."), 404);
    return page(c, `#${item.issue.id} ${item.issue.title}`, issuePage(item, null));
  });

  app.post("/issues/:id/comments", uploadLimit, async (c) => {
    const id = idParam(c);
    const item = id ? await store.getIssue(id) : null;
    if (!item) return page(c, "Not found", messagePage("Not found", "That item doesn't exist."), 404);
    const form = await c.req.parseBody({ all: true });
    const fail = (error: string) => page(c, `#${item.issue.id} ${item.issue.title}`, issuePage(item, error), 400);
    const files = await parseFiles(form.files);
    if ("error" in files) return fail(files.error);
    const input = parseNewComment(form, item.issue.status, files.length > 0);
    if ("error" in input) return fail(input.error);
    const account = me(c);
    await store.addComment(item.issue.id, { accountId: account.accountId, name: account.userid }, input.body,
      input.status, files);
    return c.redirect(`/issues/${item.issue.id}`);
  });

  // Only signed-in players can fetch files. Each is served with the type found from its bytes at upload, nosniff and a
  // policy that blocks everything else, so an image can only be displayed and any other file is sent as a download.
  app.get("/files/:id", async (c) => {
    const id = idParam(c);
    const file = id ? await store.getFile(id) : null;
    if (!file) return c.notFound();
    const headers: Record<string, string> = {
      "content-type": file.contentType,
      "cache-control": "private, max-age=31536000, immutable",
      "content-security-policy": "default-src 'none'",
      "x-content-type-options": "nosniff",
    };
    if (!isImage(file)) {
      const name = encodeURIComponent(file.name).replace(/['()*]/g, (char) => `%${char.charCodeAt(0).toString(16)}`);
      headers["content-disposition"] = `attachment; filename*=UTF-8''${name}`;
    }
    return c.body(new Uint8Array(file.data), 200, headers);
  });

  const isGm = (c: Context) => me(c).groupId >= GM_GROUP;

  app.get("/account", (c) => page(c, "Account", accountPage(me(c).userid, isGm(c), null, null)));

  app.post("/account/password", async (c) => {
    const account = me(c);
    const form = await c.req.parseBody();
    const field = (name: string) => (typeof form[name] === "string" ? (form[name] as string) : "");
    const fail = (message: string) => page(c, "Account", accountPage(account.userid, isGm(c), message, null), 400);
    if (!passwordMatches(field("current"), account.passwordHash)) return fail("Your current password is wrong.");
    const problem = passwordProblem(field("next"));
    if (problem) return fail(problem);
    if (field("next") !== field("confirm")) return fail("The new passwords don't match.");
    const hash = md5Hex(field("next"));
    await store.setPasswordHash(account.accountId, hash);
    await startSession(c, account.accountId, hash);
    return page(c, "Account",
      accountPage(account.userid, isGm(c), null, "Password changed. Use the new one in the game too."));
  });

  // GMs create player accounts here; to anyone else the pages don't exist.
  const notFound = (c: Context) => page(c, "Not found", messagePage("Not found", "That page doesn't exist."), 404);

  app.get("/accounts/new", (c) => (isGm(c) ? page(c, "Create account", newAccountPage(null)) : notFound(c)));

  app.post("/accounts", async (c) => {
    if (!isGm(c)) return notFound(c);
    const form = await c.req.parseBody();
    const userid = typeof form.userid === "string" ? form.userid.trim() : "";
    const sex = form.sex === "F" ? "F" : "M";
    const fail = (error: string) => page(c, "Create account", newAccountPage(error, { userid, sex }), 400);
    const problem = useridProblem(userid);
    if (problem) return fail(problem);
    const password = generatePassword();
    const accountId = await store.createAccount(userid, md5Hex(password), sex, 0);
    if (accountId === null) return fail(`${userid} is already taken.`);
    console.log(`${me(c).userid} created account ${accountId} (${userid})`);
    return page(c, "Create account", newAccountPage(null, { sex }, { userid, password }));
  });

  return app;
}
