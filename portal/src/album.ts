import { albumHas, cardBit } from "./events.ts";
import type { WebRequest } from "./store.ts";

/** The card album (album.txt), as deploy/bonuses/build.py exports it to bonuses.json. */
export interface AlbumData {
  /** Each set: its act (0 for the Christmas set, which comes first), name, title, regular and boss cards (a Rift
   * Collection's rare ones), and for the others the bonus it gives when full and, with boss cards, the bigger one it
   * gives with them in too. */
  sets: { act: number; name: string; title: string; regular: number[]; bosses: number[]; full?: string;
    complete?: string }[];
  /** Each act from 1: its name, title, and the bonuses it gives once every one of its sets is full. */
  acts: { name: string; title: string; bonuses: string[] }[];
  /** The headings after the acts, for the sets that belong to no act: a set's act is past the last act's. */
  groups: string[];
  /** Each card the album takes, by ID: its monster's element + 10 * its size, + 30 if an MVP drops it. */
  cards: Record<string, number>;
  /** Each kind of card bonus (album_bonuses.txt): its divisor for display, whether it shows as a cut, its capped
   * group (1 EXP, 2 Item Find, 3 Perfect Dodge, 4 movement speed), its name and its unit. */
  kinds: { div: number; less: boolean; group: number; text: string; unit: string }[];
  /** Each card's own bonuses, by ID: [kind, value at rank 1, at rank 2, ..., at rank 5]. */
  own: Record<string, number[][]>;
  elements: string[];
  /** The percent against each element with a card in, the percent against a size once `sizeCards` of its cards are
   * in, the cards for each All stats +1 from MVP cards, the cards for each EXP and Item Find +1%, the most the cards' own
   * bonuses give of each group in `kinds`, the spares a card has taken at ranks 1, 2 and 3 and at ranks 4 and 5, the
   * last two being its foil and elite copies (#158), the spares from one set that trade for a regular card of it, and
   * what an elite card adds to its card's ID in each card ID range. */
  elementBonus: number;
  sizeBonus: number;
  sizeCards: number;
  mvpCards: number;
  step: number;
  cap: number;
  rankSpares: number[];
  trade: number;
  eliteOffsets: number[];
}

/** A foil or elite copy of an album card (#158): its card, and the rank it takes the card to. */
export interface AlbumCopy {
  card: number;
  rank: number;
}

export const SIZES = ["small", "medium", "large"];

/** A set's cards: its regular ones, then its boss cards. */
export const setCards = (set: AlbumData["sets"][number]) => [...set.regular, ...set.bosses];

/** Whether a set is one of the Rift Collections, the sets of the Memory Rifts' cards (#331). */
export const isRiftSet = (data: AlbumData, set: AlbumData["sets"][number]) =>
  data.groups[set.act - data.acts.length - 1] === "Rift Collections";

/** The address of the binder, opened at a card (#137). */
export const binderHref = (card: number) => `/journal?tab=album&card=${card}#binder`;

/** What a set's boss cards are called: a Rift Collection's come from scarce monsters too (F_AlbRare). */
export const bossKind = (data: AlbumData, set: AlbumData["sets"][number]) => (isRiftSet(data, set) ? "rare" : "boss");

/** How many of a set's cards the album holds, such as "3 of 4 cards, 0 of 1 boss card". */
export function setCount(data: AlbumData, set: AlbumData["sets"][number], held: Set<number>) {
  const of = (cards: number[]) => `${cards.filter((card) => held.has(card)).length} of ${cards.length}`;
  return `${of(set.regular)} cards${set.bosses.length ? `, ${of(set.bosses)} ${bossKind(data, set)} card${
    set.bosses.length === 1 ? "" : "s"}` : ""}`;
}

/** What any set but the Christmas one gives. */
export const setGives = (data: AlbumData, set: AlbumData["sets"][number]) => `Full: ${set.full}${set.complete
  ? `; with its ${bossKind(data, set)} cards: ${set.complete}` : ""}. Title: ${set.title}.`;

/** Whether a card is an MVP's (its kind in `cards` is 30 or more). */
export const mvpCard = (data: AlbumData, card: number) => data.cards[card] >= 30;

/** The cards a set's spares trade for: its regular cards, but no MVP's, in an act's set (S_Exchange; the Christmas set
 * is an event's, so it doesn't trade). */
export const tradeCards = (data: AlbumData, set: AlbumData["sets"][number]) =>
  (set.act > 0 ? set.regular.filter((card) => !mvpCard(data, card)) : []);

/**
 * A trade a set's spares in storage can make (S_Exchange), or null if they can't make one: the card to get, a missing
 * one if there is one, and the spares that could pay for it, which never include it.
 */
