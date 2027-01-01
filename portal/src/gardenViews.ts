import { html, raw } from "hono/html";
import type { Database } from "./database.ts";
import { itemIcon, itemLink } from "./databaseViews.ts";
import {
  barrowFull, bellReady, bookTiers, compostLots, crossChance, gardenLevel, giantTimes, growHours, grownBy, hasShow,
  likesMet, nextPlot, nextRound, parentsOf, perfectHarvest, plantTier, potTaken, restHours, RESTS, showOn, type Barrow,
  type EastHouse, type GardenData, type GardenGate, type GardenPlant, type GardenRecord, type OwnHat, type PlantRecord,
  type Plot, type ShowBench, type Showpiece, type SlateLine,
} from "./garden.ts";
import { meter } from "./journalViews.ts";
import { GARDEN_CHEST } from "./lockers.ts";
import type { AccountCharacter, WebRequest } from "./store.ts";
import { count, requestLog } from "./views.ts";

/** The Almanac's pages. */
export const ALMANAC_PAGES = ["plants", "garden", "tree", "bench", "friends", "hats", "need"] as const;
export type AlmanacPage = (typeof ALMANAC_PAGES)[number];

/** What the visiting page shows: the account's own door, pot and slate, the gardens it may visit and the one picked. */
export interface VisitView {
  own: GardenGate | null;
  slate: SlateLine[];
  open: GardenGate[];
  garden: { gate: GardenGate; plots: Plot[]; east: EastHouse; bench: ShowBench; slate: SlateLine[] } | null;
}

/** What the Almanac tab shows. */
export interface AlmanacView {
  page: AlmanacPage;
  data: GardenData;
  record: GardenRecord;
  /** The account's compost in points (#Compost), and the harvests it has given for the next plot (#GardenGiven). */
  points: number[];
  given: number;
  /** The misses of each cross, by plant (#CrossTries). */
  misses: number[];
  /** The percent chance that the next perfect harvest from Mastery I on is a giant. */
  giantChance: number;
  /** Fennel's Wheelbarrow, and about how many of each material, by item ID, it has picked that isn't in the chest yet. */
  barrow: Barrow;
  picked: Map<number, number>;
  east: EastHouse;
  bench: ShowBench;
  /** The plants it has seen in a friend's garden. */
  seen: Set<number>;
  /** Whether the visiting page shows in the tabs, and what's on it when it's open. */
  visitsKnown: boolean;
  visit: VisitView | null;
  /** The account's gathering hats. Their page shows in the tabs once it has had one. */
  hats: OwnHat[];
  characters: AccountCharacter[];
  /** The changes sent to the game, newest first. */
  requests: WebRequest[];
  error: string | null;
  /** On Plants, the plant whose page shows; on "I need this", the material's item ID. */
  plant: number | null;
  item: number | null;
  /** The Unix time. */
  now: number;
}

const STYLE = `
  .plots { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: .6rem; margin: 0 0 1rem; }
  .plots.east { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .plot { display: flex; flex-direction: column; gap: .4rem; padding: .6rem; border: 1px solid var(--line);
    border-radius: 10px; background: var(--card); font-size: .85rem; min-width: 0; }
  .plot.ripe { border-color: var(--gold); box-shadow: inset 0 0 0 1px var(--gold); }
  .plot.weeds { border-style: dashed; background: none; color: var(--muted); }
  .plot h3 { margin: 0; font-size: 1rem; }
  .plot form { display: grid; gap: .35rem; margin: 0; }
  .plot button, .plot select { width: 100%; margin: 0; font-size: .85rem; }
  .plot ul, .plant-likes { list-style: none; margin: 0; padding: 0; }
  .met { color: #2f7d3b; }
  @media (prefers-color-scheme: dark) { .met { color: #7fd08c; } }
  .plot-buttons { display: grid; gap: .35rem; }
  .crosses { display: grid; gap: .6rem; list-style: none; margin: 0 0 1rem; padding: 0; }
  .crosses > li { display: flex; flex-wrap: wrap; align-items: center; gap: .5rem 1rem; padding: .6rem;
    border: 1px solid var(--line); border-radius: 10px; }
  .crosses .bestiary { display: flex; align-items: center; gap: .5rem; margin: 0; }
  .crosses .bestiary > li { width: 7rem; }
  .crosses .bestiary > .sign { width: auto; font-size: 1.3rem; }
  .crosses p { flex: 1 1 14rem; margin: 0; }
  .lots { display: flex; flex-wrap: wrap; gap: .25rem 1.25rem; list-style: none; margin: 0; padding: 0; }
  @media (max-width: 800px) { .plots { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
`;

const almanacHref = (page: AlmanacPage, more: Record<string, number> = {}) =>
  `/journal?${new URLSearchParams({ tab: "almanac", view: page,
    ...Object.fromEntries(Object.entries(more).map(([key, value]) => [key, String(value)])) })}`;

const plantLink = (plant: GardenPlant) => html`<a href="${almanacHref("plants", { plant: plant.id })}#plant">${
  plant.name}</a>`;

const recordOf = (view: AlmanacView, plant: number) => view.record.plants.find((one) => one.plant === plant);

