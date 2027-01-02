import assert from "node:assert/strict";
import { mkdtemp, rm, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test, type TestContext } from "node:test";
import { type ActQuest, type ActsData, loadActs } from "../src/acts.ts";
import type { AdventureData } from "../src/adventures.ts";
import { type EventsData, loadEvents } from "../src/events.ts";
import { createApp } from "../src/app.ts";
import { FailedLoginLimiter, md5Hex } from "../src/auth.ts";
import { loadBonuses } from "../src/bonuses.ts";
import { optionText } from "../src/accountViews.ts";
import { indexDatabase, loadDatabase } from "../src/database.ts";
import { loadBuildGuides } from "../src/buildGuides.ts";
import { parseGuide } from "../src/guides.ts";
import { parseWiki } from "../src/wiki.ts";
import type { ItemUses } from "../src/items.ts";
import { loadCrafting, type CraftingData } from "../src/crafting.ts";
import type { HuntData } from "../src/hunt.ts";
import { loadGarden } from "../src/garden.ts";
import { loadHall } from "../src/hall.ts";
import { loadRifts } from "../src/rifts.ts";
import { loadRoot } from "../src/root.ts";
import { journalRecord, loadJournal, type JournalData } from "../src/journal.ts";
import { FRONT_MONSTERS } from "../src/journalViews.ts";
import { LOCKER_GEAR, LOCKER_HOLDS, LOCKER_KINDS, stackKind, STAYS } from "../src/lockers.ts";
import { loadLooks } from "../src/looks.ts";
import { loadAtlas } from "../src/atlas.ts";
import { loadYourPage } from "../src/yourPage.ts";
import { ancientOf, stackKey } from "../src/mariadb.ts";
import type { RelicInstance } from "../src/relics.ts";
import { riftState, weekOf } from "../src/rifts.ts";
import { DATABASE_RESULTS } from "../src/databaseViews.ts";
import { TAGS_MOST } from "../src/sorting.ts";
import { PER_PAGE, SAVED_MOST } from "../src/storage.ts";
import type { UniqueData } from "../src/uniques.ts";
import { Obtainable } from "../src/obtainable.ts";
import type { ParagonData } from "../src/paragon.ts";
import { loadSkills } from "../src/skills.ts";
import type { OwnParagonCharacter } from "../src/store.ts";
import { updatesReader } from "../src/updates.ts";
import { MemoryStore } from "./memoryStore.ts";

const ORIGIN = "https://portal.test";

const HUNT: HuntData = {
  tiers: ["", "Wayfarer", "Veteran"],
  items: [
    { id: 61010, name: "Brawler's Club", kind: "unique", tier: 1, marks: 100,
      roll: { low: 1, high: 40, total: 3,
        places: [{ map: "a1_fild01", name: "Greenwood Road", act: 1, power: 150 }] } },
    { id: 4001, name: "Poring Card", kind: "card",
      monsters: [{ name: "Poring", level: 1, chance: 0.1, boss: false, total: 12,
        places: [{ map: "a1_rift3", name: "Memory Rift: El Mes Plateau", act: 1, power: 150 }] }] },
    // Dropped by a script, so it's on no monster's drop list.
    { id: 61011, name: "Hunter's Recurve", kind: "unique", tier: 1,
      monsters: [{ name: "Hill Wolf", level: 20, chance: 0.06, boss: false, total: 1,
        places: [{ map: "a1_fild02", name: "Wolfrun Hills", act: 1, power: 120 }] }] },
  ],
};

const PORING = { id: 1002, name: "Poring", level: 1, hp: 50, sp: 0, exp: 2, jobExp: 1,
  attack: [7, 10] as [number, number], defense: 0, magicDefense: 5, stats: [1, 1, 1, 0, 6, 30], range: 1, element: "Water", elementLevel: 1, race: "Plant",
  size: "Medium", kind: "normal" as const, speed: 400, picture: 1002,
  drops: [[4001, 0.1], [909, 100]] as [number, number][], rolls: [[4001, 10], [909, 10000]] as [number, number][],
  maps: [["a1_rift3", 70]] as [string, number][] };
const DATABASE = indexDatabase({
  items: [
    { id: 4001, name: "Poring Card", type: "Card", weight: 1, icon: 4001,
      description: ["MaxHP ^0000FF+100^000000", "^FFFFFF_^000000", "Card of a pink blob."], drops: [[1002, 0.1]] },
    { id: 909, name: "Jellopy", type: "Etc", weight: 1, buy: 6, description: [],
      questDrops: [[1063, 30, "Spoiled Rations"]] },
    { id: 60052, name: "Tempering Stone", type: "Etc", weight: 0, description: [] },
    { id: 60018, name: "Costume Antlers", type: "Armor", weight: 0, description: [] },
    { id: 1201, name: "Knife", type: "Weapon", sub: "Dagger", slots: 3, attack: 17, weaponLevel: 1, level: 1, weight: 4,
      locations: ["Right_Hand"], refineable: true, description: ["A simple knife."] },
    { id: 61010, name: "Brawler's Club", type: "Weapon", sub: "Mace", attack: 30, weaponLevel: 1, level: 1, weight: 40,
      locations: ["Right_Hand"],
      description: ["^C47A00Knocks the wind out of anyone^000000", "^C47A00STR +5~10^000000"] },
    // Its copy with a card slot, which crafting.json's originals pair with it.
    { id: 680101, name: "Brawler's Club", type: "Weapon", sub: "Mace", slots: 1, weight: 40, description: [] },
    { id: 61011, name: "Hunter's Recurve", type: "Weapon", sub: "Bow", attack: 40, weaponLevel: 1, level: 1, weight: 50,
      locations: ["Both_Hand"], description: [] },
    // A Celestial unique and a piece whose bonuses fuse into it.
    { id: 61503, name: "Shade's Mantle", type: "Armor", level: 105, weight: 1, locations: ["Garment"],
      description: ["^178C8CTier 5 Celestial Unique^000000", "Feint Bomb leaves a second image"] },
    { id: 61587, name: "Hundredfold Lance", type: "Weapon", sub: "2hSpear", level: 170, weight: 1,
      locations: ["Both_Hand"], description: ["^C2386BTier 6 Empyrean Unique^000000"] },
    { id: 62047, name: "Warcry Shadow Armor", type: "Shadowgear", level: 125, weight: 0, locations: ["Shadow_Armor"],
      description: ["^178C8CTier 5 Celestial Set Item^000000", "ATK +1% for each refine level"] },
    { id: 22000, name: "Temporal Str Boots", type: "Armor", level: 99, weight: 60, locations: ["Shoes"], description: [] },
    { id: 2503, name: "Muffler", type: "Armor", level: 120, weight: 1, locations: ["Garment"], description: [] },
  ],
  monsters: [PORING, { ...PORING, id: 1063, name: "Lunatic", race: "Brute", drops: [], rolls: [],
    maps: [["a1_fild02", 5]] }],
  maps: [{ map: "a1_rift3", name: "Memory Rift: El Mes Plateau", act: 1, power: 150, monsters: [[1002, 70]],
    minimap: "prt_fild08" }, { map: "a1_fild02", name: "Wolfrun Hills", act: 1, power: 120, monsters: [[1063, 5]] },
    { map: "a1_feast", name: "the Poring King's Feast", act: 1, power: null,
    monsters: [[1063, 0]] }],
  options: { 1: "MaxHP +%d", 9: "MaxHP +%d%%", 97: "ATK +%d%% against Formless monster" },
  mapNames: { a1_camp: "Hunter's Rest" },
  acts: [{ act: 1, areas: [["a1_camp", "Hunter's Rest"], ["a1_fild01", "Greenwood Road"], ["a1_den", "Rotwood Den"]],
    waypoints: ["a1_camp", "a1_den"], rifts: ["a1_rift3"], classic: [] }],
  bandRifts: [],
  riftWeekly: 10,
});

const ITEM_USES: ItemUses = {
  uses: { 909: [{ how: "Hatter", where: "Act 1 camp", item: 1201, amount: 30, cost: [[4001, 2]], zeny: 20000 },
    { how: "Trade", where: "Quinn, Hunter's Rest", name: "Quinn's trade", note: "one a day" }] },
  sources: { 1201: [{ how: "Hatter", where: "Act 1 camp", cost: [[909, 30], [4001, 2]], zeny: 20000 },
    { how: "Quest", where: "Camp Elder, Hunter's Rest", name: "The Road Out", amount: 2 }] },
  trades: [{ name: "Brewing", for: "Prepare Potion" }, { name: "Runes", for: "Rune Mastery" }],
};

const QUEST: ActQuest = { id: 90001, title: "The Road Out", kind: "main", daily: null, giver: "Camp Elder",
  place: "Hunter's Rest", area: "Greenwood Road", description: "Defeat 20 monsters on Greenwood Road.",
  targets: [{ count: 20, map: "Greenwood Road" }], items: [], counters: [] };
const ACTS: ActsData = { acts: [
  { act: 1, quests: [QUEST,
    { ...QUEST, id: 90003, title: "The Pack Leader", area: "Wolfrun Hills", description: "Defeat the Pack Leader.",
      targets: [{ count: 1, mob: 1002 }] },
    { ...QUEST, id: 91001, kind: "side", title: "Spoiled Rations", giver: "Camp Cook",
      description: "Bring 10 Jellopies.", targets: [], items: [[909, 10]] },
    { ...QUEST, id: 91005, kind: "side", title: "Wanted: Elites", daily: "A1BountyDay", giver: "Bounty Board", area: "Act 1",
      targets: [], counters: [{ var: "A1Elites", count: 5, label: "elites", bits: false }] },
    { ...QUEST, id: 91003, kind: "side", title: "Lost Supplies", giver: "Quartermaster", targets: [],
      counters: [{ var: "A1Crates", count: 4, label: "crates", bits: true }] },
    { ...QUEST, id: 91013, kind: "side", title: "The Last Shift: Lost Tags", area: "Rotwood Den", place: "Rotwood Den",
      targets: [] },
    { ...QUEST, id: 91014, kind: "side", title: "The Last Shift: Laid to Rest", area: "Rotwood Den F2",
      place: "Rotwood Den", later: 6, targets: [] }],
    respawns: [{ map: "a1_fild01", place: "Greenwood Road", mob: 1002, amount: 1, minutes: [30, 50] },
      { map: "a1_fild02", place: "Wolfrun Hills", mob: 1063, amount: 2, minutes: [20, 20] }] },
  { act: 2, quests: [{ ...QUEST, id: 90101, title: "The Embalmer", giver: "Sheriff", place: "Dunewatch" },
    { ...QUEST, id: 92016, kind: "side", title: "Three Bounties", daily: "A2OasisDay", giver: "Bounty Board",
      place: "Mirage Oasis", area: "Act 2", targets: [],
      jobs: [[0, ""], [30, "Scrapper Kobolds in Sunscorch Flats"], [3, "elites in Sunscorch Flats"],
        [1, "the Jackal Lord in Embalmer's Crypt"]] }],
    respawns: [{ map: "a2_fild01", place: "Sunscorch Flats", mob: 1002, amount: 1, minutes: [240, 270] }] }],
  later: [{ part: 6, act: 1, name: "Emberfall" }] };

const EVENTS: EventsData = { events: [{ key: "christmas",
  quests: [{ ...QUEST, id: 90501, title: "The Stolen Presents", giver: "Santa Claus", place: "Lutie",
    area: "Lutie Snowfield", targets: [{ count: 30, mob: 1002 }] }],
  respawns: [{ map: "xm_fild01", place: "Lutie Snowfield", mob: 1002, amount: 3, minutes: [5, 5] }],
  album: { regular: [4001], boss: [909] } }], cardRanges: loadEvents().cardRanges };

// Nothing gives the Knife or spawns the Poring, and the Lunatic, the Poring Card and the Costume Antlers come only with
// Christmas; the Antlers, from Santa's shop, end with it (events.ts's CALENDAR).
const OBTAINABLE = new Obtainable({ hidden: { monsters: [1002], items: [1201] },
  events: { christmas: { monsters: [1063], items: [4001, 60018] } } });
// Mid-December and early March 2027, in Unix seconds.
const DECEMBER = Date.UTC(2026, 11, 15, 12) / 1000;
const MARCH = Date.UTC(2027, 2, 1) / 1000;

const ADVENTURES: AdventureData = {
  ventures: [
    { id: 1, name: "The Poring King's Feast", npc: "Farmer Hetty", map: "a1_camp", x: 92, y: 131,
      place: "Hunter's Rest", act: 1, levels: [15, 25], power: 400,
      waypoint: { var: "#A1Waypoints", bit: 2, name: "Wolfrun Hills" }, length: "About 10 minutes",
      knownFor: "Act 1 leveling", style: "Crowds, then one boss",
      uniques: [{ id: 61465, name: "Poring King's Signet" }, { id: 61466, name: "Clutch-Shell Brooch" }],
      chase: { id: 61470, name: "Poring King's Crown" },
      stars: ["Clear it.", "Find Mossbrook's secret.", "Save the harvest.", "Clear it Empowered.", "Beat the King."], boss: 1002 },
    { id: 5, name: "The Tournament of Champions", npc: "Tournament Herald", map: "market", x: 142, y: 101,
      place: "the Market Square", act: null, levels: null, power: null, waypoint: null, length: "About 20 minutes",
      knownFor: "Class uniques", style: "Single targets", uniques: [{ id: 61480, name: "Caddoc's Pennant" }],
      chase: { id: 61488, name: "Champion's Laurel" },
      stars: ["Clear it.", "Find the secret.", "Beat all eight.", "Win at Tier 5.", "Win with time left."], boss: 1063 },
  ],
};

// The game's tiers and star goals, with a regular monster of Greenwood Road, a rare one outside the acts, and the
// stars of the road, of a map in Act 1's rift, of Spore Hollow and of Lutie's Toy Factory, the last two with only a
// Hunter star.
const GAME_JOURNAL = loadJournal();
const JOURNAL: JournalData = {
  bestiary: { ...GAME_JOURNAL.bestiary, monsters: [{ id: 1002, kind: "normal", maps: ["a1_rift3", "a1_fild01"] },
    { id: 1063, kind: "rare", maps: [] }, { id: 1004, kind: "normal", maps: ["a1_den"] },
    { id: 1031, kind: "normal", maps: [], group: "ventures" }] },
  stars: { ...GAME_JOURNAL.stars, maps: [{ map: "a1_fild01", name: "Greenwood Road", region: 1, hunt: 500, chests: 1,
    monsters: [1002], bosses: [1063], quests: [91003, 91004] }, { map: "a1_fild02", name: "Spore Hollow", region: 1, hunt: 500, chests: 0,
    monsters: [], bosses: [], quests: [] }, { map: "xm_toy01", name: "Toy Factory F1", region: 6, hunt: 500, chests: 0,
    monsters: [], bosses: [], quests: [] }, { map: "a1_ember01", name: "Emberfall Road", region: 7, hunt: 500, chests: 0,
    monsters: [], bosses: [], quests: [] }, { map: "a2_glass01", name: "Glassrain Flats", region: 8, hunt: 500, chests: 0,
    monsters: [], bosses: [], quests: [] }, { map: "a3_tide01", name: "Rotmire Mangrove", region: 9, hunt: 500, chests: 0,
    monsters: [], bosses: [], quests: [] }, { map: "a4_soul01", name: "Wakeful Heath", region: 10, hunt: 500, chests: 0,
    monsters: [], bosses: [], quests: [] }, { map: "a1_rift3", name: "El Mes Plateau", region: 14, hunt: 500, chests: 0,
    monsters: [1002], bosses: [], quests: [] }] },
};

// The real bonus families and refining table, with Jellopy as the only shard, Poring Cards as dust and Knives as the
// only catalyst (Formless).
const CRAFTING: CraftingData = { ...loadCrafting(),
  // Jellopy plays the Awakening Shard; the other shards keep their own IDs.
  materials: { shards: [909, 60002, 60003, 60004, 60005, 60007, 60008], dust: 4001, essences: [],
    stones: loadCrafting().materials.stones, seal: 60056 },
  catalysts: [[1201, [97, 107, 87]]],
  // Jellopy costs 10 Poring Cards (the dust), and 4 Jellopys make a Knife.
  dustPrices: [[909, 10]], tradeUp: { line: [909, 1201], cost: 4 } };

// Jellopy is the hospital's relic: 2 a clear, worth 5 Shard Dust. 30 buy a Knife, and 10 with a Poring Card a Brawler's
// Club. The Endless Tower has no logged clears.
const RELICS: RelicInstance[] = [{ instance: "Bangungot Hospital", guide: "Old Delver in Hunter's Rest", boss: 2327,
  bossLevel: 115, run: "Mem4", pays: [909, 1], chest: 5, relics: [{ id: 909, dust: 5, perClear: 2 }],
  rewards: [{ id: 1201, price: [[909, 30]] }, { id: 61010, price: [[909, 10]], base: 4001 }],
  hats: [{ id: 60018, price: [[909, 20]], zeny: 300000, camp: "Hunter's Rest" }] },
{ instance: "Endless Tower", guide: "Wyrm Hunter in Skyreach", boss: 1956, bossLevel: 99, run: "Mem1", pays: [60001, 3],
  chest: 5, relics: [{ id: 60001, dust: 4, perClear: 3 }], rewards: [{ id: 61503, price: [[60001, 24]] }], hats: [],
  boots: { base: 2499, forms: [22000, 22001], slotted: [22006, 22009], stats: ["Str", "Int"], formPrice: [60001, 30],
    swapPrice: [60001, 15], slotPrice: [60001, 45], kinds: ["Spell", "Luck"], enchants: [4814, 4813, 4752, 4753],
    enchantPrices: [[60001, 10], [60001, 25]], finals: [4875, 4876], finalPrice: [60001, 150] } }];

const PARAGON: ParagonData = {
  cap: 50, from: 99, every: 2, fees: 0, paths: ["Might"],
  nodes: [{ text: "STR +%d", step: 1, max: 1 }, { text: "ATK +%d", step: 1, max: 20 },
    { text: "Damage against every size +%d%", step: 1, max: 2 }, { text: "Critical damage +%d%", step: 1, max: 10 },
    { text: "ATK +%d%", step: 1, max: 2 }],
  keyAt: [2, 4], keyMost: 1,
  keystones: [{ name: "Opening Blow", text: "Your first hit counts more." }, { name: "Follow-Through", text: "Kills carry on." },
    { name: "Single Combat", text: "One at a time." }, { name: "Into the Thick", text: "The more, the better." }],
};

const UNIQUES: UniqueData = { classes: ["Rune Knight", "Shadow Chaser", "Genetic"], wearers: ["Knight", "Monk"], uniques: [
  { id: 61010, tier: 1, skills: ["Mace Mastery"], classes: [], wearers: ["Monk"], price: 100 },
  { id: 61503, tier: 5, skills: ["Feint Bomb"], classes: ["Shadow Chaser"], price: 525 },
  { id: 61587, tier: 6, skills: ["Hundred Spear"], classes: ["Rune Knight"], price: 600 },
], synergies: [{ enabler: 61587, wear: [61587], name: "Teaching Spear", item: 61010, skills: ["Mace Mastery"], jobs: ["Monk"] }],
shadowSets: [{ name: "Warcry Shadows", items: [62047, 62048], price: 200 }], setTiers: { 62059: 3 } };

let nextCharId = 150000;
/** A character at Paragon for the store, offline and never reset unless `fields` says otherwise. */
function atParagon(fields: Omit<OwnParagonCharacter, "charId" | "online" | "resets" | "paid" | "week" | "keys">
  & Partial<OwnParagonCharacter> & { accountId: number }) {
  return { charId: nextCharId++, online: false, resets: 0, paid: 0, week: 0, keys: 0, ...fields };
}

function setup(updatesDirectory = join(tmpdir(), "no-such-updates-folder"), paragon = PARAGON,
  now?: () => number, more: Partial<Parameters<typeof createApp>[0]> = {}) {
  const store = new MemoryStore();
  store.addAccount("zach", "correct-horse");
  const probes = { count: 0 };
  const app = createApp({
    store,
    probe: async () => {
      probes.count++;
      return [{ name: "Login", up: true }, { name: "Map", up: false }];
    },
    listDownloads: async () => [{ name: "client.zip", size: 4.6 * 1024 ** 3, modifiedAt: new Date(Date.UTC(2026, 11, 9)) }],
    readUpdates: updatesReader(updatesDirectory),
    hunt: HUNT,
    database: DATABASE,
    itemUses: ITEM_USES,
    adventures: ADVENTURES,
    paragon,
    journal: JOURNAL,
    garden: loadGarden(),
    root: loadRoot(),
    hall: loadHall(),
    rifts: loadRifts(),
    acts: ACTS,
    events: EVENTS,
    obtainable: OBTAINABLE,
    crafting: CRAFTING,
    bonuses: loadBonuses(),
    skills: loadSkills(),
    looks: loadLooks(),
    relics: RELICS,
    atlas: loadAtlas(),
    yourPage: loadYourPage(),
    uniques: UNIQUES,
    runs: { logged: { Mem4: [600, 600, 600], Mem1: [600] }, before: {} },
    guides: [parseGuide("first-steps", "# First steps\n\nWhere it all **begins**.\n\n## Camp\n\n- The fire."),
      parseGuide("sun-coins", "# Sun Coins\n\nOld money."), parseGuide("training", "# Training\n\nWood."),
      parseGuide("troves", "# Troves\n\nPots."), parseGuide("morrow", "# Morrow\n\nIt's morning."),
      parseGuide("as-meant", "# As Meant\n\nThey asked.")],
    wiki: [parseWiki("camp", "# The camp\nUpdated: 2026-12-24\nKind: gear\n\nWhere we meet.\n\n## The fire\n\nIt's >!warm!<.",
      {})],
    builds: loadBuildGuides(),
    serverName: "TestRO",
    secret: "x".repeat(32),
    publicOrigin: ORIGIN,
    limiter: new FailedLoginLimiter(3, 60_000),
    now,
    ...more,
  });
  const post = (path: string, fields: Record<string, string>, cookie = "", origin = ORIGIN,
    headers: Record<string, string> = {}) =>
    app.request(ORIGIN + path, {
      method: "POST",
      body: new URLSearchParams(fields),
      headers: { "content-type": "application/x-www-form-urlencoded", origin, cookie, ...headers },
    });
  const upload = (path: string, form: FormData, cookie: string) =>
    app.request(ORIGIN + path, { method: "POST", body: form, headers: { origin: ORIGIN, cookie } });
  const get = (path: string, cookie = "") => app.request(ORIGIN + path, { headers: { cookie } });
  const signIn = async (password = "correct-horse") => {
    const response = await post("/login", { userid: "zach", password });
    return (response.headers.get("set-cookie") ?? "").split(";")[0];
  };
  return { store, post, upload, get, signIn, probes };
}

test("board_ShouldRedirectToLogin_WhenNotSignedIn", async () => {
  const { get } = setup();
  const response = await get("/board");
  assert.equal(response.status, 302);
  assert.equal(response.headers.get("location"), "/login");
});

test("home_ShouldWelcomeVisitorsWithPublicPagesAndOnlineCount_WhenNotSignedIn", async () => {
  const { get, store } = setup();
  store.online = [{ name: "Secretive", classId: 0, baseLevel: 1, jobLevel: 1, map: "a1_camp", power: null }];
  const response = await get("/");
  assert.equal(response.status, 200);
  const body = await response.text();
  assert.match(body, /<a class="button" href="\/login">Sign in<\/a>/);
  assert.match(body, /1 character is online\./);
  assert.match(body, /^(?:(?!class="card tile")[^])*<h2>Server status<\/h2>/);
  assert.match(body, /<section class="banner">\s*<img src="\/static\/hero-1916\.jpg"/);
  assert.doesNotMatch(body, /class="page-head"/);
  assert.doesNotMatch(body, /Secretive/);
  assert.doesNotMatch(body, /href="\/board"/);
});

test("home_ShouldShowReleasesAndOpenBoardItems_WhenSignedIn", async () => {
  const directory = await mkdtemp(join(tmpdir(), "updates-"));
  try {
    await writeFile(join(directory, "released.tsv"), "2026-12-11T23:35:26-05:00\tAdd the Monastery\n");
    const { get, post, signIn } = setup(directory);
    const cookie = await signIn();
    await post("/issues", { kind: "bug", title: "Poring bites" }, cookie);
    await post("/issues", { kind: "feature", title: "Long done" }, cookie);
    await post("/issues/2/comments", { body: "Live", status: "done" }, cookie);

    const body = await (await get("/", cookie)).text();
    assert.match(body, /Welcome back, <span>zach<\/span>/);
    assert.match(body, /<p class="tagline">TestRO — A classic Ragnarok Online experience, reimagined\.<\/p>/);
    assert.match(body,
      /<aside class="rail"><div class="card status">\s*<div class="home-title">[^]*?<h2>Server status<\/h2>/);
    assert.match(body, /<div>Add the Monastery<\/div>/);
    assert.match(body, /<a href="\/issues\/1">Poring bites<\/a>/);
    assert.doesNotMatch(body, /Long done/);
    assert.match(body, /<a href="\/" class="here" aria-current="page"><svg[^]*?<\/svg>Home<\/a>/);
  } finally {
    await rm(directory, { recursive: true });
  }
});

test("home_ShouldShareOneServerProbe_WhenLoadedRepeatedly", async () => {
  const { get, probes } = setup();
  for (let i = 0; i < 6; i++) assert.equal((await get("/")).status, 200);
  assert.equal(probes.count, 1);
});

test("board_ShouldHideClosedItemsUntilAsked_WhenSignedIn", async () => {
  const { get, post, signIn } = setup();
  const cookie = await signIn();
  await post("/issues", { kind: "bug", title: "Poring bites" }, cookie);
  await post("/issues", { kind: "feature", title: "Long done" }, cookie);
  await post("/issues/2/comments", { body: "Live", status: "done" }, cookie);

  const open = await (await get("/board", cookie)).text();
  assert.match(open, /<a href="\/issues\/1">Poring bites<\/a>/);
  assert.doesNotMatch(open, /Long done/);
  assert.match(open, /<a href="\/board\?closed=1">Show closed \(1\)<\/a>/);
  assert.match(await (await get("/board?closed=1", cookie)).text(), /<a href="\/issues\/2">Long done<\/a>/);
  const item = await (await get("/issues/1", cookie)).text();
  assert.match(item, /<a href="\/community" class="here" aria-current="page"><svg[^]*?<\/svg>Community<\/a>/);
  assert.match(item, /<p class="band-title">Board<\/p>/);
});

test("layout_ShouldListTheRestUnderMore_WhenSignedIn", async () => {
  const { get, signIn } = setup();
  const cookie = await signIn();
  const body = await (await get("/updates", cookie)).text();
  const more = body.match(/<details class="drop more">[^]*?<\/details>/)?.[0] ?? "";
  assert.match(more, /<summary class="here">More<\/summary>/);
  // Ascendancy, Quests and Ranking are there too, shown only when the bar is too narrow for them.
  assert.deepEqual([...more.matchAll(/<a href="([^"]+)"( class="squeeze")?/g)].map((link) => link[1] + (link[2] ?? "")),
    ['/ascendancy class="squeeze"', '/quests class="squeeze"', '/records class="squeeze"', "/acts", "/community", "/bonuses",
      "/market", "/uniques", "/atlas", "/relics", "/download"]);
  // Board, Events and Updates are reached from the Community page, which is marked while you're on one of them.
  assert.match(more, /<a href="\/community" aria-current="page">Community<\/a>/);
  assert.doesNotMatch(body, /<a href="\/(board|events|updates)"[^>]*><svg/);
});

test("layout_ShouldMarkMoreForANarrowBar_WhenGivenASqueezedSectionsPage", async () => {
  const { get, signIn } = setup();
  const cookie = await signIn();
  const body = await (await get("/quests", cookie)).text();
  assert.match(body, /<summary class="squeeze-here">More<\/summary>/);
  assert.match(body, /<a href="\/quests" class="squeeze" aria-current="page">Quests<\/a>/);
});

test("guide_ShouldHideAFeaturesGuide_WhenTheAccountHasNotMetTheFeature", async () => {
  const { get, signIn, store } = setup();
  assert.equal((await get("/guide/sun-coins")).status, 404);
  const cookie = await signIn();
  store.accountNumberVars.set(2000000, new Map([["#A2SunCoin", [1]]]));
  assert.equal((await get("/guide/sun-coins", cookie)).status, 404);
  assert.doesNotMatch(await (await get("/guide", cookie)).text(), /Sun Coins/);
  store.accountNumberVars.set(2000000, new Map([["#A2SunCoin", [2]]]));
  assert.equal((await get("/guide/sun-coins", cookie)).status, 200);
  assert.match(await (await get("/guide", cookie)).text(), /Sun Coins/);
});

test("guide_ShouldCountTheTrovesOfEachKind_WhenTheAccountHasOpenedSome", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  assert.equal((await get("/guide/troves", cookie)).status, 404);
  store.accountNumberVars.set(2000000, new Map([["#Troves", [6, 4, 0, 2]]]));
  const body = await (await get("/guide/troves", cookie)).text();
  assert.match(body, /opened 6: Coin Pot 4, Shard Geode 0, Smith&#39;s Stash 2, Stray Parcel 0, Trophy Post 0, King&#39;s Hoard 0\./);
});

test("guide_ShouldCountTheMornings_WhenTheAccountHasBeenToMorrow", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  store.accountNumberVars.set(2000000, new Map([["#ExpAtCap", [75_000_000_000]]]));
  assert.equal((await get("/guide/morrow", cookie)).status, 404);
  store.accountNumberVars.set(2000000, new Map([["#Morrow", [1]], ["#ExpAtCap", [75_000_000_000]], ["#MwJob", [3, 0, 1]], ["#MwGifts", [1]]]));
  const body = await (await get("/guide/morrow", cookie)).text();
  assert.match(body, /You have 2 Mornings to give, and the next one is 50% full\. You(?:&#39;|')ve given 4 of 60: a storehouse \(3 of 5\), a kitchen \(0 of 5\), a bell \(1 of 5\)/);
});

test("guide_ShouldCountTheWins_WhenTheAccountHasBeatenADrawing", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  store.accountNumberVars.set(2000000, new Map([["#Features", [512]], ["#MeantHeat", [3]]]));
  assert.equal((await get("/guide/as-meant", cookie)).status, 404);
  store.accountNumberVars.set(2000000, new Map([["#Features", [1024]], ["#MeantHeat", [3]], ["#MeantWins", [4]], ["#MeantBest", [3]],
    ["#MeantFill", [90]]]));
  const body = await (await get("/guide/as-meant", cookie)).text();
  assert.match(body, /beaten the Lady 4 times \(best heat: 3\), and Hall Light is 25% of the way to certain\./);
  assert.match(body, /beaten the Sun King yet\./);
  assert.match(body, /beaten the Queen yet\. Heat 4 is the hottest you can pick\./);
});

test("guide_ShouldOpenOnlyForItsOwnBit_WhenTheFeatureIsOneOfABitmask", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  store.accountNumberVars.set(2000000, new Map([["#Features", [128 + 63]]]));
  assert.equal((await get("/guide/training", cookie)).status, 404);
  store.accountNumberVars.set(2000000, new Map([["#Features", [64]]]));
  assert.equal((await get("/guide/training", cookie)).status, 200);
});

test("character_ShouldListItsTrainingTests_WhenItHasTakenSome", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  const charId = CHARACTER.charId;
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  assert.doesNotMatch(await (await get(`/characters/${charId}`, cookie)).text(), /id="training"/);
  store.trainingLogs.set(charId, ["1766700000|1|512|15360|1200|Level 80, Medium Fire 2 Dragon, Boss, shots from afar",
    "1766600000|0|12345|370350|40000|Level 80, Large Earth 1 Brute, Normal, DEF 102, MDEF 38"]);
  const body = (await (await get(`/characters/${charId}`, cookie)).text()).replace(/\s+/g, " ");
  assert.match(body, /Medium Fire 2 Dragon, Boss, shots from afar<\/td> <td>512 taken<\/td><td>15,360<\/td> <td>1,200<\/td>/);
  assert.match(body, /DEF 102, MDEF 38<\/td> <td>12,345 dealt<\/td><td>370,350<\/td> <td>40,000<\/td>/);
});

test("layout_ShouldLeaveOutTheMoreMenu_WhenSignedOut", async () => {
  const { get } = setup();
  assert.doesNotMatch(await (await get("/guide")).text(), /class="drop more"/);
});

test("login_ShouldSetSessionAndShowHome_WhenGivenCorrectPassword", async () => {
  const { get, signIn, store } = setup();
  store.online = [{ name: "Zeny<Hoarder>", classId: 4010, baseLevel: 99, jobLevel: 70, map: "prontera", power: 2450 },
    { name: "Fresh", classId: 0, baseLevel: 1, jobLevel: 1, map: "a1_camp", power: null }];
  const cookie = await signIn();
  assert.match(cookie, /^session=/);

  const body = await (await get("/", cookie)).text();
  assert.match(body, /TestRO/);
  assert.match(body, /Map down/);
  assert.match(body, /Zeny&lt;Hoarder&gt;<\/strong>\s*\(High Wizard 99\/70, power 2450,\s*prontera\)/);
  assert.match(body, /Fresh<\/strong>\s*\(Novice 1\/1,\s*a1_camp\)/);
});

test("login_ShouldRejectAndThenRateLimit_WhenGivenWrongPasswords", async () => {
  const { post } = setup();
  for (let i = 0; i < 3; i++) assert.equal((await post("/login", { userid: "zach", password: "nope" })).status, 400);
  const blocked = await post("/login", { userid: "zach", password: "correct-horse" });
  assert.equal(blocked.status, 429);
});

test("login_ShouldReject_WhenAccountIsBlocked", async () => {
  const { post, store } = setup();
  store.addAccount("banned", "correct-horse", { state: 5 });
  assert.equal((await post("/login", { userid: "banned", password: "correct-horse" })).status, 400);
});

test("post_ShouldBeRefused_WhenOriginIsAnotherSite", async () => {
  const { post, signIn, store } = setup();
  const cookie = await signIn();
  const response = await post("/issues", { kind: "bug", title: "Forged" }, cookie, "https://evil.test");
  assert.equal(response.status, 403);
  assert.equal(store.issues.length, 0);
});

test("issues_ShouldCreateCommentAndMoveStatus_WhenSignedIn", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();

  const created = await post("/issues", { kind: "bug", title: "Poring <script>", body: "It bites" }, cookie);
  assert.equal(created.headers.get("location"), "/issues/1");
  assert.deepEqual([store.issues[0].authorName, store.issues[0].status], ["zach", "open"]);

  await post("/issues/1/comments", { body: "Confirmed fixed", status: "done" }, cookie);
  assert.equal(store.issues[0].status, "done");
  assert.deepEqual([store.comments[0].statusFrom, store.comments[0].statusTo], ["open", "done"]);

  const page = await (await get("/issues/1", cookie)).text();
  assert.match(page, /Poring &lt;script&gt;/);
  assert.match(page, /moved this to <strong>Done<\/strong>/);
  assert.doesNotMatch(page, /Poring <script>/);
});

test("issues_ShouldShowError_WhenGivenInvalidForm", async () => {
  const { post, signIn, store } = setup();
  const cookie = await signIn();
  const response = await post("/issues", { kind: "bug", title: "" }, cookie);
  assert.equal(response.status, 400);
  assert.match(await response.text(), /Give it a title/);
  assert.equal(store.issues.length, 0);
});

test("issue_ShouldReturnNotFound_WhenGivenUnknownId", async () => {
  const { get, signIn } = setup();
  const cookie = await signIn();
  assert.equal((await get("/issues/99", cookie)).status, 404);
  assert.equal((await get("/issues/abc", cookie)).status, 404);
});

test("changePassword_ShouldStoreMd5AndEndOtherSessions_WhenGivenValidPasswords", async () => {
  const { get, post, signIn, store } = setup();
  const oldCookie = await signIn();
  const otherBrowser = await signIn();

  const response = await post("/account/password",
    { current: "correct-horse", next: "battery-staple", confirm: "battery-staple" }, oldCookie);
  assert.equal(response.status, 200);
  assert.equal(store.accounts[0].passwordHash, md5Hex("battery-staple"));

  const newCookie = (response.headers.get("set-cookie") ?? "").split(";")[0];
  assert.equal((await get("/board", newCookie)).status, 200);
  assert.equal((await get("/board", otherBrowser)).status, 302);
});

test("changePassword_ShouldRefuse_WhenCurrentPasswordWrongOrConfirmationDiffers", async () => {
  const { post, signIn, store } = setup();
  const cookie = await signIn();
  const original = store.accounts[0].passwordHash;
  const wrong = await post("/account/password", { current: "nope", next: "battery-staple", confirm: "battery-staple" }, cookie);
  assert.match(await wrong.text(), /current password is wrong/);
  const mismatch = await post("/account/password",
    { current: "correct-horse", next: "battery-staple", confirm: "battery-stapler" }, cookie);
  assert.match(await mismatch.text(), /don&#39;t match|don't match/);
  assert.equal(store.accounts[0].passwordHash, original);
});

test("createAccount_ShouldStorePlayerAndShowPasswordOnce_WhenGmGivesNewUsername", async () => {
  const { get, post, signIn, store } = setup();
  store.accounts[0].groupId = 99;
  const cookie = await signIn();
  assert.match(await (await get("/account", cookie)).text(), /href="\/accounts\/new"/);
  assert.equal((await get("/accounts/new", cookie)).status, 200);

  const response = await post("/accounts", { userid: "new_friend", sex: "F" }, cookie);
  assert.equal(response.status, 200);
  const created = store.accounts.find((a) => a.userid === "new_friend");
  assert.ok(created);
  assert.equal(created.sex, "F");
  assert.equal(created.groupId, 0);
  const password = /Password: <code>([^<]+)<\/code>/.exec(await response.text())?.[1] ?? "";
  assert.equal(created.passwordHash, md5Hex(password));
});

test("createAccount_ShouldRefuse_WhenGivenTakenOrInvalidUsername", async () => {
  const { post, signIn, store } = setup();
  store.accounts[0].groupId = 99;
  const cookie = await signIn();
  const taken = await post("/accounts", { userid: "zach", sex: "M" }, cookie);
  assert.equal(taken.status, 400);
  assert.match(await taken.text(), /already taken/);
  const invalid = await post("/accounts", { userid: "no spaces", sex: "M" }, cookie);
  assert.equal(invalid.status, 400);
  assert.equal(store.accounts.length, 1);
});

test("createAccount_ShouldNotExist_WhenSignedInAsPlayer", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  assert.doesNotMatch(await (await get("/account", cookie)).text(), /accounts\/new/);
  assert.equal((await get("/accounts/new", cookie)).status, 404);
  assert.equal((await post("/accounts", { userid: "sneaky", sex: "M" }, cookie)).status, 404);
  assert.equal(store.accounts.length, 1);
});

test("authCheck_ShouldAllowOnlySignedInPlayers_WhenCaddyAsksBeforeServingDownloads", async () => {
  const { get, signIn } = setup();
  assert.equal((await get("/auth/check")).status, 302);
  assert.equal((await get("/auth/check", await signIn())).status, 204);
});

test("downloadPage_ShouldListFilesAndInstructions_WhenSignedIn", async () => {
  const { get, signIn } = setup();
  const body = await (await get("/download", await signIn())).text();
  assert.match(body, /<a href="\/downloads\/client\.zip">client\.zip<\/a>/);
  assert.match(body, /4\.6 GB/);
  assert.match(body, /C:\\Games\\TestRO/);
  assert.match(body, /Add an exclusion/);
  assert.match(body, /Fixing a missing game/);
  assert.match(body, /Override high DPI scaling behavior/);
});

test("updatesPage_ShouldShowReleasesRoadmapAndWaitingItems_WhenFilesExist", async () => {
  const directory = await mkdtemp(join(tmpdir(), "updates-"));
  try {
    await writeFile(join(directory, "released.tsv"),
      "2026-12-11T23:35:26-05:00\tAdd a Christmas <Present>\n2026-12-10T09:00:00-05:00\tFix the Act 1 camp\n");
    await writeFile(join(directory, "ROADMAP.md"),
      "# Roadmap\n\n## In progress\n\n- Act cards (#22)\n\n## Next\n\n- Combat shrines (#44)\n");
    const { get, post, signIn } = setup(directory);
    const cookie = await signIn();
    await post("/issues", { kind: "bug", title: "Poring bites" }, cookie);
    await post("/issues/1/comments", { body: "Fixed, please check", status: "awaiting_feedback" }, cookie);
    await post("/issues", { kind: "feature", title: "Still open" }, cookie);

    const body = await (await get("/updates", cookie)).text();
    assert.match(body, /<a href="\/community" class="here" aria-current="page"><svg[^]*?<\/svg>Community<\/a>/);
    assert.match(body,
      /Add a Christmas &lt;Present&gt;<\/div>\s*<div class="muted"><time datetime="2026-12-12T04:35:26.000Z">/);
    assert.ok(body.indexOf("Add a Christmas") < body.indexOf("Fix the Act 1 camp"));
    assert.match(body, /<h2>In progress<\/h2>\s*<ul><li>Act cards \(<a href="\/issues\/22">#22<\/a>\)<\/li><\/ul>/);
    assert.match(body, /<h2>Next<\/h2>\s*<ul><li>Combat shrines \(<a href="\/issues\/44">#44<\/a>\)<\/li><\/ul>/);
    assert.match(body, /<a href="\/issues\/1">Poring bites<\/a>/);
    assert.doesNotMatch(body, /Still open/);
    assert.doesNotMatch(body, /Nothing recorded yet/);
  } finally {
    await rm(directory, { recursive: true });
  }
});

test("updatesPage_ShouldShowFallbacks_WhenFilesAreMissing", async () => {
  const { get, signIn } = setup();
  const body = await (await get("/updates", await signIn())).text();
  assert.equal(body.match(/Nothing recorded yet\./g)?.length, 3);
  assert.match(body, /Nothing is awaiting feedback\./);
});

test("updatesPage_ShouldRedirectToLogin_WhenNotSignedIn", async () => {
  const { get } = setup();
  const response = await get("/updates");
  assert.equal(response.status, 302);
  assert.equal(response.headers.get("location"), "/login");
});

const PNG = Uint8Array.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a, 1, 2, 3]);
const PDF_BYTES = new TextEncoder().encode("%PDF-1.7\n");

function multipart(fields: Record<string, string>, files: File[]) {
  const form = new FormData();
  for (const [name, value] of Object.entries(fields)) form.append(name, value);
  for (const file of files) form.append("files", file);
  return form;
}

test("files_ShouldBeStoredShownAndServed_WhenAttachedToIssueAndComment", async () => {
  const { get, signIn, store, upload } = setup();
  const cookie = await signIn();

  await upload("/issues", multipart({ kind: "bug", title: "Black screen" }, [new File([PNG], "screen.png")]), cookie);
  const commented = await upload("/issues/1/comments", multipart({ body: "", status: "open" },
    [new File([PNG], "again.png"), new File([PDF_BYTES], "Mage's plan.pdf")]), cookie);
  assert.equal(commented.status, 302);
  assert.deepEqual(store.files.map((f) => [f.issueId, f.commentId, f.name]),
    [[1, null, "screen.png"], [1, 1, "again.png"], [1, 1, "Mage's plan.pdf"]]);

  const page = await (await get("/issues/1", cookie)).text();
  assert.match(page, /<img src="\/files\/1" alt="screen.png"/);
  assert.match(page, /<img src="\/files\/2" alt="again.png"/);
  assert.match(page, /<li><a href="\/files\/3">Mage&#39;s plan.pdf<\/a><\/li>/);

  const image = await get("/files/1", cookie);
  assert.equal(image.headers.get("content-type"), "image/png");
  assert.equal(image.headers.get("x-content-type-options"), "nosniff");
  assert.equal(image.headers.get("content-disposition"), null);
  assert.deepEqual(new Uint8Array(await image.arrayBuffer()), PNG);

  const pdf = await get("/files/3", cookie);
  assert.equal(pdf.headers.get("content-type"), "application/pdf");
  assert.equal(pdf.headers.get("content-disposition"), "attachment; filename*=UTF-8''Mage%27s%20plan.pdf");
  assert.deepEqual(new Uint8Array(await pdf.arrayBuffer()), PDF_BYTES);
});

test("files_ShouldBeRefused_WhenNotSignedInOrUnknown", async () => {
  const { get, signIn } = setup();
  assert.equal((await get("/files/1")).status, 302);
  assert.equal((await get("/files/1", await signIn())).status, 404);
});

test("upload_ShouldBeRefused_WhenGivenUnsupportedFileOrTooLargeBody", async () => {
  const { signIn, store, upload } = setup();
  const cookie = await signIn();
  const fake = await upload("/issues", multipart({ kind: "bug", title: "x" }, [new File(["<svg>"], "x.svg")]), cookie);
  assert.equal(fake.status, 400);
  assert.match(await fake.text(), /x\.svg isn(&#39;|')t an image/);

  const huge = new File([new Uint8Array(30 * 1024 * 1024)], "huge.png");
  assert.equal((await upload("/issues", multipart({ kind: "bug", title: "x" }, [huge]), cookie)).status, 413);
  assert.equal(store.issues.length, 0);
});

test("static_ShouldServeTheSitePicturesForADay_WhenGivenTheirPath", async () => {
  const { get } = setup();
  const response = await get("/static/hero-960.jpg");
  assert.equal(response.status, 200);
  assert.equal(response.headers.get("content-type"), "image/jpeg");
  assert.equal(response.headers.get("cache-control"), "public, max-age=86400");
});

test("layout_ShouldShowTheSectionsHeadingInTheBand_WhenGivenASectionsOwnPage", async () => {
  const { get } = setup();
  const body = await (await get("/guide")).text();
  assert.match(body, /<div class="page-head">[^]*?<h1>Guide<\/h1><svg class="flourish"[^]*?<\/svg><p>How the/);
  assert.equal(body.match(/<h1/g)?.length, 1);
});

test("layout_ShouldNameTheSectionInTheBand_WhenGivenAPageWithinIt", async () => {
  const { get } = setup();
  const body = await (await get("/guide/first-steps")).text();
  assert.match(body, /<p class="band-title">Guide<\/p><svg class="flourish"[^]*?<\/svg><\/div><\/div><\/div>\s*<main>/);
  assert.match(body, /<h1>First steps<\/h1>/);
});

test("databaseItem_ShouldSayWhereToFindIt_WhenGivenAUniqueTheHuntDataKnows", async () => {
  const { get } = setup();
  const body = await (await get("/database/items/61010")).text();
  assert.match(body, /<h2>Where to find it<\/h2>\s*<p>Drops from any monster of level 1 to 40\./);
  assert.match(body, /<li>Greenwood Road \(Act 1, power 150\)<\/li>/);
  assert.match(body, /And 2 more places with stronger monsters\./);
  assert.doesNotMatch(await (await get("/database/items/4001")).text(), /Where to find it/);
  const scripted = await (await get("/database/items/61011")).text();
  assert.match(scripted, /<h2>Where to find it<\/h2>\s*<p>[^<]*<\/p>\s*<ul class="files"><li>\s*Hill Wolf \(level 20\): 0\.06% each kill,/);
  assert.match(scripted, /each kill,\s*in Wolfrun Hills \(Act 1, power 120\)\s*<\/li>/);
});

test("hunt_ShouldRedirectToTheDatabase_WhenGivenAnOldHuntLink", async () => {
  const { get } = setup();
  const redirect = async (path: string) => (await get(path)).headers.get("location");
  assert.equal(await redirect("/hunt?q=club"), "/database/items/61010");
  assert.equal(await redirect("/hunt?q=Poring%20Card"), "/database/items/4001");
  assert.equal(await redirect("/hunt?q=excalibur"), "/database?q=excalibur");
  assert.equal(await redirect("/hunt"), "/database");
  assert.equal((await get("/hunt")).status, 301);
});

test("database_ShouldListMatchingItems_WhenGivenPartOfANameWithoutSigningIn", async () => {
  const { get } = setup();
  const response = await get("/database?q=card");
  assert.equal(response.status, 200);
  const body = await response.text();
  assert.match(body, /<a href="\/database\/items\/4001">Poring Card<\/a>/);
  assert.doesNotMatch(body, /Jellopy/);
  assert.match(body, /1 item matches\./);
});

test("database_ShouldListItemsWithTheLinesThatMatched_WhenSearchingEffects", async () => {
  const { get } = setup();
  const body = await (await get("/database?kind=items&in=effects&q=maxhp")).text();
  assert.match(body, /<option value="effects" selected>Effects<\/option>/);
  assert.match(body, /Poring Card<\/a>.*?<div class="muted"><mark>MaxHP<\/mark> \+100<\/div><\/td>\s*<td>Card/);
  assert.match(body, /1 item matches\./);
  const none = await (await get("/database?kind=items&in=effects&q=knife")).text();
  assert.match(none, /No items have &quot;knife&quot; in their effects\./);
});

test("databaseEntry_ShouldOfferASearchOfItsKind_WhenGivenAnItemMonsterOrMap", async () => {
  const { get } = setup();
  for (const [path, kind] of [["/database/items/909", "items"], ["/database/monsters/1002", "monsters"],
    ["/database/maps/a1_rift3", "maps"]]) {
    const body = await (await get(path)).text();
    assert.match(body, new RegExp(`<a\\s+href="/database\\?kind=${kind}" class="here" aria-current="true">`));
    assert.match(body, new RegExp(`<form method="get" action="/database"><div class="row">\\s*<input type="hidden" `
      + `name="kind" value="${kind}">\\s*<input name="q" value="" [^>]*?width: auto;">`));
  }
  assert.match(await (await get("/database")).text(), /<input name="q" value="" [^>]*?width: auto;" autofocus>/);
});

test("database_ShouldKeepThePickedFilters_WhenListingWithoutASearch", async () => {
  const { get } = setup();
  const body = await (await get("/database?kind=items&q=&in=&type=weapon&slot=weapon&from=&to=10")).text();
  assert.match(body, /<option value="weapon" selected>Weapons<\/option>/);
  assert.match(body, /<input type="number" name="to" [^>]*?value="10"/);
  assert.match(body, /2 items match\./);  // the Knife can't be had
  assert.match(body, /Brawler&#39;s Club<\/a><\/td>\s*<td>Mace \(weapon\)<div class="muted">Weapon<\/div><\/td>/);
  assert.match(await (await get("/database?type=ammo")).text(), /No items match these filters\./);
  assert.doesNotMatch(await (await get("/database?kind=maps")).text(), /aria-label="Lowest/);
});

test("database_ShouldSearchMonsters_WhenGivenMonstersKind", async () => {
  const { get } = setup();
  const body = await (await get("/database?kind=monsters&q=lun")).text();
  assert.match(body, /<a href="\/database\/monsters\/1063">Lunatic<\/a>/);
  assert.doesNotMatch(body, /\/database\/monsters\/1002/);
});

test("database_ShouldLeaveOutWhatPlayersCantGet_WhenSearching", async () => {
  const { get } = setup();
  const body = await (await get("/database?q=knife")).text();
  assert.match(body, /No items have &quot;knife&quot; in their names\./);
  assert.doesNotMatch(body, /\/database\/items\/1201/);
  assert.doesNotMatch(await (await get("/database?kind=monsters&q=poring")).text(), /\/database\/monsters\/1002"/);
});

test("databaseItem_ShouldSaySearchLeavesItOut_WhenNothingGivesIt", async () => {
  const { get } = setup();
  const response = await get("/database/items/1201");
  assert.equal(response.status, 200);
  assert.match(await response.text(), /Nothing in the game gives this item, so search leaves it out\./);
  assert.doesNotMatch(await (await get("/database/items/909")).text(), /search leaves it out/);
});

test("database_ShouldSayWhetherAnEntrysEventIsRunningOrItStaysAllYear_WhenItBelongsToAnEvent", async () => {
  const december = setup(undefined, PARAGON, () => DECEMBER);
  assert.match(await (await december.get("/database/monsters/1063")).text(),
    /Lunatic <span class="pill up">Christmas event running<\/span><\/h1>/);
  assert.match(await (await december.get("/database?kind=monsters&q=lun")).text(),
    /Lunatic<\/a> <span class="pill up">Christmas event running<\/span>/);
  const march = setup(undefined, PARAGON, () => MARCH);
  assert.match(await (await march.get("/database/items/4001")).text(),
    /Poring Card <span class="pill up">Christmas event over, still here<\/span><\/h1>/);
  assert.match(await (await march.get("/database/items/60018")).text(),
    /Costume Antlers <span class="pill muted">Christmas event over<\/span><\/h1>/);
  assert.doesNotMatch(await (await march.get("/database/monsters/1002")).text(), /event over/);
});

test("databaseMonster_ShouldSaySearchLeavesItOut_WhenNothingSpawnsIt", async () => {
  const { get } = setup();
  assert.match(await (await get("/database/monsters/1002")).text(),
    /This monster doesn&#39;t appear anywhere in the game, so search leaves it out\./);
  assert.doesNotMatch(await (await get("/database/monsters/1063")).text(), /search leaves it out/);
});

test("databaseItem_ShouldShowStatsDescriptionAndDroppers_WhenGivenAnId", async () => {
  const { get } = setup();
  const card = await (await get("/database/items/4001")).text();
  assert.match(card, /MaxHP <span style="color: #0000ff">\+100<\/span>/);
  assert.match(card, /<br>/);
  assert.match(card,
    /monsters\/1002">Poring<\/a> <span class="pill up">In an open rift<\/span><\/td><td>1<\/td><td>0.1%<\/td>/);
  const knife = await (await get("/database/items/1201")).text();
  assert.match(knife, /<h1>Knife \[3\]<\/h1>/);
  assert.match(knife, /Dagger \(weapon\)/);
  assert.match(knife, /<dt>Attack<\/dt><dd>17<\/dd>/);
  assert.match(knife, /Monsters of level 1 to 24 can drop it,\s+often with random bonuses/);
  assert.doesNotMatch(knife, /drop list/);
  assert.match(await (await get("/database/items/60052")).text(),
    /No monster on the server's maps has it on its drop list\./);
});

test("databaseItem_ShouldLinkItsAlbumSet_WhenGivenACardInOne", async () => {
  const { get } = setup(undefined, PARAGON, undefined, { database: loadDatabase(), acts: loadActs() });
  const set = async (item: number) => /<dt>Album set<\/dt><dd>(.*?)<\/dd>/.exec(
    await (await get(`/database/items/${item}`)).text())?.[1].replaceAll("&amp;", "&");
  assert.equal(await set(4001), '<a href="/journal?tab=album&card=4001#binder">Poring Family</a>');
  assert.equal(await set(63801), '<a href="/journal?tab=album&card=63801#binder">Greenwood Road</a>');
  assert.equal(await set(4515), undefined);
});

test("databaseItem_ShouldListMonstersThatDropItOnAQuest_WhenGivenAQuestDrop", async () => {
  const { get } = setup();
  const body = await (await get("/database/items/909")).text();
  assert.match(body, /Lunatic<\/a><\/td><td>1<\/td><td>30% <span class="muted">only while on the quest <em>Spoiled/);
  assert.doesNotMatch(body, /No monster on the server's maps/);
});

test("databaseItem_ShouldListWhatAsksForIt_WhenGivenAnItemThatHasUses", async () => {
  const { get } = setup();
  const body = await (await get("/database/items/909")).text();
  assert.match(body, /<h2>Used for<\/h2>[^]*?Hatter: <a href="\/database\/items\/1201">Knife<\/a><\/td><td>30, with 2/);
  assert.match(body, /Poring Card<\/a> and 20,000 zeny<\/td><td>Act 1 camp<\/td>/);
  assert.match(body,
    /Trade: Quinn&#39;s trade<\/td><td>—<\/td><td>Quinn, Hunter&#39;s Rest<br><span class="muted">one a day/);
  assert.doesNotMatch(body, /Obtained from/);
});

test("databaseItem_ShouldListWhereItComesFrom_WhenGivenAnItemWithSources", async () => {
  const { get } = setup();
  const body = await (await get("/database/items/1201")).text();
  assert.match(body,
    /<h2>Obtained from<\/h2>[^]*?<td>Hatter<\/td><td>1<\/td><td>30 <a href="\/database\/items\/909">Jellopy<\/a>, 2/);
  assert.match(body, /Quest: The Road Out<\/td><td>2<\/td><td>—<\/td><td>Camp Elder, Hunter&#39;s Rest<\/td>/);
  assert.match(body, /No quest, crafting job or trade asks for it\./);
});

test("databaseItem_ShouldSayWhereTheAccountKeepsIt_WhenSignedIn", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }, { ...CHARACTER, charId: 150001, name: "Kestrel",
    accountId: 2000000 }, { ...CHARACTER, charId: 150002, name: "Stranger", accountId: 2000001 }];
  store.storages.set(2000000, [{ ...STACK, amount: 7 }, { ...STACK, itemId: 4001, amount: 9 }]);
  store.storageTabs.set(2000000, [[], [], [], [{ ...STACK, amount: 4 }], [{ ...STACK, amount: 6 }]]);
  store.lockers.set(2000000, [{ id: 5, name: "Loot", slots: 100, kinds: 0 }]);
  store.inventories.set(150000, [{ ...STACK, amount: 2 }, { ...STACK, equip: 16 }]);
  store.carts.set(150001, [{ ...STACK, amount: 1200 }]);
  store.inventories.set(150002, [{ ...STACK, amount: 7 }]);
  const body = await (await get("/database/items/909", await signIn())).text();
  assert.match(body, /<strong>You have 1,220:<\/strong> 7 in Kafra storage, 4 in your locker "Gear Locker", /);
  assert.match(body, /4 in your locker "Gear Locker", 6 in your locker "Loot", 3 on Suyin \(1 equipped\), 1,200 in Kestrel's cart\./);
  assert.doesNotMatch(body, /Stranger/);
});

test("databaseItem_ShouldCountCopiesWithOtherSlots_WhenTheAccountHasThem", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.storages.set(2000000, [{ ...STACK, itemId: 680101 }]);
  store.inventories.set(150000, [{ ...STACK, itemId: 61010 }, { ...STACK, itemId: 680101, equip: 2 }]);
  const body = await (await get("/database/items/61010", await signIn())).text();
  assert.match(body, /<strong>You have 3:<\/strong> 2 on Suyin \(1 equipped\), 1 in Kafra storage\./);
});

test("databaseItem_ShouldSayYouHaveNone_WhenSignedInWithoutIt", async () => {
  const { get, signIn } = setup();
  assert.match(await (await get("/database/items/909", await signIn())).text(), /You have none\./);
});

test("databaseItem_ShouldNotSayWhatYouHave_WhenSignedOut", async () => {
  const { get } = setup();
  assert.doesNotMatch(await (await get("/database/items/909")).text(), /You have/);
});

test("crafting_ShouldAskToSignInAndShowTheTables_WhenSignedOut", async () => {
  const { get } = setup();
  const body = await (await get("/crafting")).text();
  assert.match(body, /<a href="\/login">Sign in<\/a> to see how many/);
  assert.match(body, /<option value="0" selected>Melee weapons<\/option>/);
  assert.match(body,
    /<td>STR, AGI, VIT, INT, DEX, LUK<\/td>\s*<td>[\d.]+%<\/td>\s*<td>5 to 10<\/td>\s*<td>8 to 12<\/td>/);
  assert.match(body,
    /Weapon element <span class="muted">\(one per item\)<\/span><\/td>\s*<td>[\d.]+%<\/td>\s*<td>—<\/td>\s*<td>—</);
  assert.match(body, /<td>\+4<\/td><td>Always<\/td>/);
  assert.match(body, /<td>\+5<\/td><td>75%<\/td>\s*<td>2 × <a href="\/database\/items\/60052">Tempering Stone<\/a><\/td>\s*<td>25,000 zeny<\/td>/);
  assert.doesNotMatch(body, /<th>With /);
});

test("crafting_ShouldShowRefinedBonusesAndOwnEffects_WhenGivenARefinedUnique", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.inventories.set(150000, [{ ...STACK, itemId: 61010, equip: 2, refine: 4, options: [[1, 100], [9, 5]] }]);
  const body = await (await get("/crafting", await signIn())).text();
  assert.match(body, /<span>MaxHP \+140 <span class="refined">\(\+40 from refining\)<\/span><\/span>/);
  assert.match(body, /<span>MaxHP \+7% <span class="refined">\(\+2% from refining\)<\/span><\/span>/);
  assert.match(body,
    /<h4>Built-in effects<\/h4><ul class="bonus-list"><li><span>Knocks the wind out of anyone<\/span><\/li><\/ul>/);
});

test("crafting_ShouldShowAUniquesRollsAgainstTheirBest_WhenItIsRefined", async (t) => {
  const rolls = CRAFTING.uniqueRolls[61010];
  t.after(() => { CRAFTING.uniqueRolls[61010] = rolls; });
  CRAFTING.uniqueRolls[61010] = [[1, 200], [9, 5]];
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.inventories.set(150000, [{ ...STACK, itemId: 61010, equip: 2, refine: 4, options: [[1, 100], [9, 5]] }]);
  const body = await (await get("/crafting", await signIn())).text();
  assert.match(body, /MaxHP \+140 [^]*?<span\s+class="muted">Rolled 100 of up to 200<\/span>/);
  assert.match(body, /MaxHP \+7% [^]*?<span\s+class="muted">Rolled 5 of up to 5<\/span>/);
  assert.match(body, /Bonus quality: Good/);
});

test("crafting_ShouldSayARollIsPastItsBest_WhenTheUniqueIsAncient", async (t) => {
  const rolls = CRAFTING.uniqueRolls[61010];
  t.after(() => { CRAFTING.uniqueRolls[61010] = rolls; });
  CRAFTING.uniqueRolls[61010] = [[1, 200]];
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.inventories.set(150000, [{ ...STACK, itemId: 61010, equip: 2, options: [[1, 230]] }]);
  assert.match(await (await get("/crafting", await signIn())).text(), />Rolled 230, past the usual best of 200<\/span>/);
});

test("crafting_ShouldNameWhatRaisedASetPiecesBonus_WhenItIsRefinedAndRankedUp", async (t) => {
  t.after(() => [62048, 62059].forEach((id) => DATABASE.item.delete(id)));
  const { get, signIn, store } = setup();
  const piece = (id: number, type: string, bonus: string) => DATABASE.item.set(id, { id, name: `Set ${type}`, type,
    weight: 1, description: ["^8A2BC2Tier 5 Set^000000", "Its story.", `^2E8B57${bonus}^000000`] });
  piece(62048, "ShadowGear", "DEF +5 for each refine level");
  piece(62059, "Armor", "DEF +10");
  CRAFTING.refine.amounts[62059] = [10];
  const ranks = Array(1060).fill(0);
  ranks[1048] = ranks[1059] = 5;
  store.accountNumberVars.set(2000000, new Map([["#UniqueRank", ranks]]));
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  const worn = async (itemId: number) => {
    store.inventories.set(150000, [{ ...STACK, itemId, equip: 16, refine: 10 }]);
    return (await get("/crafting", await signIn())).text();
  };
  // Refining raises shadow gear's bonuses, but not other set pieces'.
  assert.match(await worn(62048), /DEF \+50 <span class="refined">\(\+50 from refining and rank 5\)/);
  assert.match(await worn(62059), /DEF \+15 <span class="refined">\(\+5 from rank 5\)/);
});

test("crafting_ShouldShowTheWorkbenchBeforeAFoldedPouch_WhenSignedIn", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  const body = await (await get("/crafting", await signIn())).text();
  assert.match(body, /<h2>Workbench<\/h2>[^]*<h2>Material pouch<\/h2>\s*<details><summary>Your shards/);
});

test("crafting_ShouldCountTheAccountsMaterialsAndHeldCatalystsOnly_WhenSignedIn", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.storages.set(2000000, [{ ...STACK, amount: 5 }]);
  store.inventories.set(150000, [{ ...STACK, amount: 2 }]);
  const cookie = await signIn();
  let body = await (await get("/crafting", cookie)).text();
  assert.match(body, /Jellopy<\/a><\/td>\s*<td>7<\/td>\s*<td>5 in Kafra storage, 2 on Suyin<\/td>/);
  assert.match(body, /Poring Card<\/a><\/td>\s*<td><span class="muted">None<\/span><\/td>/);
  assert.doesNotMatch(body, /Knife<\/a>/);
  assert.doesNotMatch(body, /refine bonus/);
  assert.match(body, /<h3>Shards<\/h3><ul class="pouch">(?:(?!<\/ul>)[^])*<span>Jellopy<\/span>/);
  assert.doesNotMatch(body, /<h3>Catalysts<\/h3>/);
  store.carts.set(150000, [{ ...STACK, itemId: 1201 }]);
  body = await (await get("/crafting", cookie)).text();
  assert.match(body, /Knife<\/a><\/td>\s*<td>1<\/td>\s*<td>1 in Suyin's cart<\/td>/);
  assert.match(body, /<h3>Catalysts<\/h3><ul class="pouch">[^]*?<span>Knife<\/span>[^]*?<\/ul>/);
});

test("crafting_ShouldAskToSignInForTheArsenal_WhenSignedOut", async () => {
  const { get } = setup();
  assert.match(await (await get("/crafting")).text(), /to see\s+each of your characters' gear/);
});

test("crafting_ShouldShowTheChosenCharactersWornGearAndItsJobs_WhenSignedIn", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }, { ...CHARACTER, charId: 150001, name: "Kestrel",
    accountId: 2000000, online: false }];
  // A +4 Knife with one bonus, and a costume, which the Artisan leaves out.
  store.inventories.set(150000, [{ ...STACK, itemId: 1201, equip: 2, refine: 4, options: [[1, 100]] },
    { ...STACK, equip: 0x400 }]);
  const body = await (await get("/crafting?pool=2&tier=3", await signIn())).text();
  assert.match(body, /<a href="\/crafting\?char=150001&amp;pool=2&amp;tier=3#arsenal">Kestrel<\/a>/);
  assert.match(body, /<input type="hidden" name="char" value="150000">/);
  assert.match(body,
    /<label for="gear-2"><span class="db-icon"><\/span><span><strong>\+4 Knife<\/strong><span\s+class="muted">Weapon · Tier 1/);
  assert.match(body, /<h3>\+4 <a href="\/database\/items\/1201">/);
  assert.match(body, /<span class="tag">Tier 1<\/span><span class="tag">Weapon<\/span><span class="tag">Magic<\/span>/);
  // Max HP's tier 1 drop range is 150 to 300, so shards reach 375.
  assert.match(body, /<span>MaxHP \+100<\/span><span\s+class="muted">100 of up to 375<\/span>/);
  assert.match(body, /<h4>Card slots \(0 of 3\)<\/h4>/);
  assert.match(body, /Refine to \+5<\/label>/);
  assert.match(body, /<th scope="row">Chance<\/th><td>75%<\/td>/);
  assert.doesNotMatch(body, /Costume/);
  assert.match(await (await get("/crafting?char=150001", await signIn())).text(),
    /Kestrel isn't wearing anything the Artisan works on\./);
});

test("crafting_ShouldOpenTheGearJobAndTabTheQueryNames_WhenGivenThem", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  // A +4 Knife and a Guard: each item's first job and the first tab open unless the query picks others.
  store.inventories.set(150000, [{ ...STACK, itemId: 1201, equip: 2, refine: 4 },
    { ...STACK, itemId: 2101, equip: 32 }]);
  let body = await (await get("/crafting", cookie)).text();
  assert.match(body, /id="gear-2" checked>/);
  assert.match(body, /id="tab-trade" checked>/);
  assert.doesNotMatch(body, /id="job-2-refine" checked>/);
  body = await (await get("/crafting?gear=2&job=refine&tab=refining", cookie)).text();
  assert.match(body, /id="job-2-refine" checked>/);
  assert.match(body, /id="tab-refining" checked>/);
  assert.doesNotMatch(body, /id="tab-trade" checked>/);
  assert.match(body, /#gear-32:checked ~ \* #gear-32-pane \{ display: block; \}/);
  body = await (await get("/crafting?gear=32", cookie)).text();
  assert.match(body, /id="gear-32" checked>/);
  assert.doesNotMatch(body, /id="gear-2" checked>/);
});

test("crafting_ShouldPlaceTheWornGearAroundTheCharacter_WhenGivenThePaperDoll", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  // A +4 Knife held in both hands and a helm worn as upper and middle headgear: each fills two of the doll's slots.
  store.inventories.set(150000, [{ ...STACK, itemId: 1201, equip: 0x22, refine: 4 },
    { ...STACK, itemId: 2101, equip: 0x300 }, { ...STACK, itemId: 62047, equip: 0x10000 }]);
  const body = await (await get("/crafting", await signIn())).text();
  // The list shows first; the doll is a second view of the same picks.
  assert.match(body, /id="equip-list" checked>/);
  assert.match(body, /id="equip-doll">/);
  assert.match(body, /<label for="equip-list">List<\/label><label\s+for="equip-doll">Paper doll<\/label>/);
  const doll = body.slice(body.indexOf(`id="equip-doll-pane"`), body.indexOf(`<div class="bench-panes">`));
  assert.match(doll, /<div><div class="look" aria-hidden="true"><img src="\/img\/look\/body\/F4010_1.png"/);
  assert.deepEqual([...doll.matchAll(/(?:label for="(gear-\d+)"|class="slot") title="([^"]+)"/g)]
    .map((m) => `${m[1] ?? "empty"} ${m[2]}`), ["gear-768 Upper headgear: item 2101",
    "gear-768 Middle headgear: item 2101", "empty Lower headgear: nothing", "gear-34 Weapon: +4 Knife",
    "empty Accessory: nothing", "empty Garment: nothing", "empty Armor: nothing", "gear-34 Shield: +4 Knife",
    "empty Footgear: nothing", "empty Accessory: nothing", "empty Shadow weapon: nothing",
    "empty Shadow shield: nothing", "gear-65536 Shadow armor: Warcry Shadow Armor", "empty Shadow footgear: nothing",
    "empty Shadow accessory: nothing", "empty Shadow accessory: nothing"]);
  assert.match(doll, /<label for="doll-gear">General<\/label><label\s+for="doll-shadow">Shadow<\/label>/);
  assert.match(body, /#doll-shadow:checked ~ \* #doll-shadow-pane \{ display: block; \}/);
});

test("crafting_ShouldAddUpWhatTheGearGives_WhenGivenWornGear", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.inventories.set(150000, [{ ...STACK, itemId: 61010, equip: 2, refine: 4, options: [[1, 100], [9, 5]] },
    { ...STACK, itemId: 1201, equip: 0x20, options: [[1, 60]] }]);
  const body = await (await get("/crafting", await signIn())).text();
  assert.match(body, /<ul class="totals"><li>Max HP \+200<\/li><li>Max HP \+7%<\/li><\/ul>/);
  assert.match(body, /<li><span>Knocks the wind out of anyone <span class="muted">\([^)]+\)<\/span>/);
});

test("crafting_ShouldSayWhyNoShardTakes_WhenGivenACorruptedItem", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.inventories.set(150000, [{ ...STACK, itemId: 1201, equip: 2, options: [[CRAFTING.corruptions[0], 5]] }]);
  const body = await (await get("/crafting", await signIn())).text();
  assert.match(body, /It's corrupted, so no shard or Essence will change it again\./);
  assert.doesNotMatch(body, /id="job-2-\d+"/);
  assert.match(body, /id="job-2-refine" checked>/);
});

test("relics_ShouldShowWhatEachRewardTakes_WhenSignedOut", async () => {
  const { get } = setup();
  const body = await (await get("/relics")).text();
  assert.match(body, /<a href="\/login">Sign in<\/a> to see your relics/);
  // 30 relics at 2 a clear are 15 clears, and 15 runs of 10 minutes take 2.5 hours.
  assert.match(body, /<td>15 clears, 2\.5 hours<\/td>/);
  assert.match(body, /And 300,000 zeny, at the Hatter in Hunter&#39;s Rest/);
  // 24 relics at 3 a clear, without hours: the tower's one clear says too little about its length.
  assert.match(body, /<td>8 clears<\/td>/);
  assert.doesNotMatch(body, /<form method="post" action="\/relics/);
});

test("relics_ShouldCountTheBagStorageAndLockers_WhenSignedIn", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000, online: false }];
  store.itemHoldings = async () => [
    { itemId: 909, place: "storage", tab: 0, character: null, amount: 8, equipped: 0 },
    { itemId: 909, place: "locker", tab: 4, locker: "Gear Locker", character: null, amount: 1, equipped: 0 },
    { itemId: 909, place: "locker", tab: 5, locker: "Loot", character: null, amount: 2, equipped: 0 },
    { itemId: 909, place: "inventory", tab: 0, character: CHARACTER.name, amount: 4, equipped: 0 },
    { itemId: 909, place: "inventory", tab: 0, character: "Someone Else", amount: 100, equipped: 0 },
    { itemId: 4001, place: "inventory", tab: 0, character: CHARACTER.name, amount: 1, equipped: 0 }];
  const body = await (await get("/relics", cookie)).text();
  assert.match(body, /: 15 of 30</);
  assert.match(body, /: 10 of 10</);
  assert.match(body, /Not enough yet/);
  assert.match(body, /<input type="hidden" name="item" value="61010">/);
  assert.doesNotMatch(body, /<input type="hidden" name="item" value="1201">/);
});

test("relics_ShouldOfferNoTrade_WhenTheRewardsPlainItemIsNotInTheBag", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000, online: false }];
  store.itemHoldings = async () => [
    { itemId: 909, place: "storage", tab: 0, character: null, amount: 10, equipped: 0 },
    { itemId: 4001, place: "storage", tab: 0, character: null, amount: 1, equipped: 0 }];
  const body = await (await get("/relics", cookie)).text();
  assert.match(body, /: 10 of 10</);
  assert.doesNotMatch(body, /<input type="hidden" name="item" value="61010">/);
});

test("relics_ShouldQueueAndTakeBackATrade_WhenItsCharacterIsOffline", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000, online: false }];
  const bought = await post("/relics/trade", { char: "150000", kind: "RelicBuy", item: "1201" }, cookie);
  assert.equal(bought.headers.get("location"), "/relics?char=150000#requests");
  await post("/relics/trade", { char: "150000", kind: "RelicDust", item: "909", amount: "3" }, cookie);
  assert.deepEqual(store.requests.map((r) => [r.accountId, r.charId, r.kind, r.arg]),
    [[2000000, 150000, "RelicBuy", "1201"], [2000000, 150000, "RelicDust", "909,3"]]);
  assert.match(await (await get("/relics", cookie)).text(), /15 Shard Dust for 3 Jellopy<\/span>/);
  const cancelled = await post("/relics/cancel", { request: String(store.requests[0].id) }, cookie);
  assert.equal(cancelled.status, 302);
  assert.deepEqual(store.requests.map((r) => r.kind), ["RelicDust"]);
});

test("relics_ShouldRefuseTheTrade_WhenGivenWhatTheGuideDoesNotTradeOrAnotherAccountsCharacter", async () => {
  const { post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }, { ...CHARACTER, charId: 150001, accountId: 2000001 }];
  for (const fields of [{ char: "150000", kind: "RelicBuy", item: "60018" },
    { char: "150000", kind: "RelicDust", item: "1201", amount: "1" },
    { char: "150000", kind: "RelicDust", item: "909", amount: "0" },
    { char: "150000", kind: "ShardBuy", item: "909", amount: "1" },
    { char: "150001", kind: "RelicBuy", item: "1201" }]) {
    assert.equal((await post("/relics/trade", fields as Record<string, string>, cookie)).status, 400);
  }
  assert.equal(store.requests.length, 0);
});

test("relics_ShouldQueueAnUpgrade_WhenTheWornBootsCanTakeIt", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000, online: false }];
  store.inventories.set(150000, [{ ...STACK, itemId: 22000, equip: 0x40, uniqueId: "77", cards: [0, 0, 0, 4814] }]);
  const body = await (await get("/relics", cookie)).text();
  assert.match(body, /<option value="1,1">Stat: Item 22001, for 15 /);
  assert.match(body, /<option value="3,0">Enchant: Spell, tier 2 \(Item 4813\), for 25 /);
  // The power comes after the last tier.
  assert.doesNotMatch(body, /<option value="4,0">/);
  const send = (uid: string, upgrade: string) =>
    post("/relics/trade", { char: "150000", kind: "RelicBoots", uid, upgrade }, cookie);
  assert.equal((await send("77", "4,0")).status, 400);
  assert.equal((await send("78", "2,0")).status, 400);
  assert.equal((await send("77", "2,0")).status, 302);
  assert.deepEqual(store.requests.map((r) => [r.kind, r.arg]), [["RelicBoots", "77,2,0"]]);
  assert.match(await (await get("/relics", cookie)).text(), /Temporal Boots: a card slot<\/span>/);
});

test("relics_ShouldOfferNoUpgrade_WhenTheCharacterIsTooLowForAStat", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  store.inventories.set(150000, [{ ...STACK, itemId: 2499, equip: 0x40, uniqueId: "77", cards: [0, 0, 0, 0] }]);
  for (const [baseLevel, offered] of [[98, false], [99, true]] as const) {
    store.characters = [{ ...CHARACTER, accountId: 2000000, online: false, baseLevel }];
    const body = await (await get("/relics", cookie)).text();
    assert.equal(body.includes('<option value="1,0">'), offered);
    assert.equal(body.includes("need base level 99 to wear"), !offered);
  }
});

test("relics_ShouldTradeCandyCanes_WhenSantasShopIsClosed", async () => {
  for (const [now, status, kinds] of [[MARCH, 302, ["CaneDust"]], [DECEMBER, 400, []]] as const) {
    const { post, signIn, store } = setup(undefined, undefined, () => now);
    const cookie = await signIn();
    store.characters = [{ ...CHARACTER, accountId: 2000000, online: false }];
    const sent = await post("/relics/trade", { char: "150000", kind: "RelicDust", item: "60016", amount: "7" }, cookie);
    assert.equal(sent.status, status);
    assert.deepEqual(store.requests.map((r) => r.kind), kinds);
  }
});

test("relics_ShouldKeepTheTrade_WhenItsCharacterIsOnline", async () => {
  const { post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000, online: true }];
  await post("/relics/trade", { char: "150000", kind: "RelicBuy", item: "1201" }, cookie);
  const refused = await post("/relics/cancel", { request: String(store.requests[0].id) }, cookie);
  assert.equal(refused.status, 400);
  assert.match(await refused.text(), /already applying that trade/);
  assert.equal(store.requests.length, 1);
});

test("crafting_ShouldQueueATradeForTheChosenCharacter_WhenGivenATrade", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000, online: false }];
  const response = await post("/crafting/trade", { char: "150000", kind: "ShardBuy", shard: "909", amount: "3" },
    cookie);
  assert.equal(response.status, 302);
  assert.equal(response.headers.get("location"), "/crafting?char=150000&tab=trade#requests");
  assert.deepEqual(store.requests.map((r) => [r.accountId, r.charId, r.kind, r.arg]),
    [[2000000, 150000, "ShardBuy", "909,3"]]);
  const body = await (await get("/crafting", cookie)).text();
  assert.match(body, /<option value="909">4 Jellopys for 1 Knife<\/option>/);
  assert.match(body, /3 Jellopys for 30 Poring Card<\/span>\s*<span class="muted">Waiting for Suyin to log in\./);
});

test("crafting_ShouldRefuseTheTrade_WhenGivenTheLastShardOrAnotherAccountsCharacter", async () => {
  const { post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }, { ...CHARACTER, charId: 150001, accountId: 2000001 }];
  const last = await post("/crafting/trade", { char: "150000", kind: "ShardUp", shard: "1201", amount: "1" }, cookie);
  assert.equal(last.status, 400);
  assert.match(await last.text(), /That trade isn&#39;t valid/);
  const theirs = await post("/crafting/trade", { char: "150001", kind: "ShardBuy", shard: "909", amount: "1" }, cookie);
  assert.equal(theirs.status, 400);
  assert.equal(store.requests.length, 0);
});

test("crafting_ShouldTakeBackAWaitingTrade_WhenItsCharacterIsOffline", async () => {
  const { post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000, online: false }];
  await post("/crafting/trade", { char: "150000", kind: "ShardUp", shard: "909", amount: "2" }, cookie);
  const response = await post("/crafting/cancel", { request: String(store.requests[0].id) }, cookie);
  assert.equal(response.status, 302);
  assert.equal(store.requests.length, 0);
});

test("crafting_ShouldKeepTheTradeAndReloadUntilItsSaved_WhenItsCharacterIsOnline", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  await post("/crafting/trade", { char: "150000", kind: "ShardBuy", shard: "909", amount: "1" }, cookie);
  assert.match(await (await get("/crafting", cookie)).text(), /setTimeout\(\(\) => location\.reload\(\), 3000\)/);
  const response = await post("/crafting/cancel", { request: String(store.requests[0].id) }, cookie);
  assert.equal(response.status, 400);
  assert.match(await response.text(), /Suyin is online/);
  assert.equal(store.requests.length, 1);
  Object.assign(store.requests[0], { state: "done", message: "10 Shard Dust for 1 Jellopy.", doneAt: new Date(0) });
  const body = await (await get("/crafting", cookie)).text();
  assert.doesNotMatch(body, /location\.reload/);
  assert.match(body, /<span class="notice">10 Shard Dust for 1 Jellopy\.<\/span>/);
});

test("crafting_ShouldSendARefineToTheSafeLevel_WhenGivenAnItemThatCantFail", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000, online: false }];
  store.inventories.set(150000, [{ ...STACK, itemId: 1201, equip: 2, refine: 1 }]);
  const response = await post("/crafting/refine",
    { char: "150000", slots: "2", item: "1201", level: "1", uid: "0", go: "1" }, cookie);
  assert.equal(response.status, 302);
  assert.equal(response.headers.get("location"), "/crafting?char=150000&gear=2&job=refine#requests");
  assert.deepEqual(store.requests.map((r) => [r.charId, r.kind, r.arg]), [[150000, "Refine", "2,1201,1,0,1,0"]]);
  assert.match(await (await get("/crafting", cookie)).text(),
    /Refine the \+1 Knife to \+4 in one go<\/span>\s*<span class="muted">Waiting for Suyin to log in\./);
});

test("crafting_ShouldOfferASealOnlyWhenAFailureTakesALevel_WhenGivenARefine", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.inventories.set(150000, [{ ...STACK, itemId: 1201, equip: 2, refine: 4 }]);
  let card = await (await get("/crafting", cookie)).text();
  assert.match(card, /It stays \+4\.<\/td>/);
  assert.doesNotMatch(card, /name="seal"/);
  assert.doesNotMatch(card, /in one\s+go<\/button>/);
  store.inventories.set(150000, [{ ...STACK, itemId: 1201, equip: 2, refine: 5 }]);
  card = await (await get("/crafting", cookie)).text();
  assert.match(card, /It falls to \+4\. With a item 60056 it stays\s+\+5 and the seal is used up\.<\/td>/);
  assert.match(card, /<input type="checkbox" name="seal" value="1"> Use a/);
  const fields = { char: "150000", slots: "2", item: "1201", level: "5", uid: "0" };
  await post("/crafting/refine", fields, cookie);
  await post("/crafting/refine", { ...fields, seal: "1" }, cookie);
  assert.deepEqual(store.requests.map((r) => r.arg), ["2,1201,5,0,0,0", "2,1201,5,1,0,0"]);
});

test("crafting_ShouldCountFailuresAndAnyThirdClassAreasStones_WhenRefiningPastPlusTen", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.inventories.set(150000, [{ ...STACK, itemId: 1201, equip: 2, refine: 10, uniqueId: "77" },
    { ...STACK, itemId: 60420, amount: 1 }, { ...STACK, itemId: 60422, amount: 2 },
    { ...STACK, itemId: 60056, amount: 1 }]);
  store.fails.set("77", 2);
  const card = await (await get("/crafting", cookie)).text();
  // +11 works 25% of the time, and each of the two failures adds 5%.
  assert.match(card, /<td>35%, including 10% for failing its last 2 tries<\/td>/);
  assert.match(card, /the seal is used up\. Its next try&#39;s chance goes up by 5%\.<\/td>/);
  assert.match(card, /item 60420, item 60421, item 60422, item 60538, item 60556, item 60578, item 60728, item 60782, item 60815 or item 60850 ×2 <span class="muted">\(3 → 1\)<\/span>/);
  assert.match(card, /<input type="checkbox" name="seal" value="1" checked> Use a/);
});

test("crafting_ShouldQueueASaleForShardDust_WhenGivenSpareSeals", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000, online: false }];
  await post("/crafting/trade", { char: "150000", kind: "StoneSell", shard: "60056", amount: "2" }, cookie);
  assert.deepEqual(store.requests.map((r) => [r.kind, r.arg]), [["StoneSell", "60056,2"]]);
  assert.match(await (await get("/crafting", cookie)).text(), /150 Poring Card for 2 item 60056s/);
});

test("crafting_ShouldSellOnlyOutgrownAreasStonesForMarks_WhenGivenAThirdClassLevel", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000, baseLevel: 115, online: false }];
  store.marks.set(2000000, 30);
  const tab = (await (await get("/crafting?tab=marks", cookie)).text()).split('<section id="marks">')[1].split("</section>")[0];
  assert.match(tab, /You have <strong>30 Marks<\/strong>/);
  assert.match(tab, /<option value="60420">/);
  assert.doesNotMatch(tab, /<option value="6042[12]">/);
  assert.match(tab, /min="1" max="2"/);
  const response = await post("/crafting/trade", { char: "150000", kind: "StoneMarks", shard: "60420", amount: "2" }, cookie);
  assert.equal(response.headers.get("location"), "/crafting?char=150000&tab=marks#requests");
  assert.deepEqual(store.requests.map((r) => [r.kind, r.arg]), [["StoneMarks", "60420,2"]]);
  assert.match(await (await get("/crafting", cookie)).text(), /2 item 60420s for 24 Marks/);
});

test("crafting_ShouldShowWhatTheRefineGivesNowAndAtTheNextLevel_WhenGivenRefinedGear", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.inventories.set(150000, [{ ...STACK, itemId: 1201, equip: 2, refine: 4 }]);
  const card = await (await get("/crafting", cookie)).text();
  assert.match(card, /<dt>Refine bonus<\/dt><dd>\+8 ATK<\/dd>/);
  assert.match(card, /It goes to \+5\. Its refine bonus becomes \+10 ATK\./);
});

test("crafting_ShouldRefuseTheRefine_WhenGivenALevelOrUniqueIdTheWornItemDoesntHave", async () => {
  const { post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.inventories.set(150000, [{ ...STACK, itemId: 1201, equip: 2, refine: 4, uniqueId: "77" }]);
  for (const [level, uid] of [["3", "77"], ["4", "78"]]) {
    const response = await post("/crafting/refine", { char: "150000", slots: "2", item: "1201", level, uid }, cookie);
    assert.equal(response.status, 400);
    assert.match(await response.text(), /That refine isn&#39;t valid/);
  }
  assert.equal(store.requests.length, 0);
});

test("crafting_ShouldAskBeforeAQuickPullAndSendASafeOne_WhenGivenWornGearWithCards", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.inventories.set(150000, [{ ...STACK, itemId: 1201, equip: 2, cards: [4001, 0, 0, 0], uniqueId: "5" }]);
  // One card at base level 99: 99 × 99 × 5 zeny quick, four times that safe.
  const card = await (await get("/crafting", cookie)).text();
  assert.match(card, /Pull its card\s+safely<\/button> <span class="muted">196,020 zeny<\/span>/);
  assert.match(card, /Quick pull<\/button> <span class="muted">49,005 zeny<\/span>/);
  const fields = { char: "150000", slots: "2", item: "1201", uid: "5", quick: "49005" };
  const asked = await post("/crafting/pull", fields, cookie);
  assert.equal(asked.status, 200);
  assert.match(await asked.text(), /15% of the\s+time the cards crumble\. A safe pull/);
  assert.equal(store.requests.length, 0);
  const refused = await post("/crafting/pull", { ...fields, uid: "6", safe: "1" }, cookie);
  assert.equal(refused.status, 400);
  assert.match(await refused.text(), /id="job-2-pull" checked>/);
  const stale = await post("/crafting/pull", { ...fields, quick: "40000", safe: "1" }, cookie);
  assert.match(await stale.text(), /That pull&#39;s fee changed since the page was shown/);
  assert.equal((await post("/crafting/pull", { ...fields, safe: "1" }, cookie)).headers.get("location"),
    "/crafting?char=150000&gear=2&job=pull#requests");
  await post("/crafting/pull", { ...fields, confirm: "1" }, cookie);
  assert.deepEqual(store.requests.map((r) => r.arg), ["2,1201,5,1,196020", "2,1201,5,0,49005"]);
});

test("crafting_ShouldSendAShardCraftWithThePricesShown_WhenGivenWornGear", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  // Jellopy plays the Awakening Shard, which works on a Normal item.
  store.inventories.set(150000, [{ ...STACK, itemId: 1201, equip: 2, uniqueId: "77" }, { ...STACK, amount: 3 }]);
  store.storages.set(2000000, [{ ...STACK, amount: 2 }]);
  const card = await (await get("/crafting", cookie)).text();
  assert.match(card, /Use a\s+Jellopy<\/button>/);
  assert.match(card, /Jellopy ×1 <span class="muted">\(5 → 4\)<\/span>/);
  const offerPrice = /name="offerPrice"\s+value="(\d*)"/.exec(card)?.[1] ?? "missing";
  const fields = { char: "150000", slots: "2", item: "1201", uid: "77", options: "", lockPrice: "", offerPrice,
    shard: "909" };
  assert.match(await (await post("/crafting/craft", { ...fields, offerPrice: "1" }, cookie)).text(),
    /Suyin&#39;s gear or its prices changed since the page was shown/);
  const locked = await (await post("/crafting/craft", { ...fields, lock: "0" }, cookie)).text();
  assert.match(locked, /A lock only works with a Turmoil or Radiant Shard/);
  assert.match(locked, /id="job-2-909" checked>/);
  assert.equal(store.requests.length, 0);
  assert.equal((await post("/crafting/craft", fields, cookie)).headers.get("location"),
    "/crafting?char=150000&gear=2&job=909#requests");
  assert.deepEqual(store.requests.map((r) => [r.kind, r.arg]), [["Craft", "2,1201,77,909,-1,-1,0"]]);
  assert.match(await (await get("/crafting", cookie)).text(), /Use a Jellopy on the Knife<\/span>/);
});

test("crafting_ShouldSendTheLockAndOfferingPricesTogether_WhenGivenATurmoilCraft", async () => {
  const { post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  // A tier 1 Knife with two bonuses: a lock costs 5,000 zeny and the offering (catalyst 1, after the Knife) 10,000.
  store.inventories.set(150000, [{ ...STACK, itemId: 1201, equip: 2, uniqueId: "77", options: [[1, 5], [9, 3]] }]);
  const fields = { char: "150000", slots: "2", item: "1201", uid: "77", options: "1,5,9,3", lockPrice: "5000",
    offerPrice: "10000" };
  assert.match(await (await post("/crafting/craft", { ...fields, shard: "60005", catalyst: "1" }, cookie)).text(),
    /Only a shard that adds or swaps a bonus takes a catalyst/);
  await post("/crafting/craft", { ...fields, shard: "60004", lock: "0", catalyst: "1" }, cookie);
  assert.deepEqual(store.requests.map((r) => r.arg), ["2,1201,77,60004,0,1,15000,1,5,9,3"]);
});

test("crafting_ShouldSendTwoCatalystsAndThreeShards_WhenGivenAPickOfThree", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.inventories.set(150000, [{ ...STACK, itemId: 1201, equip: 2, uniqueId: "77" }, { ...STACK, amount: 3 },
    { ...STACK, itemId: 1201, amount: 2 }]);
  const card = await (await get("/crafting", cookie)).text();
  assert.match(card, /value="0\+0">2 Knifes: 2 in 3 chance, 3 possible bonuses<\/option>/);
  const fields = { char: "150000", slots: "2", item: "1201", uid: "77", options: "", lockPrice: "",
    offerPrice: /name="offerPrice"\s+value="(\d*)"/.exec(card)?.[1] ?? "missing", shard: "909" };
  assert.match(await (await post("/crafting/craft", { ...fields, catalyst: "0+1" }, cookie)).text(),
    /That craft isn&#39;t valid|That craft isn't valid/);
  await post("/crafting/craft", { ...fields, catalyst: "0+0", shards: "3" }, cookie);
  assert.deepEqual(store.requests.map((r) => r.arg), ["2,1201,77,909*3,-1,0+0,0"]);
  assert.match(await (await get("/crafting", cookie)).text(),
    /Use 3 Jellopys on the Knife, with 2 Knifes, to choose from three bonuses/);
});

test("crafting_ShouldShowThePickOfThreeAndSendTheChoice_WhenGivenAWaitingOffer", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  // The pick is for the second of two like items, so the bonus that goes is the one saved with it.
  store.inventories.set(150000, [{ ...STACK, itemId: 1201, equip: 32, uniqueId: "76", options: [[1, 5], [97, 8]] },
    { ...STACK, itemId: 1201, equip: 2, uniqueId: "77", options: [[1, 5], [9, 3]] }]);
  store.characterArrayVars.set(150000, new Map([["CraftOffer", [1201, 2, 2, 9, 3, 1, 40, 97, 12]]]));
  const card = await (await get("/crafting", cookie)).text();
  assert.match(card, /<h2>Choose a bonus<\/h2>/);
  assert.match(card, /in place of <strong>MaxHP \+3%<\/strong>/);
  assert.match(card, /name="pick"\s+value="1">MaxHP \+40<\/button>/);
  const craft = { char: "150000", slots: "2", item: "1201", uid: "77", options: "1,5,9,3", shard: "60005" };
  assert.match(await (await post("/crafting/craft", craft, cookie)).text(), /still waiting for you to choose/);
  const keep = { char: "150000", pick: "2", bonuses: "1,40,97,12" };
  assert.match(await (await post("/crafting/keep", { ...keep, bonuses: "1,41,97,12" }, cookie)).text(),
    /Those bonuses aren/);
  assert.match(await (await post("/crafting/keep", { ...keep, pick: "3" }, cookie)).text(), /Those bonuses aren/);
  await post("/crafting/keep", keep, cookie);
  assert.deepEqual(store.requests.map((r) => [r.kind, r.arg]), [["CraftKeep", "2,1,40,97,12"]]);
});

test("crafting_ShouldAskBeforeCorruptingAndSendAUniqueReroll_WhenGivenAUnique", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  // The Stepless Sandals (unique 61001) can still roll their second bonus higher; their power is set, so no prices.
  store.inventories.set(150000, [{ ...STACK, itemId: 61001, equip: 64, uniqueId: "78",
    options: [[4, 10], [22, 12], [1, 300]] }]);
  const card = await (await get("/crafting", cookie)).text();
  assert.match(card, /name="shard" value="60005"/);
  assert.match(card, /name="shard" value="60007"/);
  assert.match(card, /Its power is set, so most shards won't take to it\./);
  const fields = { char: "150000", slots: "64", item: "61001", uid: "78", options: "4,10,22,12,1,300", lockPrice: "",
    offerPrice: "" };
  const asked = await post("/crafting/craft", { ...fields, shard: "60007" }, cookie);
  assert.equal(asked.status, 200);
  assert.match(await asked.text(), /Corruption is a gamble/);
  assert.match(await (await post("/crafting/craft", { ...fields, shard: "60004" }, cookie)).text(),
    /That craft isn&#39;t valid/);
  assert.equal(store.requests.length, 0);
  await post("/crafting/craft", { ...fields, shard: "60007", confirm: "1" }, cookie);
  await post("/crafting/craft", { ...fields, shard: "60005" }, cookie);
  assert.deepEqual(store.requests.map((r) => r.arg),
    ["64,61001,78,60007,-1,-1,0,4,10,22,12,1,300", "64,61001,78,60005,-1,-1,0,4,10,22,12,1,300"]);
});

test("crafting_ShouldPreviewAndSendAReforge_WhenGivenAWornItemWithABonus", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000, baseLevel: 110 }];
  store.quests.set(150000, [{ questId: 90404, state: 2, counts: [0, 0, 0] }]);
  store.reforged.set(2000000, [1]);
  store.inventories.set(150000, [{ ...STACK, itemId: 1201, equip: 2, refine: 7, uniqueId: "77", options: [[3, 9]] },
    { ...STACK, itemId: 60420, amount: 3 }]);
  const card = await (await get("/crafting?gear=2&job=reforge", cookie)).text();
  assert.match(card, /Re-forge to Emberfall/);
  assert.match(card, /item 60420 ×3 <span class="muted">\(3 → 0\)<\/span>/);
  assert.match(card, /Half price, since your account has already taken gear for this slot that far/);
  // STR is 5 to 10 at tier 1 and 15 to 30 at Emberfall.
  assert.match(card, /27 <span class="muted">\(currently 9\)<\/span>/);
  const fields = { char: "150000", slots: "2", item: "1201", uid: "77", step: "1", stones: "3" };
  for (const changed of [{ uid: "78" }, { step: "2" }, { stones: "6" }]) {
    const refused = await post("/crafting/reforge", { ...fields, ...changed }, cookie);
    assert.equal(refused.status, 400);
    assert.match(await refused.text(), /That re-forge isn&#39;t valid/);
  }
  assert.equal(store.requests.length, 0);
  assert.equal((await post("/crafting/reforge", fields, cookie)).headers.get("location"),
    "/crafting?char=150000&gear=2&job=reforge#requests");
  assert.deepEqual(store.requests.map((r) => [r.kind, r.arg]), [["Reforge", "2,1201,77,1,3"]]);
  assert.match(await (await get("/crafting", cookie)).text(), /Re-forge the Knife to Emberfall<\/span>/);
});

test("crafting_ShouldSayWhatBlocksTheReforge_WhenTheCharacterIsntReady", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  store.inventories.set(150000, [{ ...STACK, itemId: 1201, equip: 2, options: [[3, 9]] },
    { ...STACK, itemId: 60420, amount: 9 }]);
  const card = async (baseLevel: number) => {
    store.characters = [{ ...CHARACTER, accountId: 2000000, baseLevel }];
    return (await get("/crafting?gear=2&job=reforge", cookie)).text();
  };
  assert.match(await card(110), /has to beat the Valkyrie Queen in Act 5 first\.[^]*?disabled>Re-forge to Emberfall/);
  store.quests.set(150000, [{ questId: 90404, state: 2, counts: [0, 0, 0] }]);
  assert.match(await card(104), /Emberfall gear takes base level 105, and[^]*?disabled>Re-forge to Emberfall/);
  assert.doesNotMatch(await card(105), /disabled>Re-forge to Emberfall/);
});

test("crafting_ShouldAskBeforeMovingABonusIntoAUniqueAndSendIt_WhenGivenAFittingPiece", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  const option = CRAFTING.families[0].options[0];
  store.inventories.set(150000, [{ ...STACK, itemId: 61503, equip: 4, uniqueId: "78" },
    { ...STACK, itemId: 2503, options: [[option, 1]] }]);
  const card = await (await get("/crafting?gear=4&job=fuse", cookie)).text();
  assert.match(card, /action="\/crafting\/fuse"/);
  const bonus = `2503,${option},${option}:1 `;
  assert.ok(card.includes(`value="${bonus}"`), card.match(/<option value="2503[^>]*>/)?.[0]);
  const fields = { char: "150000", slots: "4", item: "61503", uid: "78", options: "", to: "0", bonus };
  assert.match(await (await post("/crafting/fuse", fields, cookie)).text(), /The piece it comes from is gone for good/);
  assert.match(await (await post("/crafting/fuse", { ...fields, bonus: `2503,${option},${option}:9 `, confirm: "1" },
    cookie)).text(), /That move isn&#39;t valid/);
  // A second slot needs +20.
  assert.equal((await post("/crafting/fuse", { ...fields, to: "1", confirm: "1" }, cookie)).status, 400);
  assert.equal(store.requests.length, 0);
  await post("/crafting/fuse", { ...fields, confirm: "1" }, cookie);
  assert.deepEqual(store.requests.map((r) => [r.kind, r.arg]),
    [["Fuse", `4,61503,78,0,0,0,${CRAFTING.lockPrices[4]},${bonus}`]]);
});

test("crafting_ShouldMoveABonusOverTheOnePicked_WhenGivenOrdinaryGear", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  const [first, second, third] = CRAFTING.families[0].options;
  store.inventories.set(150000, [{ ...STACK, itemId: 2503, equip: 4, uniqueId: "78", options: [[first, 1], [second, 1]] },
    { ...STACK, itemId: 2503, options: [[second, 1], [third, 1]] }]);
  const card = await (await get("/crafting?gear=4&job=fuse", cookie)).text();
  assert.match(card, /Bonus to replace/);
  // Without the Shard Dust it takes, the button is off.
  assert.match(card, /<button type="submit" disabled>Move it/);
  const pick = (option: number) => `2503,${option},${second}:1 ${third}:1 `;
  const fields = { char: "150000", slots: "4", item: "2503", uid: "78", options: `${first},1,${second},1`, to: "0",
    bonus: pick(third), confirm: "1" };
  assert.match(await (await post("/crafting/fuse", { ...fields, bonus: pick(second) }, cookie)).text(),
    /The item already has that bonus/);
  assert.match(await (await post("/crafting/fuse", { ...fields, options: `${first},2,${second},1` }, cookie)).text(),
    /gear changed since the page was shown/);
  assert.equal(store.requests.length, 0);
  await post("/crafting/fuse", fields, cookie);
  assert.deepEqual(store.requests.map((r) => [r.kind, r.arg]),
    [["Fuse", `4,2503,78,0,${first},1,${CRAFTING.lockPrices[4] * CRAFTING.move.locks},${pick(third)}`]]);
  // One sent before #229 had no bonus to replace, and still reads right.
  store.requests[0].arg = `4,2503,78,0,300000,${pick(third)}`;
  assert.match(await (await get("/crafting", cookie)).text(), /Move (?!Bonus undefined)[^<]* from the (?!item)/);
});

test("uniques_ShouldListCelestialOnesFirstAndNarrowBySearchTierAndClass_WhenSignedOut", async () => {
  const { get } = setup();
  const listed = async (query: string) => [...(await (await get(`/uniques${query}`)).text())
    .matchAll(/<a href="\/database\/items\/(\d+)"/g)].map((link) => Number(link[1]));
  // Then the shadow gear, leaving out a piece the item database doesn't have.
  assert.deepEqual(await listed(""), [61503, 62047]);
  assert.deepEqual(await listed("?tier=0"), [61587, 61503, 61010, 62047]);
  assert.deepEqual(await listed("?tier=6"), [61587]);
  assert.deepEqual(await listed("?tier=0&class=Rune+Knight"), [61587]);
  assert.deepEqual(await listed("?tier=1"), [61010]);
  assert.deepEqual(await listed("?tier=0&class=Genetic"), []);
  // Only a Monk can wear the club, and it takes the enabler for its skill.
  assert.deepEqual(await listed("?tier=0&wearer=Knight"), [61587, 61503, 62047]);
  assert.match(await (await get("/uniques?tier=1&wearer=Monk")).text(), /As Monk, pairs with:.*?Teaching Spear/s);
  assert.doesNotMatch(await (await get("/uniques?tier=1")).text(), /Teaching Spear/);
  assert.deepEqual(await listed("?tier=0&q=mace"), [61010]);
  assert.deepEqual(await listed("?tier=0&q=second+image"), [61503]);
  assert.deepEqual(await listed("?q=warcry+shadows"), [62047]);
  assert.match(await (await get("/uniques?q=warcry")).text(), /No uniques match, but some shadow gear does/);
  assert.deepEqual(await listed("?q=refine+level"), [62047]);
  const body = await (await get("/uniques")).text();
  assert.match(body, /525 Marks/);
  assert.doesNotMatch(body, /\/uniques\/buy/);
});

test("uniques_ShouldListEveryOneAClassCanWear_WhenGivenATierWithMoreThanAPageOfThem", async () => {
  const club = UNIQUES.uniques.find((unique) => unique.id === 61010)!;
  const { get } = setup(undefined, undefined, undefined,
    { uniques: { ...UNIQUES, uniques: Array(DATABASE_RESULTS + 1).fill(club) } });
  const shown = async (query: string) => (await (await get(`/uniques${query}`)).text())
    .split('<a href="/database/items/61010"').length - 1;
  assert.equal(await shown("?tier=1&wearer=Monk"), DATABASE_RESULTS + 1);
  assert.equal(await shown("?tier=1"), DATABASE_RESULTS);
});

test("uniques_ShouldListTheSynergiesFound_WhenSignedIn", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  assert.doesNotMatch(await (await get("/uniques", cookie)).text(), /Teaching Spear/);
  const found: number[] = [];
  found[61010] = 1;
  store.accountNumberVars.set(2000000, new Map([["#Syn_61587", found]]));
  assert.match(await (await get("/uniques", cookie)).text(), /Synergies you've found[^]*Teaching Spear[^]*<\/ul>/);
});

test("uniques_ShouldAskWhoGetsItAndSendThePurchase_WhenTheAccountHasTheMarks", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.marks.set(2000000, 500);
  const page = await (await get("/uniques", cookie)).text();
  assert.match(page, /<a href="\/uniques\/buy\?item=61503">Buy<\/a>/);
  assert.match(page, /\.journal-filters \{[^]*<nav class="journal-filters" aria-label="Character">/);
  assert.match(await (await get("/uniques/buy?item=61503", cookie)).text(), /You need 25 more Marks/);
  store.marks.set(2000000, 525);
  assert.match(await (await get("/uniques/buy?item=61503", cookie)).text(), /name="price" value="525"/);
  assert.match(await (await get("/uniques?tier=6", cookie)).text(), /<a href="\/uniques\/buy\?item=61587">Buy<\/a>/);
  // Only Celestial and Empyrean uniques are sold here, at the price shown.
  assert.equal((await get("/uniques/buy?item=61010", cookie)).headers.get("location"), "/uniques");
  const fields = { char: "150000", item: "61503", price: "525" };
  for (const wrong of [{ price: "1" }, { item: "61010", price: "100" }, { char: "150001" }]) {
    assert.equal((await post("/uniques/buy", { ...fields, ...wrong }, cookie)).status, 400);
  }
  const bought = await post("/uniques/buy", fields, cookie);
  assert.equal(bought.headers.get("location"), "/crafting?char=150000&tab=marks#requests");
  assert.deepEqual(store.requests.map((r) => [r.kind, r.arg]), [["UniqueBuy", "61503,525"]]);
  assert.match(await (await get("/crafting", cookie)).text(), /Shade&#39;s Mantle for 525 Marks/);
});

test("uniques_ShouldSpendDeepwoodKnotsInACopysPlace_WhenTheCharacterHasEnough", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.inventories.set(150000, [{ ...STACK, itemId: 61010, equip: 2 }, { ...STACK, itemId: 62059, equip: 16 }]);
  const [knot, each] = CRAFTING.rankKnots;
  store.storages.set(2000000, [{ ...STACK, itemId: knot, amount: each - 1 }]);
  assert.doesNotMatch(await (await get("/uniques", cookie)).text(), />Use knots</);
  const refused = await post("/uniques/rank", { char: "150000", spare: "61010,1,knots" }, cookie);
  assert.equal(refused.status, 400);
  store.storages.set(2000000, [{ ...STACK, itemId: knot, amount: each }]);
  const listed = await (await get("/uniques", cookie)).text();
  // The set piece beside it takes copies only.
  assert.match(listed, /enough knots for these[^]*Use knots[^]*The rest of your items \(1\)[^]*See copies/);
  const copies = await (await get(rankLink(listed, "Use knots"), cookie)).text();
  assert.match(copies, new RegExp(`Or it takes ${each} Deepwood Knots`));
  const asked = await (await get(rankLink(copies, "Use knots"), cookie)).text();
  assert.match(asked, new RegExp(`This uses up ${each} Deepwood Knots for`));
  assert.equal((await post("/uniques/rank", { char: "150000", spare: "62059,1,knots" }, cookie)).status, 400);
  await post("/uniques/rank", { char: "150000", spare: "61010,1,knots" }, cookie);
  assert.deepEqual(store.requests.map((r) => [r.kind, r.arg]), [["UniqueRank", "61010,1,knots"]]);
  assert.match(await (await get("/crafting", cookie)).text(), /Raise the [^<]+ to rank 1 with Deepwood Knots/);
});

/** The page's first link to a rank-up page with this text. */
const rankLink = (body: string, text: string) =>
  new RegExp(`href="(/uniques/rank[^"]+)">${text}</a>`).exec(body)![1].replaceAll("&amp;", "&");

test("uniques_ShouldShowTheCopiesThenAskThenRaiseARank_WhenACharacterCarriesASpare", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.inventories.set(150000, [{ ...STACK, itemId: 61010, options: [[1, 5]] }]);
  store.accountNumberVars.set(2000000, new Map([["#UniqueRank", [...Array(10).fill(0), 1]]]));
  const listed = await (await get("/uniques?tier=1", cookie)).text();
  assert.match(listed, /<span class="badge">Rank 1<\/span>/);
  assert.match(listed, /<td>1<\/td>\s*<td>Rank 2, 40 Shard Dust/);
  const copies = await (await get(rankLink(listed, "Pick a copy"), cookie)).text();
  assert.match(copies, /Your copies of Brawler&#39;s Club[^]*It&#39;s at rank 1\. Rank 2 uses up one copy and 40/);
  const link = rankLink(copies, "Use this one");
  assert.match(await (await get(link, cookie)).text(), /You need 40 more Shard Dust/);
  store.storages.set(2000000, [{ ...STACK, itemId: CRAFTING.materials.dust, amount: 40 }]);
  assert.match(await (await get(link, cookie)).text(), /rank bonus to 4% on every copy[^]*<button type="submit">Use it up/);
  assert.equal((await post("/uniques/rank", { char: "150000", spare: "61010,3,1:5 ,0,0," }, cookie)).status, 400);
  await post("/uniques/rank", { char: "150000", spare: "61010,2,1:5 ,0,0," }, cookie);
  assert.deepEqual(store.requests.map((r) => [r.kind, r.arg]), [["UniqueRank", "61010,2,1:5 ,0,0,"]]);
  assert.match(await (await get("/crafting", cookie)).text(), /Raise the [^<]+ to rank 2 with a spare copy/);
});

test("uniques_ShouldFindSparesInStorageAndOnOtherCharacters_WhenTheChosenOneCarriesNone", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }, { ...CHARACTER, accountId: 2000000, charId: 150001, name: "Mule" }];
  // Hive Warden's Mail in storage and on the other character, who has a unique that's worn, one at +4 and one that isn't
  // identified. The one at +4 could go, but it isn't a spare.
  store.storages.set(2000000, [{ ...STACK, itemId: 62059 }, { ...STACK, itemId: CRAFTING.materials.dust, amount: 60 }]);
  store.inventories.set(150001, [{ ...STACK, itemId: 62059 }, { ...STACK, itemId: 62059, options: [[1, 5]] },
    { ...STACK, itemId: 61010, equip: 2 }, { ...STACK, itemId: 61010, refine: 4 },
    { ...STACK, itemId: 61010, identified: false, options: [[1, 4321]] }]);
  const listed = await (await get("/uniques?char=150000", cookie)).text();
  // The one to rank up now, then the one it can only look at.
  assert.match(listed,
    /enough knots for these[^]*<td>3<\/td>\s*<td>Rank 1, 60 Shard Dust[^]*The rest of your items \(1\)[^]*<td>3<\/td>/);
  const kept = await (await get(rankLink(listed, "See copies"), cookie)).text();
  assert.match(kept, /Mule&#39;s bag[^]*>worn<[^]*>Use this one<\/a><br><span class="muted">refined to \+4</);
  assert.match(kept, />Unknown<[^]*>not identified</);
  assert.doesNotMatch(kept, /4321/);
  assert.match(await (await get(rankLink(kept, "Use this one"), cookie)).text(),
    /You'd lose this with it: refined to \+4\./);
  const copies = await (await get(rankLink(listed, "Pick a copy"), cookie)).text();
  assert.match(copies, /<td>2 alike, in Kafra storage, Mule&#39;s bag<\/td>[^]*<td>Mule&#39;s bag<\/td>/);
  const link = rankLink(copies, "Use this one");
  assert.match(await (await get(link, cookie)).text(), /spare copy from Kafra storage for good[^]*rank bonus to 10%/);
  await post("/uniques/rank", { char: "150000", spare: "62059,1,,0,0," }, cookie);
  assert.deepEqual(store.requests.map((r) => [r.charId, r.kind, r.arg]), [[150000, "UniqueRank", "62059,1,,0,0,"]]);
});

test("uniques_ShouldTakeMoreCopiesAndSayWhatWaits_WhenAnItemIsPastRankFive", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000, online: false }];
  store.inventories.set(150000, [{ ...STACK, itemId: 61010 }]);
  store.accountNumberVars.set(2000000, new Map([["#UniqueRank", [...Array(10).fill(0), 6]]]));
  const listed = await (await get("/uniques", cookie)).text();
  assert.match(listed, /<td>1<\/td>\s*<td>Rank 7, 0 of 2 copies/);
  const copies = await (await get(rankLink(listed, "Pick a copy"), cookie)).text();
  assert.match(copies,
    /It&#39;s at rank 6\. Rank 7 uses up 2 copies, and you&#39;ve given 0 so far\. That brings its rank bonus to 12%/);
  assert.match(await (await get(rankLink(copies, "Use this one"), cookie)).text(),
    /Give up a copy of[^]*toward rank 7\?[^]*Rank 7 takes 1 more after that/);
  await post("/uniques/rank", { char: "150000", spare: "61010,7,,0,0," }, cookie);
  const waiting = await (await get("/uniques", cookie)).text();
  assert.match(waiting,
    /Waiting for the game[^]*Give a spare copy of the [^<]+ toward rank 7[^]*Waiting for Suyin to log in/);
  assert.match(waiting, /action="\/crafting\/cancel"/);
});

test("uniques_ShouldShowEachCopysAncientBonus_WhenOneCouldBeGivenUp", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.inventories.set(150000, [5, 40].map((value) => ({ ...STACK, itemId: 61010, ancient: [17, value] })));
  const copies = await (await get("/uniques/rank?char=150000&item=61010", cookie)).text();
  for (const value of [5, 40])
    assert.match(copies, new RegExp(`<div>Ancient: ${optionText(DATABASE, 17, value)}</div>`));
  const spare = encodeURIComponent("61010,1,,0,0,17:40");
  const asked = await (await get(`/uniques/rank?char=150000&spare=${spare}`, cookie)).text();
  assert.match(asked, new RegExp(`Its bonuses: Ancient: ${optionText(DATABASE, 17, 40)}<`));
});

test("uniques_ShouldShowThenSendAMergeOfEverySpare_WhenTheAccountHasSome", async (t) => {
  t.after(() => [62059, 67000].forEach((id) => DATABASE.item.delete(id)));
  DATABASE.item.set(62059, { id: 62059, name: "Hive Warden's Mail", type: "Armor", weight: 1,
    description: ["^8A2BC2Tier 3 Heroic Set: Hive Warden^000000"] });
  DATABASE.item.set(67000, { id: 67000, name: "Ironstride Boots", type: "Armor", buy: 30000, weight: 1,
    description: ["^1C6EA4Tier 3 Masterwork^000000"] });
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.inventories.set(150000, [...Array(4).fill({ ...STACK, itemId: 61010 }), { ...STACK, itemId: 61010, refine: 7 },
    ...Array(3).fill({ ...STACK, itemId: 62059 }), ...Array(3).fill({ ...STACK, itemId: 67000 })]);
  const ranks = Array(6001).fill(0);
  ranks[10] = ranks[1059] = 5;
  store.accountNumberVars.set(2000000, new Map([["#UniqueRank", ranks]]));
  const page = async (query: string) => (await get(`/uniques/merge?char=150000${query}`, cookie)).text();
  // The refined copy stays, so all four plain ones of the first can go.
  const all = await page("&keep=1");
  assert.match(all, /<td>4<\/td>[^]*Rank 5 to 7, and 1 toward rank 8[^]*<td>2<\/td>[^]*Rank 5 to 6, and 1 toward rank 7/);
  assert.match(all, /Give up 6 copies<\/button>/);
  assert.doesNotMatch(all, /<td>[^]*items\/67000/);
  assert.match(await page("&keep=3&kind=uniques"), /Give up 2 copies<\/button>/);
  assert.match(await page("&kind=Hive%20Warden"), /Give up 2 copies<\/button>/);
  assert.match(await page("&kind=masterworks"), /There's no spare copy to merge, or not enough Shard Dust for it/);
  assert.match(await page("&tier=7"), /There's no spare copy to merge\./);
  const form = { char: "150000", keep: "1", tier: "0", slot: "", kind: "", wearer: "" };
  // One copy fewer than the page showed isn't what they said yes to.
  assert.equal((await post("/uniques/merge", { ...form, copies: "7" }, cookie)).status, 400);
  assert.equal(store.requests.length, 0);
  await post("/uniques/merge", { ...form, copies: "6" }, cookie);
  assert.deepEqual(store.requests.map((r) => [r.charId, r.kind, r.arg]), [[150000, "UniqueMerge", "1,61010:4,62059:2"]]);
  assert.match(await (await get("/crafting", cookie)).text(), /Give the Collector 6 spare copies of 2 items/);
});

test("collection_ShouldLeadToCopiesOrTheDatabase_WhenAnItemIsOwnedOrMissing", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  assert.equal((await get("/uniques/collection")).status, 302);
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.inventories.set(150000, [{ ...STACK, itemId: 61010, refine: 4 }]);
  store.accountNumberVars.set(2000000, new Map([["#UniqueRank", [...Array(10).fill(0), 6]]]));
  const all = await (await get("/uniques/collection", cookie)).text();
  assert.match(all, /You've found 1 of \d+ uniques, 0 of \d+ set pieces and 0 of \d+ Masterworks/);
  assert.match(all, /<a class="find"\s+href="\/uniques\/rank\?char=150000&amp;item=61010">[^]*?Rank 6<\/span><\/a>/);
  assert.match(all, /<a class="find missing"\s+href="\/database\/items\/61503">[^]*?not found yet<\/span>/);
  const missing = await (await get("/uniques/collection?show=missing&kind=unique&tier=5", cookie)).text();
  assert.match(missing, /items\/61503"/);
  assert.doesNotMatch(missing, /item=61010|items\/61587/);
  assert.match(await (await get("/uniques/collection?kind=other", cookie)).text(), /Nothing here matches/);
});

test("uniques_ShouldSayWhatTheNextRanksGive_WhenAnItemsCopiesAreShown", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.inventories.set(150000, [{ ...STACK, itemId: 61010, refine: 4 }]);
  store.accountNumberVars.set(2000000, new Map([["#UniqueRank", [...Array(10).fill(0), 12]]]));
  const copies = await (await get("/uniques/rank?char=150000&item=61010", cookie)).text();
  assert.match(copies, /What its ranks give[^]*This is for your copy at \+4\.[^]*<th>At rank 12<\/th>/);
  assert.match(copies, /<td>All stats \+1<\/td><td><strong>Rank 15:<\/strong> All stats \+2<\/td>/);
});

test("uniques_ShouldListWhatWasGiven_WhenTheAccountHasRaisedRanks", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  assert.match(await (await get("/uniques/history", cookie)).text(), /Nothing yet/);
  const at = new Date(Date.UTC(2027, 0, 1));
  store.rankEvents.set(2000000, [{ at, item: 61010, copies: 4, knots: 0, dust: 0, from: 5, to: 7 },
    { at, item: 61010, copies: 0, knots: 3, dust: 20, from: 0, to: 1 },
    { at, item: 61010, copies: 1, knots: 0, dust: 0, from: 7, to: 7 }]);
  assert.match(await (await get("/uniques/history", cookie)).text(),
    /4 copies<\/td>\s*<td>5 to 7[^]*3 Deepwood Knots, 20 Shard Dust<\/td>\s*<td>0 to 1[^]*1 copy<\/td>\s*<td>Toward 8/);
});

test("uniques_ShouldSellAShadowGearPieceAtItsSetPrice_WhenTheAccountHasTheMarks", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.marks.set(2000000, 200);
  assert.match(await (await get("/uniques", cookie)).text(), /<a href="\/uniques\/buy\?item=62047">Buy<\/a>/);
  assert.match(await (await get("/uniques/buy?item=62047", cookie)).text(), /name="price" value="200"/);
  assert.equal((await post("/uniques/buy", { char: "150000", item: "62047", price: "525" }, cookie)).status, 400);
  await post("/uniques/buy", { char: "150000", item: "62047", price: "200" }, cookie);
  assert.deepEqual(store.requests.map((r) => [r.kind, r.arg]), [["UniqueBuy", "62047,200"]]);
});

test("crafting_ShouldAskBeforeSalvagingAndSendIt_WhenGivenCarriedLootGear", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  // Knives are tier 1 loot gear: a plain one gives 1 Shard Dust, and one with two bonuses 3.
  store.inventories.set(150000, [{ ...STACK, itemId: 1201 }, { ...STACK, itemId: 1201, options: [[1, 5], [2, 3]] }]);
  const card = await (await get("/crafting", cookie)).text();
  assert.match(card, /Salvage all plain gear<\/button> <span class="muted">\s+1 item, 1 dust<\/span>/);
  assert.match(card, /Magic gear \(up to 2 bonuses\)<\/button> <span class="muted">\s+2 items, 4 dust<\/span>/);
  const bulk = { char: "150000", most: "2", items: "2", dust: "4" };
  assert.match(await (await post("/crafting/salvage", bulk, cookie)).text(),
    /Salvaging takes these 2 items from Suyin's\s+bag for 4 Shard Dust/);
  assert.equal(store.requests.length, 0);
  const stale = await (await post("/crafting/salvage", { ...bulk, dust: "3", confirm: "1" }, cookie)).text();
  assert.match(stale, /The items that salvage takes changed since the page was shown/);
  assert.match(stale, /id="tab-salvage" checked>/);
  assert.equal((await post("/crafting/salvage", { ...bulk, confirm: "1" }, cookie)).headers.get("location"),
    "/crafting?char=150000&tab=salvage#requests");
  await post("/crafting/salvage", { char: "150000", item: "1201", options: "1,5,2,3", confirm: "1" }, cookie);
  assert.deepEqual(store.requests.map((r) => [r.kind, r.arg]), [["Salvage", "2,2,4"], ["SalvageOne", "1201,1,5,2,3"]]);
  const log = await (await get("/crafting", cookie)).text();
  assert.match(log, /Salvage all plain and Magic gear \(up to 2 bonuses\): 2 items for 4 Shard Dust/);
  assert.match(log, /Salvage the Knife \(2 bonuses\)/);
});

test("crafting_ShouldShowTheCatalystsOptionsAndRaisedChances_WhenGivenACatalyst", async () => {
  const { get } = setup();
  const body = await (await get("/crafting?pool=0&tier=4&catalyst=1201")).text();
  assert.match(body, /<option value="1201" selected>Knife<\/option>/);
  assert.match(body, /With the Knife, one new bonus in three comes from its group/);
  assert.match(body, /<td>ATK \+\d+ to \d+% against Formless monster<\/td>\s*<td>[\d.]+%<\/td><td class="up">/);
  assert.match(body, /<th>With\s+the Knife<\/th>/);
});

test("crafting_ShouldSayTheArtisanWontOfferIt_WhenGivenACatalystTheGearDoesntRoll", async () => {
  const { get } = setup();
  const body = await (await get("/crafting?pool=7&catalyst=1201")).text();
  assert.match(body, /This gear can't roll a bonus from the Knife, so\s+the Artisan won't offer it\./);
  assert.doesNotMatch(body, /<th>With /);
});

test("crafting_ShouldShowTwoInThreeOrSayTheyDontGoTogether_WhenGivenASecondCatalyst", async () => {
  const { get } = setup();
  assert.match(await (await get("/crafting?pool=0&tier=4&catalyst=1201&second=same")).text(),
    /With two Knifes, two new bonuses in three come from their group/);
  assert.match(await (await get("/crafting?pool=0&tier=4&catalyst=offering&second=1201")).text(),
    /Those two don't go together/);
});

test("crafting_ShouldPriceTheOfferingAndFallBack_WhenGivenTheOfferingOrBadValues", async () => {
  const { get } = setup();
  assert.match(await (await get("/crafting?pool=10&tier=2&catalyst=offering")).text(),
    /At tier 2 the offering costs 40,000 zeny\./);
  const top = await (await get("/crafting?pool=10&tier=6&catalyst=offering")).text();
  assert.match(top, /<option value="6" selected>Tier 6: needs level 170 or more<\/option>/);
  assert.match(top, /At tier 6 the offering costs 1,000,000 zeny\./);
  const body = await (await get("/crafting?pool=99&tier=9&catalyst=4001")).text();
  assert.match(body, /<option value="0" selected>Melee weapons<\/option>/);
  assert.match(body, /<option value="1" selected>Tier 1: under 5,000 zeny<\/option>/);
  assert.match(body, /<option value="" selected>None<\/option>/);
});

test("databaseMonster_ShouldListDropsAndMaps_WhenGivenAnId", async () => {
  const { get } = setup();
  const body = await (await get("/database/monsters/1002")).text();
  assert.match(body, /<img class="db-large" src="\/img\/monster\/1002.png"/);
  assert.match(body, /<a href="\/database\/items\/909">Jellopy<\/a><\/td><td>100%<\/td>/);
  assert.match(body, /<a href="\/database\/maps\/a1_rift3">Memory Rift: El Mes Plateau \(Act 1, power 150\)<\/a>/);
  assert.match(body, /<\/a>: 70 at a time <span class="pill up">Always open<\/span><\/li>/);
});

test("databaseMonster_ShouldShowTheAccountsKillsChancesAndDrops_WhenSignedIn", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }, { ...CHARACTER, charId: 150001, name: "Kestrel",
    online: false, accountId: 2000000 }];
  store.monsterVars.set(2000000, [{ key: "#BestSlain", index: 1002, value: 1234 },
    { key: "#Drop_1002", index: 909, value: 40 }, { key: "#DropX_1002", index: 909, value: 380000 },
    { key: "#CardLuck", index: 4001, value: 1000 }, { key: "#Loot_1002", index: 1201, value: 2 }]);
  store.characterArrayVars.set(150000, new Map([["DropFind", [0, 0, 0, 10]]]));
  store.journals.set(2000000, { ...journalRecord([]), vows: new Map([[1002, 1]]) });
  const body = await (await get("/database/monsters/1002", await signIn())).text();
  assert.match(body, /Best in the\s*<a href="\/guide\/reckoning">Reckoning Ring<\/a>: 1 vow kept\./);
  assert.match(body, /<h2>Your hunting<\/h2>\s*<p>You've defeated <strong>1,234<\/strong>\./);
  assert.match(body, /<a href="\/database\/monsters\/1002\?char=150001&amp;map=a1_rift3">Kestrel<\/a>/);
  assert.match(body, /Item Find from Suyin's gear: <strong>\+10%<\/strong>/);
  // The card: 0.1%, raised by Suyin's 10% Item Find against Plants, then doubled by 100% card luck (1,000 misses at
  // 0.1%).
  assert.match(body, /Poring Card<\/a><\/td><td>0.1%<\/td>\s*<td>0.22%[^<]*<span class="muted">\(\+100% card luck\)/);
  assert.match(body, /<td>40 <span class="muted">\(about 38 expected\)<\/span><\/td>/);
  assert.match(body, /<h2>Also found<\/h2>[^]*?Knife<\/a><\/td>\s*<td>2<\/td>/);
});

test("databaseMonster_ShouldLeaveOutTheBestiary_WhenTheMonsterIsNotInIt", async () => {
  const { get, signIn } = setup(undefined, undefined, undefined, { database: loadDatabase(), acts: loadActs() });
  const body = await (await get("/database/monsters/1085", await signIn())).text();   // a Red Mushroom
  assert.match(body, /<h2>Your hunting<\/h2>/);
  assert.doesNotMatch(body, /You haven't defeated one yet|Bestiary[: ]|Undiscovered/);
});

test("databaseMonster_ShouldKeepTheKillsAndTheirBonus_WhenTheBestiaryDoesNotListAMonsterTheAccountHasKilled", async () => {
  const { get, signIn, store } = setup(undefined, undefined, undefined, { database: loadDatabase(), acts: loadActs() });
  // Buwaya, a Memory Instance's last boss
  store.journals.set(2000000, { ...journalRecord([]), kills: new Map([[2319, 30]]) });
  const body = await (await get("/database/monsters/2319", await signIn())).text();
  assert.match(body, /You've defeated <strong>30<\/strong>\.[^]*Bestiary: Studied\./);
});

test("databaseMonster_ShouldLeaveOutTheAccountsPart_WhenSignedOut", async () => {
  const body = await (await setup().get("/database/monsters/1002")).text();
  assert.doesNotMatch(body, /Your hunting|Your chance|Dropped for you|Also found/);
});

test("databaseMap_ShouldListItsMonsters_WhenGivenAMapName", async () => {
  const { get } = setup();
  const body = await (await get("/database/maps/a1_rift3")).text();
  assert.match(body, /<img class="db-minimap" src="\/img\/map\/prt_fild08.webp"/);
  assert.match(body, /monsters\/1002">Poring<\/a><\/td><td>1<\/td><td>Water 1<\/td>\s*<td>70<\/td>/);
  assert.match(body, /<p>Act 1's Memory Rift always opens onto it\.<\/p>/);
});

test("databaseMap_ShouldNameTheTheme_WhenTheMapIsFeatured", async () => {
  const { get, store } = setup();
  assert.doesNotMatch(await (await get("/database/maps/a1_rift3")).text(), /until Monday/);
  store.serverTextArrays.set("RiftFeatured", ["", "a1_rift3 2"]);
  store.serverNumbers.set("RiftFeaturedWeek", weekOf(Date.now()));
  assert.match(await (await get("/database/maps/a1_rift3")).text(), /<strong>Crowded<\/strong> until Monday: twice as many/);
});

test("databaseMap_ShouldLinkTheRiftCollectionsOfItsCards_WhenItsMonstersDropThem", async () => {
  const { get, signIn, store } = setup();
  const collections = async (map: string, cookie = "") =>
    /Its cards count toward[^]*?<\/p>/.exec(await (await get(`/database/maps/${map}`, cookie)).text())?.[0]
      .replaceAll("&amp;", "&");
  assert.match(await collections("a1_rift3") ?? "",
    /href="\/journal\?tab=album&card=4001#binder">Poring Family<\/a> \(1\)\./);
  assert.equal(await collections("a1_fild02"), undefined);
  // The page that says where the cards drop opens with the rifts' search.
  const cookie = await signIn();
  store.accountNumberVars.set(2000000, RIFTS_KNOWN);
  assert.match(await collections("a1_rift3", cookie) ?? "",
    /href="\/journal\?tab=rifts&view=collections&set=poring-family#poring-family">Poring Family<\/a> \(1\)\./);
});

test("databaseMap_ShouldSayWhenASlowSpawnIsBack_WhenGivenRespawnTimers", async () => {
  const { get, store } = setup();
  const back = new Date(Date.now() + 754_500);
  store.respawns = [{ map: "a1_fild02", mobId: 1063, respawnAt: back }];
  const map = await (await get("/database/maps/a1_fild02")).text();
  assert.match(map, /<th>How many<\/th><th>Comes back in<\/th><th>Now<\/th>/);
  // 2 of the 5 Lunatics there are the slow spawn's.
  assert.match(map, new RegExp(`Lunatic</a></td>[^]*?<td>5</td><td class="muted">20 min \\(2 of them\\)</td>\\s*`
    + `<td>1 of 2 alive, next back <span class="countdown" data-back="${back.getTime()}">in 12:3[34]</span></td>`));
  const monster = await (await get("/database/monsters/1063")).text();
  assert.match(monster, new RegExp(`Wolfrun Hills \\(Act 1, power 120\\)</a>: 5 at a time · 2 of them come back in 20 `
    + `min ·\\s*1 of 2 alive, next back <span class="countdown" data-back="${back.getTime()}">`));
  assert.match(monster, /<script>const timers = document\.querySelectorAll/);
  const rift = await (await get("/database/maps/a1_rift3")).text();
  assert.doesNotMatch(rift, /Comes back in|querySelectorAll\("\[data-back\]"\)/);
});

test("database_ShouldCountMonstersOrSayInstance_WhenGivenMapsKind", async () => {
  const { get } = setup();
  const body = await (await get("/database?kind=maps&q=a")).text();
  assert.match(body,
    /Plateau<\/a> <span class="pill up">Always open<\/span><\/td>\s*<td>1<\/td>\s*<td>150<\/td><td>70<\/td>/);
  assert.match(body, /Feast<\/a><\/td>\s*<td>1<\/td>\s*<td><\/td><td>Instance<\/td>/);
});

test("database_ShouldReturnNotFound_WhenGivenAnUnknownIdOrMap", async () => {
  const { get } = setup();
  assert.equal((await get("/database/items/99999")).status, 404);
  assert.equal((await get("/database/monsters/abc")).status, 404);
  assert.equal((await get("/database/maps/nowhere")).status, 404);
});

test("adventures_ShouldListEveryVentureWithTheAccountsRecords_WhenSignedIn", async () => {
  const { get, signIn, store } = setup();
  // Stars has the secret only: a clear from before stars came in still counts as the first.
  store.ventures = [{ accountId: 2000000, venture: 1, stars: 2, clears: 3, bestTime: 247, bestTier: 2 },
    { accountId: 1, venture: 5, stars: 31, clears: 9, bestTime: 0, bestTier: 5 }];
  const body = await (await get("/adventures", await signIn())).text();
  assert.match(body, /Opened by <strong>Farmer Hetty<\/strong> in Hunter&#39;s Rest \(Act 1\)\./);
  assert.match(body, /Farmer Hetty offers it once you&#39;ve found Wolfrun Hills\./);
  assert.match(body, /Levels 15 to 25, recommended power 400\./);
  assert.match(body, /<a href="\/database\/items\/61465">Poring King&#39;s Signet<\/a> and/);
  assert.match(body, /<img class="venture-boss" src="\/img\/monster\/1002\.png"/);
  assert.match(body, /<h3>Stars: 2 of 5<\/h3>/);
  assert.match(body, /<li><strong>Find Mossbrook&#39;s secret\.<\/strong> \(earned\)<\/li>/);
  assert.match(body, /cleared it 3 times, best time 4:07, best Empowered clear at Tier 2\./);
  assert.match(body, /Opened by <strong>Tournament Herald<\/strong> in the Market Square\./);
  assert.match(body, /<h3>Stars: 0 of 5<\/h3>/);
  assert.match(body, /Your account hasn&#39;t cleared it yet\./);
});

test("adventures_ShouldListVenturesWithoutRecords_WhenNotSignedIn", async () => {
  const { get } = setup();
  const response = await get("/adventures");
  assert.equal(response.status, 200);
  const body = await response.text();
  assert.match(body, /Opened by <strong>Farmer Hetty<\/strong>/);
  assert.match(body, /<h3>Stars<\/h3>/);
  assert.doesNotMatch(body, /of 5<\/h3>|Your account/);
});

test("records_ShouldListParagonLevelsAndWaystoneClears_WhenGivenRecords", async () => {
  const { get, signIn, store } = setup();
  store.paragon = [
    atParagon({ accountId: 1, name: "Second", classId: 4010, level: 12, power: null, ranks: [] }),
    atParagon({ accountId: 2, name: "Top<Dog>", classId: 4008, level: 30, power: 2400, ranks: [] }),
    atParagon({ accountId: 3, name: "Middle", classId: 4012, level: 16, power: null, ranks: [] }),
    atParagon({ accountId: 4, name: "Newcomer", classId: 4011, level: 0, power: null, ranks: [] }),
  ];
  store.waystones = [
    { name: "Climber", classId: 4012, bestTier: 3, guardianKills: 0, hellKills: 0, infernoKills: 0, havocKills: 0,
      strifeKills: 0, revisionKills: 0, limboKills: 0, oblivionKills: 0, ragnarokKills: 0 },
    { name: "Slayer", classId: 4011, bestTier: 10, guardianKills: 3, hellKills: 0, infernoKills: 0, havocKills: 0,
      strifeKills: 0, revisionKills: 0, limboKills: 0, oblivionKills: 0, ragnarokKills: 0 },
    { name: "Lucky", classId: 4010, bestTier: 45, guardianKills: 1, hellKills: 2, infernoKills: 1, havocKills: 4,
      strifeKills: 3, revisionKills: 1, limboKills: 2, oblivionKills: 1, ragnarokKills: 1 }];
  const body = await (await get("/records", await signIn())).text();
  assert.match(body, /1\. <img class="class-icon" src="\/img\/class\/4008\.png"[^>]*><strong>Top&lt;Dog&gt;<\/strong>/);
  assert.match(body, /1\. <img[^>]*><strong>Top&lt;Dog&gt;<\/strong>[\s\S]*?Lord Knight, Ascendancy level 30, power 2400/);
  assert.match(body, /2\. <img[^>]*><strong>Middle<\/strong>[\s\S]*?Sniper, Ascendancy level 16<\/span>/);
  assert.match(body, /3\. <img[^>]*><strong>Second<\/strong>[\s\S]*?High Wizard, Ascendancy level 12<\/span>/);
  assert.doesNotMatch(body, /Newcomer/);
  assert.match(body, /1\. <img[^>]*><strong>Lucky<\/strong>[\s\S]*best clear Tier 45, Dread guardian slain once,/);
  assert.ok(body.includes("Dread guardian slain once, Hell guardian slain 2 times, Inferno guardian slain once, "
    + "Havoc guardian slain 4 times, Strife guardian slain 3 times, Revision guardian slain once, "
    + "Limbo guardian slain 2 times, Oblivion guardian slain once, "
    + "Ragnarok guardian slain once"));
  assert.match(body, /2\. <img[^>]*><strong>Slayer<\/strong>[\s\S]*best clear Tier 10, Dread guardian slain 3 times</);
  assert.match(body, /3\. <img[^>]*><strong>Climber<\/strong>[\s\S]*best clear Tier 3<\/span>/);
});

test("community_ShouldShowTheEventBoardTopPlayersTotalsAndLinks_WhenSignedIn", async () => {
  const { get, post, signIn, store } = setup(undefined, undefined, () => DECEMBER);
  const cookie = await signIn();
  const you = store.accounts[0].accountId;
  store.characters = [{ ...CHARACTER, accountId: you }, { ...CHARACTER, accountId: you, charId: 150001 }];
  store.ventures = [{ accountId: you, venture: 1, stars: 0, clears: 3, bestTime: 0, bestTier: 0 },
    { accountId: you, venture: 2, stars: 0, clears: 1234, bestTime: 0, bestTier: 0 }];
  store.paragon = [1, 2, 3, 4].map((n) => atParagon({ accountId: you, name: `Climber${n}`, classId: 4008, level: n,
    power: null, ranks: [] }));
  store.waystones = [
    { name: "Slayer", classId: 4011, bestTier: 5, guardianKills: 3, hellKills: 0, infernoKills: 0, havocKills: 0,
      strifeKills: 0, revisionKills: 0, limboKills: 0, oblivionKills: 0, ragnarokKills: 0 }];
  for (let n = 1; n <= 7; n++) await post("/issues", { kind: n % 2 ? "bug" : "feature", title: `Item ${n}` }, cookie);
  await post("/issues/7/comments", { body: "Live", status: "done" }, cookie);

  const body = await (await get("/community", cookie)).text();
  assert.match(body, /<h1>Community<\/h1>/);
  assert.match(body, new RegExp(String.raw`<h2>Christmas</h2>\s*<p><span class="pill up">On now</span>\s*`
    + String.raw`<span class="muted">Runs until Dec 31, for\s+levels 40 to 50\.</span>`));
  assert.match(body, /<strong>Rewards:<\/strong> Six uniques and Krampus&#39;s Bell, four costume headgears/);
  assert.match(body, /<a href="\/guide\/christmas">The guide<\/a>/);
  // The six newest board items, done ones included.
  const board = body.slice(body.indexOf("<h2>Board activity</h2>"), body.indexOf("<h2>Top players</h2>"));
  assert.deepEqual([...board.matchAll(/<a href="\/issues\/(\d+)">/g)].map((m) => Number(m[1])), [7, 6, 5, 4, 3, 2]);
  assert.match(board, /#7 · Done/);
  const players = body.slice(body.indexOf("<h2>Top players</h2>"));
  assert.deepEqual([...players.matchAll(/<strong>(Climber\d)<\/strong>/g)].map((m) => m[1]),
    ["Climber4", "Climber3", "Climber2"]);
  assert.match(players, /1\. <img[^>]*><strong>Slayer<\/strong>/);
  const rail = body.slice(body.indexOf(`<aside class="rail">`));
  for (const [label, n] of [["Accounts", "1"], ["Characters", "2"], ["Board items", "7"],
    ["Ventures cleared", "1,237"]]) {
    assert.ok(rail.includes(`<dt>${label}</dt><dd>${n}</dd>`), label);
  }
  assert.ok(rail.includes(`<strong>Christmas</strong> <span class="pill up">17 days left</span>`));
  for (const href of ["/board", "/events", "/updates", "/records", "/guide", "/guide/commands", "/database",
    "/download"]) {
    assert.ok(rail.includes(`<li><a href="${href}">`), href);
  }
});

test("community_ShouldFeatureTheNextEvent_WhenNoneIsRunning", async () => {
  const { get, signIn } = setup(undefined, undefined, () => MARCH);
  const body = await (await get("/community", await signIn())).text();
  assert.match(body,
    /<h2>Christmas<\/h2>\s*<p><span class="pill muted">Coming up<\/span>\s*<span class="muted">Starts Dec 1,/);
  assert.match(body, /Nothing recorded yet\./);
  assert.match(body, /Nothing on the board yet\./);
  assert.match(body, /No one has an Ascendancy level yet\./);
  assert.match(body, /No one has cleared a Waystone yet\./);
});

test("paragon_ShouldSendOldLinksToAscendancy_WhenGivenTheOldPaths", async () => {
  const { get, signIn } = setup();
  const cookie = await signIn();
  assert.equal((await get("/paragon", cookie)).headers.get("location"), "/ascendancy");
  assert.equal((await get("/guide/paragon")).headers.get("location"), "/guide/ascendancy");
});

test("records_ShouldSayNoOneHasThemYet_WhenGivenNoRecords", async () => {
  const { get, signIn } = setup();
  const body = await (await get("/records", await signIn())).text();
  assert.match(body, /No one has an Ascendancy level yet\./);
  assert.match(body, /No one has cleared a Waystone yet\./);
});

test("paragon_ShouldShowYourCharactersLevelsAndBoard_WhenSignedIn", async () => {
  const { get, signIn, store } = setup();
  const you = store.accounts[0].accountId;
  store.paragon = [
    atParagon({ accountId: you, name: "Mine", classId: 4008, level: 3, power: 2100,
      ranks: [1, 1], charId: 7 }),
    atParagon({ accountId: you, name: "Capped", classId: 4010, level: 50, power: null,
      ranks: [] }),
    atParagon({ accountId: you + 1, name: "Theirs", classId: 4010, level: 9, power: null,
      ranks: [] }),
  ];
  const body = await (await get("/ascendancy", await signIn())).text();
  assert.match(body, /<div class="page-head paragon">[^]*?<h1>Ascendancy Board<\/h1>/);
  assert.equal(body.match(/class="page-head/g)?.length, 1);
  assert.match(body, /Mine<\/h2>\s*<span class="facts">Lord Knight, Ascendancy level 3 of 50, power 2100</);
  assert.match(body, /The next Ascendancy level comes at base level 107\./);
  assert.match(body,
    /<strong class="free">1<\/strong> <span class="free-word">point<\/span> to\s+spend, <span class="spent">2<\/span> of 3/);
  assert.match(body, /Might\s*<small class="path-points">\(2 points\)<\/small>/);
  assert.match(body, /<div class="node-label">STR \+1<\/div>\s*<div class="node-count">1 \/ 1<\/div>/);
  assert.match(body, /<div class="node-label">ATK \+1<\/div>\s*<div class="node-count">1 \/ 20<\/div>/);
  assert.match(body,
    /<div class="node-label">Damage against every size \+1% per point<\/div>\s*<div class="node-count">0 \/ 2<\/div>/);
  // One free point: a +1 button on each node with room, none on the full STR node, and the +N buttons hidden.
  assert.equal(body.match(/action="\/ascendancy\/7\/spend">/g)?.length, 4);
  assert.doesNotMatch(body, /ascendancy\/7\/spend">\s*<input type="hidden" name="node" value="0"/);
  assert.match(body, /At the highest Ascendancy level\./);
  assert.doesNotMatch(body, /Theirs/);
});

test("paragon_ShouldShowWhereTheNextLevelComes_WhenGivenLowLevels", async () => {
  const { get, signIn, store } = setup();
  const you = store.accounts[0].accountId;
  store.paragon = [
    atParagon({ accountId: you, name: "Fresh", classId: 4008, level: 0, power: null, ranks: [] }),
    atParagon({ accountId: you, name: "Quester", classId: 4010, level: 2, power: null,
      ranks: [], charId: 8 }),
  ];
  const body = await (await get("/ascendancy", await signIn())).text();
  assert.match(body, /Fresh<\/h2>\s*<span class="facts">Lord Knight, Ascendancy level 0 of 50</);
  assert.match(body, /The next Ascendancy level comes at base level 101\./);
  assert.match(body, /High Wizard, Ascendancy level 2 of 50</);
  assert.match(body, /The next Ascendancy level comes at base level 105\./);
  assert.match(body,
    /<strong class="free">2<\/strong> <span class="free-word">points<\/span> to\s+spend, <span class="spent">0<\/span> of 2/);
  assert.match(body,
    /spend">\s*<input type="hidden" name="node" value="1"><input type="hidden" name="points" value="2">/);
  assert.doesNotMatch(body, /Reset Points/);
});

test("paragonSpend_ShouldQueueRequestAndReloadUntilApplied_WhenGivenOwnOnlineCharacter", async () => {
  const { get, post, signIn, store } = setup();
  const you = store.accounts[0].accountId;
  store.paragon = [atParagon({ accountId: you, name: "Mine", classId: 4008, level: 3,
    power: null, ranks: [], charId: 7, online: true })];
  const cookie = await signIn();

  const response = await post("/ascendancy/7/spend", { node: "1", points: "2" }, cookie);
  assert.equal(response.status, 302);
  assert.equal(response.headers.get("location"), "/ascendancy#c7");
  assert.deepEqual(store.requests.map((r) => [r.accountId, r.charId, r.kind, r.arg]),
    [[you, 7, "ParagonSpend", "1,2"]]);
  const waiting = await (await get("/ascendancy", cookie)).text();
  assert.match(waiting, /<noscript><meta http-equiv="refresh" content="3"><\/noscript>/);
  assert.match(waiting, /data-waiting="1"/);
  assert.match(waiting, /Sent: the game applies it in a few seconds\./);

  // The page reloads a few seconds more while the game saves the character, then stops.
  Object.assign(store.requests[0], { state: "done", message: "Spent 2 points: ATK +2.", doneAt: new Date() });
  const applied = await (await get("/ascendancy", cookie)).text();
  assert.match(applied, /<li class="notice" data-id="1">Spent 2 points: ATK \+2\./);
  assert.match(applied, /<meta http-equiv="refresh" content="3">/);
  store.requests[0].doneAt = new Date(Date.now() - 10_000);
  assert.doesNotMatch(await (await get("/ascendancy", cookie)).text(), /http-equiv="refresh"/);
});

test("paragonCard_ShouldSayWhetherTheGameIsStillApplyingAChange_WhenGivenOwnCharacter", async () => {
  const { get, post, signIn, store } = setup();
  const you = store.accounts[0].accountId;
  store.paragon = [
    atParagon({ accountId: you, name: "Mine", classId: 4008, level: 3, power: null, ranks: [],
      charId: 7, online: true }),
    atParagon({ accountId: you + 1, name: "Theirs", classId: 4008, level: 3, power: null,
      ranks: [], charId: 9, online: true }),
  ];
  const cookie = await signIn();
  await post("/ascendancy/7/spend", { node: "1", points: "2" }, cookie);

  const waiting = await get("/ascendancy/7/card", cookie);
  assert.equal(waiting.status, 200);
  const card = await waiting.text();
  assert.match(card, /^<section class="pchar" id="c7"[^>]*data-waiting="1"/);
  assert.doesNotMatch(card, /<html|<style/);
  assert.match(card, /<details class="log">\s*<summary>Recent changes<\/summary>/);

  Object.assign(store.requests[0], { state: "done", message: "Spent 2 points: ATK +2.",
    doneAt: new Date(Date.now() - 10_000) });
  const saved = await (await get("/ascendancy/7/card", cookie)).text();
  assert.match(saved, /data-waiting="0"/);
  assert.match(saved, /<li class="notice" data-id="1">Spent 2 points: ATK \+2\./);
  assert.equal((await get("/ascendancy/9/card", cookie)).status, 404);
});

test("paragonSpend_ShouldAnswerWithoutAPage_WhenSentByThePageScript", async () => {
  const { post, signIn, store } = setup();
  store.paragon = [atParagon({ accountId: store.accounts[0].accountId, name: "Eager", classId: 4008, level: 30,
    power: null, ranks: [], charId: 7 })];
  const cookie = await signIn();
  const send = (form: Record<string, string>) => post("/ascendancy/7/spend", form, cookie, undefined, { "X-Fetch": "1" });

  const sent = await send({ node: "1", points: "1" });
  assert.equal(sent.status, 204);
  assert.equal(store.requests.length, 1);
  const invalid = await send({ node: "9", points: "1" });
  assert.equal(invalid.status, 400);
  assert.equal(await invalid.text(), "That isn't a node on the board.");
  for (let i = 0; i < 19; i++) await send({ node: "1", points: "1" });
  const full = await send({ node: "1", points: "1" });
  assert.equal(full.status, 400);
  assert.equal(await full.text(),
    "Eager has 20 changes waiting for the game. Take some back, or try again once they're applied.");
  assert.equal(store.requests.length, 20);
});

test("paragonSpend_ShouldShowTheWaitingPointsAsSpentWithoutReloading_WhenGivenOfflineCharacter", async () => {
  const { get, post, signIn, store } = setup();
  store.paragon = [atParagon({ accountId: store.accounts[0].accountId, name: "Resting", classId: 4008, level: 3,
    power: null, ranks: [], charId: 7 })];
  const cookie = await signIn();
  await post("/ascendancy/7/spend", { node: "1", points: "2" }, cookie);
  const body = await (await get("/ascendancy", cookie)).text();
  assert.match(body,
    /<strong class="free">1<\/strong> <span class="free-word">point<\/span> to\s+spend, <span class="spent">2<\/span> of 3/);
  assert.match(body, /<div class="node taken queued"[^>]*data-points="2">[^]*?<div class="node-queued">2 of them/);
  assert.match(body, /Waiting for Resting to log in\./);
  assert.match(body, /<li><span>2 points on ATK \+1 per point<\/span>/);
  assert.match(body,
    /value="1">\s*<button type="submit" aria-label="Take back 2 points on ATK \+1 per point for Resting">Take back</);
  assert.doesNotMatch(body, /Take back all|<li class="muted"|http-equiv="refresh"/);
});

test("paragonCard_ShouldWorkOutTheBoardAsTheGameWill_WhenGivenAWaitingResetAndMorePointsThanFit", async () => {
  const { get, signIn, store } = setup();
  const you = store.accounts[0].accountId;
  store.paragon = [atParagon({ accountId: you, name: "Resting", classId: 4008, level: 3,
    power: null, ranks: [1, 1], charId: 7 })];
  await store.addWebRequest(you, 7, "ParagonSpend", "3,5");
  await store.addWebRequest(you, 7, "ParagonReset", "0");
  await store.addWebRequest(you, 7, "ParagonSpend", "2,5");
  const body = await (await get("/ascendancy", await signIn())).text();
  assert.match(body, /<span class="spent">2<\/span> of 3/);
  assert.equal(body.match(/data-points="0"/g)?.length, 4);
  assert.match(body, /<div class="node taken full queued"[^>]*data-points="2">/);
  assert.match(body, /<div class="node-count">2 \/ 2<\/div>\s*<div class="node-queued">2 of them waiting<\/div>/);
  assert.match(body, /5 points on Critical damage \+1% per point[^]*Reset every point[^]*2 points on Damage against/);
  assert.match(body, /aria-label="Take back Resting&#39;s reset">Take back</);
  assert.match(body, /aria-label="Take back all of Resting&#39;s waiting changes">Take back all</);
});

test("paragonCancel_ShouldTakeBackOnlyWaitingRequests_WhenGivenOwnOfflineCharacter", async () => {
  const { post, signIn, store } = setup();
  const you = store.accounts[0].accountId;
  store.paragon = [
    atParagon({ accountId: you, name: "Resting", classId: 4008, level: 3, power: null, ranks: [],
      charId: 7 }),
    atParagon({ accountId: you, name: "Busy", classId: 4008, level: 3, power: null, ranks: [],
      charId: 8, online: true }),
    atParagon({ accountId: you + 1, name: "Theirs", classId: 4008, level: 3, power: null,
      ranks: [], charId: 9 }),
  ];
  for (const charId of [7, 7, 7, 8]) await store.addWebRequest(you, charId, "ParagonSpend", "1,1");
  Object.assign(store.requests[0], { state: "done", doneAt: new Date() });
  const cookie = await signIn();
  const ids = () => store.requests.map((r) => r.id);

  const one = await post("/ascendancy/7/cancel", { request: "2" }, cookie);
  assert.equal(one.status, 302);
  assert.equal(one.headers.get("location"), "/ascendancy#c7");
  assert.deepEqual(ids(), [1, 3, 4]);
  assert.equal((await post("/ascendancy/7/cancel", {}, cookie, undefined, { "X-Fetch": "1" })).status, 204);
  assert.deepEqual(ids(), [1, 4]);
  const online = await post("/ascendancy/8/cancel", {}, cookie, undefined, { "X-Fetch": "1" });
  assert.equal(online.status, 400);
  assert.equal(await online.text(),
    "Busy is online now, so the game is already applying these changes and they can't be taken back.");
  assert.equal((await post("/ascendancy/9/cancel", {}, cookie)).status, 404);
  for (const request of ["1", "2", "abc", ""]) {
    const gone = await post("/ascendancy/7/cancel", { request }, cookie, undefined, { "X-Fetch": "1" });
    assert.equal(gone.status, 400);
    assert.equal(await gone.text(), "That change isn't waiting anymore. Reload the page to see where it stands.");
  }
  assert.deepEqual(ids(), [1, 4]);
});

test("paragon_ShouldLeaveTheCharactersShardTradesAlone_WhenGivenAWaitingTrade", async () => {
  const { get, post, signIn, store } = setup();
  const you = store.accounts[0].accountId;
  store.paragon = [atParagon({ accountId: you, name: "Resting", classId: 4008, level: 3,
    power: null, ranks: [], charId: 7 })];
  await store.addWebRequest(you, 7, "ShardBuy", "909,3");
  const cookie = await signIn();
  assert.equal((await get("/ascendancy", cookie)).status, 200);
  await post("/ascendancy/7/cancel", {}, cookie);
  assert.equal(store.requests.length, 1);
});

test("paragonKeystones_ShouldOfferThePairsItsPointsReach_WhenGivenACharacterHoldingOne", async () => {
  const { get, signIn, store } = setup();
  const you = store.accounts[0].accountId;
  store.paragon = [atParagon({ accountId: you, name: "Mine", classId: 4008, level: 3, power: null, ranks: [1, 1],
    charId: 7, keys: 1 << 1 })];
  const body = await (await get("/ascendancy", await signIn())).text();
  assert.match(body, /Keystones held: <span class="keys-held">1<\/span> of 1\./);
  const button = (name: string) => body.match(new RegExp(`name="take" value="(\\d)">\\s*<button class="([^"]*)"[^>]*?${
    "( disabled)?"}>\\s*<strong>${name}<`))!.slice(1);
  assert.deepEqual(button("Follow-Through"), ["0", "keystone held", undefined]);
  // The other one of its pair would take its place. The next pair needs 4 points.
  assert.deepEqual(button("Opening Blow"), ["1", "keystone", undefined]);
  assert.deepEqual(button("Single Combat"), ["1", "keystone", " disabled"]);
});

test("paragonKeystones_ShouldShowTheWaitingChoiceAsMade_WhenGivenOfflineCharacter", async () => {
  const { get, post, signIn, store } = setup();
  const you = store.accounts[0].accountId;
  store.paragon = [atParagon({ accountId: you, name: "Resting", classId: 4008, level: 3, power: null, ranks: [1, 1],
    charId: 7 })];
  const cookie = await signIn();
  await post("/ascendancy/7/key", { key: "0", take: "1" }, cookie);
  assert.deepEqual(store.requests.map((r) => [r.charId, r.kind, r.arg]), [[7, "ParagonKey", "0,1"]]);
  const body = await (await get("/ascendancy/7/card", cookie)).text();
  assert.match(body, /<span>Take Opening Blow<\/span>/);
  assert.match(body, /<button class="keystone held"[^>]*>\s*<strong>Opening Blow</);
});

test("paragonKeystones_ShouldRefuse_WhenGivenNoKeystone", async () => {
  const { post, signIn, store } = setup();
  store.paragon = [atParagon({ accountId: store.accounts[0].accountId, name: "Mine", classId: 4008, level: 3,
    power: null, ranks: [], charId: 7 })];
  const cookie = await signIn();
  for (const form of [{ key: "4", take: "1" }, { key: "0", take: "2" }, { take: "1" }]) {
    assert.equal((await post("/ascendancy/7/key", form as Record<string, string>, cookie)).status, 400);
  }
  assert.equal(store.requests.length, 0);
});

test("paragonSpend_ShouldRefuse_WhenGivenAnotherAccountsCharacterOrNoNode", async () => {
  const { post, signIn, store } = setup();
  const you = store.accounts[0].accountId;
  store.paragon = [
    atParagon({ accountId: you, name: "Mine", classId: 4008, level: 3, power: null, ranks: [],
      charId: 7 }),
    atParagon({ accountId: you + 1, name: "Theirs", classId: 4008, level: 3, power: null,
      ranks: [], charId: 9 }),
  ];
  const cookie = await signIn();
  assert.equal((await post("/ascendancy/9/spend", { node: "1", points: "1" }, cookie)).status, 404);
  for (const form of [{ node: "5", points: "1" }, { node: "1", points: "0" }, { node: "1", points: "21" },
    { node: "-1", points: "1" }, { node: "one", points: "1" }]) {
    const response = await post("/ascendancy/7/spend", form, cookie);
    assert.equal(response.status, 400);
    assert.match(await response.text(), /That isn&#39;t a node on the board\./);
  }
  assert.equal(store.requests.length, 0);
});

test("paragonSpend_ShouldRefuse_WhenTheMostRequestsAreWaiting", async () => {
  const { post, signIn, store } = setup();
  store.paragon = [atParagon({ accountId: store.accounts[0].accountId, name: "Eager", classId: 4008, level: 30,
    power: null, ranks: [], charId: 7 })];
  const cookie = await signIn();
  for (let i = 0; i < 20; i++) {
    assert.equal((await post("/ascendancy/7/spend", { node: "1", points: "1" }, cookie)).status, 302);
  }
  const response = await post("/ascendancy/7/spend", { node: "1", points: "1" }, cookie);
  assert.equal(response.status, 400);
  assert.match(await response.text(), /Eager has 20 changes waiting for the game\. Take some back, or try again/);
  assert.equal(store.requests.length, 20);
});

test("paragonReset_ShouldShowTheCostAndSendIt_WhenFeesAreOn", async () => {
  const { get, post, signIn, store } = setup(undefined, { ...PARAGON, fees: 1 });
  const you = store.accounts[0].accountId;
  const week = Math.floor((Date.now() / 1000 + 3 * 86400) / 604800);
  store.paragon = [
    atParagon({ accountId: you, name: "Paying", classId: 4008, level: 3, power: null,
      ranks: [1, 1], charId: 7, resets: 5, paid: 1, week }),
    atParagon({ accountId: you, name: "Thrifty", classId: 4008, level: 3, power: null,
      ranks: [1], charId: 8, resets: 3 }),
  ];
  store.marks.set(you, 60);
  const cookie = await signIn();
  const body = await (await get("/ascendancy", cookie)).text();
  assert.match(body, /Resetting gives back every point and clears your keystones, for 75 Marks\. You have 60\./);
  assert.match(body, /name="cost" value="75">\s*<button type="submit" disabled>Reset Paying's points/);
  assert.match(body, /It&#39;s free 2 more\s+times, then it costs Marks\./);

  assert.equal((await post("/ascendancy/8/reset", { cost: "0" }, cookie)).status, 302);
  assert.deepEqual(store.requests.map((r) => [r.charId, r.kind, r.arg]), [[8, "ParagonReset", "0"]]);
});

test("paragonReset_ShouldBeFreeAndSendIt_WhenFeesAreOff", async () => {
  const { get, post, signIn, store } = setup();
  const you = store.accounts[0].accountId;
  const week = Math.floor((Date.now() / 1000 + 3 * 86400) / 604800);
  // Past its free resets, with one paid this week: 75 Marks once fees are on.
  store.paragon = [
    atParagon({ accountId: you, name: "Paying", classId: 4008, level: 3, power: null,
      ranks: [1, 1], charId: 7, resets: 5, paid: 1, week }),
    atParagon({ accountId: you, name: "Thrifty", classId: 4008, level: 3, power: null,
      ranks: [1], charId: 8, resets: 3 }),
  ];
  store.marks.set(you, 60);
  const cookie = await signIn();
  const body = await (await get("/ascendancy", cookie)).text();
  assert.equal(body.match(/Resetting gives back every point and clears your keystones\. It&#39;s free\./g)?.length, 2);
  assert.match(body, /name="cost" value="0">\s*<button type="submit">Reset Paying's points/);
  assert.doesNotMatch(body, /Marks\. You have|then it costs Marks/);

  assert.equal((await post("/ascendancy/8/reset", { cost: "0" }, cookie)).status, 302);
  assert.deepEqual(store.requests.map((r) => [r.charId, r.kind, r.arg]), [[8, "ParagonReset", "0"]]);
});

test("paragon_ShouldSayNoneYet_WhenGivenNoParagonCharacters", async () => {
  const { get, signIn } = setup();
  const body = await (await get("/ascendancy", await signIn())).text();
  assert.match(body, /None of your characters has reached Ascendancy yet\./);
});

// Suyin is in Act 1 (on a1_rift3), so the page opens there. Kills count from the quest log, and items from Suyin's
// inventory and the account's Kafra storage together, as the quest givers count them.
test("quests_ShouldShowWhereTheCharacterStandsOnEachQuest_WhenGivenItsQuestLog", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.quests.set(150000, [{ questId: 90001, state: 2, counts: [20, 0, 0] },
    { questId: 90003, state: 1, counts: [0, 0, 0] }, { questId: 91001, state: 1, counts: [0, 0, 0] }]);
  store.inventories.set(150000, [{ ...STACK, amount: 4 }]);
  store.storages.set(2000000, [{ ...STACK, amount: 3 }]);
  const body = await (await get("/quests", await signIn())).text();
  assert.match(body, /<a href="\/quests\?act=1&amp;char=150000" class="here" aria-current="page">Act 1<\/a>/);
  assert.match(body, /The Road Out<\/strong> <span class="badge">Main<\/span>[^]*?<span class="notice">Done<\/span>/);
  assert.match(body,
    /The Pack Leader<\/strong>[^]*?Under way[^]*?<li>0 \/ 1 <a href="\/database\/monsters\/1002">Poring<\/a>\s*<\/li>/);
  assert.match(body, /Spoiled Rations<\/strong>[^]*?<li>7 \/ 10\s*<a href="\/database\/items\/909">Jellopy<\/a><\/li>/);
  assert.match(body, /Wanted: Elites<\/strong> <span class="badge">Daily<\/span>[^]*?Not started/);
});

test("quests_ShouldSayWhatTheGhostwriterAsks_WhenAnotherCharacterHasFinishedTheAct", async () => {
  const [first, ...others] = ACTS.acts;
  const { get, signIn, store } = setup(undefined, undefined, undefined, { acts: {
    acts: [{ ...first, quests: [...first.quests, { ...QUEST, id: 95020, later: 11 }, { ...QUEST, id: 95030, later: 0 },
      { ...QUEST, id: 90601, later: 12 }] }, ...others], later: [...ACTS.later,
      { part: 11, act: 1, name: "The Forge's Heart", after: "Under Whose Rules" },
      { part: 12, act: 1, name: "The Unmade", after: "The Last Order" }] } });
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.quests.set(150000, [{ questId: 90001, state: 2, counts: [20, 0, 0] }]);
  const cookie = await signIn();
  assert.doesNotMatch(await (await get("/quests?act=1", cookie)).text(), /Ghostwriter/);
  store.accountNumberVars.set(2000000, new Map([["#ActsWritten", [1]]]));
  // Two main quests and five side quests, without the daily bounty and the four that open after the Valkyrie Queen: one of
  // the other five is done.
  const act = await (await get("/quests?act=1", cookie)).text();
  assert.match(act, /Ghostwriter<\/a> in Hunter&#39;s Rest[^]*?<li>Act 1: 4 of 5 quests left, for\s+800,000 zeny<\/li>/);
  assert.doesNotMatch(act, /<li>Emberfall:/);
  assert.doesNotMatch(await (await get("/quests?act=2", cookie)).text(), /Ghostwriter/);
  store.accountNumberVars.set(2000000, new Map([["#ActsWritten", [32 | 1024 | 2048]]]));
  assert.match(await (await get("/quests?act=1", cookie)).text(),
    new RegExp("<ul><li>Emberfall: 1 of 1 quests left, for\\s+6,000,000 zeny \\(only after beating the Valkyrie Queen\\)</li>"
      + "<li>The Forge&#39;s Heart: 1 of 1 quests left, for\\s+11,000,000 zeny \\(only after beating the Valkyrie Queen and "
      + "finishing Under Whose Rules\\)</li><li>The Unmade: 1 of 1 quests left, for\\s+12,000,000 zeny "
      + "\\(only after finishing The Last Order\\)</li></ul>"));
});

test("acts_ShouldCountTheActsProgress_WhenGivenAQuestLog", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.quests.set(150000, [{ questId: 90001, state: 2, counts: [20, 0, 0] },
    { questId: 90003, state: 1, counts: [0, 0, 0] }]);
  store.acts.set(2000000, [{ act: 1, reached: 0b011, waypoints: 0b01 }]);
  const body = await (await get("/acts", await signIn())).text();
  assert.match(body, /<a href="\/acts\?act=1&amp;char=150000" class="here" aria-current="page">Act 1<\/a>/);
  assert.match(body, /<h2>Act 1: Hunter&#39;s Rest<\/h2>/);
  assert.match(body, /<strong>2 \/ 3<\/strong> areas found[^]*<strong>1 \/ 2<\/strong> waypoints/);
  assert.match(body, /<strong>1 \/ 2<\/strong> main quests done[^]*<strong>0 \/ 5<\/strong> side quests done/);
  assert.match(body, /<a href="\/quests\?act=1&amp;char=150000">/);
});

test("quests_ShouldListOneZonesQuestsWithAStorysPartsTogether_WhenAskedForAZone", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.quests.set(150000, [{ questId: 91013, state: 2, counts: [0, 0, 0] }]);
  const body = await (await get("/quests?act=1&zone=Rotwood+Den", await signIn())).text();
  assert.match(body, /class="here" aria-current="page">Rotwood Den <small>1\/2<\/small><\/a>/);
  assert.match(body, /<h3 class="story">The Last Shift<\/h3>/);
  assert.match(body, /<strong>Lost Tags<\/strong>[^]*<strong>Laid to Rest<\/strong>/);
  assert.doesNotMatch(body, /The Road Out|Wanted: Elites/);
});

test("quests_ShouldListZonesInTheGamesOrderThenTheRest_WhenGivenAnAct", async () => {
  const { get, signIn } = setup();
  const body = await (await get("/quests?act=1", await signIn())).text();
  // The database lists Greenwood Road and the den. No one area holds the bounty, and Wolfrun Hills isn't on its list.
  assert.deepEqual([...body.matchAll(/<h2>([^<]+)<\/h2>/g)].map((m) => m[1]),
    ["Greenwood Road", "Rotwood Den", "Wolfrun Hills", "Anywhere"]);
});

test("quests_ShouldOfferABountyAgain_WhenItWasDoneBeforeToday", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.quests.set(150000, [{ questId: 91005, state: 2, counts: [0, 0, 0] }]);
  const cookie = await signIn();
  const today = Number(new Date().toISOString().slice(0, 10).replaceAll("-", ""));
  store.numbers.set(150000, new Map([["A1BountyDay", today]]));
  assert.match(await (await get("/quests?show=done", cookie)).text(), /Wanted: Elites/);
  store.numbers.set(150000, new Map([["A1BountyDay", today - 1]]));
  assert.match(await (await get("/quests?show=new", cookie)).text(), /Wanted: Elites/);
});

test("quests_ShouldListEveryActsMatches_WhenGivenAStatusAndASearch", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.quests.set(150000, [{ questId: 90001, state: 2, counts: [20, 0, 0] },
    { questId: 91001, state: 1, counts: [0, 0, 0] }]);
  const cookie = await signIn();
  const undone = await (await get("/quests?act=all&show=new", cookie)).text();
  assert.match(undone, /<h2>Act 1: Wolfrun Hills<\/h2>[^]*The Pack Leader[^]*<h2>Act 2: Greenwood Road<\/h2>[^]*The Embalmer/);
  assert.doesNotMatch(undone, /The Road Out|Spoiled Rations/);
  const found = await (await get("/quests?act=all&q=jellopies", cookie)).text();
  assert.match(found, /Spoiled Rations/);
  assert.match(found, />All \(1\)<\/a>[^]*>Under way \(1\)<\/a>[^]*>Done \(0\)<\/a>/);
  assert.doesNotMatch(found, /The Pack Leader/);
});

test("quests_ShouldCountWhatTheQuestCountsInCharacterVariables_WhenGivenAQuestWithCounters", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.quests.set(150000, [{ questId: 91005, state: 1, counts: [0, 0, 0] },
    { questId: 91003, state: 1, counts: [0, 0, 0] }]);
  store.numbers.set(150000, new Map([["A1Elites", 3], ["A2Elites", 5], ["A1Crates", 0b1010]]));
  const body = await (await get("/quests", await signIn())).text();
  assert.match(body, /Wanted: Elites<\/strong>[^]*?Under way<\/strong>\s*<ul><li>3 \/ 5 elites<\/li><\/ul>/);
  assert.match(body, /Lost Supplies<\/strong>[^]*?Under way<\/strong>\s*<ul><li>2 \/ 4 crates<\/li><\/ul>/);
});

test("quests_ShouldCountTheCharactersJobs_WhenGivenABountyBoard", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.quests.set(150000, [{ questId: 92016, state: 1, counts: [0, 0, 0] }]);
  store.characterArrayVars.set(150000, new Map([["A2BountyPick", [1, 3, 2]], ["A2Bounty", [12, -1]]]));
  const body = await (await get("/quests?act=2", await signIn())).text();
  assert.match(body, new RegExp("Three Bounties</strong>[^]*?<ul><li>12 / 30 Scrapper Kobolds in Sunscorch Flats</li>"
    + '<li class="up">1 / 1 the Jackal Lord in Embalmer.+s Crypt</li><li>0 / 3 elites in Sunscorch Flats</li></ul>'));
});

test("quests_ShouldShowTheActAndCharacterAskedFor_WhenGivenThem", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 },
    { ...CHARACTER, charId: 150001, name: "Kestrel", online: false, accountId: 2000000 }];
  const body = await (await get("/quests?act=2&char=150001", await signIn())).text();
  assert.match(body, /class="here" aria-current="page">Act 2<\/a>/);
  assert.match(body, /<a href="\/quests\?act=2&amp;char=150001" class="here" aria-current="page">Kestrel<\/a>/);
  assert.match(body, /The Embalmer/);
  assert.doesNotMatch(body, /The Road Out/);
});

test("quests_ShouldShowTheAccountsOwnCharacter_WhenGivenAnotherAccountsCharacter", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 },
    { ...CHARACTER, charId: 150002, name: "Stranger", accountId: 2000001 }];
  store.quests.set(150002, [{ questId: 90001, state: 2, counts: [20, 0, 0] }]);
  const body = await (await get("/quests?char=150002", await signIn())).text();
  assert.match(body, /class="here" aria-current="page">Suyin<\/a>/);
  assert.doesNotMatch(body, /Stranger|>Done</);
});

test("quests_ShouldListTheQuestsWithoutStatus_WhenTheAccountHasNoCharacters", async () => {
  const { get, signIn } = setup();
  const body = await (await get("/quests", await signIn())).text();
  assert.match(body, /Make a character in the game/);
  assert.match(body, /The Road Out/);
  assert.doesNotMatch(body, /Not started|Under way/);
});

test("acts_ShouldShowWhenEachDeadMonsterIsBack_WhenGivenRespawnTimers", async () => {
  const { get, signIn, store } = setup();
  const back = new Date(Date.now() + 754_500);
  store.respawns = [{ map: "a1_fild02", mobId: 1063, respawnAt: back },
    { map: "a2_fild01", mobId: 1002, respawnAt: new Date(Date.now() + 60_000) }];
  const body = await (await get("/acts?act=1", await signIn())).text();
  assert.match(body, new RegExp(/Poring<\/a><\/td>\s*<td><a href="\/database\/maps\/a1_fild01">/.source
    + /Greenwood Road<\/a><\/td>\s*<td class="muted">30–50 min<\/td><td><span class="up">Alive<\/span>/.source));
  assert.match(body, new RegExp(`Lunatic</a></td>[^]*?20 min</td><td>1 of 2 alive, next back <span class="countdown" `
    + `data-back="${back.getTime()}">in 12:3[34]</span>`));
  assert.doesNotMatch(body, /Sunscorch Flats/);
});

test("acts_ShouldListEveryActsRespawns_WhenAskedForAllActs", async () => {
  const { get, signIn, store } = setup();
  store.respawns = [{ map: "a2_fild01", mobId: 1002, respawnAt: new Date(Date.now() + 3_725_000) }];
  const body = await (await get("/acts?act=1&respawns=all", await signIn())).text();
  assert.match(body, /<a href="\/acts\?act=1&amp;respawns=all" class="here" aria-current="page">All acts<\/a>/);
  assert.match(body, /<tr><td>1<\/td><td><a href="\/database\/monsters\/1002">Poring/);
  assert.match(body,
    /<td>2<\/td>[^]*?Sunscorch Flats[^]*?4–4.5 hours[^]*?Back <span class="countdown" data-back="\d+">in 1:02:0[45]<\/span>/);
  assert.match(body, /href="\/acts\?act=2&amp;respawns=all">Act 2<\/a>/);
});

test("acts_ShouldShowThePagesLines_WhenTheAccountHasSeenWhatBecameOfThePen", async () => {
  const { get, signIn, store } = setup(undefined, undefined, undefined, { database: loadDatabase(), acts: loadActs() });
  store.serverTextArrays.set("A6Page", ["Buttons & <b>string</b> - Tester"]);
  const cookie = await signIn();
  assert.doesNotMatch(await (await get("/acts?act=6", cookie)).text(), /The page<\/h2>/);
  store.accountNumberVars.set(2000000, new Map([["#A6Pen", [2]]]));
  assert.match(await (await get("/acts?act=6", cookie)).text(),
    /The page<\/h2>[^]*?<li>Buttons &amp; &lt;b&gt;string&lt;\/b&gt; - Tester<\/li>/);
  assert.doesNotMatch(await (await get("/acts?act=1", cookie)).text(), /The page<\/h2>/);
});

test("actsAndQuests_ShouldRedirectToLogin_WhenNotSignedIn", async () => {
  for (const path of ["/acts", "/quests"]) {
    const response = await setup().get(path);
    assert.equal(response.status, 302);
    assert.equal(response.headers.get("location"), "/login");
  }
});

test("recordsAndParagon_ShouldRedirectToLogin_WhenNotSignedIn", async () => {
  const { get } = setup();
  for (const path of ["/records", "/ascendancy"]) {
    const response = await get(path);
    assert.equal(response.status, 302);
    assert.equal(response.headers.get("location"), "/login");
  }
});

const CHARACTER = { charId: 150000, name: "Suyin", classId: 4010, baseLevel: 99, jobLevel: 70, zeny: 1234567,
  map: "a1_rift3", online: true, power: 2450, stats: [1, 80, 30, 99, 60, 5],
  traits: [0, 0, 0, 0, 0, 0], maxHp: 5000, maxSp: 1200, statusPoints: 3, traitPoints: 0, skillPoints: 0,
  changeLevel: 0, strokes: 0, bagSlots: 100, pushcart: false, playMinutes: 3192, baseExp: 0, jobExp: 0, topLevel: 99,
  legacy: 0,
  look: { sex: "F" as const, hair: 2, hairColor: 3, clothesColor: 1, riding: false, top: 1, middle: 0, bottom: 0 } };
const STACK = { itemId: 909, amount: 1, equip: 0, identified: true, refine: 0, step: 0, broken: false,
  cards: [0, 0, 0, 0],
  options: [] as [number, number][], uniqueId: "0", favorite: false, rental: false, locks: 0, moved: -1 };

test("characters_ShouldListOnlyTheAccountsCharacters_WhenSignedIn", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 },
    { ...CHARACTER, charId: 150001, name: "Stranger", accountId: 2000001 },
    { ...CHARACTER, charId: 150002, name: "Homebody", map: "a1_camp", playMinutes: 0, accountId: 2000000 }];
  const body = await (await get("/characters", await signIn())).text();
  assert.match(body, /Homebody[\s\S]*?<br>Hunter&#39;s Rest<br>/);
  assert.match(body, /<a class="card character"\s+href="\/characters\/150000">/);
  assert.match(body, /High Wizard, level 99\/70<br>Power 2450<br>Memory Rift: El Mes Plateau \(Act 1, power 150\)<br>/);
  assert.match(body, /1,234,567 zeny<br>2d 5h 12m played<\/p>/);
  assert.match(body, /Homebody[\s\S]*?1,234,567 zeny<\/p>/);
  assert.doesNotMatch(body, /Stranger/);
});

test("characters_ShouldShowEachLevelsEXP_WhenBelowTheHighestLevel", async () => {
  const { get, signIn, store } = setup();
  // A High Wizard's base level 50 takes 59,031 EXP and job level 30 takes 89,932 (db/re/job_exp.yml).
  store.characters = [{ ...CHARACTER, baseLevel: 50, jobLevel: 30, baseExp: 29516, jobExp: 80849, accountId: 2000000 },
    { ...CHARACTER, charId: 150001, name: "Capped", accountId: 2000000 }];
  const body = await (await get("/characters", await signIn())).text();
  assert.match(body, /<span aria-hidden="true">Base EXP 50\.0%<\/span><div class="meter" role="img" aria-label="Base EXP 50\.0%"><span\s+style="width: 50%"><\/span><\/div><\/div>/);
  assert.match(body, /Job EXP 89\.9%<\/span><div class="meter"/);
  assert.doesNotMatch(body.slice(body.indexOf("Capped")), /EXP/);
  const page = await (await get("/characters/150000", await signIn())).text();
  assert.match(page, /Base EXP 50\.0%[\s\S]*Job EXP 89\.9%/);
});

test("characters_ShouldShowTheEXPBonus_WhenBelowTheAccountsHighestLevel", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, baseLevel: 50, accountId: 2000000 },
    { ...CHARACTER, charId: 150001, name: "Highest", accountId: 2000000 }];
  const body = await (await get("/characters", await signIn())).text();
  assert.match(body, /EXP from monsters\s+\+50% until base level 99/);
  assert.doesNotMatch(body.slice(body.indexOf("Highest")), /EXP from monsters/);
  assert.match(await (await get("/characters/150000", await signIn())).text(), /until base level 99/);
  store.characters[0].legacy = 200;
  const doubled = await (await get("/characters", await signIn())).text();
  assert.match(doubled, /EXP from monsters\s+\+100% until base level 99/);
});

test("characters_ShouldShowWhatTheAccountHasDone_WhenItHasProgress", async () => {
  const { get, signIn, store } = setup();
  store.acts.set(2000000, [{ act: 1, reached: 0b101, waypoints: 0b1 }]);
  store.ventures = [{ accountId: 2000000, venture: 1, stars: 0b110, clears: 2, bestTime: 0, bestTier: 0 }];
  store.ownWaystones.set(2000000, { bestTier: 3, guardianKills: 1, hellKills: 0, infernoKills: 0, havocKills: 0,
    strifeKills: 0, revisionKills: 0, limboKills: 0, oblivionKills: 0, ragnarokKills: 0, fortune: { charges: 5, day: 0, saved: true } });
  store.marks.set(2000000, 1500);
  store.playMinutes.set(2000000, 125);
  const body = await (await get("/characters", await signIn())).text();
  assert.match(body, /<strong>Act 1:<\/strong> 2 of 3 areas found,\s+1 of 2 waypoints\./);
  assert.match(body, /<span class="muted">Hunter&#39;s Rest, Rotwood Den<\/span>/);
  assert.match(body, /<a href="\/adventures">Ventures<\/a>:<\/strong> 3 of 10\s+stars, 1 of 2 cleared\./);
  assert.match(body, /<strong>Waystones:<\/strong> best clear Tier 3, Dread guardian slain once\./);
  assert.match(body, /<strong>Fortune charges:<\/strong> 6 of\s+42, saved for later\./);
  assert.match(body, /<strong>Marks:<\/strong> 1,500\./);
  assert.match(body, /<strong>Time played:<\/strong> 2h 5m\./);
});

test("characters_ShouldLeaveOutTheProgressCard_WhenTheAccountHasNone", async () => {
  const { get, signIn } = setup();
  const body = await (await get("/characters", await signIn())).text();
  assert.doesNotMatch(body, /Your account<\/h2>/);
});

test("character_ShouldShowEquipmentWithRefineCardsAndOptions_WhenTheCharacterIsTheAccounts", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.inventories.set(150000, [{ ...STACK, amount: 7 },
    { ...STACK, itemId: 1201, equip: 0x2, refine: 7, cards: [4001, 4001, 0, 0], options: [[9, 5], [1, 300]] }]);
  store.carts.set(150000, [{ ...STACK, amount: 40 }]);
  // A hatched pet's egg stays in the inventory, marked broken, and the game hides it.
  store.inventories.get(150000)!.push({ ...STACK, itemId: 4001, broken: true, cards: [0x0100, 1002, 0, 0] });
  const body = await (await get("/characters/150000", await signIn())).text();
  assert.match(body, /<td>Weapon<\/td>[\s\S]*?\+7 <a href="\/database\/items\/1201">Knife<\/a> <span class="muted">with/);
  assert.equal(body.match(/<a href="\/database\/items\/4001">Poring Card<\/a>/g)?.length, 2);
  assert.match(body, /<li>MaxHP \+5%<\/li><li>MaxHP \+300<\/li>/);
  assert.match(body, /<h2>Inventory<\/h2>[\s\S]*?Jellopy<\/a><\/td><td>7<\/td>/);
  assert.match(body, /<h2>Cart<\/h2>[\s\S]*?Jellopy<\/a><\/td><td>40<\/td>/);
  assert.match(body, /<dt>Time played<\/dt><dd>2d 5h 12m<\/dd>/);
});

test("buildCheck_ShouldCompareTheCharacterWithItsBandsBenchmarks_WhenTheCharacterIsTheAccounts", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.inventories.set(150000, [{ ...STACK, itemId: 1610, equip: 0x2, refine: 5 }]);
  const cookie = await signIn();
  assert.match(await (await get("/characters/150000", cookie)).text(), /<a href="\/characters\/150000\/build">Build check<\/a>/);
  const body = await (await get("/characters/150000/build", cookie)).text();
  // A level 99 High Wizard is measured as a Wizard in Act 5.
  assert.match(body, /<dt>Band<\/dt><dd>Act 5, levels 87 to 99<\/dd>/);
  assert.match(body, /<h2>Entering Act 5: <a href="\/database\/maps\/a5_fild01">/);
  assert.match(body, /<td>You<\/td>[\s\S]*?<td>Fresh benchmark<\/td>/);
  assert.match(body, /<td>Invested benchmark<\/td>[\s\S]*?<td>Capped benchmark<\/td>/);
  assert.match(body, /<th>Cap<\/th>/);
  assert.match(body, /gets figures here after the next login/);
});

test("buildCheck_ShouldShowTheAccountLayerAndWhatACapCuts_WhenTheGameSavedBoth", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  // Option 13 is ATK +%, whose cap at level 99 is 40%.
  store.inventories.set(150000, [{ ...STACK, itemId: 1610, equip: 0x2, options: [[13, 90]] }]);
  store.characterArrayVars.set(150000, new Map([["AccountLayer", [1, 12, 5, 9, 25, 4, 3, 3, 0, 6]]]));
  const body = await (await get("/characters/150000/build", await signIn())).text();
  assert.match(body, /<td>ATK %<\/td>\s+<td>90% <strong>\(40% counts\)<\/strong><\/td>/);
  assert.match(body, /has 12% melee, 5% ranged and\s+20% magic damage and 10% survival against any monster\./);
});

test("buildCheck_ShouldNotFindTheCharacter_WhenItIsAnotherAccounts", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000001 }];
  assert.equal((await get("/characters/150000/build", await signIn())).status, 404);
});

test("character_ShouldShowStatsWithJobBonusAndSkillsByTree_WhenTheCharacterIsTheAccounts", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  // Suyin, a High Wizard at job level 70, has Fire Bolt 10 and a skill outside her trees.
  store.skills.set(150000, new Map([[19, 10], [5000, 1]]));
  const body = await (await get("/characters/150000?skills=list", await signIn())).text();
  assert.match(body, /<td>STR<\/td><td>1<\/td>\s*<td>\+3<\/td><td>2 status points<\/td>/);
  assert.match(body, /<td>INT<\/td><td>99<\/td>\s*<td>\+17<\/td><td>Maxed at 99<\/td>/);
  assert.match(body, /3 status points left to spend/);
  assert.match(body, /0 skill points left to spend/);
  assert.match(body, /<h3>Novice<\/h3>[^]*<h3>Magician<\/h3>[^]*<h3>Wizard<\/h3>[^]*<h3>High Wizard<\/h3>/);
  assert.match(body, /<tr><td>Fire Bolt<\/td>\s*<td>10 of 10<\/td>/);
  assert.match(body, /<tr class="muted"><td>Cold Bolt<\/td>\s*<td>0 of 10<\/td>/);
  assert.match(body, /<h3>Other skills<\/h3>[^]*<td>Skill 5000<\/td>\s*<td>1<\/td>/);
});

test("character_ShouldOfferRaisesOnlyWhereTheGameAllowsThem_WhenGivenPointsToSpend", async () => {
  const { get, signIn, store } = setup();
  // Suyin has spent the novice's 9 points and the Magician's 49, and has 2 skill points and 3 status points left.
  store.characters = [{ ...CHARACTER, accountId: 2000000, skillPoints: 2 }];
  store.skills.set(150000, new Map([[1, 9], [19, 10], [5000, 39]]));
  const body = await (await get("/characters/150000?skills=list", await signIn())).text();
  assert.match(body, /aria-label="Raise STR by 1">\+1<\/button>/);
  assert.doesNotMatch(body, /Raise INT by/);
  assert.match(body, /aria-label="Raise Cold Bolt by 1"/);
  assert.doesNotMatch(body, /Raise Fire Bolt by/);
  // Call Baby is a wedding skill, which no skill point teaches.
  assert.doesNotMatch(body, /Raise Call Baby by/);
  assert.match(body, /<td>Fire Pillar<\/td>\s*<td>0 of 10<\/td><td>Needs Fire Wall 1<\/td>/);
  assert.match(body, /a stat or skill reset costs 49,500 zeny, and\s*resetting both costs 99,000/);
});

test("character_ShouldShowATreesSkillsWhereTheSkillWindowDoes_WhenGivenATreeTab", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  // Suyin has spent 2 of the Magician's 49 points, so the Magician's tree is the last one open, and it opens first.
  store.characters = [{ ...CHARACTER, accountId: 2000000, skillPoints: 2 }];
  store.skills.set(150000, new Map([[1, 9], [19, 10]]));
  const body = await (await get("/characters/150000", cookie)).text();
  assert.match(body, /href="\/characters\/150000\?skills=1#skills" class="here" aria-current="page">Magician<\/a>/);
  assert.match(body, /href="\/characters\/150000\?skills=list#skills"\s*>List<\/a>/);
  // Fire Bolt, at its highest level, sits in the first row's sixth cell; Cold Bolt can be learned.
  assert.match(body, /<div class="skill-node learned full locked" style="grid-row: 1; grid-column: 6"\s+title/);
  assert.match(body, /<img src="\/img\/skill\/19\.png"[^>]*>\s*<span>Fire Bolt<\/span><span [^>]*>10 \/ 10/);
  assert.match(body, /<a class="skill-node" style="[^"]*" href="\/characters\/150000\/learn\?skill=14"/);
  assert.doesNotMatch(body, /aria-label="Raise Cold Bolt by 1"/);
  // The Wizard's tree waits for the Magician's points: its skills are faded, and picking one says why.
  const wizard = await (await get("/characters/150000?skills=2", cookie)).text();
  assert.match(wizard, /<a class="skill-node locked"[^>]*\s+title="As in game, the next 39 points must go to the/);
  const why = await get("/characters/150000/learn?skill=80", cookie);
  assert.equal(why.status, 400);
  assert.match(await why.text(), /As in game, the next 39 points must go to the earlier skill trees first\./);
});

test("character_ShouldLearnASkillWithWhatItNeeds_WhenGivenTheTreesPick", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000, online: false, skillPoints: 10 }];
  store.skills.set(150000, new Map([[1, 9], [19, 10], [5000, 39]]));
  const ask = await (await get("/characters/150000/learn?skill=80", cookie)).text();
  assert.match(ask, /Learn Fire Pillar 1\?/);
  assert.deepEqual([...ask.matchAll(/<tr><td>([^<]+)<\/td><td>(\d+)<\/td><td>(\d+)<\/td>/g)].map((m) => m.slice(1)),
    [["Fire Ball", "0", "5"], ["Sight", "0", "1"], ["Fire Wall", "0", "1"], ["Fire Pillar", "0", "1"]]);
  assert.match(ask, /This uses 8 of Suyin's 10 skill\s+points/);
  // The 10 points reach Fire Pillar 3, and no further.
  assert.match(ask, /level=3"\s*>Level 3 · 10\s*points<\/a><\/nav>/);
  assert.equal(store.requests.length, 0);
  const sent = await post("/characters/150000/learn", { skill: "80", level: "2" }, cookie);
  assert.equal(sent.headers.get("location"), "/characters/150000#requests");
  assert.deepEqual(store.requests.map((r) => [r.kind, r.arg]), [["SkillPlan", "17:5,10:1,18:1,80:2"]]);
  assert.match(await (await get("/characters/150000", cookie)).text(),
    /Learn Fire Pillar 2 and the skills it needs<\/span>/);
});

test("character_ShouldRefuseTheLearning_WhenTheGameWouldNotAllowIt", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000, skillPoints: 5 }];
  store.skills.set(150000, new Map([[1, 9], [19, 10], [5000, 39]]));
  const ask = await get("/characters/150000/learn?skill=80", cookie);
  assert.equal(ask.status, 400);
  assert.match(await ask.text(), /That takes 8 skill points, and there are 5 left\./);
  const sent = await post("/characters/150000/learn", { skill: "19", level: "11" }, cookie);
  assert.match(await sent.text(), /That skill can&#39;t be raised now/);
  assert.equal(store.requests.length, 0);
});

test("character_ShouldTellWhereTheNextPointsMustGo_WhenEarlierClassPointsRemain", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000, skillPoints: 2 }];
  store.skills.set(150000, new Map([[1, 9], [19, 10]]));
  const body = await (await get("/characters/150000", await signIn())).text();
  assert.match(body, /the next 39\s*points can go only to Novice and Magician skills/);
  assert.doesNotMatch(body, /Raise Fire Wall by/);
});

test("character_ShouldSendStatAndSkillRaisesToTheGame_WhenGivenAllowedOnes", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000, online: false, skillPoints: 2 }];
  store.skills.set(150000, new Map([[1, 9], [19, 10], [5000, 39]]));
  const stat = await post("/characters/150000/stat", { stat: "0", amount: "10" }, cookie);
  assert.equal(stat.status, 302);
  assert.equal(stat.headers.get("location"), "/characters/150000#requests");
  await post("/characters/150000/skill", { skill: "14" }, cookie);
  assert.deepEqual(store.requests.map((r) => [r.charId, r.kind, r.arg]),
    [[150000, "StatUp", "0,10"], [150000, "SkillUp", "14"]]);
  const body = await (await get("/characters/150000", cookie)).text();
  assert.match(body, /Raise STR by 10<\/span>\s*<span class="muted">Waiting for Suyin to log in\./);
  assert.match(body, /Raise Cold Bolt by 1<\/span>/);
});

test("character_ShouldShowAndRaiseTraits_WhenTheCharacterIsAFourthClass", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000, classId: 4252, traits: [110, 0, 0, 0, 0, 4], traitPoints: 3,
    strokes: 123 }];
  const body = await (await get("/characters/150000", cookie)).text();
  assert.match(body, /<td>POW<\/td><td>110<\/td><td>Maxed at 110<\/td>/);
  assert.match(body, /aria-label="Raise CRT by 1"/);
  assert.match(body, /3 trait points left to spend/);
  assert.match(body, /They kept\s+their name, and left the fear behind\. The hand on the hammer was nobody&#39;s\./);
  await post("/characters/150000/stat", { stat: "11", amount: "1" }, cookie);
  assert.deepEqual(store.requests.map((r) => [r.kind, r.arg]), [["StatUp", "11,1"]]);
  assert.match(await (await get("/characters/150000", cookie)).text(), /Raise CRT by 1<\/span>/);
});

test("character_ShouldLeaveOutTraits_WhenTheClassHasNone", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  const body = await (await get("/characters/150000", await signIn())).text();
  assert.doesNotMatch(body, /Trait|reforged/);
});

test("character_ShouldRefuseTheRaise_WhenGivenAStepOrSkillThePageDoesntOffer", async () => {
  const { post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000, skillPoints: 2 }];
  store.skills.set(150000, new Map([[1, 9], [19, 10], [5000, 39]]));
  const stat = await post("/characters/150000/stat", { stat: "0", amount: "7" }, cookie);
  assert.equal(stat.status, 400);
  assert.match(await stat.text(), /That stat change isn&#39;t valid/);
  const skill = await post("/characters/150000/skill", { skill: "19" }, cookie);
  assert.equal(skill.status, 400);
  assert.match(await skill.text(), /That skill can&#39;t be raised now/);
  assert.equal(store.requests.length, 0);
});

test("character_ShouldShowTheRestockListWithStorageCounts_WhenItHasOne", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.restocks.set(150000, [{ itemId: 909, amount: 50 }]);
  store.storages.set(2000000, [{ ...STACK, itemId: 909, amount: 120 }, { ...STACK, itemId: 909, amount: 30 },
    { ...STACK, itemId: 4001, amount: 8 }, { ...STACK, itemId: 1201 }]);
  const body = await (await get("/characters/150000", await signIn())).text();
  assert.match(body, /Jellopy<\/a><\/td>\s*<td><input type="number"\s+name="amount-909" value="50" min="0"[^>]*><\/td>\s*<td>150<\/td>/);
  assert.match(body, /<option value="4001">Poring Card \(8 in storage\)<\/option>/);
  assert.doesNotMatch(body, /<option value="(909|1201)"/);
});

test("character_ShouldShowAndSendTheShopBuyingSetting_WhenGivenTheRestockCard", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, online: false, accountId: 2000000 }];
  store.restocks.set(150000, [{ itemId: 909, amount: 50 }]);
  assert.match(await (await get("/characters/150000", cookie)).text(),
    /name="buy" value="1"> Buy what storage lacks[^]*With this on, Restock buys/);
  store.numbers.set(150000, new Map([["RestockBuy", 1]]));
  assert.match(await (await get("/characters/150000", cookie)).text(),
    /name="buy" value="1" checked>[^]*No shop sells anything on this list\./);
  const off = await post("/characters/150000/restock", { do: "buy" }, cookie);
  assert.equal(off.headers.get("location"), "/characters/150000#requests");
  await post("/characters/150000/restock", { do: "buy", buy: "1" }, cookie);
  assert.deepEqual(store.requests.map((r) => [r.charId, r.kind, r.arg]),
    [[150000, "RestockBuy", "0"], [150000, "RestockBuy", "1"]]);
  assert.match(await (await get("/characters/150000", cookie)).text(),
    /Turn off buying from the shops<\/span>\s*<span class="muted">Waiting for Suyin/);
});

test("character_ShouldOfferToRepairAllOfIt_WhenGivenBrokenGear", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, online: false, accountId: 2000000 }];
  store.inventories.set(150000, [{ ...STACK, itemId: 1201 }]);
  assert.doesNotMatch(await (await get("/characters/150000", cookie)).text(), /id="repair"/);
  store.inventories.set(150000, [{ ...STACK, itemId: 1201, broken: true }]);
  assert.match(await (await get("/characters/150000", cookie)).text(), /id="repair">[^]*Knife[^]*Repair all of it/);
  const sent = await post("/characters/150000/repair", {}, cookie);
  assert.equal(sent.headers.get("location"), "/characters/150000#requests");
  assert.deepEqual(store.requests.map((r) => [r.charId, r.kind, r.arg]), [[150000, "Repair", ""]]);
  assert.match(await (await get("/characters/150000", cookie)).text(),
    /Repair broken gear<\/span>\s*<span class="muted">Waiting for/);
});

test("stackKind_ShouldGiveTheLockersKind_WhenGivenEachKindOfItemThatStacks", () => {
  // A Red Potion, a Fly Wing, an Arrow, a Poring Card, an Awakening Shard, Stolen Silverware, a Bronze Key and a
  // Jellopy.
  for (const [id, type, kind] of [[501, "Healing", "Consumables"], [601, "DelayConsume", "Consumables"],
    [1750, "Ammo", "Ammo"], [4001, "Card", "Cards"], [60001, "Etc", "Crafting materials"],
    [60744, "Etc", "Valuables"], [60022, "Etc", "Keys, tokens and relics"],
    [909, "Etc", "Monster loot"]] as const) {
    assert.equal(LOCKER_KINDS[stackKind(id, type)], kind);
  }
});

test("character_ShouldCountTheLockersRestockTakesFrom_WhenTheAccountHasLockers", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.restocks.set(150000, [{ itemId: 909, amount: 50 }]);
  store.storages.set(2000000, [{ ...STACK, amount: 100 }]);
  // Locker 1 takes anything it holds, such as Jellopy; Locker 2 takes only cards, so Restock passes its Jellopy by.
  store.lockers.set(2000000, [{ id: 5, name: "Loot", slots: 100, kinds: 1 << LOCKER_HOLDS },
    { id: 6, name: "Cards", slots: 100, kinds: 0b100 }]);
  store.storageTabs.set(2000000, [[], [], [], [], [{ ...STACK, amount: 20 }],
    [{ ...STACK, amount: 1000 }, { ...STACK, itemId: 4001, amount: 3 }]]);
  const body = await (await get("/characters/150000", await signIn())).text();
  assert.match(body, /name="amount-909" value="50" min="0"[^>]*><\/td>\s*<td>120<\/td>/);
  assert.match(body, /<option value="4001">Poring Card \(3 in storage\)<\/option>/);
});

// Three days and five hours before the listings below run out.
const MARKET_NOW = 1_800_000_000;
const LISTING = { id: 1, charId: 150000, seller: "Suyin", sign: "", price: 5000, onSale: true,
  expires: new Date((MARKET_NOW + 3 * 86400 + 5 * 3600) * 1000), stack: { ...STACK, itemId: 909, amount: 40 } };

test("market_ShouldListEachStallsListings_WhenSignedIn", async () => {
  const { get, signIn, store } = setup(undefined, PARAGON, () => MARKET_NOW);
  store.listings = [LISTING, { ...LISTING, id: 2, stack: { ...STACK, itemId: 1201, refine: 7, cards: [4001, 0, 0, 0] },
    price: 250000 }, { ...LISTING, id: 3, charId: 150001, seller: "Mags", sign: "Magpie's Nest", price: 9 },
    { ...LISTING, id: 4, onSale: false }];
  const cookie = await signIn();
  const body = await (await get("/market", cookie)).text();
  assert.match(body, /<h2>Suyin&#39;s Stall<\/h2>[^]*Jellopy<\/a><\/td><td>40<\/td>\s*<td>5,000<\/td><td>3d 5h<\/td>/);
  assert.match(body, /\+7 <a[^>]*>Knife<\/a> <span class="muted">with <a[^>]*>Poring Card<\/a><\/span>[^]*250,000/);
  assert.match(body, /<h2>Magpie&#39;s Nest<\/h2>\s*<p class="muted">Mags<\/p>/);
  assert.equal(body.match(/Jellopy<\/a>/g)?.length, 2);
  const knives = await (await get("/market?q=knif", cookie)).text();
  assert.match(knives, /Knife/);
  assert.doesNotMatch(knives, /Jellopy<\/a>|Magpie/);
  assert.match(await (await get("/market?q=sword", cookie)).text(), /Nothing on sale has "sword" in its name/);
});

test("character_ShouldShowTheMarketStall_WhenTheCharacterHasListingsOrSales", async () => {
  const { get, signIn, store } = setup(undefined, PARAGON, () => MARKET_NOW);
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  const cookie = await signIn();
  assert.doesNotMatch(await (await get("/characters/150000", cookie)).text(), /Market stall/);
  store.listings = [LISTING, { ...LISTING, id: 2, onSale: false, stack: { ...STACK, itemId: 1201 } }];
  store.sales = [{ charId: 150000, itemId: 909, amount: 2, zeny: 10000, buyer: "Mags", sold: new Date(0), waiting: true },
    { charId: 150000, itemId: 909, amount: 1, zeny: 5000, buyer: "Rook", sold: new Date(0), waiting: false }];
  const body = await (await get("/characters/150000", cookie)).text();
  assert.match(body, /<h2>Market stall<\/h2>[^]*Jellopy<\/a><\/td><td>40<\/td>[^]*name="price" value="5000" min="1" max="5000"/);
  assert.match(body, /Waiting at the Consignment Clerk<\/h3>\s*<ul><li>10,000 zeny from sales<\/li><li><a[^>]*>Knife<\/a>/);
  assert.match(body, /<td>Rook<\/td><td>5,000<\/td>[^]*<td>Mags<\/td><td>10,000 <span class="muted">\(at the clerk\)/);
});

test("character_ShouldTakeBackAndLowerListings_WhenGivenTheMarketCard", async () => {
  const { post, signIn, store } = setup(undefined, PARAGON, () => MARKET_NOW);
  store.characters = [{ ...CHARACTER, accountId: 2000000 }, { ...CHARACTER, charId: 150001, accountId: 2000001 }];
  store.listings = [{ ...LISTING }, { ...LISTING, id: 2 }, { ...LISTING, id: 3, charId: 150001 }];
  const cookie = await signIn();
  const lowered = await post("/characters/150000/market", { do: "lower", listing: "1", price: "4000" }, cookie);
  assert.equal(lowered.headers.get("location"), "/characters/150000#market");
  const raised = await post("/characters/150000/market", { do: "lower", listing: "1", price: "4500" }, cookie);
  assert.equal(raised.status, 400);
  assert.match(await raised.text(), /To raise a price, see the Consignment Clerk/);
  await post("/characters/150000/market", { do: "back", listing: "2" }, cookie);
  const again = await post("/characters/150000/market", { do: "back", listing: "2" }, cookie);
  assert.match(await again.text(), /That listing isn&#39;t on sale anymore/);
  const stranger = await post("/characters/150001/market", { do: "back", listing: "3" }, cookie);
  assert.equal(stranger.status, 404);
  assert.equal((await post("/characters/150000/market", { do: "back", listing: "3" }, cookie)).status, 400);
  assert.deepEqual(store.listings.map((l) => [l.id, l.price, l.onSale]), [[1, 4000, true], [2, 5000, false],
    [3, 5000, true]]);
});

test("character_ShouldChangeTheRestockList_WhenGivenEachForm", async () => {
  const { post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 },
    { ...CHARACTER, charId: 150001, name: "Stranger", accountId: 2000001 }];
  store.inventories.set(150000, [{ ...STACK, itemId: 4001, amount: 12 }, { ...STACK, itemId: 1201 }]);
  const added = await post("/characters/150000/restock", { do: "add", item: "909", amount: "40" }, cookie);
  assert.equal(added.headers.get("location"), "/characters/150000#restock");
  await post("/characters/150000/restock", { do: "add", item: "4001", amount: "5" }, cookie);
  await post("/characters/150000/restock", { do: "save", "amount-909": "60", "amount-4001": "0" }, cookie);
  assert.deepEqual(store.restocks.get(150000), [{ itemId: 909, amount: 60 }]);
  const asked = await (await post("/characters/150000/restock", { do: "copy" }, cookie)).text();
  assert.match(asked, /<li>Poring Card\s+x12<\/li>/);
  assert.deepEqual(store.restocks.get(150000), [{ itemId: 909, amount: 60 }]);
  const changed = await (await post("/characters/150000/restock", { do: "copy", confirm: "1", shown: "4001:11" },
    cookie)).text();
  assert.match(changed, /Suyin's bag changed since you looked/);
  assert.deepEqual(store.restocks.get(150000), [{ itemId: 909, amount: 60 }]);
  await post("/characters/150000/restock", { do: "copy", confirm: "1", shown: "4001:12" }, cookie);
  assert.deepEqual(store.restocks.get(150000), [{ itemId: 4001, amount: 12 }]);
  const refused = await post("/characters/150000/restock", { do: "add", item: "1201", amount: "1" }, cookie);
  assert.equal(refused.status, 400);
  assert.match(await refused.text(), /Only items that stack can go on a Restock list\./);
  const stranger = await post("/characters/150001/restock", { do: "copy", confirm: "1", shown: "4001:12" }, cookie);
  assert.equal(stranger.status, 404);
  assert.equal(store.restocks.has(150001), false);
});

test("character_ShouldAskThenSendTheResetAtThePriceShown_WhenGivenAReset", async () => {
  const { post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  const ask = await post("/characters/150000/reset", { pick: "3" }, cookie);
  assert.match(await ask.text(), /Reset Suyin's stats and skills\?[^]*This takes 99,000 zeny/);
  assert.equal(store.requests.length, 0);
  assert.match(await (await post("/characters/150000/reset", { pick: "3" }, cookie)).text(),
    /<input type="hidden" name="price"\s*value="99000">/);
  const sent = await post("/characters/150000/reset", { pick: "3", price: "99000", confirm: "1" }, cookie);
  assert.equal(sent.status, 302);
  assert.deepEqual(store.requests.map((r) => [r.kind, r.arg]), [["Reset", "3,99000"]]);
});

test("character_ShouldRefuseTheReset_WhenThePriceChangedSinceThePageAsked", async () => {
  const { post, signIn, store } = setup();
  // Suyin leveled from 98 to 99 while the page asked at 98's price.
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  const response = await post("/characters/150000/reset", { pick: "1", price: "49000", confirm: "1" },
    await signIn());
  assert.equal(response.status, 400);
  assert.match(await response.text(), /That reset costs 49,500 zeny now\./);
  assert.equal(store.requests.length, 0);
});

test("character_ShouldRefuseTheReset_WhenTheCharacterCantPay", async () => {
  const { post, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000, zeny: 1000 }];
  const response = await post("/characters/150000/reset", { pick: "1", price: "49500", confirm: "1" },
    await signIn());
  assert.equal(response.status, 400);
  assert.match(await response.text(), /That reset costs 49,500 zeny, and Suyin has 1,000\./);
  assert.equal(store.requests.length, 0);
});

test("character_ShouldTakeBackAWaitingChangeOnlyWhileOffline_WhenAsked", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  await post("/characters/150000/stat", { stat: "1", amount: "1" }, cookie);
  assert.match(await (await get("/characters/150000", cookie)).text(), /<meta http-equiv="refresh" content="3">/);
  const online = await post("/characters/150000/cancel", { request: String(store.requests[0].id) }, cookie);
  assert.equal(online.status, 400);
  store.characters = [{ ...CHARACTER, accountId: 2000000, online: false }];
  const offline = await post("/characters/150000/cancel", { request: String(store.requests[0].id) }, cookie);
  assert.equal(offline.status, 302);
  assert.equal(store.requests.length, 0);
});

test("characters_ShouldDrawEachCharacterAsOnTheSelectScreen_WhenSignedIn", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  const cookie = await signIn();
  // Suyin, a female High Wizard in outfit color 1 with hairstyle 2 in color 3, wears Goggles (view 1).
  for (const path of ["/characters", "/characters/150000"]) {
    const body = await (await get(path, cookie)).text();
    assert.match(body,
      /<div class="look" aria-hidden="true"><img src="\/img\/look\/body\/F4010_1.png" alt=""/);
    assert.match(body, /<img src="\/img\/look\/head\/F2_3.png"[^>]*><img src="\/img\/look\/gear\/F1.png"/);
  }
});

test("character_ShouldReturnNotFound_WhenTheCharacterIsAnotherAccounts", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000001 }];
  assert.equal((await get("/characters/150000", await signIn())).status, 404);
});

test("storage_ShouldListAnEmptyCart_WhenTheCharacterKnowsPushcart", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000, pushcart: true }];
  assert.match(await (await get("/storage", await signIn())).text(),
    /href="\/storage\?tab=cart-150000">Suyin&#39;s cart<[^]*0 \/ 100</);
});

test("storage_ShouldListEverythingWithItsPlace_WhenGivenNoTab", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.storages.set(2000000, [{ ...STACK, amount: 12 }]);
  store.storageTabs.set(2000000, [[], [], [], [{ ...STACK, itemId: 1201, refine: 7 }]]);
  store.inventories.set(150000, [{ ...STACK, amount: 3, favorite: true }, { ...STACK, itemId: 4001, equip: 2 }]);
  const body = await (await get("/storage", await signIn())).text();
  assert.match(body, /aria-current="page">Everything<span class="muted">4 stacks<br>/);
  assert.match(body, /href="\/storage\?tab=0">Kafra storage<[^]*1 \/ 600</);
  assert.match(body, /href="\/storage\?tab=4">Gear Locker<[^]*1 \/ 600</);
  assert.match(body, /href="\/storage\?tab=bag-150000">Suyin&#39;s bag<[^]*2 \/ 100</);
  assert.doesNotMatch(body, /Suyin&#39;s cart/);
  assert.match(body, /<td>[^]*Jellopy<\/a><\/td>\s*<td><a href="\/storage\?tab=0">Kafra storage<\/a><\/td>\s*<td>12</);
  assert.match(body,
    /Jellopy<\/a> <span class="muted">\(favorite\)<\/span><\/td>\s*<td><a href="\/storage\?tab=bag-150000">/);
  assert.match(body, /Poring Card<\/a> <span class="muted">\(worn\)/);
});

test("storage_ShouldListOnlyMatchingItems_WhenGivenASearch", async () => {
  const { get, signIn, store } = setup();
  store.storages.set(2000000, [{ ...STACK, amount: 12 }, { ...STACK, itemId: 4001 }]);
  const body = await (await get("/storage?q=card", await signIn())).text();
  assert.match(body, /1 of 2 stacks matches\./);
  assert.match(body, /Poring Card/);
  assert.doesNotMatch(body, /Jellopy/);
});

test("storage_ShouldSearchWithinTheTab_WhenGivenATabAndASearch", async () => {
  const { get, signIn, store } = setup();
  store.storages.set(2000000, [{ ...STACK, itemId: 4001, amount: 7 }]);
  store.storageTabs.set(2000000, [[], [], [], [STACK, { ...STACK, itemId: 4001 }]]);
  const body = await (await get("/storage?tab=4&q=poring", await signIn())).text();
  assert.match(body, /1 of 2 stacks matches\./);
  assert.doesNotMatch(body, /Jellopy/);
  assert.match(body, /name="tab" value="4"/);
  assert.match(body, /href="\/storage\?tab=0&(amp;)?q=poring">Kafra storage</);
});

test("storage_ShouldShowIconsWithATooltip_WhenAskedForThem", async (t) => {
  const jellopy = DATABASE.item.get(909)!;
  t.after(() => delete jellopy.sell);
  jellopy.sell = 3;
  const { get, signIn, store } = setup();
  store.storages.set(2000000, [{ ...STACK, amount: 12 },
    { ...STACK, itemId: 1201, refine: 7, broken: true, cards: [4001, 0, 0, 0] }]);
  const cookie = await signIn();
  const body = await (await get("/storage?view=grid", cookie)).text();
  assert.match(body, /<label title="Jellopy ×12, Kafra storage\nSells for 3 each, 36 in all"><input type="checkbox"/);
  assert.match(body, /data-details="\/storage\?view=grid&amp;item=0\.1#item"[^]*<span>12<\/span><\/label>/);
  // What the list shows is in the tooltip, so stacks of one item can be told apart.
  assert.match(body,
    /title="\+7 Knife, Kafra storage\nWith Poring Card\nBroken\nSells for [^"]*">[^]*<span>\+7<\/span>/);
});

test("storage_ShouldKeepThePlaceAndLayout_WhenTheSearchIsCleared", async () => {
  const { get, signIn } = setup();
  const cookie = await signIn();
  const asked = "/storage?tab=4&q=a&in=effects&kind=card&tier=3&from=10&sort=worth&view=grid";
  assert.match(await (await get(asked, cookie)).text(),
    /<a href="\/storage\?tab=4&(amp;)?sort=worth&(amp;)?view=grid">Clear<\/a>/);
  assert.doesNotMatch(await (await get("/storage?tab=4&sort=worth", cookie)).text(), />Clear</);
});

test("storage_ShouldShowAnEmptyCart_WhenItsTheOneAskedFor", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  // A saved search can also name a character that's gone.
  const body = await (await get("/storage?tab=cart-150000&wearer=999", await signIn())).text();
  assert.match(body, /Suyin&#39;s cart is empty\./);
  assert.doesNotMatch(body, />Clear</);
});

test("storage_ShouldCountAHatchedPetsEgg_WhenItSaysHowFullABagIs", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.inventories.set(150000, [STACK, { ...STACK, itemId: 9001, broken: true, cards: [0x0100, 0, 0, 0] }]);
  const body = await (await get("/storage?tab=bag-150000", await signIn())).text();
  assert.match(body, /Suyin&#39;s bag<[^]*2 \/ 100</);
  assert.match(body, /1 stack\. A shop/);
});

test("storage_ShouldSplitTheListIntoPages_WhenItFindsMoreThanOneHolds", async () => {
  const { get, signIn, store } = setup();
  store.storages.set(2000000, Array(PER_PAGE + 1).fill(STACK));
  const cookie = await signIn();
  assert.match(await (await get("/storage", cookie)).text(),
    /Page 1 of 2<\/span>\s*<a href="\/storage\?page=2">Next</);
  const last = await (await get("/storage?page=9", cookie)).text();
  assert.match(last, /<a href="\/storage">Previous<\/a>\s*<span class="muted">Page 2/);
  assert.equal(last.match(/database\/items\/909/g)?.length, 1);
});

test("storage_ShouldKeepASearchUnderItsName_WhenTheAccountSavesIt", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.storages.set(2000000, [STACK]);
  assert.match(await (await get("/storage?kind=card&sort=worth", cookie)).text(),
    /name="address"\s+value="\/storage\?kind=card&(amp;)?sort=worth"/);
  const saved = await post("/storage/saved",
    { name: " Cards ", address: "/storage?kind=card&sort=worth&junk=1" }, cookie);
  assert.equal(saved.headers.get("location"), "/storage?kind=card&sort=worth");
  assert.match(await (await get("/storage", cookie)).text(),
    /<a href="\/storage\?kind=card&(amp;)?sort=worth">Cards<\/a>/);
  // An address from elsewhere keeps only what the page knows.
  await post("/storage/saved", { name: "Cards", address: "https://example.com/?tab=4" }, cookie);
  assert.deepEqual(await store.savedSearches(2000000), [{ name: "Cards", address: "/storage?tab=4" }]);
  assert.equal((await post("/storage/saved", { name: " ", address: "/storage?q=a" }, cookie)).status, 400);
  await post("/storage/saved/delete", { name: "Cards" }, cookie);
  assert.deepEqual(await store.savedSearches(2000000), []);
  for (let n = 0; n < SAVED_MOST; n++) await store.saveSearch(2000000, `Search ${n}`, "/storage?q=a");
  assert.equal((await post("/storage/saved", { name: "One more", address: "/storage?q=a" }, cookie)).status, 400);
  assert.equal((await post("/storage/saved", { name: "Search 3", address: "/storage?q=b" }, cookie)).status, 302);
});

/** A signed-in player with 300 Jellopies and two Knives in Kafra storage and an empty Gear Locker. */
async function mover() {
  const { get, post, signIn, store } = setup(), cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000, online: false }];
  store.storages.set(2000000, [{ ...STACK, amount: 300 }, { ...STACK, itemId: 1201, uniqueId: "7" },
    { ...STACK, itemId: 1201, uniqueId: "8" }]);
  return { store, get: async (path: string) => (await get(path, cookie)).text(),
    post: (path: string, fields: Record<string, string>) => post(path, fields, cookie) };
}

test("storageMove_ShouldSendWhatIsTicked_WhenItFits", async () => {
  const { store, get, post } = await mover();
  const list = await get("/storage?tab=0");
  assert.match(list, /name="stack" value="0\.1" form="move" data-amount="300"/);
  assert.match(list, /name="amount-0\.1" min="1" max="300" value="300"/);
  const sent = await post("/storage/move", { stack: "0.1", "amount-0.1": "50", to: "4", address: "/storage?tab=0" });
  assert.equal(sent.headers.get("location"), "/storage?tab=0#requests");
  assert.deepEqual(store.itemMoves[0].lines.map(({ from, to, amount, moved }) => [from, to, amount, moved]),
    [[0, 4, 50, null]]);
  const waiting = await get("/storage?tab=0");
  assert.match(waiting, /Jellopy ×50 from Kafra storage to Gear Locker<[^>]*><span class="muted">Waiting for one of/);
  // It can't be sent twice.
  assert.match(waiting, /\(on its way\)/);
  assert.equal((await post("/storage/move", { stack: "0.1", to: "4" })).status, 400);
  // More than there are is all there are.
  await post("/storage/move", { stack: "0.2", amount: "9", to: "4" });
  assert.equal(store.itemMoves[1].lines[0].amount, 1);
});

test("storageMove_ShouldOfferWhatFits_WhenThePlaceIsTooFull", async () => {
  const { store, post } = await mover();
  store.lockers.set(2000000, [{ id: 5, name: "Potions", slots: 1, kinds: 1 }]);
  const refused = await post("/storage/move", { all: "1", to: "5", address: "/storage?tab=0" });
  assert.equal(refused.status, 400);
  const body = await refused.text();
  assert.match(body, /These need 3 free slots in Potions, and it has 1\./);
  assert.match(body, /name="stack" value="0\.3">[^]*name="fitting" value="1">Move as many as fit</);
  assert.equal(store.itemMoves.length, 0);
  await post("/storage/move", { all: "1", to: "5", address: "/storage?tab=0", fitting: "1" });
  assert.equal(store.itemMoves[0].lines.length, 1);
});

test("storageMove_ShouldLeaveLockedItems_WhenEverythingMoves", async () => {
  const { store, get, post } = await mover();
  await post("/storage/lock", { stack: "0.2", copies: "this", address: "/storage?tab=0" });
  assert.deepEqual(await store.itemLocks(2000000), [{ accountId: 2000000, itemId: 1201, copy: "#7" }]);
  const body = await get("/storage?tab=0&item=0.2");
  assert.match(body, /This copy is locked\.[^]*>Unlock</);
  assert.match(body, /Move all 2<\/button><span class="muted">1 locked item stays</);
  await post("/storage/move", { all: "1", to: "4", address: "/storage?tab=0" });
  assert.deepEqual(store.itemMoves[0].lines.map(({ stack }) => stack.split(":")[0]), ["909", "1201"]);
  // One by itself can still go.
  await post("/storage/move", { stack: "0.2", to: "4" });
  assert.equal(store.itemMoves.length, 2);
  await post("/storage/lock", { stack: "0.2", copies: "" });
  assert.deepEqual(await store.itemLocks(2000000), []);
});

test("storageMove_ShouldBeTakenBack_WhenTheGameHasNotStarted", async () => {
  const { store, get, post } = await mover();
  await post("/storage/move", { stack: "0.1", to: "4" });
  assert.match(await get("/storage"), /action="\/storage\/move\/cancel"/);
  assert.equal((await post("/storage/move/cancel", { move: "1" })).status, 302);
  assert.equal(store.itemMoves.length, 0);
  // While somebody is online the game makes it at once, unless it has to wait.
  store.characters[0].online = true;
  await post("/storage/move", { stack: "0.1", to: "bag-150000" });
  assert.equal((await post("/storage/move/cancel", { move: "1" })).status, 400);
  store.itemMoves[0].waits = 1;
  assert.match(await get("/storage"), /Waiting for Suyin to be in a town or camp\./);
  assert.equal((await post("/storage/move/cancel", { move: "1" })).status, 302);
});

test("storageMove_ShouldKeepWhatMoved_WhenTheRestIsTakenBack", async () => {
  const { store, get, post } = await mover();
  await post("/storage/move", { all: "1", to: "4", address: "/storage?tab=0" });
  store.itemMoves[0].lines[1].moved = 1;
  await post("/storage/move/cancel", { move: "1" });
  assert.deepEqual(store.itemMoves[0].lines.map(({ moved }) => moved), [1]);
  assert.match(await get("/storage"), /Knife from Kafra storage to Gear Locker[^]*Moved\.[^]*>Undo</);
});

test("storageMove_ShouldReloadThePage_WhenTheGameIsMakingIt", async () => {
  const { store, get, post } = await mover();
  await post("/storage/move", { stack: "0.1", to: "4" });
  assert.doesNotMatch(await get("/storage"), /location\.reload/);
  store.characters[0].online = true;
  assert.match(await get("/storage"), /location\.reload/);
});

test("storageMove_ShouldBeUndoneOnce_WhenItIsDone", async () => {
  const { store, get, post } = await mover();
  await post("/storage/move", { all: "1", to: "4", address: "/storage?tab=0" });
  const [move] = store.itemMoves;
  move.doneAt = new Date();
  move.lines = move.lines.map((line, i) => ({ ...line, moved: i ? line.amount : 0, reason: i ? 0 : 3 }));
  const all = await get("/storage/moves");
  assert.match(all, /3 stacks from Kafra storage to Gear Locker</);
  assert.match(all, /2 of 3 stacks moved in full\. Jellopy ×300 didn&#39;t fit\./);
  assert.match(all, />Undo</);
  assert.match(all, /class="band-title">Characters</);
  await post("/storage/move/undo", { move: "1" });
  assert.deepEqual(store.itemMoves[1].lines.map(({ from, to, amount }) => [from, to, amount]), [[4, 0, 1], [4, 0, 1]]);
  assert.match(await get("/storage"), /Undo: 2 stacks from Gear Locker to Kafra storage[^]*Undo sent/);
  assert.equal((await post("/storage/move/undo", { move: "1" })).status, 400);
  // An undo that moved nothing can be tried again.
  store.itemMoves[1].doneAt = new Date();
  store.itemMoves[1].lines = store.itemMoves[1].lines.map((line) => ({ ...line, moved: 0, reason: 3 }));
  assert.equal((await post("/storage/move/undo", { move: "1" })).status, 302);
});

test("storageMove_ShouldMoveAllOfTheOtherPlace_WhenTwoAreSideBySide", async () => {
  const { store, post } = await mover();
  store.storageTabs.set(2000000, [[], [], [], [STACK]]);
  for (const to of ["4", "0"]) await post("/storage/move", { all: "1", to, address: "/storage?tab=0&beside=4" });
  assert.deepEqual(store.itemMoves.map(({ lines }) => [lines.length, lines[0].from, lines[0].to]),
    [[3, 0, 4], [1, 4, 0]]);
});

test("storageTag_ShouldTagOneCopyOrAllOfThem_WhenGivenAName", async () => {
  const { store, get, post } = await mover();
  await post("/storage/tag", { stack: "0.1", name: " for my  Acolyte ", address: "/storage?tab=0" });
  const sent = await post("/storage/tag", { stack: "0.2", name: "FOR MY ACOLYTE", copies: "this",
    address: "/storage?tab=0&item=0.2" });
  assert.equal(sent.headers.get("location"), "/storage?tab=0&item=0.2#item");
  assert.deepEqual(await store.tags(2000000), [{ id: 1, name: "for my Acolyte", color: 1 }]);
  assert.deepEqual(await store.itemTags(2000000),
    [{ itemId: 909, copy: "", tagId: 1 }, { itemId: 1201, copy: "#7", tagId: 1 }]);
  const list = await get("/storage?tag=1");
  assert.match(list, /class="tag tag-1">for my Acolyte</);
  assert.match(list, /value="1" selected>Tagged for my Acolyte</);
  assert.match(await get("/storage?tab=0&item=0.2"), /aria-label="Remove the tag for my Acolyte"/);
  await post("/storage/tag", { stack: "0.2", off: "1" });
  assert.deepEqual((await store.itemTags(2000000)).map(({ itemId }) => itemId), [909]);
  for (const fields of [{ stack: "0.1", name: " " }, { stack: "0.1", name: "x".repeat(25) },
    { stack: "0.9", name: "keep" }, { name: "keep" }]) {
    assert.equal((await post("/storage/tag", fields as Record<string, string>)).status, 400);
  }
  for (let n = 0; n < TAGS_MOST - 1; n++) await store.addTag(2000000, `Tag ${n}`, 0);
  assert.equal((await post("/storage/tag", { stack: "0.1", name: "One more" })).status, 400);
  assert.equal((await post("/storage/tag", { stack: "0.1", name: "Tag 3" })).status, 302);
});

test("storageRules_ShouldTellQuickStashWhatTheyComeTo_WhenTheyChange", async () => {
  const { store, get, post } = await mover();
  const places = () => store.sortRows.get(2000000)!.filter(({ itemId, step }) => (itemId === 909 || itemId === 1201)
    && !step).map(({ itemId, copy, place }) => [itemId, copy, place]);
  assert.match(await get("/storage?kind=weapon"), /action="\/storage\/rule"/);
  assert.doesNotMatch(await get("/storage?state=worn"), /action="\/storage\/rule"/);
  await post("/storage/rule", { address: "/storage?tab=0&kind=weapon&sort=worth", to: "4" });
  await post("/storage/rule", { address: "/storage?q=e", to: "0" });
  assert.deepEqual(await store.sortRules(2000000),
    [{ address: "/storage?kind=weapon", place: 4 }, { address: "/storage?q=e", place: 0 }]);
  assert.deepEqual(places(), [[909, "", 0], [1201, "", 4]]);
  // The first rule that fits decides, and the same search again only gets another place.
  await post("/storage/rules", { rule: "/storage?q=e", do: "up" });
  assert.deepEqual(places(), [[909, "", 0], [1201, "", 0]]);
  await post("/storage/rule", { address: "/storage?q=e", to: "4" });
  await post("/storage/rules", { rule: "/storage?kind=weapon", do: "place", to: "0" });
  assert.deepEqual((await store.sortRules(2000000)).map(({ place }) => place), [4, 0]);
  assert.match(await get("/storage/sorting"), /<td>1<\/td><td><a href="\/storage\?q=e">[^]*<td>3<\/td>[^]*<td>0<\/td>/);
  // A lock counts for more than a rule.
  await post("/storage/lock", { stack: "0.2", copies: "this" });
  assert.deepEqual(places(), [[909, "", 4], [1201, "", 4], [1201, "#7", STAYS]]);
  await post("/storage/rules", { rule: "/storage?q=e", do: "delete" });
  assert.deepEqual(places(), [[1201, "", 0], [1201, "#7", STAYS]]);
  for (const fields of [{ address: "/storage?kind=weapon", to: "14" }, { address: "/storage?kind=weapon", to: "9" },
    { address: "/storage?kind=weapon" }, { address: "/storage?state=worn", to: "0" }, { address: "/storage", to: "0" }]) {
    assert.equal((await post("/storage/rule", fields as Record<string, string>)).status, 400, fields.address);
  }
  assert.equal((await post("/storage/rules", { rule: "/storage?q=gone", do: "up" })).status, 400);
});

test("storageTags_ShouldTakeTheirRulesAlong_WhenDeleted", async () => {
  const { store, get, post } = await mover();
  await post("/storage/tag", { stack: "0.1", name: "junk" });
  await post("/storage/tag", { stack: "0.2", name: "keep" });
  assert.deepEqual((await store.itemTags(2000000)).map(({ itemId, copy }) => [itemId, copy]), [[909, ""], [1201, "#7"]]);
  await post("/storage/rule", { address: "/storage?tag=1", to: "4" });
  assert.match(await get("/storage/sorting"), />tagged junk</);
  await post("/storage/tags", { tag: "1", do: "save", name: "Bake-Off", color: "3" });
  const page = await get("/storage/sorting");
  assert.match(page, />tagged Bake-Off</);
  assert.match(page, /class="tag tag-3">Bake-Off</);
  assert.equal((await post("/storage/tags", { tag: "1", do: "save", name: "KEEP", color: "3" })).status, 400);
  await post("/storage/tags", { tag: "1", do: "delete" });
  assert.deepEqual([await store.sortRules(2000000), (await store.tags(2000000)).map(({ name }) => name),
    store.sortRows.get(2000000)], [[], ["keep"], []]);
});

test("storageSorting_ShouldMoveWhatThePreviewShowed_WhenNothingChangedSince", async () => {
  const { store, get, post } = await mover();
  store.inventories.set(150000, [{ ...STACK, amount: 7 }, { ...STACK, itemId: 1201, uniqueId: "9", equip: 2 }]);
  await post("/storage/rule", { address: "/storage?q=jellopy", to: "4" });
  await post("/storage/rule", { address: "/storage?kind=weapon", to: "0" });
  const plan = (page: string) => page.match(/name="plan"\s+value="(\w+)"/)![1];
  const preview = await get("/storage/sorting?preview=1");
  assert.match(preview, /1 stack to Gear Locker</);
  assert.match(preview, /<td>300<\/td>\s*<td>Kafra storage<\/td><td>&quot;jellopy&quot; in the name</);
  const withBags = await get("/storage/sorting?preview=1&bags=1");
  assert.match(withBags, /2 stacks to Gear Locker</);
  // A plan for something else is shown again instead of moving anything.
  const refused = await post("/storage/sorting/go", { what: "sort", bags: "1", plan: plan(preview) });
  assert.equal(refused.status, 400);
  assert.match(await refused.text(), /changed since[^]*2 stacks to Gear Locker</);
  assert.equal(store.itemMoves.length, 0);
  assert.equal((await post("/storage/sorting/go", { what: "sort", bags: "1", plan: plan(withBags) })).status, 302);
  assert.deepEqual(store.itemMoves.map(({ charId, lines }) => [charId, lines.map(({ from, to, amount }) =>
    [from, to, amount])]), [[0, [[0, 4, 300]]], [150000, [[-2, 4, 7]]]]);
  // What's on its way isn't moved again.
  assert.match(await get("/storage/sorting?preview=1&bags=1"), /There's nothing to move right now\./);
});

test("storageCleanup_ShouldGatherAStack_WhenItIsInTwoPlaces", async () => {
  const { store, get, post } = await mover();
  store.storageTabs.set(2000000, [[], [], [], [{ ...STACK, amount: 400 }]]);
  const page = await get("/storage/cleanup"), plan = page.match(/name="plan"\s+value="(\w+)"/)![1];
  assert.match(page, /1 stack to Gear Locker<[^]*Jellopy[^]*<td>Kafra storage<\/td>/);
  assert.match(page, />Kafra storage<\/a><\/td><td>3 of 600<\/td><td>1 stack could join others/);
  await post("/storage/sorting/go", { what: "gather", plan });
  assert.deepEqual(store.itemMoves[0].lines.map(({ from, to, amount }) => [from, to, amount]), [[0, 4, 300]]);
});

/** mover, with a price for what it has: 3 zeny for a Jellopy and 50 for a Knife. */
async function seller(t: TestContext) {
  const items = [909, 1201].map((id) => DATABASE.item.get(id)!), before = items.map(({ sell }) => sell);
  t.after(() => items.forEach((item, i) => { item.sell = before[i]; }));
  [items[0].sell, items[1].sell] = [3, 50];
  return mover();
}

test("storageSell_ShouldAskFirst_WhenSomethingIsTicked", async (t) => {
  const { store, get, post } = await seller(t);
  assert.match(await get("/storage?tab=0"), /formaction="\/storage\/sell" formnovalidate>Sell<[^]*>Sell all</);
  const asked = await post("/storage/sell", { stack: "0.1", "amount-0.1": "50", address: "/storage?tab=0" });
  const body = await asked.text();
  assert.match(body, /1 stack, for 150 zeny<[^]*name="stack" value="0\.1"[^]*name="amount-0\.1"\s+value="50"/);
  assert.match(body, /<td>50 of 300<\/td>/);
  assert.equal(store.itemMoves.length, 0);
  const sent = await post("/storage/sell/confirm",
    { stack: "0.1", "amount-0.1": "50", address: "/storage?tab=0", bank: "1", junk: "1" });
  assert.equal(sent.headers.get("location"), "/storage?tab=0#requests");
  const [{ bank, lines: [line] }] = store.itemMoves;
  assert.deepEqual([bank, line.from, line.to, line.amount], [true, 0, 15, 50]);
  const waiting = await get("/storage");
  assert.match(waiting, /Sale: Jellopy ×50 from Kafra storage<[^]*Waiting for one of[^]*\(junk, on its way\)/);
  // The next sale starts with what was picked last.
  assert.match(await (await post("/storage/sell", { stack: "0.2" })).text(), /value="1" selected>My bank</);
  assert.deepEqual(await store.junk(2000000), [909]);
});

test("storageSell_ShouldWantASecondYes_WhenAnItemIsRefined", async (t) => {
  const { store, post } = await seller(t);
  store.storages.get(2000000)![1].refine = 7;
  const body = await (await post("/storage/sell", { all: "1", address: "/storage?tab=0" })).text();
  assert.match(body, /2 stacks, for 950 zeny</);
  assert.match(body, /name="sure" value="0\.2" data-zeny="50"[^]*>\(refined to \+7\)</);
  // Sent along as if it were like the others, it's asked about again.
  const again = await post("/storage/sell/confirm", { stack: "0.2" });
  assert.equal(again.status, 400);
  assert.match(await again.text(), /nothing was sold yet/);
  assert.equal(store.itemMoves.length, 0);
  assert.equal((await post("/storage/sell/confirm", { sure: "0.2" })).status, 302);
  assert.equal(store.itemMoves[0].lines.length, 1);
});

test("storageSell_ShouldRefuse_WhenNothingCanBeSold", async (t) => {
  const { store, post } = await seller(t);
  await post("/storage/lock", { stack: "0.1", copies: "every" });
  const says = async (path: string, fields: Record<string, string>) => {
    const refused = await post(path, fields);
    assert.equal(refused.status, 400);
    return refused.text();
  };
  assert.match(await says("/storage/sell", { stack: "0.1" }), /Those are locked\. Unlock them first\./);
  assert.match(await says("/storage/sell/confirm", { stack: "0.1" }), /nothing was sold yet/);
  assert.match(await says("/storage/sell", {}), /First tick the items/);
  assert.match(await says("/storage/sell/confirm", {}), /Nothing was ticked/);
  assert.match(await says("/storage/sell", { stack: "0.9" }), /That item isn&#39;t there anymore/);
  assert.equal(store.itemMoves.length, 0);
});

test("storageSell_ShouldGoThroughOnce_WhenItsSentTwiceAtOnce", async (t) => {
  const { store, post } = await seller(t);
  const choice = store.sellChoice.bind(store);
  store.sellChoice = (accountId) => new Promise((done) => setTimeout(() => done(choice(accountId)), 5));
  const send = () => post("/storage/sell/confirm", { stack: "0.1", "amount-0.1": "50" });
  assert.deepEqual((await Promise.all([send(), send()])).map(({ status }) => status).sort(), [302, 400]);
  assert.equal(store.itemMoves.length, 1);
});

test("storageLock_ShouldRefuse_WhenASaleOfTheItemIsWaiting", async (t) => {
  const { store, post } = await seller(t);
  store.storages.get(2000000)!.push({ ...STACK, itemId: 909, amount: 5, uniqueId: "7" });
  await post("/storage/sell/confirm", { stack: "0.1", "amount-0.1": "50" });
  // The other stack isn't in the sale, but a lock on every copy would cover the one that is.
  for (const [stack, copies] of [["0.1", "this"], ["0.4", "every"]]) {
    const refused = await post("/storage/lock", { stack, copies });
    assert.equal(refused.status, 400);
    assert.match(await refused.text(), /in a sale that&#39;s still waiting/);
  }
  assert.equal((await post("/storage/lock", { stack: "0.4", copies: "this" })).status, 302);
  assert.equal((await post("/storage/lock", { stack: "0.2", copies: "every" })).status, 302);
  store.itemMoves[0].doneAt = new Date();
  assert.equal((await post("/storage/lock", { stack: "0.4", copies: "every" })).status, 302);
});

test("storageSell_ShouldTakeWhatIsOnTheJunkList_WhenItsSoldAtOnce", async (t) => {
  const { store, get, post } = await seller(t);
  await post("/storage/junk", { item: "1201", junk: "1", address: "/storage?tab=0&item=0.2" });
  assert.match(await get("/storage?tab=0&item=0.2"), /It&#39;s on your|It's on your/);
  store.inventories.set(150000, [{ ...STACK, itemId: 1201, uniqueId: "9" }]);
  const list = await get("/storage/selling");
  assert.match(list, /value="\/storage\?state=junk"><button type="submit" name="all" value="1">Sell all your/);
  assert.match(list, />Sell all your junk: 3\s+stacks</);
  assert.match(list, />Knife<\/a><\/td><td>3</);
  const body = await (await post("/storage/sell", { all: "1", address: "/storage?state=junk" })).text();
  assert.match(body, /3 stacks, for 150 zeny</);
  assert.doesNotMatch(body, /Jellopy/);
  await post("/storage/junk", { item: "1201" });
  assert.deepEqual(await store.junk(2000000), []);
  await post("/storage/junk", { valuables: "1" });
  assert.ok((await store.junk(2000000)).includes(60763));
});

test("storageSell_ShouldAskAboutMore_WhenTheAccountLowersThePrice", async (t) => {
  const { get, post } = await seller(t);
  await post("/storage/selling/above", { above: "49" });
  assert.match(await (await post("/storage/sell", { stack: "0.2" })).text(), /sells for more than 49 each/);
  assert.equal((await post("/storage/selling/above", { above: "lots" })).status, 400);
  await post("/storage/selling/above", { above: "1,000" });
  assert.match(await get("/storage/selling"), /name="above"\s+value="1000"/);
});

test("storageBuyback_ShouldReturnAStackForItsPrice_WhenItWasSoldToday", async (t) => {
  const { store, get, post } = await seller(t);
  await post("/storage/sell/confirm", { all: "1", stack: "0.1", address: "/storage?tab=0" });
  await post("/storage/sell/confirm", { stack: "0.2" });
  for (const move of store.itemMoves) {
    move.doneAt = new Date();
    move.lines = move.lines.map((line) => ({ ...line, moved: line.amount, kept: line.amount, price: 4 }));
  }
  assert.match(await get("/storage"), /Sold for 1,200 zeny\.<[^]*href="\/storage\/selling#sold">Buy back</);
  const list = await get("/storage/selling");
  assert.match(list, /Jellopy ×300<\/td><td>1,200 zeny<[^]*value="1\.0"/);
  assert.equal((await post("/storage/buyback", { buy: "1.0", to: "4", bank: "1" })).status, 302);
  const { undoes, bank, lines } = store.itemMoves[2];
  assert.deepEqual([undoes, bank, lines.map(({ line, from, to, amount }) => [line, from, to, amount])],
    [1, true, [[0, 15, 4, 300]]]);
  assert.match(await get("/storage"), />Buyback: Jellopy ×300/);
  // It can't be bought back twice, and isn't offered meanwhile.
  assert.equal((await post("/storage/buyback", { buy: "1.0", to: "" })).status, 400);
  assert.doesNotMatch(await get("/storage/selling"), /value="1\.0"/);
  // Nor from a sale that's too old or somebody else's, or into the Garden Chest.
  assert.equal((await post("/storage/buyback", { buy: "9" })).status, 400);
  assert.equal((await post("/storage/buyback", { buy: "2", to: "14" })).status, 400);
  store.itemMoves[1].doneAt = new Date(0);
  assert.equal((await post("/storage/buyback", { buy: "2" })).status, 400);
});

test("storage_ShouldShowTwoPlaces_WhenOneIsPutBesideTheOther", async () => {
  const { get } = await mover();
  const body = await get("/storage?tab=0&beside=4&kind=gear");
  assert.match(body, /<section class="side" aria-label="Kafra storage">[^]*form="move-0"[^]*aria-label="Gear Locker">/);
  assert.equal(body.match(/<label draggable="true"/g)?.length, 2);
  // Beside itself or a place that isn't there, there's only the list.
  for (const beside of ["0", "77"]) assert.doesNotMatch(await get(`/storage?tab=0&beside=${beside}`), /class="side"/);
});

test("storage_ShouldShowTheExtraBonus_WhenAUniqueIsAncient", async () => {
  const { get, signIn, store } = setup();
  store.storages.set(2000000, [{ ...STACK, itemId: 1201, options: [[1, 5]], ancient: [3, 9] }]);
  const body = await (await get("/storage", await signIn())).text();
  assert.match(body, /<ul class="options"><li>[^<]+<\/li><li>Ancient: [^<]*9[^<]*<\/li><\/ul>/);
});

test("stackKey_ShouldTellEveryFieldApart_WhenGivenARow", () => {
  const options = Object.fromEntries([0, 1, 2, 3, 4].flatMap((i) => [[`option_id${i}`, 10 + i],
    [`option_val${i}`, i ? 20 + i : -7], [`option_parm${i}`, i ? 30 + i : -1]]));
  assert.equal(stackKey({ nameid: 1201, identify: 1, refine: 7, attribute: 0, enchantgrade: 2, expire_time: 0, bound: 1,
    unique_text: "18446744073709551615", card0: 4001, card1: 0, card2: 0, card3: 5, ...options }),
  "1201:1:7:0:2:0:1:18446744073709551615:4001:0:0:5:10:-7:-1:11:21:31:12:22:32:13:23:33:14:24:34");
});

test("ancientOf_ShouldReadTheBonusFromTheLastFourParams_WhenTheyHoldOne", () => {
  // setancient in the game puts bonus 1003 at -5 this way.
  assert.deepEqual(ancientOf({ option_parm0: 1, option_parm1: 235, option_parm2: 3, option_parm3: 251,
    option_parm4: 255 }), [1003, -5]);
  // The column is a signed byte.
  assert.deepEqual(ancientOf({ option_parm1: -21, option_parm2: 3, option_parm3: 44, option_parm4: 1 }), [1003, 300]);
  assert.equal(ancientOf({ option_parm0: 17, option_parm1: 0, option_parm2: 0, option_parm3: 0, option_parm4: 0 }),
    undefined);
});

test("storage_ShouldReturnNotFound_WhenGivenALockerTheAccountHasNotBought", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  store.storageTabs.set(2000000, [[], [], [], [{ ...STACK, itemId: 1201 }]]);
  const gear = await get("/storage?tab=4", cookie);
  assert.equal(gear.status, 200);
  assert.match(await gear.text(), /<summary>Settings for Gear Locker: /);
  assert.equal((await get("/storage?tab=5", cookie)).status, 404);
  assert.equal((await get("/storage?tab=gear", cookie)).status, 404);
});

test("storage_ShouldShowALockersSettings_WhenGivenItsTab", async () => {
  const { get, signIn, store } = setup();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }, { ...CHARACTER, charId: 150001, name: "Kestrel",
    online: false, accountId: 2000000 }];
  store.lockers.set(2000000, [{ id: 5, name: "Potions", slots: 100, kinds: 1 << LOCKER_HOLDS | 0b1 },
    { id: 6, name: "Cards", slots: 200, kinds: 1 << LOCKER_HOLDS | 0b101 }]);
  store.storageTabs.set(2000000, [[], [], [], [], [], [STACK, { ...STACK, itemId: 4001 }]]);
  const body = await (await get("/storage?tab=6", await signIn())).text();
  assert.match(body, /<summary>Settings for Cards: /);
  assert.match(body, /aria-current="page">Cards<[^]*2 \/ 200</);
  assert.match(body, /name="kind-2" value="1" checked> Cards\s*<\/label>/);
  assert.match(body, /name="kind-0" value="1" checked> Consumables <span class="muted">\(Potions gets them first, except what this locker already holds\)<\/span>/);
  assert.match(body, /name="kind-3" value="1"> Crafting materials/);
  // Both lockers take what they hold, and neither gets it before the other.
  assert.match(body, /value="1" checked> Anything it already holds<\/label>/);
  assert.match(body, /<option value="150000">Suyin\s+\(1,234,567 zeny\)<\/option><option value="150001">Kestrel/);
  assert.match(body, /Add 100 slots for 2,000,000 zeny/);
});

test("storage_ShouldFillTheFirstLockerLast_WhenABoughtOneTakesTheSameKind", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  store.lockers.set(2000000, [{ id: 5, name: "Blades", slots: 100, kinds: 1 << LOCKER_GEAR }]);
  assert.match(await (await get("/storage?tab=4", cookie)).text(),
    /name="kind-7" value="1" checked> Weapons <span class="muted">\(Blades gets them first\)/);
  assert.match(await (await get("/storage?tab=5", cookie)).text(), /name="kind-7" value="1" checked> Weapons\s*<\/label>/);
});

test("storage_ShouldRenameTheFirstLocker_WhenTheAccountHasBoughtNone", async () => {
  const { post, signIn, store } = setup();
  await post("/storage/locker", { locker: "4", do: "name", name: "Everything" }, await signIn());
  assert.deepEqual(store.requests.map((r) => [r.charId, r.kind, r.arg]), [[0, "LockerName", "4,Everything"]]);
});

test("storage_ShouldSendTheLockerChange_WhenGivenEachForm", async () => {
  const { post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, online: false, accountId: 2000000 }];
  store.lockers.set(2000000, [{ id: 5, name: "Locker 1", slots: 100, kinds: 0 }]);
  const renamed = await post("/storage/locker", { locker: "5", do: "name", name: " Potions, mostly " }, cookie);
  assert.equal(renamed.headers.get("location"), "/storage?tab=5#requests");
  await post("/storage/locker", { locker: "5", do: "kinds", "kind-1": "1", "kind-5": "1" }, cookie);
  await post("/storage/locker", { locker: "5", do: "grow", slots: "100", char: "150000" }, cookie);
  assert.deepEqual(store.requests.map((r) => [r.charId, r.kind, r.arg]), [[0, "LockerName", "5,Potions, mostly"],
    [0, "LockerKinds", "5,34"], [150000, "LockerGrow", "5,100"]]);
});

test("storage_ShouldRefuseTheLockerChange_WhenItIsntValid", async () => {
  const { post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }, { ...CHARACTER, charId: 150001, name: "Kestrel",
    online: false, accountId: 2000000 }];
  store.lockers.set(2000000, [{ id: 5, name: "Locker 1", slots: 200, kinds: 0 }]);
  const refusals: [Record<string, string>, RegExp][] = [
    [{ locker: "6", do: "name", name: "Cards" }, /You haven&#39;t bought that locker/],
    [{ locker: "5", do: "name", name: "Cards: rare" }, /Names are 1 to 20/],
    [{ locker: "5", do: "name", name: "x".repeat(21) }, /Names are 1 to 20/],
    [{ locker: "5", do: "grow", slots: "100", char: "150000" }, /Locker 1 has 200 slots now/],
    [{ locker: "5", do: "grow", slots: "200", char: "150002" }, /Pick one of your characters/],
    [{ locker: "5", do: "grow", slots: "200", char: "150001" }, /Kestrel has 1,234,567 zeny, and 100 more slots cost 2,000,000/]];
  for (const [form, error] of refusals) {
    const response = await post("/storage/locker", form, cookie);
    assert.equal(response.status, 400);
    assert.match(await response.text(), error);
  }
  assert.equal(store.requests.length, 0);
});

test("storage_ShouldBuyTheNextLocker_WhenTheAccountHasTheMarks", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.lockers.set(2000000, [{ id: 5, name: "Locker 1", slots: 100, kinds: 0 }]);
  store.marks.set(2000000, 100);
  assert.match(await (await get("/storage?tab=new", cookie)).text(), /You need 150 more Marks\./);
  assert.equal((await post("/storage/buy", { locker: "6" }, cookie)).status, 400);
  store.marks.set(2000000, 300);
  assert.match(await (await get("/storage?tab=new", cookie)).text(), /name="locker" value="6"[^]*Buy Locker 2/);
  assert.equal((await post("/storage/buy", { locker: "5" }, cookie)).status, 400);
  const bought = await post("/storage/buy", { locker: "6" }, cookie);
  assert.equal(bought.headers.get("location"), "/storage?tab=new#requests");
  assert.equal((await post("/storage/buy", { locker: "6" }, cookie)).status, 400);
  assert.deepEqual(store.requests.map((r) => [r.charId, r.kind, r.arg]), [[0, "LockerBuy", "6"]]);
});

test("storage_ShouldTakeBackAWaitingLockerChange_WhenItsCharacterIsOffline", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }, { ...CHARACTER, charId: 150001, name: "Kestrel",
    online: false, accountId: 2000000 }];
  store.lockers.set(2000000, [{ id: 5, name: "Locker 1", slots: 100, kinds: 0 }]);
  await store.addWebRequest(2000000, 150001, "LockerGrow", "5,100");
  await store.addWebRequest(2000000, 0, "LockerKinds", "5,4");
  const body = await (await get("/storage?tab=5", cookie)).text();
  assert.match(body, /Add 100 slots to Locker 1 for 1,000,000 zeny from Kestrel<\/span>\s*<span class="muted">Waiting for Kestrel to log in\./);
  assert.match(body, /Have Quick Stash put Cards in Locker 1<\/span>\s*<span class="muted">Sent: the game applies it/);
  assert.equal((await post("/storage/cancel", { request: String(store.requests[1].id) }, cookie)).status, 400);
  const response = await post("/storage/cancel", { request: String(store.requests[0].id) }, cookie);
  assert.equal(response.status, 302);
  assert.deepEqual(store.requests.map((r) => r.kind), ["LockerKinds"]);
});

test("storage_ShouldShowTheGardenChestWithoutALockersSettings_WhenGivenAnOpenGarden", async () => {
  const { store, get, post, signIn } = setup();
  const cookie = await signIn();
  store.lockers.set(2000000, [{ id: 14, name: "Garden Chest", slots: 100, kinds: 1 << LOCKER_HOLDS }]);
  const body = await (await get("/storage?tab=14", cookie)).text();
  assert.match(body, /harvests\s+go here/);
  assert.match(body, /Buy a locker<\/a>/);
  assert.doesNotMatch(body, /Quick Stash/);
  assert.equal((await post("/storage/locker", { locker: "14", do: "name", name: "Mine" }, cookie)).status, 400);
  // The first locker to buy is still for sale.
  store.marks.set(2000000, 1000);
  await post("/storage/buy", { locker: "5" }, cookie);
  assert.deepEqual(store.requests.map((r) => [r.kind, r.arg]), [["LockerBuy", "5"]]);
});

test("almanac_ShouldShowTheBestiary_WhenTheGardenIsNotOpen", async () => {
  const { get, post, signIn } = setup();
  const cookie = await signIn();
  const body = await (await get("/journal?tab=almanac", cookie)).text();
  assert.match(body, /tab=bestiary" class="here"/);
  assert.doesNotMatch(body, /Almanac/);
  assert.equal((await post("/journal/garden", { do: "water" }, cookie)).status, 404);
});

test("worldRoot_ShouldShowTheBestiary_WhenItsQuestIsNotDone", async () => {
  const { get, signIn } = setup();
  const body = await (await get("/journal?tab=root", await signIn())).text();
  assert.doesNotMatch(body, /World Root/);
});

test("worldRoot_ShouldShowDepthsAndLetters_WhenItsQuestIsDone", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.accountNumberVars.set(2000000, new Map([["#UnmadeLegacy", [4096]], ["#RootBest", [17]], ["#RootTied", [1]],
    ["#RootLetters", [2]]]));
  store.characterArrayVars.set(150000, new Map([["RootBest", [0, 17, 0, 6]]]));
  const body = await (await get("/journal?tab=root", cookie)).text();
  assert.match(body, /class="here" aria-current="page">World Root<\/a>/);
  assert.match(body, /floor 17<\/strong>[^]*start from floors 1, 6 and 11\./);
  assert.match(body, /<th>Alone<\/th><th>3 players<\/th>[^]*<td>17<\/td><td>6<\/td>/);
  assert.match(body, /Floor 5<\/span><br>“Please stop knocking\.”[^]*Floor 10<\/span><br><span class="muted">You haven't read/);
});

test("rifts_ShouldShowTheBestiary_WhenItsQuestIsNotDone", async () => {
  const { get, post, signIn } = setup();
  const cookie = await signIn();
  assert.doesNotMatch(await (await get("/journal?tab=rifts", cookie)).text(), /What do you have in mind/);
  assert.match(await (await get("/journal?tab=rifts&view=collections", cookie)).text(), /<h2>Bestiary<\/h2>/);
  assert.equal((await post("/journal/rifts/favorite", { map: "a1_rift068", on: "1" }, cookie)).status, 404);
});

const RIFTS_KNOWN = new Map([["#Features", [128]]]);

test("rifts_ShouldSayWhereEachCollectionsCardsDrop_WhenGivenTheCollectionsView", async () => {
  const { get, signIn, store } = setup(undefined, PARAGON, undefined, { rifts: { favorites: 10,
    maps: { a1_rift3: { name: "El Mes Plateau", rift: 1, level: 1, finds: [] } } } });
  const cookie = await signIn();
  store.accountNumberVars.set(2000000, new Map([...RIFTS_KNOWN, ["#AlbC", [1]]]));
  assert.match(await (await get("/journal?tab=rifts", cookie)).text(), /view=collections">Rift Collections<\/a>/);
  const body = await (await get("/journal?tab=rifts&view=collections&set=poring-family", cookie)).text();
  assert.match(body, /class="here" aria-current="page">Rifts<\/a>/);
  assert.equal(body.match(/<details class="card fold" id="/g)?.length, 54);
  // The set that was asked for is open, with where the Poring Card drops, that the album has it and that it lacks
  // Mastering's.
  assert.equal(body.match(/<details class="card fold" id="[^"]*" open>/g)?.length, 1);
  assert.match(body, new RegExp(`id="poring-family" open>\\s*<summary><h2>Poring Family</h2> <span class="muted">1 of ${
    PORINGS.regular.length} cards, 0 of ${PORINGS.bosses.length} rare cards</span>`));
  assert.ok(body.includes(`with its rare cards: ${PORINGS.complete}. Title: ${PORINGS.title}.`));
  assert.match(body, new RegExp(/<h3>Regular cards<\/h3>[^]*?\/items\/4001">Poring Card<\/a><\/td>\s*<td>/.source
    + /<div><a href="\/database\/monsters\/1002">Poring<\/a>[^]*?In an open rift[^]*?Act 1: <a\s+/.source
    + /href="\/database\/maps\/a1_rift3">El Mes Plateau<\/a><\/div><\/div><\/td>\s*/.source
    + /<td><span class="up">Has it</.source));
  assert.match(body, /<h3>Rare cards<\/h3>[^]*?<td>Card 4197<\/td>\s*<td><\/td>\s*<td><span class="muted">Missing</);
});

test("rifts_ShouldListMatchesWithTheirShares_WhenGivenASearch", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  store.accountNumberVars.set(2000000, RIFTS_KNOWN);
  const body = await (await get("/journal?tab=rifts&q=payon+f9", cookie)).text();
  assert.match(body, /class="here" aria-current="page">Rifts<\/a>/);
  assert.match(body, /Maps for “payon f9”[^]*1 map[^]*href="\/database\/maps\/a1_rift068">Payon Forest F9<\/a><\/td><td>32</);
  assert.doesNotMatch(body, />Go there<\/button>/);
  const none = await (await get("/journal?tab=rifts&q=zzz", cookie)).text();
  assert.match(none, /Nothing in any rift fits/);
});

test("rifts_ShouldNameTheThemes_WhenMapsAreFeatured", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  store.accountNumberVars.set(2000000, RIFTS_KNOWN);
  store.serverTextArrays.set("RiftFeatured", ["", "", "", "", "a5_rift001 3"]);
  store.serverNumbers.set("RiftFeaturedWeek", weekOf(Date.now()));
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.characterArrayVars.set(CHARACTER.charId, new Map([["RiftReach", [1 << 1 | 1 << 5]]]));
  assert.match(await (await get("/journal?tab=rifts", cookie)).text(),
    /<strong>Lucky:<\/strong> cards drop twice as often\.[^]*maps\/a5_rift001">[^<]*<\/a> <span class="pill"[^>]*>Lucky</);
  assert.match(await (await get("/journal?tab=rifts&q=lucky", cookie)).text(), />1 map\.</);
});

test("rifts_ShouldLockAMap_WhenTheCharacterHasNotReachedItsRift", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  store.accountNumberVars.set(2000000, RIFTS_KNOWN);
  store.characters = [{ ...CHARACTER, accountId: 2000000, online: true }];
  const ship = async () => (await get("/journal?tab=rifts&q=sunken+ship+b2", cookie)).text();
  const locked = await ship();
  assert.match(locked, />Sunken Ship B2<\/a>[^]*<span class="pill muted">Locked<\/span>/);
  assert.doesNotMatch(locked, />Go there<\/button>/);
  store.characterArrayVars.set(CHARACTER.charId, new Map([["RiftReach", [1 << 1 | 1 << 2]]]));
  assert.doesNotMatch(await ship(), />Locked</);
});

test("rifts_ShouldKeepAFavoriteOnTop_WhenItsMarkedUpToTheLimit", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.accountNumberVars.set(2000000, RIFTS_KNOWN);
  const mark = (map: string, on: string) =>
    post("/journal/rifts/favorite", { map, q: "payon", ...on ? { on } : {} }, cookie);
  assert.equal((await mark("a1_rift068", "1")).headers.get("location"), "/journal?tab=rifts&q=payon");
  assert.match(await (await get("/journal?tab=rifts", cookie)).text(),
    /Your favorites[^]*Take Payon Forest F9 off your favorites/);
  await mark("a1_rift068", "");
  assert.deepEqual(await store.riftFavorites(2000000), []);
  for (let i = 100; i < 110; i++) await mark(`a1_rift${i}`, "1");
  const full = await mark("a1_rift068", "1");
  assert.equal(full.status, 400);
  assert.match(await full.text(), /You have 10 favorites/);
  assert.equal((await store.riftFavorites(2000000)).length, 10);
});

test("rifts_ShouldAskTheGameToSendTheCharacterThere_WhenOneIsInTheGame", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.accountNumberVars.set(2000000, RIFTS_KNOWN);
  store.characters = [{ ...CHARACTER, accountId: 2000000, online: false }];
  assert.match(await (await post("/journal/rifts/go", { map: "a1_rift068" }, cookie)).text(),
    /None of your characters is in the game/);
  store.characters = [{ ...CHARACTER, accountId: 2000000, online: true }];
  assert.match(await (await get("/journal?tab=rifts&q=payon", cookie)).text(), />Go there<\/button>/);
  await post("/journal/rifts/go", { map: "a1_rift069" }, cookie);
  await post("/journal/rifts/go", { map: "a1_rift068" }, cookie);
  const waiting = store.requests.filter((r) => r.kind === "RiftGo");
  assert.equal(waiting.length, 1);    // the second takes the first one's place
  waiting[0].createdAt = new Date();
  assert.match(waiting[0].arg, /^a1_rift068 \d+$/);
  assert.match(await (await get("/journal?tab=rifts", cookie)).text(), /Opening the rift…/);
  Object.assign(waiting[0], { state: "refused", message: "This map opens on Monday, Feb 8.", doneAt: new Date() });
  assert.match(await (await get("/journal?tab=rifts", cookie)).text(), /class="error">This map opens on Monday, Feb 8\./);
});

test("provingHall_ShouldShowTheBestiary_WhenItsQuestIsNotDone", async () => {
  const { get, signIn } = setup();
  const body = await (await get("/journal?tab=hall", await signIn())).text();
  assert.doesNotMatch(body, /Proving Hall/);
});

test("provingHall_ShouldShowWeightAndEarnedFavors_WhenItsQuestIsDone", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.accountNumberVars.set(2000000, new Map([["#UnmadeLegacy", [16777216]], ["#HallBest", [235]], ["#HallFav", [0b100]],
    ["#HallCourses", [1]]]));
  store.characterArrayVars.set(150000, new Map([["HallBest", [194]]]));
  const body = await (await get("/journal?tab=hall", cookie)).text();
  assert.match(body, /class="here" aria-current="page">Proving Hall<\/a>/);
  assert.match(body, /<strong>235%<\/strong>[^]*You've finished\s+one course\.[^]*<td>194%<\/td>/);
  assert.match(body, /You have 1 of their 8 Favors/);
  assert.match(body, /<strong>The Anvil:<\/strong> Every 5th kill[^<]*<\/p>/);
  assert.match(body, /<strong>Both Cats:<\/strong>[^<]*<span class="muted">You haven't earned this one yet/);
});

test("almanac_ShouldShowPlantsPlotsAndMaterials_WhenTheGardenIsOpen", async () => {
  const { store, get, signIn } = setup(undefined, undefined, () => DECEMBER);
  const cookie = await signIn();
  store.accountNumberVars.set(2000000, new Map([["#Features", [1]], ["#Compost", [0, 0, 0, 0, 0, 30]]]));
  const plot = { compost: 5, rest: 0, water: true, beside: [26], lastPlant: 1, lastCompost: 5, tended: 0 };
  store.gardens.set(2000000, { plots: [{ ...plot, plot: 2, plant: 1, ripe: DECEMBER - 5 },
    { ...plot, plot: 3, plant: 26, water: false, ripe: DECEMBER + 4800 }, { ...plot, plot: 6, plant: 0, ripe: 0 }],
  plants: [{ plant: 1, known: 7, notBeside: 0, notCompost: 0, notRest: 0, harvests: 9, perfect: 3 },
    { plant: 26, known: 0, notBeside: 0, notCompost: 0b100, notRest: 0, harvests: 1, perfect: 0 }],
  giants: [{ plant: 1, mine: 0, best: 1234, by: "Rival" }], chestCoal: 0 });
  assert.match(await (await get("/journal", cookie)).text(), /tab=almanac">Almanac<\/a>/);

  const plants = await (await get("/journal?tab=almanac&plant=1", cookie)).text();
  assert.match(plants, /2 of 38 plants found, and 4 of 228 tiers/);
  assert.match(plants, /<h2>Twinwort<\/h2>[^]*Mastery I<\/strong>[^]*10% more of its materials[^]*3 of 10 perfect harvests/);
  assert.match(plants, /The server&#39;s biggest weighs 123\.4 pounds, by Rival\.[^]*is sure to be a giant, with 3 times as much/);
  assert.match(plants, /class="unseen"[^]*?<span class="name">\?<\/span>/);
  const rumproot = await (await get("/journal?tab=almanac&plant=26", cookie)).text();
  assert.match(rumproot, /Compost: <span class="muted">not known yet\. Not plant<\/span>/);
  assert.match(rumproot, /From Mastery I on, a perfect harvest can be a giant/);

  const garden = await (await get("/journal?tab=almanac&view=garden", cookie)).text();
  assert.match(garden, /<strong>Ripe<\/strong>[^]*?Neighbor: <span class="met">happy<\/span>/);
  assert.match(garden, /Ripe in 1 hour 20 minutes, dry/);
  assert.match(garden, /Water every plot<\/button>/);
  assert.match(garden, /href="\/storage\?tab=14">Garden Chest<\/a>/);
  assert.match(garden, /Scraps: 3 lots/);
  assert.match(garden, /sprinkler runs once your Almanac has 40 tiers\. You have 4\./);
  assert.doesNotMatch(garden, /The east house/);
  // A plant the account hasn't worked out shows question marks, whatever it has.
  assert.match(garden, /Rumproot<\/a><\/h3>[^]*?Neighbor: <span class="muted">\?<\/span>/);

  assert.match(await (await get("/journal?tab=almanac&view=need&item=510", cookie)).text(), /Twinwort<\/a><\/h3>/);
});

test("almanac_ShouldShowTheEastHouseAndItsLodgers_WhenTheLodgersIsFinished", async () => {
  const { store, get, signIn } = setup(undefined, undefined, () => DECEMBER);
  const cookie = await signIn();
  const plot = { plant: 0, ripe: 0, compost: 0, rest: 0, water: false, beside: [], lastPlant: 0, lastCompost: 0, tended: 0 };
  const plants = Array.from({ length: 10 }, (_, i) => ({ plant: i + 1, known: 7, notBeside: 0, notCompost: 0, notRest: 0,
    harvests: 60, perfect: 50 }));
  const garden = async () => (await get("/journal?tab=almanac&view=garden", cookie)).text();
  store.gardens.set(2000000, { plots: [...Array(8).keys()].map((n) => ({ ...plot, plot: n })), plants: plants.slice(0, 9),
    giants: [], chestCoal: 0 });
  store.accountNumberVars.set(2000000, new Map([["#Features", [1]]]));
  assert.match(await garden(), /until\s+you have 60 tiers in your Almanac\. You have 54\./);
  store.gardens.set(2000000, { plots: [...Array(8).keys()].map((n) => ({ ...plot, plot: n })), plants, giants: [], chestCoal: 0 });
  assert.match(await garden(), /see The Lodgers in your quest log/);

  store.gardens.set(2000000, { plots: [...Array(8).keys(), 9].map((n) => ({ ...plot, plot: n })), plants, giants: [], chestCoal: 0 });
  store.accountNumberVars.set(2000000, new Map([["#Features", [9]], ["#BoxAt", [1]]]));
  const open = await garden();
  assert.match(open, /Box lives here\.[^]*The east house<\/h3>[^]*Loam: 25% more\. Wick lives here\./);
  assert.match(open, /Not cleared<\/h3><span class="muted">Deep: giants are 2 times as likely\. Cog lives here\./);
  assert.match(open, /72 tiers/);
});

test("almanac_ShouldShowEachShowpiecesState_WhenTheShowBenchIsOpened", async () => {
  const { store, get, signIn } = setup(undefined, undefined, () => DECEMBER);
  const cookie = await signIn();
  const plot = { ripe: 0, compost: 0, rest: 0, water: true, beside: [], lastPlant: 0, lastCompost: 0, tended: 0 };
  // The first plant of Brewing, Poisons and Runes, at Mastery IV.
  const plants = [1, 8, 15].map((plant) => ({ plant, known: 7, notBeside: 0, notCompost: 0, notRest: 0, harvests: 60,
    perfect: 50 }));
  store.gardens.set(2000000, { plots: [2, 3].map((n) => ({ ...plot, plot: n, plant: 101, ripe: DECEMBER + 180000 })), plants,
    giants: [], chestCoal: 0 });
  store.accountNumberVars.set(2000000, new Map([["#Features", [1]], ["#Showpieces", [0b100000]]]));
  const bench = await (await get("/journal?tab=almanac&view=bench", cookie)).text();
  assert.match(bench, /1 of 6 showpieces\./);
  assert.match(bench, /Lullaby Lily<\/h3>[^]*?Growing\. Ready in 2 days 2 hours\./);
  assert.match(bench, /Widow&#39;s Lantern<\/h3>[^]*?You can breed it\./);
  assert.match(bench, /Prism Rose<\/h3>[^]*?Runes, Mastery IV; Elements, none yet\./);
  assert.match(bench, /Bell Tulip<\/h3>[^]*?<em>[^]*?On the show bench\./);
  const garden = await (await get("/journal?tab=almanac&view=garden", cookie)).text();
  assert.match(garden, /Lullaby Lily<\/a><\/h3><span>Ready in 2 days 2 hours\. It takes two plots\./);
});

test("almanac_ShouldShowWhatTheWheelbarrowHasDoneSinceTheLastLogin_WhenItTendsAPlot", async () => {
  const { store, get, post, signIn } = setup(undefined, undefined, () => DECEMBER);
  const cookie = await signIn();
  const round = Math.floor(DECEMBER / 43200) * 43200;
  store.accountNumberVars.set(2000000, new Map([["#Features", [1]], ["#Compost", [0, 0, 0, 0, 0, 30]],
    ["#BarrowPlots", [4]], ["#BarrowCoal", [12]], ["#BarrowRound", [round - 43200]]]));
  const plot = { compost: 5, rest: 0, water: true, beside: [26], lastPlant: 1, lastCompost: 5, tended: 0 };
  store.gardens.set(2000000, { plots: [{ ...plot, plot: 2, plant: 1, ripe: round - 60, tended: 2 },
    { ...plot, plot: 3, plant: 1, ripe: round - 60 }],
  plants: [{ plant: 1, known: 7, notBeside: 0, notCompost: 0, notRest: 0, harvests: 20, perfect: 10 }], giants: [], chestCoal: 0 });
  const garden = await (await get("/journal?tab=almanac&view=garden", cookie)).text();
  assert.match(garden, /Coal: 11 of 40\. It tends 1 of the 4 plots it has room for/);
  assert.match(garden, /Waiting in the Wheelbarrow: about \d+ item 510\./);
  assert.match(garden, /Scraps: 2 lots/);
  assert.match(garden, /The Wheelbarrow picks item 510\.[^]*Let the Wheelbarrow pick item 509/);
  // The plot it has planted again can't be picked, though the saved row is ripe.
  assert.match(await (await post("/journal/garden", { do: "pick", plot: "2", which: "0" }, cookie)).text(), /isn&#39;t ripe yet/);
  await post("/journal/garden", { do: "coal" }, cookie);
  assert.match(await (await get("/journal?tab=almanac&view=garden", cookie)).text(), /Fill the Wheelbarrow&#39;s tank/);
});

test("almanac_ShouldKeepVisitingOutOfSight_WhenTheAccountHasNoCompany", async () => {
  const { store, get, post, signIn } = setup();
  const cookie = await signIn();
  store.accountNumberVars.set(2000000, new Map([["#Features", [1]]]));
  const body = await (await get("/journal?tab=almanac&view=friends", cookie)).text();
  assert.match(body, /<h2>Plants<\/h2>/);
  assert.doesNotMatch(body, /view=friends/);
  assert.equal((await post("/journal/garden", { do: "door", door: "1" }, cookie)).status, 404);
});

test("almanac_ShouldKeepTheGatheringHatsOutOfSight_WhenTheAccountHasNotHadOne", async () => {
  const { store, get, post, signIn } = setup();
  const cookie = await signIn();
  store.accountNumberVars.set(2000000, new Map([["#Features", [1]]]));
  const body = await (await get("/journal?tab=almanac&view=hats", cookie)).text();
  assert.match(body, /<h2>Plants<\/h2>/);
  assert.doesNotMatch(body, /view=hats/);
  assert.equal((await post("/journal/garden", { do: "track", trade: "1", item: "1033" }, cookie)).status, 404);
});

test("almanac_ShouldChangeWhatAHatLooksFor_WhenTheAccountHasOne", async () => {
  const { store, get, post, signIn } = setup(undefined, undefined, undefined,
    { database: loadDatabase(), acts: loadActs() });
  const cookie = await signIn();
  store.accountNumberVars.set(2000000, new Map([["#Features", [1]], ["#GatherHats", [1]], ["#GatherTrack", [0, 1033]],
    ["#GatherKills", [0, 40]], ["#GatherLodes", [0, 3]]]));
  const page = async () => (await get("/journal?tab=almanac&view=hats", cookie)).text();
  const body = await page();
  assert.match(body, /It looks for [^]*Maneater Root<\/a>\. At \+7, a quarter of them come as [^]*Bloodsuck Plant Seed<\/a>/);
  assert.match(body, /<option value="1033" selected>Maneater Root, 2 at a time<\/option>/);
  assert.match(body, /40 of 150 kills so far, and it can turn up sooner\.[^]*only on these maps: Mirage Oasis, [^]* and The Hammermill\./);
  assert.match(body, /Overgrown Patch Card<\/a><\/h3>[^]*3 of 20 motherlodes/);

  await post("/journal/garden", { do: "track", trade: "1", item: "510" }, cookie);
  assert.equal((await post("/journal/garden", { do: "track", trade: "1", item: "909" }, cookie)).status, 400);
  assert.deepEqual(store.requests.map((r) => [r.kind, r.arg]), [["Garden", "track,1,510"]]);
  assert.match(await page(), /Look for Blue Herb/);
  store.accountNumberVars.get(2000000)!.set("#GatherKills", [0, 150]);
  assert.match(await page(), /The next one is due, away from any boss\./);
});

test("almanac_ShouldShowAFriendsGardenAndSendAPlantToItsPot_WhenTheyMayVisit", async () => {
  const { store, get, post, signIn } = setup(undefined, undefined, () => DECEMBER);
  const cookie = await signIn();
  const plot = { compost: 5, rest: 0, water: false, beside: [], lastPlant: 1, lastCompost: 5, tended: 0 };
  const plants = [{ plant: 1, known: 7, notBeside: 0, notCompost: 0, notRest: 0, harvests: 20, perfect: 10 }];
  const gate = { door: 0, plant: 1, ripe: DECEMBER - 5, guest: "", guestId: 0 };
  store.accountNumberVars.set(2000000, new Map([["#Features", [33]], ["#Compost", [0, 0, 0, 0, 0, 30]],
    ["#PlantsSeen", [1 << 26]]]));
  store.accountNumberVars.set(3, new Map([["#Features", [9]], ["#Showpieces", [1]]]));
  store.gardens.set(2000000, { plots: [], plants, giants: [], chestCoal: 0 });
  store.gardens.set(3, { plots: [{ ...plot, plot: 2, plant: 26, ripe: DECEMBER - 5 }, { ...plot, plot: 3, plant: 5,
    ripe: DECEMBER + 3600 }], plants: [], giants: [], chestCoal: 0 });
  store.gates = [{ ...gate, account: 2000000, owner: { id: 150000, name: "Me" }, guest: "Ada", guestId: 3,
    ripe: DECEMBER + 7200 }, { ...gate, account: 3, owner: { id: 30, name: "Ada" } },
  { ...gate, account: 4, owner: { id: 40, name: "Stranger" } }];
  store.gardenFriends.set(2000000, [3]);
  store.slates.set(2000000, [{ guest: "Ada", remark: 1 }]);

  const list = await (await get("/journal?tab=almanac&view=friends", cookie)).text();
  assert.match(list, /garden=30#friend">Ada's garden<\/a>, guest pot free/);
  assert.match(list, /Ada&#39;s Twinwort, ripe in 2 hours\.[^]*Take it out[^]*Ada: It smells wonderful in here\./);
  assert.doesNotMatch(list, /Stranger/);
  const look = await (await get("/journal?tab=almanac&view=friends&garden=30", cookie)).text();
  // Rumproot has been seen and Syrupcane hasn't.
  assert.match(look, /<h3>Rumproot<\/h3><span>Ripe, dry/);
  assert.match(look, /<h3>Something new to you<\/h3><span>Ripe in 1 hour, dry/);
  assert.match(look, /The east house[^]*On the show bench: Lullaby Lily\./);
  assert.doesNotMatch(await (await get("/journal?tab=almanac&view=friends&garden=40", cookie)).text(), /id="friend"/);
  assert.match(await (await get("/journal?tab=almanac&plant=26", cookie)).text(), /Rumproot, not found yet/);

  await post("/journal/garden", { do: "pot", garden: "30", pick: "1-0" }, cookie);
  assert.equal((await post("/journal/garden", { do: "pot", garden: "40", pick: "1-0" }, cookie)).status, 400);
  assert.deepEqual(store.requests.map((r) => [r.charId, r.kind, r.arg]), [[0, "Garden", "pot,3,1,0"]]);
  assert.match(await (await get("/journal?tab=almanac&view=friends", cookie)).text(),
    /Plant Twinwort in a friend&#39;s guest pot/);
});

test("almanac_ShouldGiveCluesWithoutNames_WhenAPlantHasNotBeenFound", async () => {
  const { store, get, signIn } = setup();
  const cookie = await signIn();
  const studied = { known: 7, notBeside: 0, notCompost: 0, notRest: 0, harvests: 4, perfect: 0 };
  store.accountNumberVars.set(2000000, new Map([["#Features", [3]], ["#CrossTries", [0, 0, 0, 0, 0, 2]]]));
  store.gardens.set(2000000, { plots: [], plants: [{ ...studied, plant: 1 }, { ...studied, plant: 19 }],
    giants: [], chestCoal: 0 });
  const page = async (query: string) => (await get(`/journal?tab=almanac&${query}`, cookie)).text();

  const jellycap = await page("plant=3");
  assert.match(jellycap, /Not found yet<\/h2>[^]*It grows wild\. Map: <strong>Spore Hollow<\/strong>/);
  assert.doesNotMatch(jellycap, /Jellycap/);
  assert.match(await page("view=need&item=7126"), /A plant you haven't found<\/h3>[^]*Spore Hollow/);
  const before = await page("view=tree");
  assert.match(before, /A two-headed herb beside something that wobbles\.[^]*?Find its other parent first\./);
  assert.doesNotMatch(before, /Jellycap|Syrupcane/);

  // Scrawlvine (19) is a cross, so Syrupcane's next try isn't the account's first.
  store.gardens.get(2000000)!.plants.push({ ...studied, plant: 3 });
  assert.match(await page("view=tree"), /wobbles\.[^]*?Ready\.<\/strong> The next try has a 30% chance/);
  store.gardens.get(2000000)!.plants.push({ ...studied, plant: 5 });
  assert.match(await page("plant=5"), /Brewing, from <a[^>]*>Twinwort<\/a> and <a[^>]*>Jellycap<\/a>/);
});

test("almanac_ShouldSendTheGameEachChangeOnceAndTakeItBack_WhenGivenTheGardensButtons", async () => {
  const { store, get, post, signIn } = setup();
  const cookie = await signIn();
  store.accountNumberVars.set(2000000, new Map([["#Features", [1]]]));
  await post("/journal/garden", { do: "water" }, cookie);
  await post("/journal/garden", { do: "water" }, cookie);
  assert.deepEqual(store.requests.map((r) => [r.charId, r.kind, r.arg]), [[0, "Garden", "water,0"]]);
  const body = await (await get("/journal?tab=almanac&view=garden", cookie)).text();
  assert.match(body, /Water every plot<\/span>\s*<span class="muted">Waiting for one of your characters to log in\./);
  const refused = await post("/journal/garden", { do: "pick", plot: "2", which: "0" }, cookie);
  assert.equal(refused.status, 400);
  assert.match(await refused.text(), /That change isn(&#39;|')t valid/);
  await post("/journal/garden/cancel", { request: String(store.requests[0].id) }, cookie);
  assert.equal(store.requests.length, 0);
});

test("accountPages_ShouldRedirectToLogin_WhenNotSignedIn", async () => {
  const { get } = setup();
  for (const path of ["/characters", "/characters/150000", "/storage", "/journal"]) {
    assert.equal((await get(path)).headers.get("location"), "/login");
  }
});

test("guide_ShouldListEveryGuideWithItsSummary_WhenNotSignedIn", async () => {
  const { get } = setup();
  const body = await (await get("/guide")).text();
  assert.match(body, /<a class="card character" href="\/guide\/first-steps"><h2>First steps<\/h2>/);
  assert.match(body, /Where it all <strong>begins<\/strong>\./);
});

test("guide_ShouldShowTheGuide_WhenGivenItsName", async () => {
  const { get } = setup();
  const body = await (await get("/guide/first-steps")).text();
  assert.match(body, /<h1>First steps<\/h1>[\s\S]*<h2>Camp<\/h2>\s*<ul><li>The fire\.<\/li><\/ul>/);
});

test("guide_ShouldReturnNotFound_WhenGivenAnUnknownName", async () => {
  const { get } = setup();
  assert.equal((await get("/guide/no-such-guide")).status, 404);
});

test("wiki_ShouldListTheActsAndThePagesThatArentMaps_WhenNotSignedIn", async () => {
  const { get } = setup();
  const body = await (await get("/wiki")).text();
  assert.match(body, /href="\/wiki\?act=1"><h2>Act 1: /);
  assert.match(body, /href="\/wiki\/camp"><h2>The camp<\/h2>/);
});

test("wiki_ShouldListAnActsQuests_WhenGivenAnAct", async () => {
  const { get } = setup();
  const body = await (await get("/wiki?act=1")).text();
  for (const { title } of ACTS.acts[0].quests) assert.ok(body.includes(`<strong>${title}</strong>`), title);
});

test("wiki_ShouldFindASpoilerWithoutQuotingIt_WhenSearched", async () => {
  const { get } = setup();
  const body = await (await get("/wiki?q=warm")).text();
  assert.match(body, /href="\/wiki\/camp#the-fire"[\s\S]*in a spoiler there/);
  assert.doesNotMatch(body, /It's warm/);
});

test("wiki_ShouldShowThePageWithItsContentsAndASwitchForItsSpoilers_WhenGivenItsName", async () => {
  const { get } = setup();
  const body = await (await get("/wiki/camp")).text();
  assert.match(body, /<li><a href="#the-fire">The fire<\/a><\/li>/);
  assert.match(body, /class="all-spoilers"><input type="checkbox">/);
  assert.match(body, /<h2 id="the-fire">The fire<\/h2>\s*<p>It's <label class="spoiler">/);
});

/** The app with a walkthrough of the Wolfrun Hills, and none of the Poring King's Feast. */
const withMapPages = () => setup(undefined, undefined, undefined, {
  database: { ...DATABASE, acts: [{ ...DATABASE.acts[0],
    areas: [["a1_fild02", "Wolfrun Hills"], ["a1_feast", "the Poring King's Feast"]] }] },
  wiki: [parseWiki("first-steps", "# Wolfrun Hills\nUpdated: 2026-12-26\nMaps: a1_fild02\n\nHills.\n\n## The Pack Leader\n\n"
    + "It's a [Poring](/database/monsters/1002) with [Jellopy](/database/items/909).", {})],
});

test("wiki_ShouldBeLinkedFromTheQuestTheGuideAndTheDatabase_WhenAPageCoversThem", async () => {
  const { get, signIn } = withMapPages();
  const cookie = await signIn();
  const section = 'href="/wiki/first-steps#the-pack-leader"';
  for (const [path, link] of [["/quests?act=1", `${section}>Walkthrough`], ["/guide/first-steps", 'href="/wiki/first-steps">Wiki'],
    ["/database/monsters/1002", section], ["/database/items/909", section], ["/database/maps/a1_fild02", 'href="/wiki/first-steps"']]) {
    assert.ok((await (await get(path, cookie)).text()).includes(link), path);
  }
  assert.doesNotMatch(await (await setup().get("/guide/first-steps")).text(), /href="\/wiki\//);
});

test("wiki_ShouldShowWhatTheGameKnows_WhenAMapHasNoWalkthrough", async () => {
  const { get } = withMapPages();
  const body = await (await get("/wiki/poring-kings-feast")).text();
  assert.match(body, /no walkthrough for this place yet[\s\S]*href="\/database\/monsters\/1063"/);
});

test("builds_ShouldListOnlyTheGuidesThatFit_WhenGivenAClassStageStyleOrSearch", async () => {
  const { get } = setup();
  const shown = async (query: string) => (await (await get(`/guide/builds${query}`)).text())
    .includes('href="/guide/builds/point-blank-gunslinger"');
  for (const query of ["", "?class=24&stage=glassfall&style=ranged", "?q=desperado", "?stage=nonsense"]) {
    assert.ok(await shown(query), query);
  }
  for (const query of ["?class=7", "?stage=third", "?style=caster", "?q=storm+gust"]) {
    assert.ok(!await shown(query), query);
  }
});

/** The portal with the whole database, which the guides' gear, monsters and maps come from. */
const withBuildPages = () =>
  setup(undefined, undefined, undefined, { database: loadDatabase(), acts: loadActs() });

test("databaseItem_ShouldNameTheMasterworkItIsAttunedFrom_WhenGivenAnAttunedOne", async () => {
  const body = await (await withBuildPages().get("/database/items/67114")).text();
  assert.match(body, /attuning<\/a> the\s+<a href="\/database\/items\/67007">Hawkfeather Cloak<\/a>/);
  assert.doesNotMatch(body, /drop list/);
});

test("build_ShouldShowTheStageAskedForOrTheFirst_WhenGivenAStage", async () => {
  const { get } = withBuildPages();
  const text = async (query: string) => (await get(`/guide/builds/cart-cannon-biolo${query}`)).text();
  assert.match(await text(""), /<h2 id="stage">Beginner: Act 1<\/h2>/);
  // Its Emberfall stage goes on to the Tidefall.
  for (const stage of ["emberfall", "glassfall", "tidefall"]) {
    assert.match(await text(`?stage=${stage}`), /<h2 id="stage">Emberfall to Tidefall: levels 105 to 140<\/h2>/, stage);
  }
});

test("build_ShouldReturnNotFound_WhenGivenAnUnknownName", async () => {
  const { get } = setup();
  assert.equal((await get("/guide/builds/no-such-build")).status, 404);
});

test("database_ShouldLinkTheBuildsThatUseIt_WhenAnItemMonsterOrMapIsInAGuide", async () => {
  const { get } = withBuildPages();
  const linked = async (path: string) => (await (await get(`/database/${path}`)).text())
    .includes('href="/guide/builds/point-blank-gunslinger"');
  for (const path of ["items/63793", "monsters/31106", "maps/a1_fild04"]) assert.ok(await linked(path), path);
  for (const path of ["items/61547", "monsters/1002"]) assert.ok(!await linked(path), path);
});

test("caps_ShouldShowTheLimitOfEachBonus_WhenCalled", async () => {
  const { get } = setup();
  const body = await (await get("/guide/caps")).text();
  assert.match(body, /<td>ATK %<\/td><td>40%<\/td>/);
  assert.match(body, /<strong>ASPD:<\/strong> 195/);
});

test("wiki_ShouldReturnNotFound_WhenGivenAnUnknownName", async () => {
  const { get } = setup();
  assert.equal((await get("/wiki/no-such-page")).status, 404);
});

test("journal_ShouldShowEachMonstersTierAndTheAreasProgress_WhenGivenKills", async () => {
  const { get, signIn, store } = setup();
  store.journals.set(2000000, { ...journalRecord([]), kills: new Map([[1002, 1000]]),
    devoted: new Map([["a1_fild01", 1]]) });
  const body = await (await get("/journal", await signIn())).text();
  assert.match(body, /<a href="\/journal\?tab=bestiary&amp;monster=1002#monster">[^]*?Poring[^]*?Mastery IV<\/span>/);
  assert.match(body,
    /<a href="\/journal\?tab=bestiary&amp;monster=1063#monster" class="unseen">[^]*?Undiscovered · Rare/);
  assert.match(body, /<a href="\/journal\?tab=bestiary&amp;act=1&amp;area=a1_fild01">Act 1: Greenwood Road<\/a>/);
  assert.match(body, /Greenwood Road<\/a>\s*<span class="badge">Devoted<\/span>[^]*?1 of 1 at Mastery IV/);
});

// The game also counts monsters the bestiary doesn't list, such as summons.
test("journal_ShouldShowTheGamesOwnCounts_WhenGivenItsCounters", async () => {
  const { get, signIn, store } = setup();
  store.journals.set(2000000, { ...journalRecord([]), kills: new Map([[1002, 1]]), found: 49, mastered: 100 });
  const body = await (await get("/journal", await signIn())).text();
  assert.match(body, /<strong>49 of 4<\/strong> discovered/);
  assert.match(body, /<strong>100<\/strong> mastered/);
  assert.match(body, /<strong>\+2%<\/strong> damage against all monsters/);
  assert.match(body, /<strong>1 more<\/strong> to discover:\s*50 discovered pays 5 Marks/);
});

test("journal_ShouldListOnlyTheAreasMonsters_WhenGivenAnArea", async () => {
  const { get, signIn } = setup();
  const body = await (await get("/journal?act=1&area=a1_fild01", await signIn())).text();
  assert.match(body,
    /<a\s+href="\/journal\?tab=bestiary&amp;act=1&amp;area=a1_fild01" class="here" aria-current="page">Greenwood Road/);
  assert.match(body, /monster=1002#monster/);
  const den = await (await get("/journal?act=1&area=a1_den", await signIn())).text();
  assert.match(den, /monster=1004#monster/);
  assert.doesNotMatch(den, /monster=1002#monster/);
});

test("journal_ShouldGuideTheAreaTowardDevotedThenExalted_WhenGivenAnArea", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  const guide = async () => (await (await get("/journal?act=1&area=a1_fild01", cookie)).text())
    .split("<h2>Monsters</h2>")[0];
  JOURNAL.bestiary.monsters.push({ id: 1005, kind: "rare", maps: ["a1_fild01"] },
    { id: 1006, kind: "normal", maps: ["a1_fild01"] });
  try {
    store.journals.set(2000000, { ...journalRecord([]), kills: new Map([[1002, 990], [1006, 995]]) });
    let body = await guide();
    assert.match(body, /<h2>Act 1: Greenwood Road<\/h2>/);
    assert.doesNotMatch(body, /<h2>Areas<\/h2>/);
    assert.match(body, /<strong>0 of 2<\/strong> regular monsters at Mastery IV, for Devoted/);
    assert.match(body,
      /<strong>0 of 1<\/strong> bosses and rare spawns at Mastery IV; Exalted needs the regular monsters too/);
    assert.match(body, /hunting streaks here reach \+\d+% instead of\s+\+\d+%, elites come 100% more often and rare/);
    // With no boss, the Echo is one of its rare spawns.
    assert.match(body, /about 1 in \d+ of those you kill here\s+calls up an Echo of one of this area's rare spawns\./);
    // Those closest to Mastery IV come first.
    assert.match(body, /Hunt next, for Devoted<\/h3>\s*<ul class="star-goals"><li><a\s+href="[^"]*monster=1006#/);
    assert.match(body, /Monster 1006<\/a>: 5 more kills\s+for Mastery IV<\/li><li>[^]*?Poring<\/a>: 10 more kills/);
    // With its bosses and rare spawns done first, the regular monsters still missing are for both.
    store.journals.set(2000000, { ...journalRecord([]), kills: new Map([[1002, 1000], [1006, 995], [1005, 100]]) });
    assert.match(await guide(),
      /Hunt next, for Devoted and Exalted<\/h3>\s*<ul class="star-goals"><li><a[^>]*>Monster 1006/);
    // Once it's Devoted, its bosses and rare spawns are next.
    store.journals.set(2000000, { ...journalRecord([]), kills: new Map([[1002, 1000], [1006, 1000], [1005, 60]]),
      devoted: new Map([["a1_fild01", 1]]) });
    body = await guide();
    assert.match(body, /Greenwood Road<\/h2> <span class="badge">Devoted<\/span>/);
    assert.match(body, /Hunt next, for Exalted<\/h3>[^]*?Monster 1005<\/a> \(rare spawn\): 40 more kills/);
    store.journals.set(2000000, { ...journalRecord([]), kills: new Map([[1002, 1000], [1006, 1000], [1005, 100]]),
      devoted: new Map([["a1_fild01", 2]]) });
    assert.match(await guide(), /<h3>Hunt next<\/h3>\s*<p>Every monster here is at Mastery IV\.<\/p>/);
    // A Devoted area that has gained a regular monster since needs it for Exalted.
    store.journals.set(2000000, { ...journalRecord([]), kills: new Map([[1002, 1000], [1006, 995], [1005, 60]]),
      devoted: new Map([["a1_fild01", 1]]) });
    assert.match(await guide(), /Hunt next, for Exalted<\/h3>\s*<ul class="star-goals"><li><a[^>]*>Monster 1006/);
    // An Exalted area that has gained a monster since is still Exalted.
    store.journals.set(2000000, { ...journalRecord([]), kills: new Map([[1002, 1000], [1006, 995], [1005, 100]]),
      devoted: new Map([["a1_fild01", 2]]) });
    body = await guide();
    assert.doesNotMatch(body, /Exalted needs|Hunt next, for/);
    assert.match(body, /<h3>Hunt next<\/h3>\s*<ul class="star-goals"><li><a[^>]*>Monster 1006/);
  } finally {
    JOURNAL.bestiary.monsters.splice(-2);
  }
  // An area with no bosses or rare spawns promises no rare spawns and no Exalted.
  const den = await (await get("/journal?act=1&area=a1_den", cookie)).text();
  assert.match(den, /\+\d+% and elites come 100% more often\. It has no bosses or rare spawns, so Devoted is as far/);
  // The summary counts the areas Devoted, Exalted ones among them.
  assert.match(await (await get("/journal", cookie)).text(), /<strong>1<\/strong> area Devoted \(1 Exalted\)/);
  // Without bosses or rare spawns, Devoted is as far as it goes.
  store.journals.set(2000000, { ...journalRecord([]), devoted: new Map([["a1_den", 1]]) });
  assert.match(await (await get("/journal?act=1&area=a1_den", cookie)).text(),
    /<h3>Hunt next<\/h3>\s*<ul class="star-goals">/);
});

test("journal_ShouldIgnoreTheArea_WhenGivenOneOutsideTheActOrWithoutMonsters", async () => {
  const { get, signIn } = setup();
  for (const area of ["prt_fild08", "a1_camp"]) {
    const body = await (await get(`/journal?act=1&area=${area}`, await signIn())).text();
    assert.match(body, /<a\s+href="\/journal\?tab=bestiary&amp;act=1" class="here" aria-current="page">Whole act/);
    assert.match(body, /monster=1002#monster/);
  }
});

test("journal_ShouldListOnlyMonstersOutsideTheActs_WhenGivenActZero", async () => {
  const { get, signIn } = setup();
  const body = await (await get("/journal?act=0", await signIn())).text();
  assert.match(body, /monster=1063#monster/);
  assert.doesNotMatch(body, /monster=1002#monster/);
  assert.doesNotMatch(body, /<h2>Areas<\/h2>/);
});

test("journal_ShouldNarrowTheMonstersOutsideTheActsToAGroup_WhenGivenOne", async () => {
  const { get, signIn } = setup();
  const cookie = await signIn();
  // Only the groups with monsters get a filter: the Memory Rifts (Poring, which is also in act 1), Ventures and Other
  // (the rest; the fixture's database has no a1_den, so its monster is outside the acts too).
  const all = await (await get("/journal?act=0", cookie)).text();
  assert.match(all, /aria-label="Group"><a\s+href="\/journal\?tab=bestiary&amp;act=0"\s+class="here"[^>]*>Everything/);
  assert.deepEqual([...all.matchAll(/act=0&amp;area=(\w+)"[^>]*>([^<]+)</g)].map((m) => [m[1], m[2]]),
    [["rifts", "Memory Rifts"], ["ventures", "Ventures"], ["other", "Other"]]);
  const monsters = async (area: string) => [...(await (await get(`/journal?act=0&area=${area}`, cookie)).text())
    .matchAll(/monster=(\d+)#monster"/g)].map((m) => Number(m[1]));
  assert.deepEqual(await monsters("rifts"), [1002]);
  assert.deepEqual(await monsters("ventures"), [1031]);
  assert.deepEqual((await monsters("other")).sort(), [1004, 1063]);
  // A group without monsters shows them all.
  assert.deepEqual((await monsters("christmas")).sort(), [1004, 1031, 1063]);
});

// Act 1's rift with 25 maps, of which any week opens 10: their names say which place each has in the rotation. Each
// holds the Poring, and map 7 a Lunatic too, which is on no other map.
const RIFT_MAPS = Array.from({ length: 25 }, (_, i) => `a1_rift${i}`);
const RIFTS_DATABASE = indexDatabase({ ...DATABASE,
  maps: RIFT_MAPS.map((map, i) => ({ map, name: `Memory Rift: Memory ${i}`, act: 1, power: 100,
    monsters: i === 7 ? [[1002, 10], [1063, 30]] : [[1002, 10]] })),
  mapNames: Object.fromEntries(RIFT_MAPS.map((map, i) => [map, `Memory Rift: Memory ${i}`])),
  acts: DATABASE.acts.map((act) => ({ ...act, rifts: RIFT_MAPS })) });
const RIFTS_JOURNAL: JournalData = {
  bestiary: { ...JOURNAL.bestiary, monsters: [{ id: 1002, kind: "normal", maps: ["a1_fild01", ...RIFT_MAPS] },
    { id: 1063, kind: "normal", maps: ["a1_rift7"] }, { id: 1004, kind: "normal", maps: ["a1_den"] }] },
  stars: { ...JOURNAL.stars, maps: [JOURNAL.stars.maps[0], ...RIFT_MAPS.map((map, i) => ({ map, name: `Memory ${i}`,
    region: 14, hunt: 500, chests: 0, monsters: [1002], bosses: [], quests: [], level: 60 + i }))] },
};
const setupRifts = () => setup(undefined, undefined, undefined, { database: RIFTS_DATABASE, journal: RIFTS_JOURNAL });
const isLater = (map: string) => riftState(RIFTS_DATABASE, map)?.open === "later";

test("journal_ShouldListOneRiftsMapsWithTheOpenOnesFirst_WhenGivenARift", async () => {
  const { get, signIn, store } = setupRifts();
  const cookie = await signIn();
  store.journals.set(2000000, { ...journalRecord([]), kills: new Map([[1063, 300]]) });
  const picker = await (await get("/journal?act=0&area=rifts", cookie)).text();
  assert.match(picker, /<a\s+href="\/journal\?tab=bestiary&amp;act=0&amp;area=rift14">\s*Act 1&#39;s rift<\/a>/);
  const body = await (await get("/journal?act=0&area=rift14", cookie)).text();
  assert.match(body, /area=rifts"\s+class="here" aria-current="page">Memory Rifts</);
  assert.match(body, /<summary>15 maps closed this\s+week<\/summary>/);
  const [open, closed] = body.split("<h2>Monsters</h2>")[0].split("<summary>15 maps");
  const maps = (part: string) => [...part.matchAll(/area=(a1_rift\d+)"/g)].map((m) => m[1]).sort();
  assert.deepEqual(maps(open), RIFT_MAPS.filter((map) => !isLater(map)).sort());
  assert.deepEqual(maps(closed), RIFT_MAPS.filter(isLater).sort());
  assert.match(body, />Memory 7<\/a>[^]*?1 of 2 discovered, 1 mastered/);
  assert.deepEqual(codexTiles(body).sort(), [1002, 1063]);
});

test("journal_ShouldShowOnlyThatMapsMonsters_WhenGivenARiftsMap", async () => {
  const { get, signIn } = setupRifts();
  const cookie = await signIn();
  const body = await (await get("/journal?act=0&area=a1_rift3", cookie)).text();
  assert.match(body, /<h2>Memory 3<\/h2>\s*<span class="muted">Level 63<[^]*0 of 1 discovered, 0 mastered/);
  assert.match(body, /area=rift14"\s+class="here" aria-current="page">/);
  assert.match(body, /href="\/database\/maps\/a1_rift3"/);
  assert.deepEqual(codexTiles(body), [1002]);
  assert.deepEqual(codexTiles(await (await get("/journal?act=0&area=a1_rift7", cookie)).text()), [1063, 1002]);
});

/** The monsters the Bestiary page's Monsters card shows, in order. */
const codexTiles = (body: string) => [...body.split("<h2>Monsters</h2>")[1].matchAll(/monster=(\d+)#monster"/g)]
  .map((m) => Number(m[1]));

test("journal_ShouldShowMonstersAtTheTierPickedOrPastIt_WhenGivenAState", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  store.journals.set(2000000, { ...journalRecord([]), kills: new Map([[1002, 1000], [1004, 1], [1031, 25]]) });
  for (const [state, shown] of Object.entries({ mastered: [1002], studied: [1002, 1031], discovered: [1002, 1004, 1031],
    undiscovered: [1063] })) {
    assert.deepEqual(codexTiles(await (await get(`/journal?state=${state}`, cookie)).text()).sort(), shown, state);
  }
});

test("journal_ShouldShowOnlyTheKindPicked_WhenGivenAKind", async () => {
  const { get, signIn } = setup();
  const cookie = await signIn();
  assert.deepEqual(codexTiles(await (await get("/journal?kind=rare", cookie)).text()), [1063]);
  // An unknown choice shows every monster.
  assert.deepEqual(codexTiles(await (await get("/journal?state=nope&kind=nope", cookie)).text()).length, 4);
});

test("journal_ShouldFindMonstersByName_WhenGivenASearch", async () => {
  const { get, signIn } = setup();
  const body = await (await get("/journal?state=undiscovered&q=LUN", await signIn())).text();
  assert.deepEqual(codexTiles(body), [1063]);
  assert.match(body, /<input type="search" name="q" value="LUN"/);
  assert.match(body, /<input type="hidden" name="state"\s+value="undiscovered">/);
});

test("journal_ShouldPutTheMonstersClosestToTheirNextTierFirst_WhenSortedByClosest", async () => {
  const { get, signIn, store } = setup();
  // Poring is 19 of the 24 kills from Discovered to Studied, the rare Lunatic 1 of 2, and 1004 1 of 24.
  store.journals.set(2000000, { ...journalRecord([]), kills: new Map([[1002, 20], [1063, 2], [1004, 2]]) });
  const body = await (await get("/journal?sort=closest", await signIn())).text();
  assert.deepEqual(codexTiles(body), [1002, 1063, 1004, 1031]);
  assert.match(body, /<option value="closest" selected>/);
});

test("journal_ShouldShowTheMonstersTiersAndWhereItSpawns_WhenGivenAMonster", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  store.journals.set(2000000, { ...journalRecord([]), kills: new Map([[1002, 30]]) });
  const body = await (await get("/journal?act=1&monster=1002", cookie)).text();
  assert.match(body, /<section class="card monster-panel" id="monster">[^]*?Poring/);
  assert.match(body, /Studied,\s+30 kills: \d+ more for Mastery I\./);
  assert.match(body, /<li class="here"><strong>Studied<\/strong>/);
  assert.match(body, /<a\s+href="\/journal\?tab=bestiary&amp;act=1&amp;area=a1_fild01">Act 1: Greenwood Road<\/a>/);
  assert.match(body, /<a href="\/journal\?tab=bestiary&amp;act=1">Close<\/a>/);
  assert.match(body,
    /<li><a href="\/journal\?tab=bestiary&amp;act=0&amp;area=a1_rift3">a1_rift3<\/a> <span[^>]*>Always open<\/span><\/li>/);
  // A monster the bestiary doesn't list opens no panel.
  assert.doesNotMatch(await (await get("/journal?monster=9999", cookie)).text(), /id="monster"/);
});

test("journal_ShouldListTheOtherMonstersOfItsAreas_WhenGivenAMonster", async () => {
  const { get, signIn } = setup();
  const cookie = await signIn();
  JOURNAL.bestiary.monsters.push({ id: 1005, kind: "normal", maps: ["a1_den"] });
  try {
    const panel = (await (await get("/journal?monster=1004", cookie)).text()).split('id="monster"')[1]
      .split("<h2>Monsters</h2>")[0];
    assert.match(panel, /Also in these areas[^]*?monster=1005#monster/);
    assert.doesNotMatch(panel, /monster=1004#monster/);
  } finally {
    JOURNAL.bestiary.monsters.pop();
  }
  // A monster with no map of its own says where it comes from instead.
  assert.match(await (await get("/journal?monster=1063", cookie)).text(), /doesn't spawn naturally on any map/);
});

test("journal_ShouldOrderTheMonstersByNameOrKills_WhenGivenThatOrder", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  store.journals.set(2000000, { ...journalRecord([]), kills: new Map([[1002, 5], [1063, 9]]) });
  // 1004 and 1031 have no name in the fixture's database, so they come first by name and last by kills.
  assert.deepEqual(codexTiles(await (await get("/journal?sort=name", cookie)).text()), [1004, 1031, 1063, 1002]);
  assert.deepEqual(codexTiles(await (await get("/journal?sort=kills", cookie)).text()), [1063, 1002, 1004, 1031]);
});

test("journal_ShouldShowTheAccountsGoalsAndClosestMonsters_WhenOnTheBestiaryFrontPage", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  JOURNAL.bestiary.monsters.push({ id: 1005, kind: "boss", maps: ["a1_rift3"] });
  try {
    store.journals.set(2000000, { ...journalRecord([]), kills: new Map([[1002, 990], [1004, 1], [1063, 2]]) });
    const body = await (await get("/journal", cookie)).text();
    assert.match(body,
      /Closest to Devoted: <a\s+href="\/journal\?tab=bestiary&amp;act=1&amp;area=a1_fild01">Act 1: Greenwood/);
    assert.match(body, /Next: <a href="[^"]*monster=1002#monster">Poring<\/a>, 10 more kills for Mastery IV\./);
    assert.match(body, /1 act boss not discovered yet:\s+<a\s+href="[^"]*monster=1005#monster">Monster 1005<\/a>\./);
    // Closest goes by progress through the current step: 1063 is 2 of 3 to Studied, 1002 at 990 of 1000 to Mastery IV.
    const closest = body.split("<h2>Closest to the next tier</h2>")[1].split("</section>")[0];
    assert.deepEqual([...closest.matchAll(/monster=(\d+)#monster"/g)].map((m) => Number(m[1])), [1002, 1063, 1004]);
    // Narrowed to an act, tier, kind or search, the page shows the monsters alone.
    for (const narrowed of ["act=1", "state=studied", "kind=boss", "q=por"]) {
      assert.doesNotMatch(await (await get(`/journal?${narrowed}`, cookie)).text(), /<h2>Goals<\/h2>/);
    }
  } finally {
    JOURNAL.bestiary.monsters.pop();
  }
  store.journals.set(2000000, { ...journalRecord([]), devoted: new Map([["a1_fild01", 1], ["a1_den", 1]]) });
  assert.match(await (await get("/journal", cookie)).text(),
    /Every act area is Devoted\.[^]*Every act boss is discovered\./);
});

test("journal_ShouldPinAndUnpinMonstersUpToTheLimit_WhenGivenPinRequests", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  const pin = (monster: number, on: boolean, back = "/journal?tab=bestiary&monster=1002") =>
    post("/journal/pin", { monster: String(monster), pin: on ? "1" : "0", back }, cookie);
  const unpinned = await (await get("/journal", cookie)).text();
  assert.doesNotMatch(unpinned, /<h2>Pinned<\/h2>/);
  assert.match(unpinned, /or to pin it to the top of this page\./);
  const response = await pin(1004, true);
  assert.equal(response.status, 302);
  assert.equal(response.headers.get("location"), "/journal?tab=bestiary&monster=1002#monster");
  await pin(1002, true);
  const pinned = (await (await get("/journal", cookie)).text()).split("<h2>Pinned</h2>")[1].split("</section>")[0];
  assert.deepEqual([...pinned.matchAll(/monster=(\d+)#monster"/g)].map((m) => Number(m[1])), [1004, 1002]);
  assert.match(await (await get("/journal?monster=1002", cookie)).text(), /name="pin" value="0">[^]*?>Unpin<\/button>/);
  await pin(1004, false);
  assert.deepEqual(store.pins.get(2000000), [1002]);
  // Pins of monsters the bestiary no longer lists take no slot; past the limit, a pin changes nothing and the panel
  // says why.
  store.pins.set(2000000, [1, 2, 3, 4, 5]);
  await pin(1002, true);
  assert.deepEqual(store.pins.get(2000000), [1, 2, 3, 4, 5, 1002]);
  JOURNAL.bestiary.monsters.push({ id: 1005, kind: "normal", maps: [] }, { id: 1006, kind: "normal", maps: [] });
  try {
    store.pins.set(2000000, [1004, 1005, 1006, 1031, 1063]);
    await pin(1002, true);
    assert.deepEqual(store.pins.get(2000000), [1004, 1005, 1006, 1031, 1063]);
    const full = await (await get("/journal?monster=1002", cookie)).text();
    assert.match(full, /You've pinned 5 monsters\. Unpin one to pin this one\./);
    assert.doesNotMatch(full, /action="\/journal\/pin"/);
  } finally {
    JOURNAL.bestiary.monsters.splice(-2);
  }
  // Anywhere but the Journal, the request goes back to the Bestiary instead; a monster it doesn't list isn't found.
  assert.equal((await pin(1002, false, "https://example.com/")).headers.get("location"),
    "/journal?tab=bestiary#monster");
  assert.equal((await pin(9999, true)).status, 404);
});

test("journal_ShouldFoldAreasAndKeepProgressAndStreaksAtTheBottom_WhenGivenNoFilters", async () => {
  const { get, signIn } = setup();
  const cookie = await signIn();
  const body = await (await get("/journal", cookie)).text();
  assert.deepEqual([...body.matchAll(/<h2>([^<]+)<\/h2>/g)].map(([, title]) => title).slice(-4),
    ["Areas", "Monsters", "Recent progress", "Hunting streaks"]);
  assert.match(body, /<details class="card fold">\s*<summary><h2>Areas<\/h2>/);
  assert.match(await (await get("/journal?act=1", cookie)).text(),
    /<details class="card fold" open>\s*<summary><h2>Areas<\/h2>/);
  assert.match(await (await get("/journal?tab=stars", cookie)).text(),
    /<details class="card fold">\s*<summary><h2>Hunting streaks<\/h2>/);
});

test("journal_ShouldFoldTheMonstersPastTheFirstOnes_WhenGivenNoFilters", async () => {
  const { get, signIn } = setup();
  const cookie = await signIn();
  const extra = Array.from({ length: FRONT_MONSTERS }, (_, i) => ({ id: 9000 + i, kind: "normal" as const, maps: [] }));
  const listed = JOURNAL.bestiary.monsters.length;
  JOURNAL.bestiary.monsters.push(...extra);
  try {
    const list = async (path: string) => (await (await get(path, cookie)).text()).split("<h2>Monsters</h2>")[1]
      .split("</section>")[0];
    const [open, folded] = (await list("/journal")).split(`<summary>Show the other ${listed}</summary>`);
    assert.equal(open.match(/#monster"/g)?.length, FRONT_MONSTERS);
    assert.equal(folded.match(/#monster"/g)?.length, listed);
    assert.doesNotMatch(await list("/journal?act=0"), /Show the other/);
  } finally {
    JOURNAL.bestiary.monsters.splice(-extra.length);
  }
});

test("journal_ShouldListTheAccountsRecentProgress_WhenGivenBestiaryEvents", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  assert.match(await (await get("/journal", cookie)).text(),
    /<details class="card fold">\s*<summary><h2>Recent progress<\/h2><\/summary>\s*<p class="muted">Nothing yet\./);
  const at = new Date("2026-12-16T18:30:00Z");
  store.bestiaryEvents.set(2000000, [{ at, character: "Zach", monster: 1002, tier: 4, map: "" },
    { at, character: "Zach", monster: 0, tier: 2, map: "a1_fild01" },
    { at, character: "Kit", monster: 1002, tier: 1, map: "" }]);
  const recent = (await (await get("/journal", cookie)).text()).split("<h2>Recent progress</h2>")[1]
    .split("</details>")[0];
  assert.match(recent,
    /<strong>Zach<\/strong>\s*<span>brought <a\s+href="[^"]*monster=1002#monster">Poring<\/a> to Mastery II<\/span>/);
  assert.match(recent, /<span>turned Greenwood Road Exalted<\/span>/);
  assert.match(recent, /<strong>Kit<\/strong>\s*<span>discovered <a\s+href="[^"]*">Poring<\/a><\/span>/);
  assert.match(recent, /<time datetime="2026-12-16T18:30:00.000Z">2026-12-16 18:30 UTC<\/time>/);
});

test("journal_ShouldShowEarnedStarsAndTheirDropBonus_WhenGivenStarProgress", async () => {
  const { get, signIn, store } = setup();
  store.journals.set(2000000, { ...journalRecord([], [new Set([91003])]),
    stars: new Map([["a1_fild01", { kills: 500, elites: 3, chests: 1, got: 0b101 }]]) });
  const body = await (await get("/journal?tab=stars", await signIn())).text();
  assert.match(body, /aria-label="2 of 6 stars"/);
  assert.match(body, /Chronicler<\/span>\s*<span class="muted">1 \/ 2<\/span>/);
  assert.match(body, /<summary>Quests left: 1<\/summary>Thief in the Den</);
  assert.match(body, /Elite Slayer<\/span>\s*<span class="muted">3 \/ 10<\/span>/);
  assert.match(body, /Hunter<\/span>\s*<span class="muted">Earned<\/span>/);
  assert.match(body, /\+8% drops on this map/);
  assert.match(body, /0 of 2 maps mastered/);
});

test("journal_ShouldHideMasteredMaps_WhenGivenNotMastered", async () => {
  const { get, signIn, store } = setup();
  store.journals.set(2000000, { ...journalRecord([]),
    stars: new Map([["a1_fild02", { kills: 500, elites: 10, chests: 0, got: 0b100011 }]]) });
  const body = await (await get("/journal?tab=stars&show=open", await signIn())).text();
  assert.match(body, /1 of 2 maps mastered/);
  assert.match(body, /Greenwood Road/);
  assert.doesNotMatch(body, /Spore Hollow/);
  assert.match(body, /<a\s+href="\/journal\?tab=stars&amp;act=1&amp;show=open">Act 1<\/a>/);
});

test("journal_ShouldShowEmberfallsMapsUnderTheirOwnRegion_WhenGivenEmberfallsFilter", async () => {
  const { get, signIn } = setup();
  const body = await (await get("/journal?tab=stars&act=7", await signIn())).text();
  assert.match(body, /<h2>Emberfall<\/h2>[^]*Emberfall Road/);
  assert.doesNotMatch(body, /Greenwood Road/);
  assert.match(body, /<a\s+href="\/journal\?tab=stars&amp;act=7"\s+class="here" aria-current="page">Emberfall<\/a>/);
});

test("journal_ShouldShowTheGlassfallsMapsUnderTheirOwnRegion_WhenGivenTheGlassfallsFilter", async () => {
  const { get, signIn } = setup();
  const body = await (await get("/journal?tab=stars&act=8", await signIn())).text();
  assert.match(body, /<h2>Glassfall<\/h2>[^]*Glassrain Flats/);
  assert.doesNotMatch(body, /Emberfall Road/);
  assert.match(body, /<a\s+href="\/journal\?tab=stars&amp;act=8"\s+class="here" aria-current="page">Glassfall<\/a>/);
});

test("journal_ShouldShowTheTidefallsMapsUnderTheirOwnRegion_WhenGivenTheTidefallsFilter", async () => {
  const { get, signIn } = setup();
  const body = await (await get("/journal?tab=stars&act=9", await signIn())).text();
  assert.match(body, /<h2>Tidefall<\/h2>[^]*Rotmire Mangrove/);
  assert.doesNotMatch(body, /Glassrain Flats/);
  assert.match(body, /<a\s+href="\/journal\?tab=stars&amp;act=9"\s+class="here" aria-current="page">Tidefall<\/a>/);
});

test("journal_ShouldShowSoulfallsMapsUnderTheirOwnRegion_WhenGivenSoulfallsFilter", async () => {
  const { get, signIn } = setup();
  const body = await (await get("/journal?tab=stars&act=10", await signIn())).text();
  assert.match(body, /<h2>Soulfall<\/h2>[^]*Wakeful Heath/);
  assert.doesNotMatch(body, /Glassrain Flats/);
  assert.match(body, /<a\s+href="\/journal\?tab=stars&amp;act=10"\s+class="here" aria-current="page">Soulfall<\/a>/);
});

test("journal_ShouldListTheMapsNearestAStarFirstAcrossTheActs_WhenGivenClosestToAStar", async () => {
  const { get, signIn, store } = setup();
  store.journals.set(2000000, { ...journalRecord([]),
    stars: new Map([["a1_fild01", { kills: 100, elites: 0, chests: 0, got: 0 }],
      ["a1_fild02", { kills: 450, elites: 0, chests: 0, got: 0 }],
      ["xm_toy01", { kills: 490, elites: 0, chests: 0, got: 0 }]]) });
  const body = await (await get("/journal?tab=stars&show=closest", await signIn())).text();
  assert.match(body, /Toy Factory F1<\/h3>[^]*?<div class="muted">Lutie<\/div>[^]*Spore Hollow[^]*Greenwood Road/);
  assert.doesNotMatch(body, /<h2>Act 1<\/h2>/);
  // Greenwood Road was mastered before it had a Chronicler star, which it can still earn. The toy factory has none.
  store.journals.set(2000000, { ...journalRecord([]), stars: new Map([["a1_fild01", { kills: 500, elites: 10, chests: 1,
    got: 0b111111 }], ["xm_toy01", { kills: 500, elites: 10, chests: 1, got: 0b111111 }]]) });
  const mastered = await (await get("/journal?tab=stars&show=closest", await signIn())).text();
  assert.match(mastered, /Greenwood Road<\/h3>/);
  assert.doesNotMatch(mastered, /Toy Factory F1<\/h3>/);
});

test("journal_ShouldSumUpEachRift_WhenGivenEveryActsStars", async () => {
  const { get, signIn, store } = setupRifts();
  store.journals.set(2000000, { ...journalRecord([]),
    stars: new Map([["a1_rift3", { kills: 500, elites: 10, chests: 0, got: 0b101011 }]]) });
  const body = await (await get("/journal?tab=stars", await signIn())).text();
  assert.match(body, /<h2>Memory Rifts<\/h2>[^]*href="\/journal\?tab=stars&amp;act=14">Act 1&#39;s rift<\/a>/);
  assert.match(body, /3 of 75 stars, 1 of 25 maps mastered/);
  assert.doesNotMatch(body, /Memory 3</);
});

test("journal_ShouldShowTheRiftsMapsWithTheOpenOnesFirst_WhenGivenARiftsRegion", async () => {
  const { get, signIn } = setupRifts();
  const body = await (await get("/journal?tab=stars&act=14", await signIn())).text();
  assert.match(body, /<h2>Act 1&#39;s rift<\/h2>\s*<span class="muted">0 of 25 maps mastered/);
  assert.match(body, /Memory 3<\/h3>[^]*?Level \d+ <span class="pill[^>]*>(Open this week|Opens [^<]+)<\/span>/);
  const later = [...body.matchAll(/<h3[^>]*>Memory (\d+)<\/h3>/g)].map((m) => isLater(`a1_rift${m[1]}`));
  assert.equal(later.length, 25);
  assert.deepEqual(later, [...later].sort());
});

test("journal_ShouldLeaveOutRiftsClosedThisWeekAndUntouchedOnes_WhenGivenClosestToAStar", async () => {
  const { get, signIn, store } = setupRifts();
  const [open, closed] = [RIFT_MAPS.find((map) => !isLater(map))!, RIFT_MAPS.find(isLater)!];
  const progress = { kills: 400, elites: 0, chests: 0, got: 0 };
  store.journals.set(2000000, { ...journalRecord([]), stars: new Map([[open, progress], [closed, progress]]) });
  const body = await (await get("/journal?tab=stars&show=closest", await signIn())).text();
  assert.deepEqual([...body.matchAll(/<h3[^>]*>([^<]+)<\/h3>/g)].map((m) => m[1]),
    [open.replace("a1_rift", "Memory "), "Greenwood Road"]);
});

test("journal_ShouldTellAFinishedRiftFromOneNotStarted_WhenNothingIsCloseToAStar", async () => {
  const { get, signIn, store } = setupRifts();
  const cookie = await signIn();
  const closest = async () => (await get("/journal?tab=stars&act=14&show=closest", cookie)).text();
  store.journals.set(2000000, journalRecord([]));
  assert.match(await closest(), /No stars are in progress on this rift&#39;s open maps\./);
  store.journals.set(2000000, { ...journalRecord([]),
    stars: new Map(RIFT_MAPS.map((map) => [map, { kills: 500, elites: 10, chests: 0, got: 0b101011 }])) });
  assert.match(await closest(), /Every star here is earned\./);
});

test("journal_ShouldCountDownOnlyTheStreaksStillRunning_WhenGivenStreaks", async () => {
  const { get, signIn, store } = setup();
  const ago = (seconds: number) => new Date(Date.now() - seconds * 1000);
  store.streaks.set(2000000, [
    { name: "Suyin", map: "a1_camp", kills: 120, last: ago(600), loggedOut: null, online: true },
    { name: "Brambleback", map: "a1_fild01", kills: 300, last: ago(4000), loggedOut: null, online: false }]);
  const body = await (await get("/journal", await signIn())).text();
  assert.match(body, /<strong>Suyin<\/strong>\s*<span>Hunter&#39;s Rest<\/span>\s*<span>120 kills, \+2% drops<\/span>/);
  assert.match(body, /<span class="countdown muted" data-expires="\d+">lapses in (49|50):\d\d/);
  assert.doesNotMatch(body, /Brambleback/);
});

// Suyin logged out 10 minutes after the last kill, a day ago, so 50 minutes stay paused; Brambleback had used up the
// hour before logging out, and Kestrel has logged back in since its last save, so it counts down from its 20 minutes.
test("journal_ShouldHoldTheTimeLeft_WhenGivenStreaksOfLoggedOutCharacters", async () => {
  const { get, signIn, store } = setup();
  const now = Date.now();
  const ago = (seconds: number) => new Date(now - seconds * 1000);
  store.streaks.set(2000000, [
    { name: "Suyin", map: "a1_camp", kills: 120, last: ago(86400 + 600), loggedOut: ago(86400), online: false },
    { name: "Brambleback", map: "a1_fild01", kills: 300, last: ago(9000), loggedOut: ago(5000), online: false },
    { name: "Kestrel", map: "a1_fild02", kills: 50, last: ago(7200), loggedOut: ago(7200 - 2400), online: true }]);
  const body = await (await get("/journal", await signIn())).text();
  assert.match(body, /<strong>Suyin<\/strong>[^]*?<span class="muted">50:00 left, paused while logged out<\/span>/);
  assert.doesNotMatch(body, /Brambleback/);
  assert.match(body, /<strong>Kestrel<\/strong>[^]*?<span class="countdown muted" data-expires="\d+">lapses in 20:00/);
});

test("journal_ShouldShowTheAlbumsSetsAndWhatItsStoredCardsCanDo_WhenGivenTheAlbumTab", async () => {
  const { get, signIn, store } = setup();
  // The album holds Greenwood Road's cards 63801 and 63803 (bits 1799 and 1801: word 58, bits 1 and 3), each at rank 2
  // from one spare taken.
  const spares = Array(1802).fill(0);
  spares[1799] = 1;
  spares[1801] = 1;
  store.accountNumberVars.set(2000000, new Map([["#AlbC", [...Array(58).fill(0), (1 << 1) | (1 << 3)]],
    ["#AlbSpare", spares]]));
  // Five spares of 63801, which it takes two of, and one of 63803, which takes it only partway to rank 3. Then the
  // set's card 63804, the Poring Card of a Rift Collection and 4515, which is in no set, all new to the album.
  store.storages.set(2000000, [{ ...STACK, itemId: 63801, amount: 5 }, { ...STACK, itemId: 63803 },
    { ...STACK, itemId: 63804 }, { ...STACK, itemId: 4001, amount: 2 }, { ...STACK, itemId: 4515 },
    { ...STACK, amount: 7 }]);
  const body = await (await get("/journal?tab=album&act=1", await signIn())).text();
  assert.match(body, /<a href="\/journal\?tab=album" class="here" aria-current="page">Album<\/a>/);
  assert.match(body, /<strong>2 of 1,696<\/strong> cards in your album/);
  assert.match(body, /<strong>0 of 93<\/strong> area sets full</);
  assert.match(body, /<strong>0 of 54<\/strong> Rift Collections full</);
  assert.match(body, new RegExp(/Register:<\/strong> 3 cards in your\s+storage and lockers are new to your /.source
    + /album: Card 4515, Card 63804, Poring Card\./.source));
  assert.match(body,
    /Rank up:<\/strong> spares in your storage and lockers can rank up 1 card, and bring 1 more partway to the next rank\./);
  assert.match(body,
    /you have enough stored for Greenwood Road \(6\): pick the card you want in that set's section below\./);
  assert.match(body, /Poring Card<\/a> × 2<\/span><span><span class="muted">Poring Family, 1 spare once it&#39;s in</);
  assert.match(body, /Card 4515 × 1<\/span><span><span class="muted">no set</);
  assert.match(body, /Card 63801 × 5<\/span><span><span class="muted">rank 2 to 3 with 2 of them</);
  assert.match(body, /Card 63803 × 1<\/span><span><span class="muted">rank 2, partway to 3</);
  assert.match(body, /<h2>Act 1: Greenwood<\/h2>/);
  assert.match(body, /Card 63801<\/span><span class="muted">rank 2, 5 stored</);
  assert.match(body, /<li class="missing"><span>Card 63804<\/span><span class="muted">missing, 1 stored</);
  assert.doesNotMatch(body, /<h2>Christmas<\/h2>|Jellopy/);
  // The buttons send requests for the cards in storage, and the trade form picks a missing card to get and three spares
  // that aren't it.
  assert.match(body, /name="action" value="register"><button type="submit">Register them all<\/button>/);
  assert.match(body, /name="card" value="63804"><button type="submit" class="link" aria-label="Register Card 63804">/);
  assert.match(body, /name="card" value="63801"><button type="submit" class="link" aria-label="Rank up Card 63801">/);
  assert.match(body, /<input type="number" name="count" min="1" max="5" value="5"\s+aria-label="Copies of Card 63801/);
  assert.match(body, /<option value="63804" selected>Card 63804 \(missing\)<\/option>/);
  assert.equal(body.match(/<option value="63801" selected>Card 63801 ×\s+5<\/option>/g)?.length, 3);
});

test("journal_ShouldCountCardsInEveryLocker_WhenGivenTheAlbumTab", async () => {
  const { get, signIn, store } = setup();
  // The album holds 63801 at rank 3, so its foil can go in.
  const spares = Array(1802).fill(0);
  spares[1799] = 3;
  store.accountNumberVars.set(2000000, new Map([["#AlbC", [...Array(58).fill(0), 1 << 1]], ["#AlbSpare", spares]]));
  // Copies of the Poring Card in Kafra storage and two lockers, one of which also has the foil. Nothing but the garden
  // goes in the Garden Chest, and the game doesn't look for cards there.
  store.lockers.set(2000000, [{ id: 6, name: "Cards", slots: 100, kinds: 0 },
    { id: 14, name: "Garden Chest", slots: 100, kinds: 1 << LOCKER_HOLDS }]);
  store.storages.set(2000000, [{ ...STACK, itemId: 4001 }]);
  store.storageTabs.set(2000000, [[], [], [], [{ ...STACK, itemId: 4001, amount: 2 }], [],
    [{ ...STACK, itemId: 4001, amount: 3 }, { ...STACK, itemId: 73801 }], [], [], [], [], [], [], [],
    [{ ...STACK, itemId: 4001, amount: 50 }]]);
  const body = await (await get("/journal?tab=album", await signIn())).text();
  assert.match(body, /Poring Card<\/a> × 6<\/span>/);
  assert.match(body, /Ranks 4 and 5:<\/strong> foils and elite cards in your storage and lockers can\s+rank up 1 card: Card 73801\./);
});

test("journal_ShouldOfferEachStoredFoilAndEliteCardForItsCard_WhenGivenTheAlbumTab", async () => {
  const { get, post, signIn, store } = setup();
  // The album holds 63801 at rank 3 (three spares taken) and 63803 at rank 4 (its foil in too).
  const spares = Array(1802).fill(0);
  spares[1799] = 3;
  spares[1801] = 4;
  store.accountNumberVars.set(2000000, new Map([["#AlbC", [...Array(58).fill(0), (1 << 1) | (1 << 3)]],
    ["#AlbSpare", spares]]));
  // The foils of 63801, of 63803 and of the Poring Card, which isn't in the album, and the elite cards of 63801 and 63803.
  store.storages.set(2000000, [73801, 73803, 74001, 83801, 83803].map((itemId) => ({ ...STACK, itemId })));
  const cookie = await signIn();
  const body = await (await get("/journal?tab=album", cookie)).text();
  assert.match(body, new RegExp(/<strong>1<\/strong> card at rank 3<\/div>\s*<div><strong>1<\/strong> card at rank 4/
    .source + /<\/div>\s*<div><strong>0<\/strong> cards at rank 5/.source));
  assert.match(body, new RegExp(/Ranks 4 and 5:<\/strong> foils and elite cards in your storage and lockers can\s+/.source
    + /rank up 2 cards: Card 73801, Card 83803\./.source));
  assert.match(body, /<h3>Foils and elite cards \(5\)<\/h3>/);
  assert.match(body,
    /name="card" value="73801"><button type="submit" class="link" aria-label="Rank up Card 63801 with its foil">/);
  assert.match(body,
    /name="card" value="83803"><button type="submit" class="link" aria-label="Rank up Card 63803 with its elite card">/);
  assert.match(body, /its card is already at rank 4/);
  assert.match(body, /its card is at rank 3; rank 4 first/);
  assert.match(body, /its card isn&#39;t in your album/);
  assert.doesNotMatch(body, /value="73803"|value="74001"|value="83801"|new to your album/);
  await post("/journal/album", { action: "rank", card: "73801" }, cookie);
  await post("/journal/album", { action: "rank", card: "83803" }, cookie);
  assert.deepEqual(store.requests.map((r) => [r.kind, r.arg]), [["AlbumRank", "73801"], ["AlbumRank", "83803"]]);
});

test("journal_ShouldShowEmberfallsSetsUnderTheirOwnHeading_WhenGivenItsFilter", async () => {
  const { get, signIn } = setup();
  const cookie = await signIn();
  // Its cards' panels and the Bonuses page name the heading, not an act.
  const panel = await (await get("/journal?tab=album&card=63171", cookie)).text();
  assert.match(panel, /Emberfall Road set, Emberfall/);
  assert.doesNotMatch(panel, /Act 6/);
  const bonuses = await (await get("/bonuses", cookie)).text();
  assert.match(bonuses, /<strong>Emberfall<\/strong>, 0 of\s+2 sets full: these sets belong to no act/);
  const body = await (await get("/journal?tab=album&act=6", cookie)).text();
  assert.match(body, /<a\s+href="\/journal\?tab=album&amp;act=6"\s+class="here" aria-current="page">Emberfall<\/a>/);
  assert.match(body, /<h2>Emberfall<\/h2>\s*<span class="muted">0 of 2 sets full; they belong to no act<\/span>/);
  assert.match(body, /Emberfall Road/);
  assert.match(body, /<label for="spread-\d+" class="binder-tab-6">Emberfall<\/label>/);
  assert.doesNotMatch(body, /<h2>Act 1: Greenwood<\/h2>/);
});

test("journal_ShouldShowTheBinderAndThePickedCardsPanel_WhenGivenACard", async () => {
  const { get, signIn, store } = setup();
  // The album holds Greenwood Road's 63801 at rank 3, with its foil in storage.
  const spares = Array(1800).fill(0);
  spares[1799] = 3;
  store.accountNumberVars.set(2000000, new Map([["#AlbC", [...Array(58).fill(0), 1 << 1]], ["#AlbSpare", spares]]));
  store.storages.set(2000000, [{ ...STACK, itemId: 73801 }]);
  const cookie = await signIn();
  const body = await (await get("/journal?tab=album&card=63801", cookie)).text();
  // The binder opens on the card's spread, with its sleeve picked, a silhouette for a missing card, and every card in
  // no set on the spreads after the sets.
  const spread = /<input type="radio" class="switch" name="spread" id="spread-(\d+)" checked>/.exec(body)?.[1];
  assert.match(body, new RegExp(`id="spread-${spread}-pane">[^]*?<h3>Greenwood Road</h3>`));
  assert.match(body, /<a class="sleeve held picked" href="\/journal\?tab=album&card=63801#binder" data-card="63801">/);
  assert.match(body, /<span class="pips" role="img" aria-label="rank 3">●●●○○<\/span>/);
  assert.match(body, /<a class="sleeve" href="\/journal\?tab=album&card=63802#binder" data-card="63802">/);
  assert.match(body, /<h3>Other cards: [^<]+ to [^<]+<\/h3>/);
  assert.match(body,
    /<a class="sleeve boss"[^]*?<span class="visually-hidden">, missing<\/span><span\s+class="visually-hidden">, boss/);
  assert.equal(body.match(/<a class="sleeve/g)?.length, 1696);
  // The panel: its rank's bonus marked, and the button that ranks it up with the foil.
  assert.match(body, /<li class="here"><strong>Rank 3:<\/strong>/);
  assert.match(body, /<strong>Rank 4 \(foil\):<\/strong>[^]*?<strong>Rank 5 \(elite card\):<\/strong>/);
  assert.match(body, new RegExp(/Its foil is in your storage or a locker\.[^]*?name="card" value="73801"><input /.source
    + /type="hidden" name="back" value="63801"><button type="submit"\s+aria-label="Rank up Card 63801 with its foil">/
      .source));
  // The script loads the same panel for any card, and refuses one the album doesn't take.
  const panel = await (await get("/journal/album/card/63801", cookie)).text();
  assert.match(panel, /^<div class="binder-card">[^]*Rank up with the foil/);
  assert.equal((await get("/journal/album/card/501", cookie)).status, 404);
});

// The Rift Collection of the Poring Card and of Mastering's, 4197, which is one of its rare cards.
const { album: ALBUM } = loadBonuses();
const PORINGS = ALBUM.sets.find(({ regular }) => regular.includes(4001))!;

test("journal_ShouldCallTheirBossCardsRare_WhenGivenTheRiftCollections", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  store.accountNumberVars.set(2000000, new Map([["#AlbC", [1]]]));
  const count = `1 of ${PORINGS.regular.length} cards, 0 of ${PORINGS.bosses.length} rare cards`;
  const body = await (await get(`/journal?tab=album&act=${PORINGS.act}`, cookie)).text();
  const list = body.slice(body.indexOf("<h2>Rift Collections</h2>"));
  assert.match(list, /^<h2>Rift Collections<\/h2>\s*<span class="muted">0 of 54 sets full; they belong to no act</);
  assert.match(list,
    new RegExp(`Poring Family</h3>[^]*?${count}[^]*?; with its rare cards: [^]*?<details><summary>Its cards`));
  assert.match(list, /Card 4197<\/span><span class="muted">rare, missing</);
  assert.doesNotMatch(list, /boss/);
  assert.match(body, /data-card="4197">[^]*?<span\s+class="visually-hidden">, rare card</);
  assert.match(await (await get("/journal/album/card/4197", cookie)).text(),
    /Poring Family set, Rift Collections · rare card · missing/);
  assert.match(await (await get("/bonuses", cookie)).text(),
    new RegExp(`<strong>Poring Family</strong>, ${count}: [^<]* with the rare cards\\)</li>`));
});

test("journal_ShouldSpreadASetOverTwoSpreads_WhenItHasMoreCardsThanOneHolds", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  store.accountNumberVars.set(2000000, new Map([["#AlbC", [1]]]));
  const last = PORINGS.bosses.at(-1);
  const body = await (await get(`/journal?tab=album&card=${last}`, cookie)).text();
  const spread = /<input type="radio" class="switch" name="spread" id="spread-(\d+)" checked>/.exec(body)?.[1];
  assert.match(body, new RegExp(`id="spread-${spread}-pane">[^]*?<h3>Poring Family \\(2 of 2\\)</h3>`
    + `[^]*?1 of ${PORINGS.regular.length + PORINGS.bosses.length} cards</span>[^]*?data-card="${last}"`));
  // The Rift Collections' names open each one's first spread.
  assert.match(body, new RegExp(`<label for="spread-${Number(spread) - 1}">Poring Family</label>`));
});

test("journal_ShouldLinkWhereTheirCardsDrop_WhenTheAccountCanSearchTheRifts", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  const link = 'href="/journal?tab=rifts&view=collections&set=poring-family#poring-family">Where its cards drop</a>';
  const body = async () => (await (await get("/journal?tab=album&card=4001", cookie)).text()).replaceAll("&amp;", "&");
  assert.ok(!(await body()).includes("view=collections"));
  store.accountNumberVars.set(2000000, RIFTS_KNOWN);
  assert.ok((await body()).includes(link));
});

test("journal_ShouldSayWhatEachCardCanDoNext_WhenGivenCardsAtEachStanding", async () => {
  const { get, post, signIn, store } = setup();
  // 63801 at rank 1 with two spares stored, 63803 at rank 4, and 63802 missing with a copy stored.
  const spares = Array(1802).fill(0);
  spares[1801] = 4;
  store.accountNumberVars.set(2000000, new Map([["#AlbC", [...Array(58).fill(0), (1 << 1) | (1 << 3)]],
    ["#AlbSpare", spares]]));
  store.storages.set(2000000, [{ ...STACK, itemId: 63801, amount: 2 }, { ...STACK, itemId: 63802 }]);
  const cookie = await signIn();
  const panel = async (card: number) => (await (await get(`/journal/album/card/${card}`, cookie)).text())
    .replace(/\s+/g, " ");
  assert.match(await panel(63801), /2 spares in your storage and lockers\. Rank 2 takes 1 more\.[^]*name="back" value="63801"/);
  assert.match(await panel(63803), /An elite copy takes it to rank 5\./);
  assert.match(await panel(63802), /1 copy in your storage and lockers\.[^]*Register it/);
  spares[1801] = 5;
  assert.match(await panel(63803), /At rank 5, the highest\./);
});

test("journal_ShouldOpenTheActsFirstSpreadAndComeBackToTheCard_WhenGivenAnActOrAPanelButton", async () => {
  const { get, post, signIn } = setup();
  const cookie = await signIn();
  const body = await (await get("/journal?tab=album&act=2", cookie)).text();
  const spread = /<input type="radio" class="switch" name="spread" id="spread-(\d+)" checked>/.exec(body)?.[1];
  assert.match(body, new RegExp(`id="spread-${spread}-pane">[^]*?<span class="muted">Act 2\\s+· spread`));
  const response = await post("/journal/album", { action: "rank", card: "63801", back: "63801" }, cookie);
  assert.equal(response.headers.get("location"), "/journal?tab=album&card=63801#binder");
});

test("journal_ShouldQueueAlbumRequestsForTheWholeAccount_WhenGivenAlbumForms", async () => {
  const { post, signIn, store } = setup();
  const cookie = await signIn();
  const response = await post("/journal/album", { action: "register" }, cookie);
  assert.equal(response.status, 302);
  assert.equal(response.headers.get("location"), "/journal?tab=album#album");
  await post("/journal/album", { action: "trade", want: "63804", spare1: "63801", spare2: "63801", spare3: "63803" },
    cookie);
  await post("/journal/album", { action: "salvage", card: "63801", count: "2" }, cookie);
  assert.deepEqual(store.requests.map((r) => [r.accountId, r.charId, r.kind, r.arg]), [
    [2000000, 0, "AlbumRegister", ""], [2000000, 0, "AlbumTrade", "63804,63801,63801,63803"],
    [2000000, 0, "AlbumSalvage", "63801,2"]]);
});

test("journal_ShouldRefuseTheAlbumRequest_WhenGivenATradeOfSparesFromAnotherSet", async () => {
  const { post, signIn, store } = setup();
  const response = await post("/journal/album", { action: "trade", want: "63804", spare1: "63801", spare2: "63801",
    spare3: "4001" }, await signIn());
  assert.equal(response.status, 400);
  const body = await response.text();
  assert.match(body, /<p class="error">That album request isn&#39;t valid\./);
  assert.match(body, /<a href="\/journal\?tab=album" class="here" aria-current="page">Album<\/a>/);
  assert.equal(store.requests.length, 0);
});

test("journal_ShouldTakeBackAWaitingAlbumRequest_WhenNoCharacterIsOnline", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, online: false, accountId: 2000000 }];
  await post("/journal/album", { action: "rank", card: "63801" }, cookie);
  assert.match(await (await get("/journal?tab=album", cookie)).text(),
    /Rank up Card 63801<\/span>\s*<span class="muted">Waiting for one of your characters to log in\./);
  const response = await post("/journal/album/cancel", { request: String(store.requests[0].id) }, cookie);
  assert.equal(response.status, 302);
  assert.equal(store.requests.length, 0);
});

test("journal_ShouldReloadUntilTheAlbumRequestIsSaved_WhenACharacterIsOnline", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  await post("/journal/album", { action: "register" }, cookie);
  assert.match(await (await get("/journal?tab=album", cookie)).text(),
    /setTimeout\(\(\) => location\.reload\(\), 3000\)/);
  assert.doesNotMatch(await (await get("/journal", cookie)).text(), /location\.reload/);
  Object.assign(store.requests[0], { state: "done", message: "2 cards bound into your album: +10 Marks.",
    doneAt: new Date(0) });
  const body = await (await get("/journal?tab=album", cookie)).text();
  assert.doesNotMatch(body, /location\.reload/);
  assert.match(body,
    /Register every new card<\/span>\s*<span class="notice">2 cards bound into your album: \+10 Marks\./);
});

test("events_ShouldRedirectToLogin_WhenNotSignedIn", async () => {
  const { get } = setup();
  assert.equal((await get("/events")).headers.get("location"), "/login");
});

test("events_ShouldShowSantasQuestsAndTheAccountsProgress_WhenTheEventIsRunning", async () => {
  const { get, signIn, store } = setup(undefined, undefined, () => DECEMBER);
  store.characters = [{ ...CHARACTER, accountId: 2000000 }, { ...CHARACTER, accountId: 2000000, charId: 150009,
    name: "Bram" }];
  store.inventories.set(150009, [{ ...STACK, itemId: 60019, amount: 1 }]);
  store.quests.set(150000, [{ questId: 90501, state: 1, counts: [12, 0, 0] }]);
  store.storages.set(2000000, [{ ...STACK, itemId: 60021, amount: 2 }, { ...STACK, itemId: 60018, amount: 1 },
    { ...STACK, itemId: 60066, amount: 1 }]);
  store.storageTabs.set(2000000, [[], [], [], [{ ...STACK, itemId: 60067, amount: 1 }]]);
  store.accountNumberVars.set(2000000, new Map([["#XmasPresent", [20261215]], ["#AlbC", [1]]]));
  store.respawns = [{ map: "xm_fild01", mobId: 1002, respawnAt: new Date(Date.now() + 90_000) }];
  const body = await (await get("/events", await signIn())).text();
  assert.match(body, /Christmas <span class="pill up">On until Dec 31<\/span>/);
  assert.match(body, /The\s+<a href="\/guide\/christmas">Christmas guide<\/a> explains how it works\./);
  assert.match(body, /<strong>Suyin: 33% done<\/strong> <span class="muted">1 of 3 in all,[^]*?aria-label="33% done"/);
  assert.match(body, /<h2>Santa's quests<\/h2>[\s\S]*?12 \/ 30 <a href="\/database\/monsters\/1002">Poring<\/a>/);
  assert.match(body, /Today's present:<\/strong> <span class="up">taken<\/span>/);
  assert.match(body, /2 of 15 on Suyin and in Kafra storage,\s+to trade with Santa/);
  assert.match(body, /1 of 1 cards, 0 of\s+1 boss cards\./);
  assert.match(body, /Poring Card<\/a> \(in your album\)/);
  assert.match(body, /Lutie Snowfield<\/a><\/td>[\s\S]*?2 of 3 alive, next back/);
  assert.match(body, /<h2>Ends with the event<\/h2>[\s\S]*?0 of 1 done by Suyin\./);
  assert.match(body, /<li class="up"><a href="\/database\/items\/60018">Costume Antlers<\/a> \(Suyin or storage has/);
  assert.match(body, /<li>Item 60017<\/li>/);
  assert.match(body, /<li>Item 60019<\/li>/);
  assert.match(body, /<li class="up">Item 60066 \(Suyin or storage has one\)<\/li>/);
  assert.match(body, /<li class="up">Item 60067 \(Suyin or storage has one\)<\/li>/);
  assert.match(body, /crafting stop when December ends/);
});

test("events_ShouldShowWhenTheEventStartsAndWhatLastsOrEnds_WhenItIsNotRunning", async () => {
  const { get, signIn, store } = setup(undefined, undefined, () => MARCH);
  store.characters = [{ ...CHARACTER, accountId: 2000000 }];
  store.quests.set(150000, [{ questId: 90501, state: 2, counts: [30, 0, 0] }]);
  const body = await (await get("/events", await signIn())).text();
  assert.match(body, /<span class="pill muted">Starts Dec 1<\/span>/);
  assert.match(body, /Christmas album set:/);
  assert.doesNotMatch(body, /Santa's quests<\/h2>|Today's present|% done/);
  assert.match(body, /aria-label="Character"/);
  assert.match(body, /<h2>Ends with the event<\/h2>[\s\S]*?1 of 1 done by Suyin \(The Stolen Presents\)\./);
  assert.match(body, /the Elf's crafting come back next December\./);
  assert.match(body, /<h2>Respawns<\/h2>/);
});

test("home_ShouldShowEachEventsDatesAndDaysLeftInTheRail_WhenSignedIn", async () => {
  for (const [now, tag, dates] of [[DECEMBER, `<span class="pill up">17 days left</span>`, "On until Dec 31"],
    [Date.UTC(2026, 11, 31, 12) / 1000, `<span class="pill up">1 day left</span>`, "On until Dec 31"],
    [Date.UTC(2026, 10, 30, 12) / 1000, `<span class="pill muted">Tomorrow</span>`, "Starts Dec 1"],
    [MARCH, `<span class="pill muted">In 275 days</span>`, "Starts Dec 1"]] as const) {
    const { get, signIn } = setup(undefined, undefined, () => now);
    const body = await (await get("/", await signIn())).text();
    const rail = body.slice(body.indexOf(`<aside class="rail">`));
    assert.ok(rail.includes(`<strong>Christmas</strong> ${tag}`), tag);
    assert.ok(rail.includes(`<div class="muted">${dates}</div>`), dates);
  }
});

test("bonuses_ShouldTotalEachSourceAndAddThePickedCharactersOwn_WhenSignedIn", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  const you = store.accounts[0].accountId;
  store.characters = [{ ...CHARACTER, accountId: you }, { ...CHARACTER, accountId: you, charId: 150001, name: "Bo" }];
  // The first character is at Paragon with a point in STR +1, and the account has Dread's Bane.
  store.paragon = [atParagon({ accountId: you, charId: 150000, name: "Suyin", classId: 4010, level: 3,
    power: null, ranks: [1] })];
  store.accountNumberVars.set(you, new Map([["#LegacyLv", [12]], ["#LegacyXP", [100]], ["#LegacyClass", [1]], ["#Mastery", [2]],
    ["#Honor", [0, 1]], ["#CollUN", [10]], ["#CollCN", [25]], ["#CollSets", [1]], ["#MarkXP", [8000]],
    // The album holds card 63801 (bit 1799: word 58, bit 1), a Water monster's card giving Max HP +1%.
    ["#AlbC", [...Array(58).fill(0), 1 << 1]]]));
  // Suyin finished The Silted Well and left Swordman at job level 50.
  store.quests.set(150000, [{ questId: 92001, state: 2, counts: [] }]);
  store.numbers.set(150000, new Map([["JobTrained", 1], ["JobTrainedCls", 1]]));
  const mine = await (await get("/bonuses", cookie)).text();
  assert.match(mine, new RegExp("STR \\+10</strong></td>\\s*<td>Legacy \\+1, Collections \\+1, "
    + "Suyin&#39;s full training \\+7, Suyin&#39;s Ascendancy board \\+1<"));
  assert.match(mine, /Damage against bosses \+6%<\/strong><\/td>\s*<td>Legacy \+1%, Suyin&#39;s Honors \+5%</);
  assert.match(mine, new RegExp("Max HP \\+14%</strong></td>\\s*<td>Legacy \\+1%, Class Mastery \\+6%, "
    + "Card album \\+1%, Suyin&#39;s quests \\+3%, Suyin&#39;s full training \\+3%<"));
  assert.match(mine, /Damage against the Water element \+3%<\/strong><\/td>\s*<td>Card album \+3%</);
  assert.match(mine, /<strong>1 card<\/strong> in your album/);
  assert.match(mine, /Ranged damage \+2%<\/strong><\/td>\s*<td>Marksman \(ranged weapons\) \+2%</);
  assert.match(mine, /<strong>Rank 3, Sharpshooter<\/strong>/);
  assert.match(mine, /Suyin left Swordman fully trained: STR \+7/);
  assert.match(mine, /<strong>Level 12 of 300<\/strong>/);
  assert.match(mine, /<td>Knight<\/td><td>Yes<\/td><td><\/td><td><\/td><td><\/td>/);
  const bo = await (await get("/bonuses?char=150001", cookie)).text();
  assert.match(bo, /Damage against bosses \+1%<\/strong><\/td>\s*<td>Legacy \+1%</);
  assert.match(bo, /Bo isn&#39;t at Ascendancy yet/);
  assert.match(bo, /Bo hasn&#39;t left a first class fully trained/);
});

test("bonuses_ShouldListPlaceBoundBonusesApart_WhenSignedIn", async () => {
  const { get, signIn, store } = setup();
  const cookie = await signIn();
  const you = store.accounts[0].accountId;
  store.characters = [{ ...CHARACTER, accountId: you }];
  // 1002 is at Mastery IV; 100 monsters mastered; Greenwood Road is Devoted, with its
  // Hunter star; Suyin killed 300 there and logged out 10 minutes later, 50 minutes of streak left. Her Spore Hollow
  // streak has lapsed, and Kestrel's is another character's.
  store.journals.set(you, { ...journalRecord([]), kills: new Map([[1002, 1000]]), mastered: 100,
    devoted: new Map([["a1_fild01", 1]]),
    stars: new Map([["a1_fild01", { kills: 500, elites: 0, chests: 0, got: 1 }]]) });
  const ago = (seconds: number) => new Date(Date.now() - seconds * 1000);
  store.streaks.set(you, [{ name: "Suyin", map: "a1_fild01", kills: 300, last: ago(7200), loggedOut: ago(6600),
    online: false }, { name: "Suyin", map: "a1_fild02", kills: 80, last: ago(7200), loggedOut: null, online: false },
  { name: "Kestrel", map: "a1_fild02", kills: 50, last: ago(60), loggedOut: null, online: true }]);
  const body = await (await get("/bonuses", cookie)).text();
  assert.match(body, /Damage against all monsters \+2%<\/strong><\/td>\s*<td>Bestiary \+2%</);
  assert.match(body, /<strong>Mastery IV<\/strong>, 1 monster: its drops \+50%, damage to it \+5%/);
  assert.match(body, /<strong>Act 1<\/strong>,\s*1 of \d+ stars, 0 of 2 maps mastered: drops up to \+4% on its/);
  assert.match(body,
    /<strong>Greenwood Road<\/strong>,\s*300 kills: drops \+6%, 50 minutes\s*left, paused while logged out/);
  assert.doesNotMatch(body, /Spore Hollow<\/strong>,\s*\d+ kills?:/);
});

test("character_ShouldShowAndSendTheMaterialsCrate_WhenGivenATrade", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, online: false, accountId: 2000000 }];
  store.numbers.set(150000, new Map([["RunCrate", 1]]));
  assert.match(await (await get("/characters/150000", cookie)).text(),
    /<option value="1" selected>Brewing - Prepare Potion<\/option>/);
  const sent = await post("/characters/150000/crate", { trade: "2" }, cookie);
  assert.equal(sent.headers.get("location"), "/characters/150000#requests");
  const waiting = await (await get("/characters/150000", cookie)).text();
  assert.match(waiting, /<option value="2" selected>Runes/);
  assert.match(waiting, /Get a materials crate for runes/);
  // A new choice replaces the one still waiting.
  await post("/characters/150000/crate", { trade: "0" }, cookie);
  assert.deepEqual(store.requests.map((r) => [r.charId, r.kind, r.arg]), [[150000, "Crate", "0"]]);
  assert.equal((await post("/characters/150000/crate", { trade: "3" }, cookie)).status, 400);
  assert.equal(store.requests.length, 1);
});

test("lootFilters_ShouldCreateCopyEquipAndDeleteFilters_WhenGivenEachForm", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000 },
    { ...CHARACTER, charId: 150001, name: "Stranger", accountId: 2000001 }];
  const first = await (await get("/lootfilters", cookie)).text();
  assert.match(first, /Basic<\/a> <span class="pill">Default<\/span>[^]*Keeps all gear/);
  assert.match(first, new RegExp(`<td>${CHARACTER.name}</td>`));
  assert.doesNotMatch(first, /Stranger/);

  assert.equal((await post("/lootfilters", { name: "Endgame", from: "0" }, cookie)).headers.get("location"),
    "/lootfilters/2");
  assert.equal((await post("/lootfilters", { name: "endgame", from: "0" }, cookie)).status, 400);
  await post("/lootfilters/2", { do: "items", add: "909", as: "1" }, cookie);
  await post("/lootfilters/2", { do: "items", "does-909": "2", "keep-909": "25" }, cookie);
  await post("/lootfilters", { name: "Spare", from: "2" }, cookie);
  assert.deepEqual(store.filters.map((filter) => [filter.name, filter.settings]), [["Basic", ""],
    ["Endgame", "LootItemId:0:909,LootItemDo:0:102"], ["Spare", "LootItemId:0:909,LootItemDo:0:102"]]);

  // A character of another account keeps its filter.
  const used = await post("/lootfilters/use", { "filter-150000": "2", "filter-150001": "2", back: "150000" }, cookie);
  assert.equal(used.headers.get("location"), "/characters/150000#lootfilter");
  assert.deepEqual([...store.filterUses], [[150000, 2]]);
  assert.match(await (await get("/characters/150000", cookie)).text(),
    /<option value="2" selected>Endgame<\/option>[^]*Use this filter/);

  const asked = await (await post("/lootfilters/2", { do: "delete" }, cookie)).text();
  assert.match(asked, new RegExp(`${CHARACTER.name} will use Basic, your default filter, instead`));
  assert.equal(store.filters.length, 3);
  await post("/lootfilters/2", { do: "delete", confirm: "1" }, cookie);
  assert.deepEqual([store.filters.length, store.filterUses.size], [2, 0]);
  assert.equal((await post("/lootfilters/1", { do: "delete", confirm: "1" }, cookie)).status, 400);
  await post("/lootfilters/3", { do: "default" }, cookie);
  assert.deepEqual(store.filters.filter((filter) => filter.isDefault).map((filter) => filter.id), [3]);
});

test("lootFilter_ShouldShowAndChangeOnlyItsAccountsFilter_WhenGivenItsPagesForms", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.filters = [
    { accountId: 2000000, id: 1, name: "Endgame", isDefault: true, settings: "LootKeepOpt:0:9,LootKeepMin:0:10" },
    { accountId: 2000001, id: 2, name: "Theirs", isDefault: true, settings: "" }];
  const shown = await (await get("/lootfilters/1", cookie)).text();
  assert.match(shown, /<td>Max HP %<\/td>\s*<td><input type="number" name="least-9" value="10"/);
  assert.match(shown, /value="9" disabled>Max HP % ✓<[^]*<b>Damage against a race<\/b>/);
  assert.match(shown, /<td>All monster materials<\/td>\s*<td><select name="does-1"/);
  assert.doesNotMatch(shown, /Jellopy<\/button>/);
  const found = await (await get("/lootfilters/1?item=jello&bonus=race+formless", cookie)).text();
  assert.match(found, /name="add" value="909">[^]*Jellopy<\/button>/);
  assert.match(found, /<b>Damage against a race<\/b>\s*<div><button class="pick" name="add" value="97">/);
  assert.match(await (await get("/lootfilters/1?item=zzz&bonus=zzz", cookie)).text(),
    /Nothing found\.[^]*No bonus has that name\./);
  // The page comes back to the same search, for adding another one.
  const added = await post("/lootfilters/1", { do: "keep", bonus: "max hp", add: "1" }, cookie);
  assert.equal(added.headers.get("location"), "/lootfilters/1?bonus=max+hp#keep");
  await post("/lootfilters/1", { do: "keep", remove: "9" }, cookie);
  await post("/lootfilters/1", { do: "name", name: " Main " }, cookie);
  assert.deepEqual([store.filters[0].name, store.filters[0].settings], ["Main", "LootKeepOpt:0:1"]);
  const refused = await post("/lootfilters/1", { do: "keep", "least-1": "-5" }, cookie);
  assert.equal(refused.status, 400);
  assert.match(await refused.text(), /Minimum values are whole numbers/);
  // A refused item leaves the search and what to add items as, and says why beside them.
  const unsold = await post("/lootfilters/1", { do: "items", add: "909", as: "7", item: "jello" }, cookie);
  assert.equal(unsold.status, 400);
  assert.match(await unsold.text(),
    /<p class="error">That change[^<]*<\/p>\s*<h3>Add items<\/h3>[^]*value="jello"[^]*Jellopy<\/button>/);
  const sold = await post("/lootfilters/1", { do: "items", item: "jello", as: "2" }, cookie);
  assert.equal(sold.headers.get("location"), "/lootfilters/1?item=jello&as=2#items");
  assert.match(await (await get("/lootfilters/1?item=jello&as=2", cookie)).text(),
    /<select name="as"[^>]*>(<option value="\d">[^<]*<\/option>){2}<option value="2" selected>/);
  const forms: Record<string, string>[] = [{ do: "name", name: "Mine" }, { do: "delete", confirm: "1" },
    { do: "keep", remove: "9" }];
  for (const form of forms) {
    assert.equal((await post("/lootfilters/2", form, cookie)).status, 404);
  }
  assert.equal((await get("/lootfilters/2", cookie)).status, 404);
  assert.equal(store.filters[1].name, "Theirs");
});

test("lootFilters_ShouldRefuseAnother_WhenTheAccountHasTen", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  for (let i = 1; i < 10; i++) await post("/lootfilters", { name: `Filter ${i}`, from: "0" }, cookie);
  assert.equal(store.filters.length, 10);
  assert.match(await (await get("/lootfilters", cookie)).text(), /You have 10 filters, the most an account can have/);
  assert.equal((await post("/lootfilters", { name: "Eleventh", from: "0" }, cookie)).status, 400);
  assert.equal(store.filters.length, 10);
});

test("yourPage_ShouldQueueAKeystoneAndRunes_WhenTheCharacterHasItsPage", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000, classId: 4280, online: false }];
  const path = `/your-page/${CHARACTER.charId}`;
  // Before Your Name Here, nothing shows that there is a page.
  assert.equal((await get("/your-page", cookie)).headers.get("location"), "/ascendancy");
  assert.doesNotMatch(await (await get("/ascendancy", cookie)).text(), /href="\/your-page"/);
  assert.equal((await post(`${path}/key`, { key: "2" }, cookie)).status, 404);
  store.accountNumberVars.set(2000000, new Map([["#Features", [512]], ["#HallFav", [1 << 2]]]));
  assert.match(await (await get("/ascendancy", cookie)).text(), /href="\/your-page"/);
  assert.match(await (await get("/your-page", cookie)).text(), /This page isn't open yet/);
  store.quests.set(CHARACTER.charId, [{ questId: 90622, state: 2, counts: [] }]);
  store.numbers.set(CHARACTER.charId, new Map([["PageKey", 1], ["PageRunes", 1]]));
  const shown = await (await get("/your-page", cookie)).text();
  assert.match(shown, /class="held"><strong>Servants&#39; Day Out<\/strong>/);
  assert.match(shown, /Runes \(1 of 2\)/);
  assert.match(shown, /aria-label="Write The Anvil"/);
  assert.match(shown, /Opens with Odin's feat in the Proving Hall/);
  // A Dragon Knight's keystones are 1 and 2, The Anvil's god has given it, and Word Gets Around's hasn't.
  assert.equal((await post(`${path}/key`, { key: "2" }, cookie)).headers.get("location"), `/your-page#c${CHARACTER.charId}`);
  assert.equal((await post(`${path}/key`, { key: "3" }, cookie)).status, 400);
  assert.equal((await post(`${path}/rune`, { rune: "4", take: "1" }, cookie)).status, 400);
  assert.equal((await post(`${path}/rune`, { rune: "5", take: "1" }, cookie)).status, 302);
  // With the two runes there's room for, a third has to wait until one is rubbed out.
  assert.equal((await post(`${path}/rune`, { rune: "1", take: "1" }, cookie)).status, 400);
  assert.equal((await post(`${path}/rune`, { rune: "0", take: "0" }, cookie)).status, 302);
  assert.equal((await post(`${path}/rune`, { rune: "1", take: "1" }, cookie)).status, 302);
  assert.deepEqual(store.requests.map((r) => [r.charId, r.kind, r.arg]), [["PageKey", "2"], ["PageRune", "5,1"],
    ["PageRune", "0,0"], ["PageRune", "1,1"]].map((r) => [CHARACTER.charId, ...r]));
  assert.match(await (await get("/your-page", cookie)).text(), /class="held"><strong>The Long End<\/strong>/);
  assert.equal((await post(`${path}/cancel`, { request: String(store.requests[3].id) }, cookie)).status, 302);
  assert.equal(store.requests.length, 3);
  // There are twelve runes, and the game is already applying an online character's changes.
  assert.equal((await post(`${path}/rune`, { rune: "12", take: "1" }, cookie)).status, 400);
  store.characters[0].online = true;
  assert.equal((await post(`${path}/cancel`, { request: String(store.requests[2].id) }, cookie)).status, 400);
  assert.equal(store.requests.length, 3);
});

test("yourPage_ShouldRefuseAChange_WhenTheCharacterHasNoPageOrIsSomebodyElses", async () => {
  const { post, signIn, store } = setup();
  const cookie = await signIn();
  // A third class, and another account's fourth class.
  store.characters = [{ ...CHARACTER, accountId: 2000000, classId: 4054 },
    { ...CHARACTER, charId: 777, accountId: 2000001, classId: 4280 }];
  store.accountNumberVars.set(2000000, new Map([["#Features", [512]]]));
  for (const { charId } of store.characters) {
    store.quests.set(charId, [{ questId: 90622, state: 2, counts: [] }]);
    assert.equal((await post(`/your-page/${charId}/key`, { key: "1" }, cookie)).status, 404);
    assert.equal((await post(`/your-page/${charId}/rune`, { rune: "0", take: "1" }, cookie)).status, 404);
  }
  assert.equal(store.requests.length, 0);
});

test("atlas_ShouldQueueSeveralNodesOfABranch_WhenThePointsAllowThem", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();
  store.characters = [{ ...CHARACTER, accountId: 2000000, online: false }];
  store.accountNumberVars.set(2000000, new Map([["#WayOpen", [1]], ["#WayBest", [4]]]));
  assert.match(await (await get("/atlas", cookie)).text(), /<strong>2 of 2<\/strong> left to spend/);
  for (const node of ["0", "1"]) {
    assert.equal((await post("/atlas/change", { node, kind: "AtlasTake" }, cookie)).headers.get("location"), "/atlas");
  }
  // Both points are spent, there are no Marks to give a node back, and the tree has 30 nodes.
  for (const [node, kind] of [["2", "AtlasTake"], ["1", "AtlasDrop"], ["30", "AtlasTake"]]) {
    assert.equal((await post("/atlas/change", { node, kind }, cookie)).status, 400);
  }
  assert.deepEqual(store.requests.map((r) => [r.accountId, r.charId, r.kind, r.arg]),
    [[2000000, 0, "AtlasTake", "0"], [2000000, 0, "AtlasTake", "1"]]);
  assert.match(await (await get("/atlas", cookie)).text(), /<strong>0 of 2<\/strong> left to spend/);
  assert.equal((await post("/atlas/cancel", { request: String(store.requests[1].id) }, cookie)).status, 302);
  assert.deepEqual(store.requests.map((r) => r.arg), ["0"]);
});

test("atlas_ShouldOfferNoNodes_WhenTheAccountHasNoWaystonesYet", async () => {
  const { get, signIn } = setup();
  const body = await (await get("/atlas", await signIn())).text();
  assert.match(body, /The tree opens with your first Waystones/);
  assert.doesNotMatch(body, /action="\/atlas\/change"/);
});