export function tradeOffer(data: AlbumData, set: AlbumData["sets"][number], held: Set<number>,
  stored: Map<number, number>) {
  const spares = setCards(set).filter((card) => held.has(card))
    .flatMap((card) => Array<number>(stored.get(card) ?? 0).fill(card));
  const pays = (card: number) => spares.filter((spare) => spare !== card).length >= data.trade;
  const options = tradeCards(data, set).filter(pays);
  const want = options.find((card) => !held.has(card)) ?? options[0];
  return want === undefined ? null : { want, pay: spares.filter((spare) => spare !== want), spares: spares.length };
}

/** A card the album takes, from a form's or an address's value, or null. */
export const albumCardId = (data: AlbumData, value: unknown) =>
  (typeof value === "string" && /^\d+$/.test(value) && Object.hasOwn(data.cards, value) ? Number(value) : null);

/** The album's foils and elite cards by ID (#158), from the items copied from another ([copy, original]): an elite
 * card takes its card to rank 5, a foil to rank 4 (F_AlbCopyRank). */
export const albumCopies = (data: AlbumData, originals: [number, number][]) =>
  new Map<number, AlbumCopy>(originals.filter(([, card]) => Object.hasOwn(data.cards, card))
    .map(([copy, card]) => [copy, { card, rank: data.eliteOffsets.includes(copy - card) ? 5 : 4 }]));

/** The highest rank a card can reach: 5 when it has an elite version, in `elites`, and 4 otherwise (#158). */
export const topRank = (data: AlbumData, elites: Set<number>, card: number) =>
  data.rankSpares.length - (elites.has(card) ? 0 : 1);

/** What a copy that takes a card to `rank` is called. */
export const copyName = (rank: number) => (rank === 5 ? "elite card" : "foil");

/**
 * The web request an Album tab form asks for (#126), or null if it isn't a valid one: register or rank up one card or
 * every one in storage (an empty `card`), or rank one up to 4 or 5 with a foil or elite card (#158); trade `trade`
 * spares of a set for a card of it; or salvage some copies of a card or every spare of a card at rank 3 or higher. The
 * game checks the rest, such as what storage holds.
 */
export function albumRequest(data: AlbumData, copies: Map<number, AlbumCopy>, form: Record<string, unknown>)
  : { kind: WebRequest["kind"]; arg: string } | null {
  const card = (value: unknown) => albumCardId(data, value);
  const copy = (value: unknown) => (typeof value === "string" && /^\d+$/.test(value) && copies.has(Number(value))
    ? Number(value) : null);
  if (form.action === "register" || form.action === "rank") {
    const one = form.card === undefined || form.card === "" ? 0
      : card(form.card) ?? (form.action === "rank" ? copy(form.card) : null);
    if (one === null) return null;
    return { kind: form.action === "register" ? "AlbumRegister" : "AlbumRank", arg: one ? String(one) : "" };
  }
  if (form.action === "trade") {
    const want = card(form.want);
    const set = data.sets.find((s) => want !== null && tradeCards(data, s).includes(want));
    const spares = Array.from({ length: data.trade }, (_, i) => card(form[`spare${i + 1}`]));
    if (!set || spares.some((spare) => spare === null || spare === want || !setCards(set).includes(spare))) return null;
    return { kind: "AlbumTrade", arg: [want, ...spares].join(",") };
  }
  if (form.action === "salvage") {
    if (form.card === "rank3") return { kind: "AlbumSalvage", arg: "rank3" };
    const one = card(form.card);
    const copies = typeof form.count === "string" && /^[1-9]\d{0,4}$/.test(form.count) ? form.count : null;
    return one === null || copies === null ? null : { kind: "AlbumSalvage", arg: `${one},${copies}` };
  }
  return null;
}

/** A set's stage: 0, then 1 to 4 for each quarter of its regular cards, and 5 once its boss cards are in too
 * (F_AlbStage). */
export function setStage(set: AlbumData["sets"][number], held: Set<number>) {
  const have = set.regular.filter((card) => held.has(card)).length;
  const stage = Math.min(4, Math.floor((4 * have) / set.regular.length));
  return stage === 4 && set.bosses.length && set.bosses.every((card) => held.has(card)) ? 5 : stage;
}

/** The cards in the account's album (#AlbC, a bit for each card by F_CardBit) that it still takes. */
export const albumCards = (data: AlbumData, words: number[], ranges: [number, number][]) =>
  new Set(Object.keys(data.cards).map(Number).filter((card) => albumHas(words, ranges, card)));

/** The spares a card has taken (#AlbSpare, by bit). */
export const sparesTaken = (spares: number[], ranges: [number, number][], card: number) =>
  spares[cardBit(ranges, card)] ?? 0;

/** A card's album rank, 1 to 5, from the spares it has taken and its foil and elite copies (F_AlbRank). */
export const rankFrom = (data: AlbumData, taken: number) =>
  1 + data.rankSpares.slice(1).filter((spares) => taken >= spares).length;