const levelOf = (view: AlmanacView) => gardenLevel(view.characters.map((ch) => ch.baseLevel));

/** A time to wait, as "3 hours 20 minutes", or "2 days 5 hours" from two days on. */
function waitText(seconds: number) {
  const minutes = Math.ceil(seconds / 60);
  const part = (n: number, unit: string) => (n ? `${n} ${unit}${n === 1 ? "" : "s"}` : "");
  return (minutes >= 48 * 60 ? [part(Math.floor(minutes / 1440), "day"), part(Math.floor(minutes % 1440 / 60), "hour")]
    : [part(Math.floor(minutes / 60), "hour"), part(minutes % 60, "minute")]).filter(Boolean).join(" ");
}

/** What a plant's harvest can be, each with how many a perfect one gives the account. */
function harvestList(view: AlmanacView, plant: GardenPlant, database: Database) {
  const more = view.data.rules.tierMore[plantTier(view.data, recordOf(view, plant.id))] ?? 0;
  return html`<ul>${plant.harvest.map(([id, amount]) => {
    const item = database.item.get(id);
    return html`<li>about ${perfectHarvest(view.data, view.bench, amount, levelOf(view), more).toFixed(1).replace(/\.0$/, "")} ${
      item ? itemLink(item) : `item ${id}`}</li>`;
  })}</ul>`;
}

/** A plant's three likes: each one the account knows, or what it has tried so far. */
function likesList(data: GardenData, plant: GardenPlant, record: PlantRecord | undefined) {
  const [neighbor, compost, rest] = plant.likes;
  const tried = (mask: number, names: [number, string][]) => {
    const no = names.filter(([bit]) => mask >> bit & 1).map(([, name]) => name);
    return html`<span class="muted">not known yet${no.length ? `. Not ${no.join(", ")}` : ""}</span>`;
  };
  const known = (bit: number, text: string) => ((record?.known ?? 0) & bit ? html`<strong class="met">${text}</strong>` : null);
  return html`<ul class="plant-likes">
    <li>Neighbor: ${known(1, data.trades[neighbor - 1])
      ?? tried(record?.notBeside ?? 0, data.trades.map((name, t) => [t + 1, name]))}</li>
    <li>Compost: ${known(2, data.composts[compost - 1])
      ?? tried(record?.notCompost ?? 0, data.composts.map((name, k) => [k + 1, name]))}</li>
    <li>Picking: ${known(4, RESTS.find(({ hours }) => hours === rest)!.label)
      ?? tried(record?.notRest ?? 0, RESTS.map(({ hours, label }) => [hours / 12, label]))}</li>
  </ul>`;
}

/** Where a plant the account hasn't found comes from, with its clue. */
function unfoundText(plant: GardenPlant) {
  return plant.clue ? html`<p>It grows wild. Map: <strong>${plant.from}</strong>. Fennel's note says:</p>
    <p><em>"${plant.clue}"</em></p>`
    : html`<p>It comes from two other plants, side by side in your garden (see the <a href="${almanacHref("tree")}">family
      tree</a>). Fennel's note says:</p><p><em>"${plant.hint}"</em></p>`;
}

/** A giant's weight, which the game keeps in tenths of a pound. */
const pounds = (size: number) => `${(size / 10).toFixed(1)} pounds`;

/** A plant's biggest giants: the account's and the server's, or what it takes to grow one. */
function giantText(view: AlmanacView, plant: GardenPlant, tier: number) {
  const { tierNames } = view.data.rules;
  const times = giantTimes(view.data, view.bench);
  const giant = view.record.giants.find((one) => one.plant === plant.id);
  return html`<h3>Giants</h3>
    ${giant ? html`<p>${giant.mine ? `Your biggest weighs ${pounds(giant.mine)}. ` : ""}${giant.mine === giant.best
      ? "It's the server's biggest." : `The server's biggest weighs ${pounds(giant.best)}, by ${giant.by ?? "somebody"}.`}</p>`
      : ""}
    <p class="muted">${tier < 3 ? `From ${tierNames[3]} on, a perfect harvest can be a giant, with ${times} times as much.`
      : view.giantChance === 100 ? `Your next perfect harvest is sure to be a giant, with ${times} times as much.`
      : `Chance of a giant, with ${times} times as much, from your next perfect harvest: ${view.giantChance}%.`}</p>`;
}

