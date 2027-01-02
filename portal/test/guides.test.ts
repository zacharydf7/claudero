import assert from "node:assert/strict";
import { readdirSync, readFileSync } from "node:fs";
import { test } from "node:test";
import { loadActs } from "../src/acts.ts";
import { loadAdventures } from "../src/adventures.ts";
import { isRiftSet } from "../src/album.ts";
import { readJson } from "../src/calc/benchmark.ts";
import { Game } from "../src/calc/game.ts";
import type { shadowPowers } from "../src/calc/shadow.ts";
import { LEGACY_LAST, legacyNeed, loadBonuses, trainingBonuses } from "../src/bonuses.ts";
import { loadCrafting } from "../src/crafting.ts";
import { loadDatabase } from "../src/database.ts";
import { loadGuides, parseGuide, renderMarkdown } from "../src/guides.ts";
import { loadItemUses } from "../src/items.ts";
import { jobName } from "../src/jobs.ts";
import { loadJournal } from "../src/journal.ts";
import { FREE_RESETS, loadParagon, nodeText, resetCost } from "../src/paragon.ts";

/** What each source of Marks pays in the game. */
const MARKS = Game.load().data.loot.marks;

test("renderMarkdown_ShouldRenderHeadingsListsAndParagraphs_WhenGivenAGuide", () => {
  assert.equal(renderMarkdown("## Camp\n\nThe fire\nis warm.\n\n- **West:** the Kafra.\n- `@act`"),
    "<h2>Camp</h2>\n<p>The fire is warm.</p>\n"
      + "<ul><li><strong>West:</strong> the Kafra.</li><li><code>@act</code></li></ul>");
});

test("renderMarkdown_ShouldEscapeHtml_WhenGivenMarkup", () => {
  assert.equal(renderMarkdown("Use <b> & [the Database](/database)."),
    '<p>Use &lt;b&gt; &amp; <a href="/database">the Database</a>.</p>');
});

test("parseGuide_ShouldThrow_WhenGivenNoTitle", () => {
  assert.throws(() => parseGuide("bad", "No title here."), /must start with a "# Title" line/);
});

test("loadGuides_ShouldLoadEveryGuide_WhenCalled", () => {
  assert.deepEqual(loadGuides().map((guide) => guide.slug),
    ["getting-started", "greenwood", "farm", "hollow", "moss", "den", "hills", "gulch", "fen", "woods", "grove", "hollows", "flats", "spires", "crypt", "canyon", "burrow", "wastes", "oasis", "wells", "valley", "road", "descent", "sun-coins", "strangler", "briarwood", "webwood", "grotto", "rootdeep", "jungle", "sinkmire", "ruins", "archive", "coast", "shipgraveyard", "cove", "isle", "temple", "throne", "heath", "moor", "fields", "shore", "ford", "cathedral", "city", "deep", "pale", "heights", "cloudbreak", "roost", "rimeholt", "valhall", "einherjar", "ember", "glass", "tide", "soul", "sky", "forge", "fourth", "unmade", "root", "standstill", "vacancy", "anvil", "morrow", "as-meant", "hall", "reckoning", "commands", "camp", "loot", "troves", "garden", "gathering", "shadow-gear", "training", "masterworks",
      "stars", "crafting", "hatter", "marks", "album", "legacy", "mastery", "lasting", "armory", "ascendancy",
      "ventures", "waystones", "rifts", "relics", "christmas"]);
});