/** A card's album rank, 1 to 5, from the account's #AlbSpare. */
export const cardRank = (data: AlbumData, spares: number[], ranges: [number, number][], card: number) =>
  rankFrom(data, sparesTaken(spares, ranges, card));

/** A card bonus's text at a total `value` (F_AlbBonusText): hundredths keep a leading zero and drop a trailing one. */
function kindText(kind: AlbumData["kinds"][number], value: number) {
  const v = kind.less ? -value : value;
  const amount = String(Math.abs(v) / kind.div);
  return `${kind.text} ${v < 0 ? "-" : "+"}${amount}${kind.unit}`;
}

/** One card's own bonuses at an album rank, as text (#137's binder). */
export const cardBonusTexts = (data: AlbumData, card: number, rank: number) =>
  (data.own[card] ?? []).map(([kind, ...values]) => kindText(data.kinds[kind], values[rank - 1]));

/** The cards' own bonuses at their ranks, added up by kind in kind order, with each group capped (F_AlbRecount). */
export function ownBonuses(data: AlbumData, held: Set<number>, rank: (card: number) => number) {
  const totals = new Map<number, number>();
  for (const card of held) {
    for (const [kind, ...values] of data.own[card] ?? []) {
      totals.set(kind, (totals.get(kind) ?? 0) + values[rank(card) - 1]);
    }
  }
  const room = Array<number>(5).fill(data.cap);
  return data.kinds.flatMap((kind, k) => {
    let value = totals.get(k) ?? 0;
    if (kind.group) {
      value = Math.min(value, room[kind.group]);
      room[kind.group] -= value;
    }
    return value ? [kindText(kind, value)] : [];
  });
}

/** The Christmas set's bonuses at its stage, doubled in December: half of its first and second bonus, rounded up,
 * comes a stage early, and immunity to Freezing comes with its boss cards (album.txt's OnPCStatCalcEvent). The
 * Present's chance, in hundredths of a percent in the script, has no total to join. */
export function christmasBonuses(stage: number, december: boolean) {
  const x = december ? 2 : 1;
  const half = (stage >= 1 ? 1 : 0) + (stage >= 2 ? 1 : 0);
  const full = (stage >= 3 ? 1 : 0) + (stage >= 4 ? 1 : 0);
  const races = Math.floor((10 * x * half + 1) / 2);
  const healing = Math.floor((20 * x * full + 1) / 2);
  const present = Math.floor((100 * x * full + 1) / 2) / 100;
  return [...(half ? [`Damage against Demi-Humans +${races}%`, `Damage against Formless +${races}%`] : []),
    ...(full ? [`a ${present}% chance on each kill of a Christmas Present`, `HP from healing items +${healing}%`,
      `SP from healing items +${healing}%`] : []),
    ...(stage === 5 ? ["immunity to Freezing"] : [])];
}

/** The account's album: each set's stage, the elements it has a card of, its cards of each size, its MVP cards, the
 * Christmas set's bonuses, the cards' own, and every bonus it gives (album.txt's OnPCStatCalcEvent). */
export function albumBonuses(data: AlbumData, held: Set<number>, rank: (card: number) => number, december: boolean) {
  const stages = data.sets.map((set) => setStage(set, held));
  const tier = (s: number) => (stages[s] === 5 ? 3 : Math.floor(stages[s] / 2));
  const sets = data.sets.flatMap((set, s) => (s === 0 || tier(s) < 2 ? []
    : [tier(s) === 3 ? set.complete ?? set.full! : set.full!]));
  const acts = data.acts.flatMap((act, a) =>
    (data.sets.every((set, s) => set.act !== a + 1 || tier(s) >= 2) ? act.bonuses : []));
  const kinds = [...held].map((card) => data.cards[card]);
  const elements = data.elements.filter((_, e) => kinds.some((v) => v % 10 === e));
  const sizes = SIZES.map((_, z) => kinds.filter((v) => Math.floor(v / 10) % 3 === z).length);
  const mvps = kinds.filter((v) => v >= 30).length;
  const count = Math.floor(held.size / data.step);
  const christmas = christmasBonuses(stages[0], december);
  const own = ownBonuses(data, held, rank);
  return {
    stages, elements, sizes, mvps, christmas, own,
    texts: [...christmas, ...sets, ...acts,
      ...elements.map((element) => `Damage against the ${element} element +${data.elementBonus}%`),
      ...SIZES.filter((_, z) => sizes[z] >= data.sizeCards)
        .map((size) => `Damage against ${size} monsters +${data.sizeBonus}%`),
      `All stats +${Math.floor(mvps / data.mvpCards)}`, `EXP +${count}%`, `Item Find +${count}%`, ...own],
  };
}