/** The page of the plant picked: its harvest, its likes, its line and its next tier. */
function plantPage(view: AlmanacView, plant: GardenPlant, database: Database) {
  const { rules, trades } = view.data;
  const record = recordOf(view, plant.id);
  if (!record) {
    return html`<section class="card" id="plant">
      <h2>${view.seen.has(plant.id) ? `${plant.name}, not found yet` : "Not found yet"}</h2>
      <p>${trades[plant.trade - 1]}</p>${unfoundText(plant)}</section>`;
  }
  const parents = parentsOf(view.data, plant);
  const tier = plantTier(view.data, record);
  const needed = rules.tierPerfect[tier + 1] ?? null;
  const perks = [rules.tierMore[tier] ? `${rules.tierMore[tier]}% more of its materials` : "",
    rules.tierSave[tier] ? `each one you craft with has a ${rules.tierSave[tier]}% chance to be saved` : ""].filter(Boolean);
  return html`<section class="card" id="plant">
    <h2>${plant.name}</h2>
    <p><strong>${tier ? rules.tierNames[tier] : "Not harvested yet"}</strong> · ${trades[plant.trade - 1]}, from ${
      parents ? html`${plantLink(parents[0])} and ${plantLink(parents[1])}` : plant.from}</p>
    <p><em>"${plant.line}"</em></p>
    <h3>A perfect harvest</h3>
    <p class="muted" style="margin-bottom: .25rem">One of these, at level ${levelOf(view)}:</p>
    ${harvestList(view, plant, database)}
    <h3>What it likes</h3>
    ${likesList(view.data, plant, record)}
    <h3>Progress</h3>
    <p>${count(record.harvests)} ${record.harvests === 1 ? "harvest" : "harvests"}, ${
      count(record.perfect)} perfect.${perks.length ? ` It gives ${perks.join(", and ")}.` : ""}</p>
    ${tier === 1 ? html`<p class="muted">Work out all three likes to study it.</p>`
      : needed ? html`${meter(record.perfect, needed, `${record.perfect} of ${needed} perfect harvests`)}
        <p class="muted">${record.perfect} of ${needed} perfect harvests for ${rules.tierNames[tier + 1]}.</p>` : ""}
    ${giantText(view, plant, tier)}
  </section>`;
}

/** A plant with a ring for its tier, in a list of them. */
function plantRing(view: AlmanacView, plant: GardenPlant, database: Database) {
  const { tierNames } = view.data.rules;
  const mine = recordOf(view, plant.id);
  const tier = plantTier(view.data, mine);
  const item = database.item.get(plant.harvest[0][0]);
  const seen = mine || view.seen.has(plant.id);
  return html`<li><a href="${almanacHref("plants", { plant: plant.id })}#plant"${seen ? "" : raw(' class="unseen"')}>
    <span class="ring" style="--p: ${Math.round(tier * 100 / (tierNames.length - 1))}; --ring: var(--gold)"><span>${
      item ? itemIcon(item) : ""}</span></span>
    <span class="name">${seen ? plant.name : "?"}</span>
    <span class="tier">${tier ? tierNames[tier] : mine ? "Not harvested yet" : plant.clue ? plant.from : "A cross"}</span>
  </a></li>`;
}

/** Every plant, in its trade. */
function plantsPage(view: AlmanacView, database: Database) {
  const { data, record } = view;
  const top = data.rules.tierNames.length - 1;
  const picked = data.plants.find((plant) => plant.id === view.plant);
  return html`${picked ? plantPage(view, picked, database) : ""}
    <section class="card">
      <h2>Plants</h2>
      <p>${record.plants.length} of ${data.plants.length} plants found, and ${bookTiers(data, record.plants)} of ${
        data.plants.length * top} tiers.</p>
      <p class="muted">A plant is Discovered once you harvest it and Studied once you know its three likes. Perfect
        harvests do the rest. From Studied on, you get more of its materials from the garden, rich spots and materials
        crates, and from Mastery I on, crafting doesn't always use them up. <a href="/guide/garden">The garden guide</a>
        has the numbers.</p>
      <p class="muted">The plants with a map's name grow wild there. Pick one for a clue about where.</p>
      ${data.trades.map((trade, t) => html`<h3>${trade}</h3>
        <ul class="bestiary">${data.plants.filter((plant) => plant.trade === t + 1).map((plant) =>
          plantRing(view, plant, database))}</ul>`)}
    </section>`;
}

/** What stands between the account and a cross it hasn't found. */
function crossText(view: AlmanacView, cross: GardenPlant, parents: [GardenPlant, GardenPlant]) {
  const { data, record, misses } = view;
  const found = parents.filter((plant) => recordOf(view, plant.id));
  if (found.length < 2) return `Find ${found.length ? "its other parent" : "both of its parents"} first.`;
  const left = parents.filter((plant) => recordOf(view, plant.id)!.known !== 7);
  if (left.length) return `Study ${left.map((plant) => plant.name).join(" and ")} first.`;
  return html`<strong class="met">Ready.</strong> The next try has a ${
    crossChance(data, record.plants, misses[cross.id] ?? 0)}% chance.`;
}

/** The family tree: every cross with its parents. */
function treePage(view: AlmanacView, database: Database) {
  const { data } = view;
  return html`<section class="card">
    <h2>Family tree</h2>
    <p>Some plants only come up between two others. Study both parents, plant them side by side and give each one a neighbor
      it likes. Every time you grow the two together, the first one you pick gives you a try. Your first cross always works.
      After that, a try has a ${data.rules.crossFirst}% chance, and each miss adds ${data.rules.crossMore}% to the next try
      at the same cross.</p>
    ${data.trades.map((trade, t) => html`<h3>${trade}</h3>
      <ul class="crosses">${data.plants.filter((plant) => plant.trade === t + 1).map((plant) => {
        const parents = parentsOf(data, plant);
        return parents ? html`<li><ul class="bestiary">${plantRing(view, parents[0], database)}<li class="sign">+</li>${
          plantRing(view, parents[1], database)}<li class="sign">=</li>${plantRing(view, plant, database)}</ul>
          <p>${recordOf(view, plant.id) ? html`<strong class="met">Found.</strong>`
            : html`<em>"${plant.hint}"</em><br>${crossText(view, plant, parents)}`}</p></li>` : "";
      })}</ul>`)}
  </section>`;
}

