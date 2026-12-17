import { html, raw } from "hono/html";
import { albumBonuses, SIZES } from "./album.ts";
import {
  bestiaryBonus, bonusText, bonusTotals, boonRewards, collectionBonuses, hallBonuses, LEGACY_LAST, legacyBonuses,
  legacyNeed, legacyNext, marksmanBonuses, marksmanRank, masteryBonuses, masteryLines, paragonBonuses, signed,
  trainingBonuses, trophyBonus, trophyRaces, type BonusData, type BonusSource, type CollectionCounts,
} from "./bonuses.ts";
import { bonusesAt, levelText, MAX_LEVEL, type HallData } from "./hall.ts";
import {
  bestiaryTier, devotedCounts, mapStars, streakBonus, streakLeft, type JournalData, type JournalRecord,
} from "./journal.ts";
import { JOURNAL_STYLE, meter, REGION_NAMES } from "./journalViews.ts";
import { paragonLevel, type ParagonData } from "./paragon.ts";
import type { AccountCharacter, HallRecord, OwnParagonCharacter, Streak } from "./store.ts";
import { count } from "./views.ts";

const STYLE = `
  .bonus-grid { display: grid; gap: 1rem; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); }
  .bonus-grid .card { margin: 0; }
  .bonus-grid ul { margin: .4rem 0 0; padding-left: 1.1rem; font-size: .9rem; }
  .bonus-grid li.left { color: var(--muted); }
  .bonus-grid .wide { grid-column: 1 / -1; }
`;

/** What the Bonuses page shows: the account's lasting progress, and the picked character's own. */
export interface BonusesView {
  characters: AccountCharacter[];
  /** The picked character, or null when the account has none. */
  character: AccountCharacter | null;
  /** The picked character's Paragon board, or null when it isn't at Paragon. */
  paragon: OwnParagonCharacter | null;
  legacy: { level: number; xp: number };
  /** #Mastery: each class line's rank, by index. */
  mastery: number[];
  /** #Honor: each Honor earned, by ID. */
  honors: number[];
  hall: HallRecord;
  /** Whether the account has each of the Guild Hall's trophies. */
  trophies: boolean[];
  /** The account's bestiary and Map Stars, and its characters' hunting streaks as of their last saves. */
  journal: JournalRecord;
  streaks: Streak[];
  /** The time, in Unix seconds, for the streaks' time left. */
  now: number;
  collections: CollectionCounts;
  /** #MarkXP: the account's Marksman XP. */
  marksmanXp: number;
  /** The quests the picked character has finished, by ID. */
  quests: Set<number>;
  /** The picked character's full training: JobTrained (a bit for each first class left at job level 50) and
   * JobTrainedCls (that class). */
  training: { trained: number; cls: number };
  /** The cards in the account's album, and each one's album rank. */
  album: { held: Set<number>; rank: (card: number) => number };
  /** Whether it's December, when the Christmas set's bonuses double. */
  december: boolean;
}

/** The sources the totals add up: the account's systems, then the character's own, named for the character. */
function sources(data: BonusData, paragon: ParagonData, hall: HallData, view: BonusesView): BonusSource[] {
  const found: BonusSource[] = [
    { name: "Legacy", texts: legacyBonuses(data, view.legacy.level) },
    { name: "Class Mastery", texts: masteryBonuses(data, view.mastery) },
    { name: "Guild Hall", texts: hallBonuses(hall, view.hall.levels, view.trophies) },
    { name: "Bestiary", texts: [bestiaryBonus(view.journal.mastered)] },
    { name: "Collections", texts: collectionBonuses(view.collections) },
    { name: "Marksman (ranged weapons)", texts: marksmanBonuses(marksmanRank(data, view.marksmanXp)) },
    { name: "Card album", texts: albumBonuses(data.album, view.album.held, view.album.rank, view.december).texts },
  ];
  if (view.character) {
    found.push({ name: `${view.character.name}'s quests`, texts: boonRewards(data, view.quests) });
    found.push({ name: `${view.character.name}'s full training`,
      texts: trainingBonuses(data, view.training.trained, view.training.cls) });
  }
  if (view.character && view.paragon) {
    found.push({ name: `${view.character.name}'s Honors`,
      texts: data.honors.filter((honor) => view.honors[honor.id]).map((honor) => honor.bonus) });
    found.push({ name: `${view.character.name}'s Paragon board`, texts: paragonBonuses(paragon, view.paragon.ranks) });
  }
  return found;
}

