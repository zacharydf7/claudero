import { serve } from "@hono/node-server";
import { setTimeout as sleep } from "node:timers/promises";
import { loadAdventures } from "./adventures.ts";
import { loadGuides } from "./guides.ts";
import { createApp } from "./app.ts";
import { directoryListing } from "./downloads.ts";
import { loadDatabase } from "./database.ts";
import { loadHunt } from "./hunt.ts";
import { loadItemUses } from "./items.ts";
import { dbConfigFromEnv, MariaDbStore } from "./mariadb.ts";
import { loadActs } from "./acts.ts";
import { loadEvents } from "./events.ts";
import { loadObtainable } from "./obtainable.ts";
import { loadBonuses } from "./bonuses.ts";
import { loadBuildGuides } from "./buildGuides.ts";
import { loadCrafting } from "./crafting.ts";
import { loadGarden } from "./garden.ts";
import { loadHall } from "./hall.ts";
import { loadRifts } from "./rifts.ts";
import { loadRoot } from "./root.ts";
import { loadJournal } from "./journal.ts";
import { loadLooks } from "./looks.ts";
import { loadAtlas } from "./atlas.ts";
import { loadYourPage } from "./yourPage.ts";
import { loadRelics } from "./relics.ts";
import { loadUniques } from "./uniques.ts";
import { loadRuns } from "./calc/runs.ts";
import { loadParagon } from "./paragon.ts";
import { tcpProbe } from "./probe.ts";
import { loadSkills } from "./skills.ts";
import { saveSortRows } from "./sorting.ts";
import { updatesReader } from "./updates.ts";
import { loadWiki } from "./wiki.ts";

const secret = process.env.PORTAL_SECRET ?? "";
if (secret.length < 32) throw new Error("Set PORTAL_SECRET to a random string of at least 32 characters.");

const store = new MariaDbStore(dbConfigFromEnv(process.env));

// The database may still be starting when the stack comes up.
for (let attempt = 1; ; attempt++) {
  try {
    await store.migrate();
    break;
  } catch (error) {
    if (attempt === 30) throw error;
    console.log(`Waiting for the database (${(error as Error).message})`);
    await sleep(2000);
  }
}

const database = loadDatabase(), garden = loadGarden(), journal = loadJournal();
const uniques = loadUniques(), obtainable = loadObtainable(), crafting = loadCrafting(), builds = loadBuildGuides();
const app = createApp({
  store,
  probe: tcpProbe(process.env),
  listDownloads: directoryListing(process.env.DOWNLOADS_DIR ?? "/downloads"),
  readUpdates: updatesReader(process.env.UPDATES_DIR ?? "/updates"),
  hunt: loadHunt(),
  database,
  itemUses: loadItemUses(),
  adventures: loadAdventures(),
  paragon: loadParagon(),
  journal,
  garden,
  root: loadRoot(),
  hall: loadHall(),
  rifts: loadRifts(),
  acts: loadActs(),
  events: loadEvents(),
  obtainable,
  crafting,
  bonuses: loadBonuses(),
  skills: loadSkills(),
  looks: loadLooks(),
  relics: loadRelics(),
  atlas: loadAtlas(),
  yourPage: loadYourPage(),
  uniques,
  runs: loadRuns(),
  guides: loadGuides(),
  wiki: loadWiki(garden, database, journal.bestiary, uniques, obtainable),
  builds,
  serverName: process.env.SERVER_NAME || "EvermoreRO",
  secret,
  publicOrigin: process.env.PUBLIC_ORIGIN || undefined,
});

// A rule can find other items than it did before this version.
for (const accountId of await store.sortingAccounts()) {
  await saveSortRows(store, crafting, database, builds, accountId);
}

const port = Number(process.env.PORT ?? 3000);
serve({ fetch: app.fetch, port }, () => console.log(`Portal listening on port ${port}`));