/** The show bench: the six showpieces, what each does and what it takes. */
function benchPage(view: AlmanacView) {
  const { data, record, bench, now } = view;
  const { showHours, tierNames } = data.rules;
  const top = tierNames.length - 1;
  const state = ({ id, trades }: Showpiece) => {
    if (hasShow(bench, id)) return html`<strong class="met">On the show bench.</strong>`;
    const growing = record.plots.find((plot) => showOn(data, plot)?.id === id);
    if (growing) {
      return growing.ripe > now ? `Growing. Ready in ${waitText(growing.ripe - now)}.`
        : html`<strong class="met">Ready.</strong> Carry it to its stand in the game.`;
    }
    const best = trades.map((trade) => Math.max(0, ...record.plants
      .filter((plant) => data.plants[plant.plant - 1].trade === trade).map((plant) => plantTier(data, plant))));
    return best.every((tier) => tier === top) ? html`<strong class="met">You can breed it.</strong>`
      : `Your best so far: ${trades.map((trade, k) => `${data.trades[trade - 1]}, ${
        best[k] ? tierNames[best[k]] : "none yet"}`).join("; ")}.`;
  };
  return html`<section class="card">
    <h2>Show bench</h2>
    <p>${data.shows.filter(({ id }) => hasShow(bench, id)).length} of ${data.shows.length} showpieces. Each one comes from two
      plants at ${tierNames[top]}, one from each of its trades. In the game, click a bare plot next to another
      bare one to breed it. It always works, and takes both plots for ${showHours / 24} days. Then carry it to its stand: it
      helps the whole garden for good, and you get a costume.</p>
    ${data.shows.map((show) => html`<h3>${show.name}</h3>
      <p class="muted">${show.trades.map((trade) => data.trades[trade - 1]).join(" and ")}</p>
      <p>${show.aura}</p>${hasShow(bench, show.id) ? html`<p><em>"${show.line}"</em></p>` : ""}
      <p>${state(show)}</p>`)}
  </section>`;
}

/** A form of the garden page with its hidden fields. */
const form = (fields: Record<string, string | number>, body: unknown) =>
  html`<form method="post" action="/journal/garden">${Object.entries(fields).map(([name, value]) =>
    html`<input type="hidden" name="${name}" value="${value}">`)}${body}</form>`;

/** What the Wheelbarrow does on a plot, with a button to change it. */
function tendForm(view: AlmanacView, plot: Plot, plant: GardenPlant, database: Database) {
  const name = (id: number) => database.item.get(id)?.name ?? `item ${id}`;
  if (plot.tended) {
    return html`<span>The Wheelbarrow picks ${name(plant.harvest[plot.tended - 1][0])}.</span>
      ${form({ do: "tend", plot: plot.plot, which: 0 }, html`<button type="submit" class="link">Take it back</button>`)}`;
  }
  if (!view.barrow.plots || plantTier(view.data, recordOf(view, plant.id)) < 4) return "";
  return plant.harvest.map(([id], k) => form({ do: "tend", plot: plot.plot, which: k + 1 },
    html`<button type="submit" class="link">Let the Wheelbarrow pick ${name(id)}</button>`));
}

/** The Wheelbarrow's Coal, its plots and what it has picked. */
function barrowText(view: AlmanacView, database: Database) {
  const { data, record, barrow, picked, now } = view;
  const { barrowEvery, barrowPlants, barrowTank, tierNames } = data.rules;
  if (!barrow.plots) {
    const ready = record.plants.filter((plant) => plantTier(data, plant) >= 4).length;
    return html`<p>Fennel fixes it up once ${barrowPlants} of your plants are at ${tierNames[4]}. You have ${ready}.</p>`;
  }
  const full = barrowFull(data, barrow);
  const tends = record.plots.filter((plot) => plot.tended && plot.plant).length;
  return html`<p>Coal: ${barrow.coal} of ${barrowTank}. It tends ${tends} of the ${
      barrow.plots} plots it has room for, and its next round is in ${waitText(nextRound(data, now))}.</p>
    ${picked.size ? html`<p>Waiting in the Wheelbarrow${full ? ", not counting giants" : ""}: about ${[...picked].map(([id, amount]) =>
      `${Math.round(amount)} ${database.item.get(id)?.name ?? `item ${id}`}`).join(", ")}. All of it
      goes into your Garden Chest the next time you log in or enter the garden.</p>` : ""}
    ${barrow.coal < barrowTank ? form({ do: "coal" }, html`<button type="submit" class="link">Fill the tank</button>`) : ""}
    <p class="muted">Every ${barrowEvery} hours it picks what's ripe on its plots and plants the same again. A harvest burns 1
      Coal, and planting takes compost. ${full ? "Once the tank is empty it takes its Coal from the Garden Chest. "
        + "It can grow giants, too." : "Its harvests don't count in your Almanac."}</p>`;
}

