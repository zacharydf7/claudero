import { html, raw } from "hono/html";
import type { Database } from "./database.ts";
import { itemIcon, itemLink } from "./databaseViews.ts";
import {
  bookTiers, compostLots, gardenLevel, grownBy, likesMet, nextPlot, perfectHarvest, plantsToFind, plantTier, RESTS,
  type GardenData, type GardenPlant, type GardenRecord, type PlantRecord, type Plot,
} from "./garden.ts";
import { meter } from "./journalViews.ts";
import type { AccountCharacter, WebRequest } from "./store.ts";
import { count, requestLog } from "./views.ts";

/** The Almanac's pages. */
export const ALMANAC_PAGES = ["plants", "garden", "need"] as const;
export type AlmanacPage = (typeof ALMANAC_PAGES)[number];

/** What the Almanac tab shows. */
export interface AlmanacView {
  page: AlmanacPage;
  data: GardenData;
  record: GardenRecord;
  /** The account's compost in points (#Compost), and the harvests it has given for the next plot (#GardenGiven). */
  points: number[];
  given: number;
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

/** A time to wait, as "3 hours 20 minutes". */
function waitText(seconds: number) {
  const minutes = Math.ceil(seconds / 60);
  const part = (n: number, unit: string) => (n ? `${n} ${unit}${n === 1 ? "" : "s"}` : "");
  return [part(Math.floor(minutes / 60), "hour"), part(minutes % 60, "minute")].filter(Boolean).join(" ");
}

/** What a plant's harvest can be, each with how many a perfect one gives the account. */
function harvestList(view: AlmanacView, plant: GardenPlant, database: Database) {
  const more = view.data.rules.tierMore[plantTier(view.data, recordOf(view, plant.id))] ?? 0;
  return html`<ul>${plant.harvest.map(([id, amount]) => {
    const item = database.item.get(id);
    return html`<li>about ${perfectHarvest(amount, levelOf(view), more).toFixed(1).replace(/\.0$/, "")} ${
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

/** The page of the plant picked: its harvest, its likes, its line and its next tier. */
function plantPage(view: AlmanacView, plant: GardenPlant, database: Database) {
  const { rules, trades } = view.data;
  const record = recordOf(view, plant.id);
  const tier = plantTier(view.data, record);
  const needed = rules.tierPerfect[tier + 1] ?? null;
  const perks = [rules.tierMore[tier] ? `${rules.tierMore[tier]}% more of its materials` : "",
    rules.tierSave[tier] ? `each one you craft with has a ${rules.tierSave[tier]}% chance to be saved` : ""].filter(Boolean);
  return html`<section class="card" id="plant">
    <h2>${plant.name}</h2>
    <p><strong>${tier ? rules.tierNames[tier] : "Not harvested yet"}</strong> · ${trades[plant.trade - 1]}, from ${
      plant.from}</p>
    <p><em>"${plant.line}"</em></p>
    <h3>A perfect harvest</h3>
    <p class="muted" style="margin-bottom: .25rem">One of these, at level ${levelOf(view)}:</p>
    ${harvestList(view, plant, database)}
    <h3>What it likes</h3>
    ${likesList(view.data, plant, record)}
    <h3>Progress</h3>
    <p>${count(record?.harvests ?? 0)} ${record?.harvests === 1 ? "harvest" : "harvests"}, ${
      count(record?.perfect ?? 0)} perfect.${perks.length ? ` It gives ${perks.join(", and ")}.` : ""}</p>
    ${tier === 1 ? html`<p class="muted">Work out all three likes to study it.</p>`
      : needed ? html`${meter(record?.perfect ?? 0, needed, `${record?.perfect ?? 0} of ${needed} perfect harvests`)}
        <p class="muted">${record?.perfect ?? 0} of ${needed} perfect harvests for ${rules.tierNames[tier + 1]}.</p>` : ""}
  </section>`;
}

/** Every plant the account can find, in its trade, with a ring for its tier. */
function plantsPage(view: AlmanacView, database: Database) {
  const { data, record } = view;
  const plants = plantsToFind(data);
  const top = data.rules.tierNames.length - 1;
  const picked = plants.find((plant) => plant.id === view.plant && recordOf(view, plant.id));
  return html`${picked ? plantPage(view, picked, database) : ""}
    <section class="card">
      <h2>Plants</h2>
      <p>${bookTiers(data, record.plants)} of ${plants.length * top} tiers.</p>
      <p class="muted">A plant is Discovered once you harvest it and Studied once you know its three likes. Perfect
        harvests do the rest. From Studied on, you get more of its materials from the garden, rich spots and materials
        crates, and from Mastery I on, crafting doesn't always use them up. <a href="/guide/garden">The garden guide</a> has the numbers.</p>
      ${data.trades.map((trade, t) => html`<h3>${trade}</h3>
        <ul class="bestiary">${plants.filter((plant) => plant.trade === t + 1).map((plant) => {
          const mine = recordOf(view, plant.id);
          const tier = plantTier(data, mine);
          const item = database.item.get(plant.harvest[0][0]);
          return html`<li><a href="${almanacHref("plants", { plant: plant.id })}#plant"${mine ? "" : raw(' class="unseen"')}>
            <span class="ring" style="--p: ${Math.round(tier * 100 / top)}; --ring: var(--gold)"><span>${
              item ? itemIcon(item) : ""}</span></span>
            <span class="name">${mine ? plant.name : "?"}</span>
            <span class="tier">${tier ? data.rules.tierNames[tier] : mine ? "Not harvested yet" : "Not found yet"}</span>
          </a></li>`;
        })}</ul>`)}
      <p class="muted">Fennel says there are ${data.plants.length - plants.length} more: some grow wild, and some have to be
        bred. They aren't in the game yet.</p>
    </section>`;
}

/** A form of the garden page with its hidden fields. */
const form = (fields: Record<string, string | number>, body: unknown) =>
  html`<form method="post" action="/journal/garden">${Object.entries(fields).map(([name, value]) =>
    html`<input type="hidden" name="${name}" value="${value}">`)}${body}</form>`;

/** One plot: what grows there and what it can do now. */
function plotCard(view: AlmanacView, plot: Plot | undefined, lots: number[], short: number, database: Database) {
  const { data, record, now } = view;
  if (!plot) return html`<div class="plot weeds"><h3>Overgrown</h3><span>Clear it in the greenhouse.</span></div>`;
  if (!plot.plant) {
    return html`<div class="plot"><h3>Bare soil</h3>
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
  const plant = data.plants[plot.plant - 1];
  const known = recordOf(view, plant.id)?.known ?? 0;
  const met = likesMet(data, plot);
  const ripe = plot.ripe <= now;
  const rest = RESTS.find(({ hours }) => hours === plant.likes[2])!;
  // Only the likes the account knows are given away.
  const like = (bit: number, name: string, wants: string) => html`<li>${name}: ${known & bit
    ? met & bit ? html`<span class="met">happy</span>` : `wants ${wants}` : html`<span class="muted">?</span>`}</li>`;
  return html`<div class="plot${ripe ? " ripe" : ""}">
    <h3>${plantLink(plant)}</h3>
    <span>${ripe ? html`<strong>Ripe</strong>` : `Ripe in ${waitText(plot.ripe - now)}`}${plot.water ? "" : ", dry"}</span>
    <ul>${like(1, "Neighbor", data.trades[plant.likes[0] - 1])}${like(2, "Compost", data.composts[plant.likes[1] - 1])}${
      like(4, "Picking", rest.label)}</ul>
    ${ripe ? html`<div class="plot-buttons">${plant.harvest.map(([id], which) => form({ do: "pick", plot: plot.plot, which },
        html`<button type="submit">Pick ${database.item.get(id)?.name ?? `item ${id}`}</button>`))}${
      short ? form({ do: "pick", plot: plot.plot, which: -1 },
        html`<button type="submit" class="link">Pick for the greenhouse</button>`) : ""}${
      plot.rest ? "" : RESTS.slice(1).filter(({ hours }) => !(known & 4) || hours === rest.hours).map(({ hours }) =>
        form({ do: "rest", plot: plot.plot, hours }, html`<button type="submit" class="link">Let it rest ${
          hours === 24 ? "a day" : "half a day"}</button>`))}</div>` : ""}
  </div>`;
}

/** A change sent to the game, as "Plant Twinwort". */
function requestText(data: GardenData, database: Database, request: WebRequest) {
  const [what, plot, ...more] = request.arg.split(",");
  const where = `plot ${Number(plot) + 1}`;
  if (what === "water") return "Water every plot";
  if (what === "plant") return `Plant ${data.plants[Number(more[0]) - 1]?.name} in ${where}`;
  if (what === "rest") return `Let ${where} rest ${more[0] === "24" ? "a day" : "half a day"}`;
  return `Pick ${where}${more[0] === "-1" ? " for the greenhouse" : ""}`;
}

/** The plots as they lie in the greenhouse, with a button for everything they can do. */
function gardenPage(view: AlmanacView, database: Database) {
  const { data, record, characters } = view;
  const { plotX, plotY } = data.rules;
  const lots = compostLots(data, view.points);
  const next = nextPlot(data, record.plots.length, view.given);
  const dry = record.plots.some((plot) => plot.plant && !plot.water);
  const order = [...plotX.keys()].sort((a, b) => plotY[b] - plotY[a] || plotX[a] - plotX[b]);
  return html`${view.error || view.requests.length ? html`<section class="card" id="requests">${view.error
      ? html`<p class="error">${view.error}</p>` : ""}${requestLog("Garden changes", view.requests,
        (request) => requestText(data, database, request), characters.some((ch) => ch.online),
        "Waiting for one of your characters to log in.", "/journal/garden/cancel")}</section>` : ""}
    <section class="card">
      <div class="row" style="justify-content: space-between"><h2>My garden</h2>
        ${dry ? form({ do: "water" }, html`<button type="submit">Water every plot</button>`) : ""}</div>
      <div class="plots">${order.map((n) => plotCard(view, record.plots.find((plot) => plot.plot === n), lots,
        next?.harvests ?? 0, database))}</div>
      <p class="muted">Neighbors are up, down and sideways. Corners don't count. Harvests go into your <a
        href="/storage?tab=10">Garden Chest</a>, and ripe plants never go bad.</p>
      <h3>Compost</h3>
      <ul class="lots">${data.composts.map((name, k) => html`<li>${name[0].toUpperCase()}${name.slice(1)}: ${
        count(lots[k + 1])} ${lots[k + 1] === 1 ? "lot" : "lots"}</li>`)}</ul>
      <p class="muted">Fennel makes it from what monsters drop, and swaps three lots of one kind for one of another.</p>
      ${next ? html`<h3>The next plot</h3>
        <ul><li>${next.tiers} tiers in your Almanac. You have ${bookTiers(data, record.plants)}.</li>
          <li>${next.harvests ? `${next.harvests} more ${next.harvests === 1 ? "harvest" : "harvests"} for the greenhouse.`
            : "The greenhouse has all the harvests it needs."}</li>
          <li>${count(next.zeny)} zeny.</li></ul>
        <p class="muted">Then clear an overgrown plot next to one of yours, in the greenhouse.</p>` : ""}
    </section>`;
}

/** "I need this": a material, the plant that grows it and what to do to get it. */
function needPage(view: AlmanacView, database: Database) {
  const { data } = view;
  const materials = [...new Set(plantsToFind(data).flatMap((plant) => plant.harvest.map(([id]) => id)))]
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
      const hours = data.rules.grow + (record && record.known & 4 ? plant.likes[2] : 0);
      return html`<h3>${plantLink(plant)}</h3>
        <p>A perfect harvest gives about ${perfectHarvest(amount, levelOf(view), more).toFixed(1).replace(/\.0$/, "")} at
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
      link("need", "I need this")}</nav>
    ${view.page === "garden" ? gardenPage(view, database) : view.page === "need" ? needPage(view, database)
      : plantsPage(view, database)}`;
}