/** Each bonus summed over every source, with where it comes from. */
function totalsCard(data: BonusData, paragon: ParagonData, hall: HallData, view: BonusesView) {
  const totals = bonusTotals(sources(data, paragon, hall, view));
  return html`<section class="card" id="totals"><h2>Totals</h2>
    <p class="muted">What your progress adds on top of gear and cards, as the game last saved it.
      ${view.character ? `Sources named for ${view.character.name} count only for `
        + `${view.character.name}.` : ""}</p>
    ${totals.length ? html`<table class="data"><thead><tr><th>Bonus</th><th>From</th></tr></thead><tbody>
      ${totals.map((total) => html`<tr><td><strong>${bonusText(total)}</strong></td>
        <td>${total.parts.map((part) => `${part.name} ${signed(part.amount, total.percent)}`).join(", ")}</td></tr>`)}
      </tbody></table>`
      : html`<p class="muted">None yet: every card below adds to this as you progress.</p>`}
  </section>`;
}

/** Legacy: the level, the XP to the next, the next bonus, the bonuses so far and the milestones. */
function legacyCard(data: BonusData, { level, xp }: BonusesView["legacy"]) {
  const need = legacyNeed(level + 1);
  const next = legacyNext(data, level);
  const bonuses = legacyBonuses(data, level);
  return html`<section class="card"><h3>Legacy</h3>
    <div><strong>Level ${level}</strong>${level >= 100 ? " (Legend)" : ""}, for the whole account</div>
    ${meter(xp, need, `${count(xp)} of ${count(need)} Legacy XP`)}
    <div class="muted">${count(xp)} / ${count(need)} XP to level ${level + 1}</div>
    <p>${next ? `Next: ${next.reward} at level ${next.level}. The last bonus comes at level ${LEGACY_LAST}, `
      + `${LEGACY_LAST - level} level${LEGACY_LAST - level === 1 ? "" : "s"} to go.` : "Every Legacy bonus is earned."}
    </p>
    ${bonuses.length ? html`<div class="muted">So far:</div><ul>${bonuses.map((text) => html`<li>${text}</li>`)}</ul>`
      : ""}
    <div class="muted">Milestones:</div>
    <ul>${data.legacy.milestones.map((text, i) => html`<li${level >= (i + 1) * 10 ? "" : raw(' class="left"')}>Level
      ${(i + 1) * 10}: ${text}</li>`)}</ul>
  </section>`;
}

/** Class Mastery: the ranks earned of the most, and each line's rank, bonus and perk. */
function masteryCard(data: BonusData, ranks: number[]) {
  const lines = masteryLines(data, ranks);
  const earned = lines.reduce((sum, line) => sum + line.rank, 0);
  return html`<section class="card"><h3>Class Mastery</h3>
    <div><strong>${earned} of ${lines.length * 3} ranks</strong>, for the whole account</div>
    ${meter(earned, lines.length * 3, `${earned} of ${lines.length * 3} ranks`)}
    <ul>${lines.map((line) => html`<li${line.rank ? "" : raw(' class="left"')}><strong>${line.name}</strong>, rank
      ${line.rank} of 3: ${line.bonus ?? `none yet (up to ${line.most})`}${line.rank >= 3 ? `, and ${line.perk}`
        : line.rank ? ` (rank 3: ${line.perk})` : ""}</li>`)}</ul>
  </section>`;
}

/** Honors: each one earned or how to earn it, and whether the picked character can use them. */
function honorsCard(data: BonusData, view: BonusesView) {
  const earned = data.honors.filter((honor) => view.honors[honor.id]).length;
  const name = view.character?.name;
  const ready = name ? `, and ${name} ${view.paragon ? "is" : "isn't yet"}` : "";
  return html`<section class="card"><h3>Honors</h3>
    <div><strong>${earned} of ${data.honors.length}</strong> earned</div>
    <p class="muted">Honors work only on characters at Paragon${ready}.</p>
    <ul>${data.honors.map((honor) => html`<li${view.honors[honor.id] ? "" : raw(' class="left"')}><strong>${honor.name}
      </strong>: ${honor.bonus}${view.honors[honor.id] ? "" : `. ${honor.how}.`}</li>`)}</ul>
  </section>`;
}