/** One plot: what grows there and what it can do now. */
function plotCard(view: AlmanacView, n: number, lots: number[], short: number, database: Database) {
  const { data, record, east, bench, now } = view;
  const { plotLoam, loamMore, plotDeep, deepTimes, plotWest } = data.rules;
  const plot = record.plots.find((one) => one.plot === n);
  const lodger = east.lodgers.get(n);
  const about = [n === plotLoam ? `Loam: ${loamMore}% more.` : "",
    n === plotDeep ? `Deep: giants are ${deepTimes} times as likely.` : "", lodger ? `${lodger} lives here.` : ""]
    .filter(Boolean).join(" ");
  const note = about ? html`<span class="muted">${about}</span>` : "";
  if (!plot) {
    return html`<div class="plot weeds"><h3>${n < plotWest ? "Overgrown" : "Not cleared"}</h3>${note}<span>Clear it in the ${
      n < plotWest ? "greenhouse" : "east house"}.</span></div>`;
  }
  if (!plot.plant) {
    return html`<div class="plot"><h3>Bare soil</h3>${note}
      ${form({ do: "plant", plot: plot.plot }, html`<select name="plant" aria-label="Plant">${data.trades.map((trade, t) => {
        const mine = record.plants.map((one) => data.plants[one.plant - 1]).filter((plant) => plant.trade === t + 1);
        return mine.length ? html`<optgroup label="${trade}">${mine.map((plant) => html`<option value="${plant.id}"${
          plant.id === plot.lastPlant ? raw(" selected") : ""}>${plant.name}</option>`)}</optgroup>` : "";
      })}</select>
      <select name="compost" aria-label="Compost"><option value="0">No compost</option>${data.composts.map((name, k) => html`<option
        value="${k + 1}"${k + 1 === plot.lastCompost && lots[k + 1] ? raw(" selected") : ""}${lots[k + 1] ? ""
          : raw(" disabled")}>${name[0].toUpperCase()}${name.slice(1)} (${lots[k + 1]})</option>`)}</select>
      <button type="submit">Plant</button>`)}</div>`;
  }
  const show = showOn(data, plot);
  if (show) {
    return html`<div class="plot${plot.ripe <= now ? " ripe" : ""}"><h3><a href="${almanacHref("bench")}">${show.name}</a></h3>${
      note}<span>${plot.ripe <= now ? "Ready for the show bench. Carry it there in the game."
      : `Ready in ${waitText(plot.ripe - now)}. It takes two plots.`}</span></div>`;
  }
  const plant = data.plants[plot.plant - 1];
  const known = recordOf(view, plant.id)?.known ?? 0;
  const met = likesMet(data, plot);
  const ripe = plot.ripe <= now;
  const rest = RESTS.find(({ hours }) => hours === plant.likes[2])!;
  // Only the likes the account knows are given away.
  const like = (bit: number, name: string, wants: string) => html`<li>${name}: ${known & bit
    ? met & bit ? html`<span class="met">happy</span>` : `wants ${wants}` : html`<span class="muted">?</span>`}</li>`;
  return html`<div class="plot${ripe ? " ripe" : ""}">
    <h3>${plantLink(plant)}</h3>${note}
    <span>${ripe ? html`<strong>Ripe</strong>` : `Ripe in ${waitText(plot.ripe - now)}`}${plot.water ? "" : ", dry"}</span>
    <ul>${like(1, "Neighbor", data.trades[plant.likes[0] - 1])}${like(2, "Compost", data.composts[plant.likes[1] - 1])}${
      like(4, "Picking", rest.label)}</ul>
    ${ripe ? html`<div class="plot-buttons">${plant.harvest.map(([id], which) => form({ do: "pick", plot: plot.plot, which },
        html`<button type="submit">Pick ${database.item.get(id)?.name ?? `item ${id}`}</button>`))}${
      short ? form({ do: "pick", plot: plot.plot, which: -1 },
        html`<button type="submit" class="link">Pick for the greenhouse</button>`) : ""}${
      plot.rest ? "" : RESTS.slice(1).filter(({ hours }) => !(known & 4) || hours === rest.hours).map(({ hours }) =>
        form({ do: "rest", plot: plot.plot, hours }, html`<button type="submit" class="link">Let it rest ${
          hours === 24 ? "a day" : "half a day"}${hasShow(bench, 1) ? ` (${restHours(bench, hours)} hours)` : ""}</button>`))}</div>`
      : bellReady(bench, now) ? form({ do: "ring", plot: plot.plot },
        html`<button type="submit" class="link">Ring the Bell Tulip</button>`) : ""}
    ${tendForm(view, plot, plant, database)}
  </div>`;
}