test("loadGuides_ShouldGiveTheHeadingItsId_WhenAPageLinksToIt", () => {
  const guides = new Map(loadGuides().map(({ slug, html }) => [slug, html]));
  const links = [...guides].flatMap(([slug, html]) => [...html.matchAll(/href="#([^"]+)"/g)].map(([, id]) => [slug, id]));
  for (const folder of ["../src/", "../src/guides/", "../src/builds/"]) {
    for (const file of readdirSync(new URL(folder, import.meta.url)).filter((name) => /\.(ts|md|json)$/.test(name))) {
      const text = readFileSync(new URL(folder + file, import.meta.url), "utf8");
      links.push(...[...text.matchAll(/\/guide\/([\w-]+)#([\w-]+)/g)].map(([, slug, id]) => [slug, id]));
    }
  }
  assert.ok(links.length > 10);
  assert.deepEqual(links.filter(([slug, id]) => !guides.get(slug)?.includes(` id="${id}">`)), []);
});

// The Guide page shows each summary inside its guide's link, so a link in one would nest.
test("loadGuides_ShouldLeaveLinksOutOfTheSummaries_WhenCalled", () => {
  for (const guide of loadGuides()) assert.doesNotMatch(guide.summary, /<a /, guide.slug);
});

test("loadGuides_ShouldLeaveNoMarkdownInTheHtml_WhenCalled", () => {
  for (const guide of loadGuides()) assert.doesNotMatch(guide.html, />\s*(#|\d+\. )|(>|\s)(- |\* )|\*\*|`/, guide.slug);
});

test("shadowGearGuide_ShouldGiveEveryClassItsMeasuredPower_WhenGivenTheSavedReport", () => {
  const text = readFileSync(new URL("../src/guides/shadow-gear.md", import.meta.url), "utf8");
  const listed = text.split("\n### ").slice(1).flatMap((section) => [...section.matchAll(
    /^- \*\*(.+?):?\*\*(?: \((.+)\):)? (?:even from \+(\d+)|never even), (\d+)% at \+10\./gm)]
    .map(([, job, skill, even, percent]) =>
      [section.split(",")[0], job, skill, even ? Number(even) : null, Number(percent)].join()));
  const game = Game.load();
  const { powers }: { powers: ReturnType<typeof shadowPowers> } = readJson("./shadow.json");
  const measured = powers.map(({ set, job, skill, even, ratio }) =>
    [set, jobName(game.jobIds[job.toUpperCase()]), game.skillsByName.get(skill ?? "")?.description, even,
      Math.round(ratio * 100)].join());
  assert.deepEqual(listed.sort(), measured.sort());
});

test("venturesGuide_ShouldListEveryActVentureAsTheGameDoes_WhenGivenItsAdventureData", () => {
  const text = readFileSync(new URL("../src/guides/ventures.md", import.meta.url), "utf8");
  const ventures = loadAdventures().ventures;
  for (const { name, act, levels, npc, place } of ventures) {
    const line = levels && `**${name}:** Act ${act}, levels ${levels[0]} to ${levels[1]}, from ${npc} in ${place}.`;
    if (line) assert.ok(text.includes(line), name);
  }
  assert.match(text, /There are eight Ventures/);
  assert.equal(ventures.length, 8);
});

test("albumGuide_ShouldMatchTheGamesAlbum_WhenGivenItsAlbumData", () => {
  const album = loadBonuses().album;
  const text = readFileSync(new URL("../src/guides/album.md", import.meta.url), "utf8").replace(/\s+/g, " ");
  const sets = album.sets.filter((set) => set.act);
  const rifts = sets.filter((set) => isRiftSet(album, set)).length;
  assert.ok(text.includes(`${sets.length} sets in all: ${sets.length - rifts} for the areas and ${rifts} for the `
    + "rifts."));
  assert.ok(text.includes(`its bonus, such as ${sets[0].full} for ${sets[0].name}.`));
  assert.ok(text.includes(`(${sets[0].complete}, in ${sets[0].name}'s case)`));
  album.acts.forEach((act, a) => {
    const line = text.split(`**Act ${a + 1}, ${act.title}:**`)[1]?.split(/\.( |$)/)[0] ?? "";
    for (const amount of act.bonuses.join(" ").match(/\d+%?/g) ?? []) assert.ok(line.includes(amount), act.title);
  });
  assert.match(text, new RegExp(`\\+${album.elementBonus}% damage against each element`));
  assert.match(text, new RegExp(`\\+${album.sizeBonus}% damage .* once ${album.sizeCards} cards of that size`));
  assert.match(text, new RegExp(`All stats \\+1 for every ${album.mvpCards}\\.`));
  assert.match(text, new RegExp(`Every ${album.step} cards:\\*\\* EXP and Item Find \\+1%`));
  assert.match(text, new RegExp(`stop at ${album.cap}% each`));
  const [, rank2, rank3] = album.rankSpares;
  assert.match(text, new RegExp(`${rank2} spare takes the card to rank 2, and ${rank3 - rank2} more to rank 3`));
  assert.ok(text.includes("takes one foil copy of it to reach rank 4."));
  assert.ok(text.includes("takes one elite copy of it to reach rank 5, the highest"));
  assert.deepEqual(album.rankSpares.slice(3), [rank3 + 1, rank3 + 2],
    "a foil reaches rank 4 and an elite card rank 5, and no rank comes after it");
  const { card, stage, tiers, act } = MARKS.album;
  assert.ok(text.includes(`Each card pays ${card[0]} Marks, or ${card[1]} for a boss, MVP or rare card.`));
  assert.ok(text.includes(`- **A quarter:** ${stage[0]} Marks. - **Half:** ${tiers[0]} Marks. - **Three quarters:** `
    + `${stage[0]} Marks. - **All of them:** ${tiers[1]} Marks,`));
  assert.ok(text.includes(`and you get ${tiers[2]} Marks more.`));
  assert.ok(text.includes(`a bonus and ${act[0]} Marks:`));
  const { levels, marks, near } = MARKS.bounties;
  assert.ok(text.includes(`within ${near[0]} levels of the first character`));
  assert.ok(text.includes(`${marks[0]} up to level ${levels[0]}, ${marks[1]} up to ${levels[1]}, ${marks[2]} up to `
    + `${levels[2]} and ${marks[3]} from ${levels[2] + 1}.`));
});

test("legacyGuide_ShouldMatchTheGamesLegacy_WhenGivenItsLegacyData", () => {
  const { slots, stats, milestones, high, highMilestones, classes } = loadBonuses().legacy;
  const text = readFileSync(new URL("../src/guides/legacy.md", import.meta.url), "utf8").replace(/\s+/g, " ");
  const xp = (level: number) => legacyNeed(level).toLocaleString("en-US");
  assert.ok(text.includes(`${xp(1)} for level 1, ${xp(10)} for level 10, ${xp(50)} for level 50, ${xp(100)} for level `
    + `100, ${xp(200)} for level 200 and ${xp(LEGACY_LAST)} for level ${LEGACY_LAST}.`));
  const [first, ...later] = classes.map((c) => `${c.xp.toLocaleString("en-US")} at ${c.at}`);
  assert.ok(text.includes(`${first}, ${later[0]}, ${later[1]} and ${later[2]}.`), first);
  for (const slot of [1, 3, 4, 5, 6, 9]) assert.ok(text.includes(`**${slot}:** ${slots[slot]}.`), slots[slot]);
  assert.ok(text.includes(`in the order ${stats.join(", ")} and around again`));
  milestones.forEach((milestone, i) => assert.ok(text.includes(`**Level ${i * 10 + 10}:** ${milestone}.`), milestone));
  for (const slot of [1, 3, 4, 5, 7, 8, 9, 0]) assert.ok(text.includes(`**${slot}:** ${high[slot]}.`), high[slot]);
  highMilestones.forEach((milestone, i) =>
    assert.ok(text.includes(`**Level ${i * 50 + 150}:** ${milestone}.`), milestone));
  assert.ok(text.includes(`From level 101 to ${LEGACY_LAST}, a second cycle`));
  assert.ok(text.includes(`Levels past ${LEGACY_LAST} add nothing`));
});

test("riftsGuide_ShouldMatchTheGamesRifts_WhenGivenItsDatabase", () => {
  const db = loadDatabase();
  const { bandRifts, riftWeekly } = db;
  const acts = db.acts.filter(({ rifts }) => rifts.length);     // the Unmade's is among bandRifts
  const text = readFileSync(new URL("../src/guides/rifts.md", import.meta.url), "utf8").replace(/\s+/g, " ");
  for (const { act, rifts } of acts) assert.ok(text.includes(`**Act ${act}:** ${rifts.length} maps,`), `Act ${act}`);
  for (const { name, rifts } of bandRifts) assert.ok(text.includes(`**${name}:** ${rifts.length} maps,`), name);
  assert.ok(text.includes(`Each rift opens ${riftWeekly} of its maps at a time and moves on to the next ${riftWeekly} `
    + "every Monday"));
  const always = [...acts.map(({ act, rifts }) => ({ owner: `Act ${act}`, rifts })),
    ...bandRifts.map(({ name, rifts }) => ({ owner: name.replace(/^The /, "the "), rifts }))]
    .filter(({ rifts }) => rifts.length <= riftWeekly);
  const few = always.map(({ owner, rifts }, i) => `${owner}'s${i ? "" : " rift has"} only ${rifts.length}`);
  assert.ok(text.includes(`${few.slice(0, -1).join(", ")} and ${few.at(-1)}, so they're always open`));
  const mvpMaps = [...acts, ...bandRifts].flatMap(({ rifts }) => rifts).filter((map) => db.place.get(map)?.monsters
    .some(([id]) => db.monster.get(id)?.kind === "mvp")).length;
  assert.ok(text.includes(`${mvpMaps} rift maps have one`));
  const { album } = loadBonuses();
  const collections = album.sets.filter((set) => isRiftSet(album, set)).length;
  assert.ok(text.includes(`They fill ${collections} sets of your card album, the Rift Collections`));
  assert.ok(text.includes(`${acts.flatMap(({ classic }) => classic).length} of the acts' maps keep their pre-renewal `
    + "monsters"));
});

test("starsGuide_ShouldMatchTheGamesStarsAndBestiary_WhenGivenItsJournalData", () => {
  const { stars, bestiary } = loadJournal();
  const text = readFileSync(new URL("../src/guides/stars.md", import.meta.url), "utf8").replace(/\s+/g, " ");
  const kills = (n: number) => n.toLocaleString("en-US");
  const list = (values: (number | string)[]) => `${values.slice(0, -1).join(", ")} and ${values.at(-1)}`;
  assert.ok(text.includes(`**Elite Slayer:** kill ${stars.elites} elites`));
  assert.ok(text.includes(`reach ${stars.bestiary} bestiary kills`));
  assert.ok(text.includes(`every drop on its map by ${stars.drop}%, and the Conqueror star by `
    + `${stars.drop + stars.conquerorDrop}%`));
  assert.ok(text.includes(`Chronicler star also adds ${stars.exp}% EXP`));
  assert.ok(text.includes(`for ${stars.masteredDrop}% more drops there`));
  assert.ok(text.includes(`adds ${stars.regionDrop}% on all`));
  assert.ok(text.includes(`Every ${stars.streakStep} kills on one star map add 1% to its drops, up to `
    + `${stars.streakMax}% at ${kills(stars.streakStep * stars.streakMax)} kills (${stars.streakMaxDevoted}%`));
  assert.ok(text.includes(`each for an hour after`) && stars.streakHold === 3600);
  assert.ok(text.includes(`**Studied** (${kills(bestiary.tiers[1])} kills)`));
  assert.ok(text.includes(`**Mastery I to IV** (${list(bestiary.tiers.slice(2).map(kills))} kills)`));
  assert.ok(text.includes(`**From 5% up to 10%:** ${list(bestiary.halfTiers)}.`));
  assert.ok(text.includes(`**From 2.5% up to 5%:** ${list(bestiary.quarterTiers)}.`));
  assert.ok(text.includes(`all bosses and rare spawns: ${list(bestiary.bossTiers)}.`));
  const crowd = readFileSync(new URL("../../deploy/bestiary/build.py", import.meta.url), "utf8").match(/^CROWD = (\d+)$/m)![1];
  assert.ok(text.includes(`fewer than ${crowd} monsters counts as having ${crowd}.`));
  assert.ok(text.includes(`need fewer still: ${list(bestiary.eventTiers)}.`));
  const { drop, damage, defense, exp, elite } = bestiary.bonuses;
  assert.ok(text.includes(`and +${drop[2]}% to its drops`));
  assert.ok(text.includes(`Mastery IV also makes it spawn as an elite ${elite[6]}% more often`));
  assert.ok(text.includes(`+${drop[3]}% to +${drop[6]}% to its drops, +${damage[3]}% to +${damage[6]}% damage to it, `
    + `-${defense[3]}% to -${defense[6]}% damage from it and +${exp[3]}% to +${exp[6]}% EXP`));
  const found = bestiary.foundMarks.map((marks, i) => `${marks}${i ? "" : " Marks"} at ${bestiary.foundAt[i]}`);
  assert.ok(text.includes(`**Monsters discovered:** ${list(found)}.`));
  assert.ok(text.includes(`**Mastery I to IV:** ${list(MARKS.bestiary.marks.slice(3))} Marks for each monster.`));
  assert.ok(text.includes(`**Act areas:** ${MARKS.bestiary.area[0]} Marks`));
});

test("masteryGuide_ShouldListEveryClassAsTheGameDoes_WhenGivenItsMasteryData", () => {
  const { names, order, bonuses, per, perks } = loadBonuses().mastery;
  const text = readFileSync(new URL("../src/guides/mastery.md", import.meta.url), "utf8").replace(/\s+/g, " ");
  assert.match(text, new RegExp(`Each of the ${names.length} classes`));
  for (const line of order) {
    const bonus = bonuses[line].replace("%d", String(per[line]));
    assert.ok(text.includes(`**${names[line]}:** ${bonus} at each of ranks 1 to 3. Rank 4: ${perks[line]}.`),
      names[line]);
  }
});

test("lastingGuide_ShouldMatchTheGamesBonuses_WhenGivenItsTrainingQuestAndHonorData", () => {
  const data = loadBonuses();
  const { training, boons, honors } = data;
  const text = readFileSync(new URL("../src/guides/lasting.md", import.meta.url), "utf8").replace(/\s+/g, " ");
  training.forEach(({ name }, i) => {
    const gains = trainingBonuses(data, 1, i + 1);
    const line = `**${name}:** ${gains.slice(0, -2).join(", ")} and ${gains.at(-2)}, and ${gains.at(-1)}.`;
    assert.ok(text.includes(line), name);
  });
  const quests = loadActs().acts.flatMap(({ act, quests }) => quests.map((quest) => ({ ...quest, act })));
  for (const { quest, title, reward } of boons) {
    const { giver, act } = quests.find((q) => q.id === quest)!;
    const entry = text.split(`**${title}** (`)[1]?.split(" - ")[0] ?? "";
    assert.ok(entry.startsWith(`the ${giver} `) && entry.includes(`, Act ${act}): ${reward}.`), title);
  }
  for (const { name, bonus, how } of honors) assert.ok(text.includes(`**${name}:** ${bonus}. ${how}.`), name);
  const entries = (heading: string) => text.split(`## ${heading} `)[1].split(" ## ")[0].match(/- \*\*/g)?.length;
  assert.deepEqual([entries("Full training"), entries("Side quests"), entries("Honors")],
    [training.length, boons.length, honors.length]);
});

test("hatterGuide_ShouldMatchTheGamesHatter_WhenGivenItsHatsAndEarnedCostumes", () => {
  const db = loadDatabase();
  const text = readFileSync(new URL("../src/guides/hatter.md", import.meta.url), "utf8").replace(/\s+/g, " ");
  const section = (heading: string) => text.split(`${heading} `)[1].split(" ## ")[0];
  const name = (id: number | string) => db.item.get(Number(id))!.name;
  const costumeZeny = new Map<string, number>();
  let hats = 0;
  let earned = 0;
  for (const [id, rows] of Object.entries(loadItemUses().sources)) {
    for (const { how, where, cost, zeny, note } of rows) {
      if (how !== "Hatter") continue;
      if (note === "turns the hat into its costume") costumeZeny.set(name(cost![0][0]), zeny!);
      else if (zeny) {
        // A hat: only its act's Hatter sews it.
        const mats = cost!.map(([item, amount]) => `${amount} ${name(item)}`);
        const line = `**${name(id)}:** ${mats.slice(0, -1).join(", ")} and ${mats.at(-1)}, plus `
          + `${zeny.toLocaleString("en-US")} zeny.`;
        assert.ok(section(`### ${where}`).split(" ### ")[0].includes(line), name(id));
        hats++;
      } else {
        // An earned costume: a Venture's for its five stars, or the album's.
        const entry = section("## Earned costumes").split(`**${name(id)}:** `)[1]?.split(" - ")[0] ?? "";
        assert.ok(entry.includes(/stars in The (.+)$|(album set of all five acts)/.exec(note!)!.slice(1).join("")),
          name(id));
        earned++;
      }
    }
  }
  const entries = (heading: string) => section(heading).match(/- \*\*/g)?.length;
  assert.deepEqual([entries("## Hats"), entries("## Earned costumes")], [hats, earned]);
  // The costume prices the guide quotes: "20,000 for the Baseball Cap's costume".
  const quoted = [...section("## Costumes").matchAll(/([\d,]+) for the ([^']+)'/g)];
  assert.ok(quoted.length);
  for (const [, zeny, hat] of quoted) assert.equal(zeny, costumeZeny.get(hat)?.toLocaleString("en-US"), hat);
});

test("marksGuide_ShouldGiveTheGamesCharacterSlots_WhenGivenTheServersLimits", () => {
  const defines = readFileSync(new URL("../../src/custom/defines_pre.hpp", import.meta.url), "utf8");
  const limit = (name: string) => new RegExp(`#define ${name}_CHARS (\\d+)`).exec(defines)![1];
  const text = readFileSync(new URL("../src/guides/marks.md", import.meta.url), "utf8").replace(/\s+/g, " ");
  assert.ok(text.includes(`your account, up to ${limit("MAX")}. Accounts start with ${limit("MIN")}.`));
});

test("marksGuide_ShouldMatchTheGamesPrices_WhenGivenTheCashShopAndShardBroker", () => {
  const db = loadDatabase();
  const { uses, sources } = loadItemUses();
  const text = readFileSync(new URL("../src/guides/marks.md", import.meta.url), "utf8").replace(/\s+/g, " ");
  const section = (heading: string) => text.split(`${heading} `)[1].split(/ #+ /)[0];
  // What the guide says each item costs: "- **A, B and C:** 2 Marks each." gives each of A, B and C 2.
  const prices = new Map<string, number>();
  for (const [, names, marks] of `${section("### Shards")} ${section("### Consumables")}`
    .matchAll(/- \*\*([^*]+):\*\* (\d+) Marks/g)) {
    for (const name of names.split(/, | and /)) prices.set(name, Number(marks));
  }
  const shop = Object.entries(sources).flatMap(([id, rows]) => rows.filter((row) => row.how === "Cash Shop")
    .map((row) => ({ id: Number(id), marks: row.marks! })));
  const range = (first: number) => {
    const marks = shop.filter(({ id }) => id >= first && id < first + 1000).map((item) => item.marks);
    return `from ${Math.min(...marks)} to ${Math.max(...marks)} Marks`;
  };
  assert.ok(text.includes(`uniques, ${range(61000)}.`));
  assert.ok(text.includes(`**Set Items:** ${range(62000)},`));
  const others = shop.filter(({ id }) => id < 61000 || id >= 63000);
  for (const { id, marks } of others) assert.equal(prices.get(db.item.get(id)!.name), marks, db.item.get(id)!.name);
  assert.equal(prices.size, others.length);
  const selling = section("## Selling shards");
  let bought = 0;
  for (const [id, rows] of Object.entries(uses)) {
    const sale = rows.find((row) => row.how === "Shard Broker");
    if (!sale) continue;
    const pays = `${sale.name} ${sale.amount === 1 ? "each" : `for ${sale.amount}`}`;
    assert.ok(selling.includes(`**${db.item.get(Number(id))!.name}:** ${pays}.`), id);
    bought++;
  }
  assert.equal(selling.match(/- \*\*/g)?.length, bought);
  const { collection: { each, set }, bounties } = MARKS;
  assert.ok(text.includes(`**Uniques:** ${each[0]} Marks for each new one,`));
  assert.ok(text.includes(`**Set items:** ${each[1]} Marks for each new one and ${set[0]} more for`));
  assert.ok(text.includes(`**Cards:** ${each[2]} Mark for each new one,`));
  assert.ok(text.includes(`${each[0]} Marks for each unique and set item your account finds for the first time, and `
    + `${each[2]} for each card`));
  assert.ok(text.includes(`${bounties.marks[0]} to ${bounties.marks.at(-1)} Marks each`));
});

test("armoryGuide_ShouldMatchTheGamesArmory_WhenGivenItsRanksAndStock", () => {
  const { need, titles } = loadBonuses().marksman;
  const db = loadDatabase();
  const { uses, sources } = loadItemUses();
  const text = readFileSync(new URL("../src/guides/armory.md", import.meta.url), "utf8").replace(/\s+/g, " ");
  const donation = (id: number) => uses[id].find((row) => row.how === "Armory" && row.name?.endsWith(" Marksman XP"))
    ?.name?.split(" ")[0];
  assert.ok(text.includes(`act materials for ${donation(60038)} Marksman XP each, Awakening Shards for `
    + `${donation(60001)} and Growth Shards for ${donation(60002)},`));
  const list = (values: string[]) => values.length > 1 ? `${values.slice(0, -1).join(", ")} and ${values.at(-1)}`
    : values[0];
  titles.forEach((title, i) => assert.ok(text.includes(i ? `**${title}:** rank ${i + 1}, at ${need[i]
    .toLocaleString("en-US")}` : `**${title}:** rank 1,`), title));
  // The ammo the Armory sells, by what licenses it: "rank N" alone or "rank N after the X trial".
  const ammo = new Map<string, string[]>();
  for (const [id, rows] of Object.entries(sources)) {
    const item = db.item.get(Number(id));
    const note = rows.find((row) => row.how === "Armory")?.note?.replace("from Marksman ", "");
    if (note && item?.type === "Ammo") ammo.set(note, [...ammo.get(note) ?? [], item.name]);
  }
  for (const [license, names] of ammo) {
    const trial = / after the (.+) trial$/.exec(license)?.[1];
    if (!trial) {
      assert.ok(text.includes(`**R${license.slice(1)}:** ${list(names)}.`), license);
      continue;
    }
    const line = text.split(`**${trial}** (${license.replace(/ after.*/, "")}, `)[1]?.split(" - ")[0] ?? "";
    assert.ok(line.includes(`Licenses ${list(names)}.`), trial);
    let brings = false;
    for (const [id, rows] of Object.entries(uses)) {
      const handIn = rows.find((row) => row.how === "Armory" && row.name === `the ${trial} trial`);
      if (handIn) assert.ok(line.includes(`bring ${handIn.amount} ${db.item.get(Number(id))?.name}s.`), trial);
      brings ||= !!handIn;
    }
    assert.equal(line.includes(" bring "), brings, trial);
  }
  // 3 ranks' ammo that needs no trial and 17 trials. This also fails if the Armory rows go missing, or if a trial
  // leaves the game but stays in the guide.
  assert.equal(ammo.size, 20);
});

test("craftingGuide_ShouldMatchTheRefinersPrices_WhenStonesSellForMarks", () => {
  const { stoneMarks, stoneLevel: [first, second, third, fourth, fifth, sixth, seventh, eighth, ninth] } = loadCrafting().refine;
  const text = readFileSync(new URL("../src/guides/crafting.md", import.meta.url), "utf8").replace(/\s+/g, " ");
  assert.ok(text.includes(`for ${stoneMarks} Marks each: Emberfall's from level ${first}, Glassfall's from ${second}, `
    + `Tidefall's from ${third}, Soulfall's from ${fourth}, Skyfall's from ${fifth}, the Forge's Heart's from ${sixth}, `
    + `Selvage's from ${seventh}, the Standstill's from ${eighth} and the Vacancy's from ${ninth}.`));
});

test("lootGuide_ShouldGiveTheGamesOverLevelSteps_WhenMaterialsDropLess", () => {
  const script = readFileSync(new URL("../../npc/custom/loot.txt", import.meta.url), "utf8")
    .split("function\tscript\tF_OverLevel")[1];
  const steps = (name: string) =>
    script.match(new RegExp(`setarray \\.@${name}, ([\\d, ]+);`))![1].split(", ").map(Number).reverse();
  const [over, keep] = [steps("over"), steps("keep")];
  assert.equal(over.length, keep.length);
  const loot = readFileSync(new URL("../src/guides/loot.md", import.meta.url), "utf8").replace(/\s+/g, " ");
  const listed = loot.slice(loot.indexOf("They drop 90%"), loot.indexOf("In a party, the highest level"));
  assert.deepEqual([...listed.matchAll(/(\d+)%\D*?from (\d+)/g)].map(([, percent, level]) => [+level, +percent]),
    over.map((level, i) => [level, keep[i]]));
});

test("lootGuide_ShouldGiveTheAreaStonesDropRate_WhenGivenEveryThirdClassArea", () => {
  const script = readFileSync(new URL("../../npc/custom/loot.txt", import.meta.url), "utf8");
  const loot = readFileSync(new URL("../src/guides/loot.md", import.meta.url), "utf8").replace(/\s+/g, " ");
  const [kills, forge, vacancy] = loot.match(new RegExp(": about one kill in (\\d+), or one in (\\d+) at the Forge's Heart "
    + "and in the Unmade and one in (\\d+) in the Vacancy and the Last Anvil, but"))!.slice(1).map(Number);
  const chance = Number(script.match(/\.BandStoneChance = (\d+);/)![1]);  // out of 10,000
  const rates = script.match(/setarray \.MaterialRate,(.*);/)![1].split(",").map(Number).slice(5);
  for (const [i, rate] of rates.entries()) {
    const said = i === 5 || i === 6 ? forge : i >= 8 ? vacancy : kills;
    assert.ok(Math.abs(10000 / (chance * rate / 100) / said - 1) < 0.06, `one in ${said} at ${rate}%`);
  }
});

test("waystonesGuide_ShouldGiveTheGamesDropsAndTiers_WhenGivenTheKillHookAndEachAreasMonsters", () => {
  const script = readFileSync(new URL("../../npc/custom/waystones.txt", import.meta.url), "utf8")
    .split("function\tscript\tF_WayKill")[1];
  const guide = readFileSync(new URL("../src/guides/waystones.md", import.meta.url), "utf8").replace(/\s+/g, " ");
  const chances = script.match(/\.@chance = \.@mvp \? (\d+) : \(\.@boss \? (\d+) : \(.*? \? (\d+) : (\d+)\)\);/)!;
  const TIERS = 45;
  const [mvp, boss, elite, ordinary] = chances.slice(1).map((n) => (1000 / Number(n)).toLocaleString("en-US"));
  assert.ok(guide.includes(`an ordinary monster 1 time in ${ordinary}, an elite 1 time in ${elite}, a mini-boss 1 time `
    + `in ${boss} and an MVP 1 time in ${mvp}.`));
  const [, base, step, spread] = script.match(/\(getarg\(6\) - (\d+)\) \/ (\d+) \+ rand\(-(\d+), \3\)/)!.map(Number);
  const nearest = (level: number) => Math.trunc((level - base) / step);
  const { monsters } = loadDatabase();
  const areas = [
    /^a1_ember/, /^a2_(glass|sealed)/, /^a3_(tide|shrine)/, /^a4_(soul|crypt)/, /^a5_(isles|coil|rime|vault)/,
    /^a5_(works|beds|heart)/, /^a6_(roots|vale|ground|draft|gnawed)/, /^a6_(sea|tarry|splash|back|last)/,
    /^a6_(desk|folio|under|drawer|ink)/, /^a6_(even|mill|small|smith|anvil|end)/,
  ].map((maps) => {
    const found = monsters.filter((mob) => mob.maps.some(([map]) => maps.test(map)));
    assert.ok(found.some((mob) => mob.kind === "boss"), `a boss on ${maps}`);
    const levels = found.map((mob) => mob.level);
    const [low, high] = [nearest(Math.min(...levels)) - spread, nearest(Math.max(...levels)) + spread]
      .map((tier) => Math.min(TIERS, tier));
    return low === high ? `${low}` : `${low} to ${high}`;
  });
  assert.ok(guide.includes(`That's Tier ${areas[0]} in Emberfall, ${areas[1]} in the Glassfall, ${areas[2]} in the `
    + `Tidefall, ${areas[3]} in Soulfall, ${areas[4]} in Skyfall, ${areas[5]} at the Forge's Heart, ${areas[6]} in the `
    + `Unmade, ${areas[7]} in the Standstill, ${areas[8]} in the Vacancy and ${areas[9]} in the Last Anvil.`), areas.join("; "));
});

test("ascendancyGuide_ShouldMatchTheGamesBoard_WhenGivenItsParagonData", () => {
  const data = loadParagon();
  const text = readFileSync(new URL("../src/guides/ascendancy.md", import.meta.url), "utf8").replaceAll("\r\n", "\n");
  assert.match(text, new RegExp(`the first at base level ${data.from + data.every},\\s+and the highest,\\s+level ${
    data.cap}, at base level ${data.from + data.cap * data.every}\\.`));
  assert.equal(data.fees, 1);
  const cost = (paid: number) => resetCost({ resets: FREE_RESETS, paid, week: 0 }, 0);
  assert.match(text, new RegExp(`After that a reset costs ${cost(0)} Marks, and ${cost(1) - cost(0)} more for each`));
  data.paths.forEach((path, p) => {
    const bullet = text.split(`**${path}:**`)[1].split(/\n(?:- |\n)/)[0];
    const said = bullet.replace(/\s+/g, " ").replace(/ up to/g, "").trim().replace(/\.$/, "").toLowerCase();
    assert.deepEqual(said.split(", "),
      data.nodes.slice(p * 5, p * 5 + 5).map((node) => nodeText(node, node.max).toLowerCase()), path);
  });
  assert.deepEqual(text.split("\n").filter((line) => /^\| \w+ \| \d/.test(line)), data.keystones.map((key, k) =>
    `| ${data.paths[Math.floor(k / 6)]} | ${data.keyAt[Math.floor(k % 6 / 2)]} | **${key.name}** | ${key.text} |`));
});