/** The picked character's Paragon board: its level, points spent and bonuses. */
function paragonCard(paragon: ParagonData, view: BonusesView) {
  const name = view.character?.name ?? "";
  if (!view.paragon) {
    return html`<section class="card"><h3>Paragon board</h3>
      <p class="muted">${name ? `${name} isn't at Paragon yet.` : "Make a character to see its Paragon board."} The
        board opens at base level 99 and the highest job level.</p></section>`;
  }
  // The stored level lags the XP until the next kill or @paragon, as on the Paragon page.
  const level = paragonLevel(paragon, view.paragon.level, view.paragon.xp);
  const spent = view.paragon.ranks.reduce((sum, rank) => sum + rank, 0);
  const most = paragon.nodes.reduce((sum, node) => sum + node.max, 0);
  const bonuses = paragonBonuses(paragon, view.paragon.ranks);
  return html`<section class="card"><h3>Paragon board</h3>
    <div><strong>${name}: Paragon level ${level}</strong> of ${paragon.cap}</div>
    ${meter(spent, most, `${spent} of ${most} points spent`)}
    <div class="muted">${spent} of ${most} points spent, ${Math.max(0, level - spent)} to spend.</div>
    ${bonuses.length ? html`<ul>${bonuses.map((text) => html`<li>${text}</li>`)}</ul>` : ""}
    <p><a href="/paragon">Spend points on the Paragon page</a></p>
  </section>`;
}

/** The Guild Hall: each building's level, bonuses so far and next level, and the trophy room. */
function hallCard(hall: HallData, record: HallRecord, have: boolean[]) {
  const trophies = have.filter(Boolean).length;
  const nextStep = (trophyBonus(hall, trophies) + 1) * hall.trophyStep;
  const races = trophyRaces(hall, have);
  return html`<section class="card"><h3>Guild Hall</h3>
    <ul>${hall.names.map((name, b) => {
      const level = record.levels[b];
      const sofar = bonusesAt(hall, b, level);
      return html`<li${level ? "" : raw(' class="left"')}><strong>${name}</strong>, level ${level} of
        ${MAX_LEVEL}${sofar.length ? `: ${sofar.join(", ")}` : ""}${level < MAX_LEVEL
          ? `. Next: ${levelText(hall, b, level + 1)}` : ""}</li>`;
    })}
      <li><strong>Trophies</strong>, ${trophies} of ${hall.trophies.length}: damage against bosses
        +${trophyBonus(hall, trophies)}%${nextStep <= hall.trophies.length ? `, +1% more at ${nextStep}` : ""}. Each
        trophy also adds damage against its boss's race, +2% for an MVP and +1% for any other boss${races.length
          ? `: ${races.map(({ race, pct }) => `${race} +${pct}%`).join(", ")}` : ""}</li></ul>
    <p><a href="/hall">Donate on the Guild Hall page</a></p>
  </section>`;
}

/** The Collector's log: uniques, set items and cards, each with its bonus and the next step. */
function collectionsCard(data: BonusData, counts: CollectionCounts) {
  const [stats, atk, , find] = collectionBonuses(counts);
  const nextUniques = (Math.floor(counts.uniques / 10) + 1) * 10;
  const nextCards = (Math.floor(counts.cards / 25) + 1) * 25;
  return html`<section class="card"><h3>Collections</h3>
    <p class="muted">The Collector in each camp logs every unique, set item and card your account finds.</p>
    <ul><li><strong>Uniques</strong>, ${count(counts.uniques)} of ${count(data.collections.uniques)}: ${stats}${
      nextUniques <= data.collections.uniques ? `, +1 more at ${count(nextUniques)}` : ""}</li>
      <li><strong>Set items</strong>, ${counts.setItems} of ${data.collections.setItems}, with ${counts.sets} of
        ${data.collections.sets} sets full: ${find}, +3% for each full set</li>
      <li><strong>Cards</strong>, ${count(counts.cards)}: ${atk.replace("ATK", "ATK and MATK")}, +1% more at
        ${count(nextCards)}</li></ul>
  </section>`;
}

/** Marksman: the rank, the XP to the next and what the rank gives with a ranged weapon. */
function marksmanCard(data: BonusData, xp: number) {
  const rank = marksmanRank(data, xp);
  const next = data.marksman.need[rank];
  const bonuses = marksmanBonuses(rank);
  return html`<section class="card"><h3>Marksman</h3>
    <div><strong>Rank ${rank}, ${data.marksman.titles[rank - 1]}</strong>, for the whole account</div>
    ${next === undefined ? html`<div class="muted">${count(xp)} Marksman XP, the highest rank.</div>`
      : html`${meter(xp, next, `${count(xp)} of ${count(next)} Marksman XP`)}
        <div class="muted">${count(xp)} / ${count(next)} Marksman XP to ${data.marksman.titles[rank]}</div>`}
    <p>${bonuses.length ? `With a bow, instrument, whip or gun in hand, or any weapon for a Ninja: ${bonuses.join(
      " and ")}.` : "From rank 2, a bow, instrument, whip or gun in hand (or any weapon, for a Ninja) gives ranged "
      + "damage +1% a rank, and HIT +5 from rank 4."} Marksman XP comes from kills with a ranged weapon, the
      Armory's trials and act materials donated at the Armory.</p>
  </section>`;
}

/** The picked character's quest rewards that last: each done, or still to do. */
function questsCard(data: BonusData, view: BonusesView) {
  const name = view.character?.name;
  return html`<section class="card"><h3>Quest rewards</h3>
    <p class="muted">${name ? `Rewards that last, for ${name}, who keeps them through job changes and rebirth.`
      : "Make a character to see its quest rewards."}</p>
    <ul>${data.boons.map((boon) => html`<li${view.quests.has(boon.quest) ? "" : raw(' class="left"')}><strong>
      ${boon.title}</strong>: ${boon.reward}${view.quests.has(boon.quest) ? "" : ", not done yet"}</li>`)}</ul>
  </section>`;
}

/** The picked character's full training: what it keeps, or how to earn it. */
function trainingCard(data: BonusData, view: BonusesView) {
  const name = view.character?.name;
  const { trained, cls } = view.training;
  const bonuses = trainingBonuses(data, trained, cls);
  const how = "A character that leaves its first class at job level 50 keeps that class's job bonus stats for good, "
    + "plus a bonus that suits the class, such as Max HP +3% for a Swordman. Leaving the transcendent first class at "
    + "job level 50 adds that bonus again.";
  return html`<section class="card"><h3>Full training</h3>
    <p>${name && bonuses.length ? `${name} left ${data.training[cls - 1].name} fully trained${trained === 3
      ? " both times" : ""}: ${bonuses.join(", ")}.` : name ? `${name} hasn't left a first class fully trained.`
      : "Make a character to see its full training."}</p>
    <p class="muted">${how}</p>
  </section>`;
}

/** The card album: each act's sets, those under the headings after the acts, the Christmas set, the bonuses of every
 * card and each card's own. */
function albumCard(data: BonusData, view: BonusesView) {
  const album = data.album;
  const { held, rank } = view.album;
  const { stages, elements, sizes, mvps, christmas, own } = albumBonuses(album, held, rank, view.december);
  const has = (cards: number[]) => cards.filter((card) => held.has(card)).length;
  const full = (s: number) => stages[s] >= 4;
  const xmas = album.sets[0];
  return html`<section class="card wide"><h3>Card album</h3>
    <div><strong>${count(held.size)} card${held.size === 1 ? "" : "s"}</strong> in your album, for the whole
      account</div>
    <p class="muted">The Album Keeper in each camp binds monster cards into your album for good. An act's set
      gives its bonus once all its regular cards are in, and half again with its boss cards; an act gives its own once
      every one of its sets is full. The Christmas set's bonuses build up as its cards come in.</p>
    <ul>${[...album.acts, ...album.groups].map((act, a) => {
      const sets = album.sets.map((set, s) => ({ set, s })).filter(({ set }) => set.act === a + 1);
      const done = sets.filter(({ s }) => full(s)).length;
      return html`<li${done === sets.length ? "" : raw(' class="left"')}><strong>${typeof act === "string" ? act
        : act.name}</strong>, ${done} of ${sets.length} sets full: ${typeof act === "string"
        ? "these sets belong to no act" : `${act.bonuses.join(", ")} and the title ${act.title}`}
        <details><summary>Its sets</summary><ul>${sets.map(({ set, s }) => html`<li${full(s) ? ""
          : raw(' class="left"')}><strong>${set.name}</strong>, ${has(set.regular)} of ${set.regular.length}
          cards${set.bosses.length ? `, ${has(set.bosses)} of ${set.bosses.length} boss card${set.bosses.length === 1
            ? "" : "s"}` : ""}: ${set.full}${set.complete ? ` (${set.complete} with the boss cards)` : ""}</li>`)}
        </ul></details></li>`;
    })}
      <li${christmas.length ? "" : raw(' class="left"')}><strong>${xmas.name}</strong>, ${has(xmas.regular)} of
        ${xmas.regular.length} cards, ${has(xmas.bosses)} of ${xmas.bosses.length} boss cards: ${christmas.length
          ? `${christmas.join(", ")}${view.december ? ", the amounts doubled in December" : ""}` : "nothing yet"}</li>
      <li><strong>Elements</strong>, +${album.elementBonus}% damage against each element you have a card of:
        ${elements.length ? elements.join(", ") : "none yet"}</li>
      <li><strong>Sizes</strong>, +${album.sizeBonus}% damage against monsters of a size once ${album.sizeCards} of
        its cards are in: ${SIZES.map((size, z) => `${sizes[z]} ${size}`).join(", ")}</li>
      <li><strong>MVP cards</strong>, ${mvps}: All stats +${Math.floor(mvps / album.mvpCards)}, +1 for every
        ${album.mvpCards}</li>
      <li><strong>Card count</strong>, ${count(held.size)}: EXP and Item Find +${Math.floor(held.size / album.step)}%,
        +1% for every ${album.step} cards</li>
    </ul>
    <details><summary>Each card's own bonus, added up (${own.length})</summary>
      ${own.length ? html`<ul>${own.map((text) => html`<li>${text}</li>`)}</ul>` : html`<p class="muted">None
        yet.</p>`}
      <p class="muted">Spare copies rank a card up to 3, then a foil copy to 4 and an elite copy to 5, each rank raising
        its bonus. EXP and Item Find from cards stop at +${album.cap}% each.</p></details>
  </section>`;
}

/** The bestiary's tiers, each with what it gives against its monster, and the Devoted and Exalted areas. */
function bestiaryCard(journal: JournalData, record: JournalRecord) {
  const { bestiary, stars } = journal;
  const counts = bestiary.tierNames.map(() => 0);
  for (const monster of bestiary.monsters) {
    counts[bestiaryTier(bestiary, monster, record.kills.get(monster.id) ?? 0).tier]++;
  }
  const { drop, damage, defense, exp, elite } = bestiary.bonuses;
  const perks = (t: number) => [drop[t] ? `its drops +${drop[t]}%` : "", damage[t] ? `damage to it +${damage[t]}%` : "",
    defense[t] ? `damage from it -${defense[t]}%` : "", exp[t] ? `EXP from it +${exp[t]}%` : "",
    elite[t] ? `its elite spawns +${elite[t]}%` : ""].filter(Boolean);
  const { devoted, exalted } = devotedCounts(record);
  return html`<section class="card"><h3>Bestiary</h3>
    <p class="muted">What you get against a monster once your account's kills of it reach each tier.</p>
    <ul>${bestiary.tierNames.slice(1).map((name, i) => html`<li${counts[i + 1] ? "" : raw(' class="left"')}>
      <strong>${name}</strong>, ${count(counts[i + 1])} monster${counts[i + 1] === 1 ? "" : "s"}${perks(i + 1).length
        ? `: ${perks(i + 1).join(", ")}` : ""}</li>`)}
      <li${devoted ? "" : raw(' class="left"')}><strong>Devoted areas</strong>, ${devoted} (${exalted} Exalted): their
        elites come 100% more often (200% in Exalted ones) on top of your other elite boosts, their rare spawns
        return in half the time, and hunting streaks there reach +${stars.streakMaxDevoted}%</li></ul>
    <p><a href="/journal?tab=bestiary">See each monster in the Journal</a></p>
  </section>`;
}

/** Map Stars: in each region, the maps mastered, the stars earned and the drops they add on its maps. */
function starsCard(journal: JournalData, record: JournalRecord) {
  const { stars } = journal;
  const regions = REGION_NAMES.map((name, region) => {
    const maps = stars.maps.filter((map) => map.region === region).map((map) => mapStars(stars, map,
      record.stars.get(map.map), record.kills, (record.regions >> region & 1) === 1));
    const drops = maps.map((map) => map.drops);
    return { name, maps, earned: maps.reduce((sum, map) => sum + map.stars.filter((s) => s.earned).length, 0),
      total: maps.reduce((sum, map) => sum + map.stars.length, 0), mastered: maps.filter((map) => map.mastered).length,
      low: Math.min(...drops), high: Math.max(...drops) };
  }).filter((region) => region.maps.length);
  return html`<section class="card"><h3>Map Stars</h3>
    <p class="muted">Each star raises every drop on its map by ${stars.drop}% (Conqueror ${stars.drop
      + stars.conquerorDrop}%). Mastering the map adds ${stars.masteredDrop}%, and mastering every map of a region adds
      ${stars.regionDrop}% more on all of them.</p>
    <ul>${regions.map((region) => html`<li${region.earned ? "" : raw(' class="left"')}><strong>${region.name}</strong>,
      ${region.earned} of ${region.total} stars, ${region.mastered} of ${region.maps.length} maps mastered: ${
        region.high ? `drops ${region.low === region.high ? "+" : "up to +"}${region.high}% on its maps`
          : "no drop bonus yet"}</li>`)}</ul>
    <p><a href="/journal?tab=stars">See each map in the Journal</a></p>
  </section>`;
}

/** The picked character's hunting streaks still running, each with its drop bonus and the minutes it has left. */
function streaksCard(journal: JournalData, view: BonusesView) {
  const { stars } = journal;
  const name = view.character?.name;
  const running = view.streaks.filter((streak) => streak.name === name)
    .map((streak) => ({ ...streak, left: streakLeft(stars, streak, view.now) })).filter((streak) => streak.left > 0);
  return html`<section class="card"><h3>Hunting streaks</h3>
    <p class="muted">Every ${stars.streakStep} kills on one star map add 1% to its drops, up to ${stars.streakMax}%
      (${stars.streakMaxDevoted}% on a Devoted area), for an hour of play after the last kill there.</p>
    ${running.length ? html`<ul>${running.map((streak) => {
      const minutes = Math.ceil(streak.left / 60);
      return html`<li><strong>${stars.maps.find((map) => map.map === streak.map)?.name ?? streak.map}</strong>,
        ${count(streak.kills)} kill${streak.kills === 1 ? "" : "s"}: drops +${streakBonus(stars, streak.kills,
          (view.journal.devoted.get(streak.map) ?? 0) > 0)}%, ${minutes} minute${minutes === 1 ? "" : "s"}
        left${streak.loggedOut && !streak.online ? ", paused while logged out" : ""}</li>`;
    })}</ul>`
      : html`<p>${name ? `${name} has no hunting streak running.`
        : "Make a character to see its hunting streaks."}</p>`}
  </section>`;
}

/** The bonuses that work only on certain maps or against certain monsters, apart from the totals. */
function placesSection(journal: JournalData, view: BonusesView) {
  return html`<section class="card" id="places"><h2>Only on certain maps or monsters</h2>
    <p class="muted">These aren't in the totals, since each works only where its card says. Labyrinth Favors aren't
      listed: they work only inside a run.</p>
    <div class="bonus-grid">${bestiaryCard(journal, view.journal)}${starsCard(journal, view.journal)}
      ${streaksCard(journal, view)}</div>
  </section>`;
}

/** The Bonuses page: a character picker, the totals and a card for each system. */
export function bonusesPage(data: BonusData, paragon: ParagonData, hall: HallData, journal: JournalData,
  view: BonusesView) {
  return html`<style>${raw(JOURNAL_STYLE)}${raw(STYLE)}</style>
    <section class="card">
      <p>Most of these bonuses are for the whole account. Quest rewards, full training and the Paragon board are
        each character's own, and Honors, though the account earns them, work only on characters at Paragon.
        ${view.characters.length > 1 ? "Pick a character to see its own." : ""}</p>
      ${view.characters.length ? html`<nav class="journal-filters" aria-label="Character">${view.characters.map((ch) =>
        html`<a href="/bonuses?char=${ch.charId}"${ch.charId === view.character?.charId
          ? raw(' class="here" aria-current="page"') : ""}>${ch.name}</a>`)}</nav>` : ""}
    </section>
    ${totalsCard(data, paragon, hall, view)}
    <div class="bonus-grid">${legacyCard(data, view.legacy)}${masteryCard(data, view.mastery)}
      ${honorsCard(data, view)}${paragonCard(paragon, view)}${hallCard(hall, view.hall, view.trophies)}
      ${collectionsCard(data, view.collections)}${marksmanCard(data, view.marksmanXp)}${questsCard(data, view)}
      ${trainingCard(data, view)}${albumCard(data, view)}</div>
    ${placesSection(journal, view)}`;
}