/** A change sent to the game, as "Plant Twinwort". */
function requestText(data: GardenData, database: Database, request: WebRequest) {
  const [what, plot, ...more] = request.arg.split(",");
  const where = `plot ${Number(plot) + 1}`;
  if (what === "water") return "Water every plot";
  if (what === "pot") return `Plant ${data.plants[Number(more[0]) - 1]?.name} in a friend's guest pot`;
  if (what === "empty") return "Empty your guest pot";
  if (what === "door") return `Set who may visit: ${data.rules.doors[Number(plot)]?.toLowerCase()}`;
  if (what === "coal") return "Fill the Wheelbarrow's tank";
  if (what === "track") return `Look for ${database.item.get(Number(more[0]))?.name}`;
  if (what === "ring") return `Ring the Bell Tulip for ${where}`;
  if (what === "tend") return more[0] === "0" ? `Take ${where} off the Wheelbarrow` : `Give ${where} to the Wheelbarrow`;
  if (what === "plant") return `Plant ${data.plants[Number(more[0]) - 1]?.name} in ${where}`;
  if (what === "rest") return `Let ${where} rest ${more[0] === "24" ? "a day" : "half a day"}`;
  return `Pick ${where}${more[0] === "-1" ? " for the greenhouse" : ""}`;
}

/** The changes sent to the game, and why the site refused the last one. */
function changes(view: AlmanacView, database: Database) {
  if (!view.error && !view.requests.length) return "";
  return html`<section class="card" id="requests">${view.error ? html`<p class="error">${view.error}</p>` : ""}${
    requestLog("Garden changes", view.requests, (request) => requestText(view.data, database, request),
      view.characters.some((ch) => ch.online), "Waiting for one of your characters to log in.", "/journal/garden/cancel")}
  </section>`;
}

/** A garden's plots as they lie in the greenhouse and the east house, each drawn by `card`. */
function plotGrids({ rules: { plotWest, plotX, plotY } }: GardenData, east: EastHouse, card: (plot: number) => unknown) {
  const order = [...plotX.keys()].sort((a, b) => plotY[b] - plotY[a] || plotX[a] - plotX[b]);
  return html`<div class="plots">${order.filter((n) => n < plotWest).map(card)}</div>
    ${east.open ? html`<h3>The east house</h3>
      <div class="plots east">${order.filter((n) => n >= plotWest).map(card)}</div>` : ""}`;
}

/** The plots, with a button for everything they can do. */
function gardenPage(view: AlmanacView, database: Database) {
  const { data, record, east, bench } = view;
  const { plotTiers, plotWest } = data.rules;
  const eastTiers = plotTiers * (plotWest - 3);
  const lots = compostLots(data, view.points);
  const next = nextPlot(data, record.plots.length, view.given, east);
  const dry = record.plots.some((plot) => plot.plant && !plot.water);
  const tiers = bookTiers(data, record.plants);
  return html`${changes(view, database)}
    <section class="card">
      <div class="row" style="justify-content: space-between"><h2>My garden</h2>
        ${dry ? form({ do: "water" }, html`<button type="submit">Water every plot</button>`) : ""}</div>
      ${plotGrids(data, east, (n) => plotCard(view, n, lots, next?.harvests ?? 0, database))}
      <p class="muted">Neighbors are up, down and sideways. ${hasShow(bench, 3) ? "With the Prism Rose, corners count too."
        : "Corners don't count."} Harvests go into your <a
        href="/storage?tab=${GARDEN_CHEST}">Garden Chest</a>, and ripe plants never go bad.</p>
      <p>${tiers >= data.rules.sprinklerTiers ? "Fennel's sprinkler waters every plot."
        : `Fennel's sprinkler runs once your Almanac has ${data.rules.sprinklerTiers} tiers. You have ${tiers}.`}</p>
      <h3>Fennel's Wheelbarrow</h3>
      ${barrowText(view, database)}
      <h3>Compost</h3>
      <ul class="lots">${data.composts.map((name, k) => html`<li>${name[0].toUpperCase()}${name.slice(1)}: ${
        count(lots[k + 1])} ${lots[k + 1] === 1 ? "lot" : "lots"}</li>`)}</ul>
      <p class="muted">Fennel makes it from what monsters drop, and swaps three lots of one kind for one of another.</p>
      ${next ? html`<h3>The next plot</h3>
        <ul><li>${next.tiers} tiers in your Almanac. You have ${tiers}.</li>
          <li>${next.harvests ? `${next.harvests} more ${next.harvests === 1 ? "harvest" : "harvests"} for the greenhouse.`
            : "The greenhouse has all the harvests it needs."}</li>
          <li>${count(next.zeny)} zeny.</li></ul>
        <p class="muted">Then clear a plot next to one of yours, in the garden.</p>` : east.open ? ""
        : html`<h3>The next plot</h3><p>Every plot in the greenhouse is clear. ${tiers < eastTiers
          ? `There's another house next door, but Fennel won't talk about it until you have ${eastTiers} tiers in your `
            + `Almanac. You have ${tiers}.`
          : "Something is moving behind its east door: see The Lodgers in your quest log."}</p>`}
    </section>`;
}

/** The last remarks on a garden's slate. */
const slateList = (data: GardenData, slate: SlateLine[]) => (slate.length
  ? html`<ul>${slate.map(({ guest, remark }) => html`<li>${guest}: ${data.rules.remarks[remark]}.</li>`)}</ul>`
  : html`<p class="muted">Nobody has written anything yet.</p>`);

/** What grows in a guest pot, or "" while it's empty. */
const potText = ({ data, now }: AlmanacView, gate: GardenGate) => (gate.ripe <= now ? ""
  : `${gate.guestId ? gate.guest : "Bryony"}'s ${data.plants[gate.plant - 1].name}, ripe in ${waitText(gate.ripe - now)}.`);

/** A friend's garden to look around in, with its guest pot. A plant the account doesn't know keeps its name to itself. */
function friendGarden(view: AlmanacView, { gate, plots, east, bench, slate }: NonNullable<VisitView["garden"]>,
  database: Database) {
  const { data, record, now } = view;
  const lots = compostLots(data, view.points);
  const card = (n: number) => {
    const plot = plots.find((one) => one.plot === n);
    if (!plot) return html`<div class="plot weeds"><h3>Not cleared</h3></div>`;
    if (!plot.plant) return html`<div class="plot"><h3>Bare soil</h3></div>`;
    const known = recordOf(view, plot.plant) || view.seen.has(plot.plant);
    const name = showOn(data, plot)?.name ?? (known ? data.plants[plot.plant - 1].name : "Something new to you");
    return html`<div class="plot${plot.ripe <= now ? " ripe" : ""}"><h3>${name}</h3><span>${plot.ripe <= now ? "Ripe"
      : `Ripe in ${waitText(plot.ripe - now)}`}${plot.water ? "" : ", dry"}</span></div>`;
  };
  const studied = record.plants.filter((plant) => plantTier(data, plant) >= 2).map(({ plant }) => data.plants[plant - 1]);
  const taken = potTaken(gate, now);
  const shows = data.shows.filter(({ id }) => hasShow(bench, id)).map(({ name }) => name);
  return html`<section class="card" id="friend">
    <h2>${gate.owner.name}'s garden</h2>
    <h3>The guest pot</h3>
    <p>${potText(view, gate) || "It's empty."}${taken || gate.ripe <= now ? ""
      : " Hers ripens at once if you plant something."}</p>
    ${taken ? "" : html`${form({ do: "pot", garden: gate.owner.id }, html`<select name="pick" aria-label="Plant">${
      studied.map((plant) => html`<optgroup label="${plant.name}, on ${data.composts[plant.likes[1] - 1]} compost">${
        plant.harvest.map(([id], which) => html`<option value="${plant.id}-${which}"${lots[plant.likes[1]] ? ""
          : raw(" disabled")}>${plant.name}: ${database.item.get(id)?.name ?? `item ${id}`}</option>`)}</optgroup>`)}</select>
      <button type="submit">Plant it</button>`)}
      <p class="muted">Only plants you've Studied. It takes one lot of the compost the plant likes, and your
        account can have one plant at a time in other people's gardens.</p>`}
    <h3>The plots</h3>
    ${plotGrids(data, east, card)}
    <p class="muted">In the game, click a plant that's new to you, and your Almanac shows its picture and name from then
      on. You can water the plots there, too.</p>
    ${shows.length ? html`<p>On the show bench: ${shows.join(", ")}.</p>` : ""}
    <h3>The slate</h3>
    ${slateList(data, slate)}
  </section>`;
}

/** Visiting: the account's own door, pot and slate, and the gardens it may visit. */
function friendsPage(view: AlmanacView, { own, slate, open, garden }: VisitView, database: Database) {
  const { data, now } = view;
  return html`${changes(view, database)}${garden ? friendGarden(view, garden, database) : ""}
    <section class="card">
      <h2>Friends' gardens</h2>
      <p>Plant something in a friend's guest pot. When it's ripe, you each get half of a perfect harvest in your Garden
        Chest, based on your own level and perks. It counts as a perfect harvest in the Almanac of whoever planted it.</p>
      ${open.length ? html`<ul>${open.map((gate) => html`<li><a href="${almanacHref("friends", { garden: gate.owner.id })
        }#friend">${gate.owner.name}'s garden</a>, guest pot ${potTaken(gate, now) ? "taken" : "free"}</li>`)
        }</ul>`
        : html`<p class="muted">Nobody you know has a garden open to you right now.</p>`}
    </section>
    ${own ? html`<section class="card">
      <h2>Who may visit you</h2>
      ${form({ do: "door" }, html`<select name="door" aria-label="Who may visit">${data.rules.doors.map((name, n) =>
        html`<option value="${n}"${n === own.door ? raw(" selected") : ""}>${name}</option>`)}</select>
        <button type="submit">Save</button>`)}
      <p class="muted">Visitors can look around, water, write on the slate and plant in your guest pot. They can't pick,
        move or take anything.</p>
      <h3>Your guest pot</h3>
      <p>${potText(view, own)
        || `It's empty. After ${data.rules.potDays} days without a plant, Bryony puts one in, and half of it is yours.`}</p>
      ${potTaken(own, now) ? form({ do: "empty" },
        html`<button type="submit" class="link">Take it out, and give the compost back</button>`) : ""}
      <h3>Your slate</h3>
      ${slateList(data, slate)}
    </section>` : ""}`;
}

/** The gathering hats: what each looks for, with a menu to change it, its next deposit and its motherlodes' card. */
function hatsPage(view: AlmanacView, database: Database) {
  const item = (id: number) => database.item.get(id)!;
  return html`${changes(view, database)}${view.hats.map((hat) => {
    const made = hat.finds.find(([id]) => id === hat.tracked)![2];
    return html`<section class="card">
      <h2>${itemIcon(item(hat.hat))} ${itemLink(item(hat.hat))}</h2>
      <p>It looks for ${itemLink(item(hat.tracked))}.${made ? html` At +7, a quarter of them come as ${
        itemLink(item(made))}.` : ""}</p>
      ${form({ do: "track", trade: hat.trade }, html`<select name="item" aria-label="What it looks for">${hat.finds.map(
        ([id, many]) => html`<option value="${id}"${id === hat.tracked ? raw(" selected") : ""}>${item(id).name}, ${many
        } at a time</option>`)}</select>
        <button type="submit">Look for this</button>`)}
      <h3>Next ${hat.deposit}</h3>
      ${meter(hat.kills, hat.sure, `${hat.kills} of ${hat.sure} kills`)}
      <p>${hat.kills < hat.sure ? `${hat.kills} of ${hat.sure} kills so far, and it can turn up sooner.`
        : "The next one is due, away from any boss."}</p>
      <p>Only kills with the hat on count, and only on these maps: ${
        new Intl.ListFormat("en").format(hat.spots.map((spot) => database.mapNames[spot] ?? spot))
      }. Every monster you kill there counts, whatever your level.</p>
      <h3>${itemLink(item(hat.card))}</h3>
      ${meter(hat.lodes, hat.cardSure, `${hat.lodes} of ${hat.cardSure} motherlodes`)}
      <p>${hat.lodes} of ${hat.cardSure} motherlodes so far, and it can turn up sooner. Only motherlodes hold it.</p>
      <p class="muted">The <a href="/guide/gathering">Gathering guide</a> has the rest.</p>
    </section>`;
  })}`;
}

/** "I need this": a material, the plant that grows it and what to do to get it. */
function needPage(view: AlmanacView, database: Database) {
  const { data } = view;
  const materials = [...new Set(data.plants.flatMap((plant) => plant.harvest.map(([id]) => id)))]
    .map((id) => ({ id, name: database.item.get(id)?.name ?? `Item ${id}` })).sort((a, b) => a.name.localeCompare(b.name));
  const plants = view.item === null ? [] : grownBy(data, view.item);
  return html`<section class="card">
    <h2>I need this</h2>
    <form method="get" action="/journal" class="row"><input type="hidden" name="tab" value="almanac"><input type="hidden"
      name="view" value="need">
      <select name="item" aria-label="Material" style="flex: 1; width: auto">${materials.map(({ id, name }) => html`<option
        value="${id}"${id === view.item ? raw(" selected") : ""}>${name}</option>`)}</select>
      <button type="submit">Show me</button></form>
    ${plants.map((plant) => {
      const record = recordOf(view, plant.id);
      const amount = plant.harvest.find(([id]) => id === view.item)![1];
      const more = data.rules.tierMore[plantTier(data, record)] ?? 0;
      const hours = growHours(data, plant) + (record && record.known & 4 ? restHours(view.bench, plant.likes[2]) : 0);
      return html`${record ? html`<h3>${plantLink(plant)}</h3>` : html`<h3>A plant you haven't found</h3>${unfoundText(plant)}`}
        <p>A perfect harvest gives about ${perfectHarvest(data, view.bench, amount, levelOf(view), more).toFixed(1).replace(/\.0$/, "")} at
          level ${levelOf(view)}, and takes ${hours} hours${record && !(record.known & 4) ? ", or longer if it likes a rest"
          : ""}.</p>
        ${likesList(data, plant, record)}
        ${record && !(record.known & 1) ? html`<p class="muted">Try a different trade beside it each time. Two neighbors are
          two tries at once.</p>` : ""}`;
    })}
  </section>`;
}

/** The Almanac tab of the Journal. */
export function almanacTab(view: AlmanacView, database: Database) {
  const link = (page: AlmanacPage, label: string) => html`<a href="${almanacHref(page)}"${view.page === page
    ? raw(' class="here" aria-current="page"') : ""}>${label}</a>`;
  return html`<style>${raw(STYLE)}</style>
    <nav class="journal-filters" aria-label="Almanac">${link("plants", "Plants")}${link("garden", "My garden")}${
      link("tree", "Family tree")}${link("bench", "Show bench")}${
      view.visitsKnown ? link("friends", "Friends") : ""}${view.hats.length ? link("hats", "Gathering") : ""}${
      link("need", "I need this")}</nav>
    <p class="muted">Stuck? The <a href="/wiki/garden">wiki page</a> has every answer, hidden until you click it.</p>
    ${view.page === "garden" ? gardenPage(view, database) : view.page === "tree" ? treePage(view, database)
      : view.page === "bench" ? benchPage(view) : view.visit ? friendsPage(view, view.visit, database)
      : view.page === "hats" ? hatsPage(view, database)
      : view.page === "need" ? needPage(view, database) : plantsPage(view, database)}`;
}
