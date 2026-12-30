import assert from "node:assert/strict";
import { test } from "node:test";
import {
  albumBonuses, albumCards, albumCopies, albumRequest, cardBonusTexts, cardRank, christmasBonuses, ownBonuses, setCount,
  setGives, setStage, topRank, tradeOffer,
  type AlbumData,
} from "../src/album.ts";
import { loadEvents } from "../src/events.ts";

// A Christmas set, an act of two sets (one with a boss card) and four kinds of card bonus.
const ALBUM: AlbumData = {
  sets: [
    { act: 0, name: "Christmas", title: "Santa's Helper", regular: [1, 2, 3, 4], bosses: [5] },
    { act: 1, name: "Road", title: "Roadwarden", regular: [11, 12, 13, 14], bosses: [15],
      full: "+4% damage against Insects", complete: "+6% damage against Insects" },
    { act: 1, name: "Den", title: "Broodbane", regular: [21, 22], bosses: [], full: "+20% resistance to Poison" },
    // Under the heading after the acts, so it belongs to no act.
    { act: 2, name: "Ember Road", title: "Emberwalker", regular: [31], bosses: [], full: "ATK +2%" },
  ],
  acts: [{ name: "Greenwood", title: "Warden", bonuses: ["EXP +5%", "Max HP +3%"] }],
  groups: ["Emberfall"],
  // 11 and 12 are Fire, small and medium; 15 is a Dark MVP card; the rest are small.
  cards: { 1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 11: 3, 12: 13, 13: 1, 14: 1, 15: 37, 21: 0, 22: 0, 31: 0 },
  kinds: [{ div: 1, less: false, group: 0, text: "STR", unit: "" },
    { div: 100, less: false, group: 0, text: "Poison resistance", unit: "%" },
    { div: 1, less: false, group: 1, text: "EXP from Brutes", unit: "%" },
    { div: 1, less: true, group: 0, text: "Damage from Insects", unit: "%" }],
  own: { 11: [[0, 1, 2, 3, 4, 5], [1, 150, 300, 450, 600, 750]], 12: [[2, 20, 25, 30, 35, 40]],
    13: [[2, 10, 12, 15, 20, 25], [3, 3, 6, 9, 12, 15]] },
  elements: ["Neutral", "Water", "Earth", "Fire", "Wind", "Poison", "Holy", "Dark", "Ghost", "Undead"],
  elementBonus: 3, sizeBonus: 5, sizeCards: 2, mvpCards: 1, step: 2, cap: 25, rankSpares: [0, 1, 3, 4, 5], trade: 3,
  eliteOffsets: [80000, 20000],
};
// The same album with a Rift Collection as its only set.
const RIFTS: AlbumData = { ...ALBUM, groups: ["Rift Collections"], sets: [{ act: 2, name: "Of a Feather",
  title: "Feather Friend", regular: [31], bosses: [32, 33], full: "FLEE +8", complete: "FLEE +12" }] };
// Card 11's foil and elite card.
const COPIES = new Map([[70011, { card: 11, rank: 4 }], [80011, { card: 11, rank: 5 }]]);

test("setStage_ShouldCountQuartersAndTheBossCards_WhenGivenCards", () => {
  assert.equal(setStage(ALBUM.sets[1], new Set([11])), 1);
  assert.equal(setStage(ALBUM.sets[1], new Set([11, 12, 13, 14])), 4);
  assert.equal(setStage(ALBUM.sets[1], new Set([11, 12, 13, 14, 15])), 5);
  assert.equal(setStage(ALBUM.sets[2], new Set([21, 22])), 4);
});

test("setCount_ShouldCountRareCardsInPlaceOfBossCards_WhenGivenARiftCollection", () => {
  const [, road, den] = ALBUM.sets;
  assert.equal(setCount(ALBUM, road, new Set([11, 15])), "1 of 4 cards, 1 of 1 boss card");
  assert.equal(setCount(ALBUM, den, new Set([11, 15])), "0 of 2 cards");
  assert.equal(setCount(RIFTS, RIFTS.sets[0], new Set([31])), "1 of 1 cards, 0 of 2 rare cards");
});

test("setGives_ShouldNameTheCardsThatRaiseTheBonus_WhenGivenEachKindOfSet", () => {
  const [, road, den] = ALBUM.sets;
  assert.equal(setGives(ALBUM, road),
    "Full: +4% damage against Insects; with its boss cards: +6% damage against Insects. Title: Roadwarden.");
  assert.equal(setGives(ALBUM, den), "Full: +20% resistance to Poison. Title: Broodbane.");
  assert.equal(setGives(RIFTS, RIFTS.sets[0]),
    "Full: FLEE +8; with its rare cards: FLEE +12. Title: Feather Friend.");
});

test("christmasBonuses_ShouldGiveHalfEarlyAndDoubleInDecember_WhenGivenAStage", () => {
  assert.deepEqual(christmasBonuses(0, true), []);
  assert.deepEqual(christmasBonuses(1, false), ["Damage against Demi-Humans +5%", "Damage against Formless +5%"]);
  assert.deepEqual(christmasBonuses(3, false), ["Damage against Demi-Humans +10%", "Damage against Formless +10%",
    "a 0.5% chance on each kill of a Christmas Present", "HP from healing items +10%", "SP from healing items +10%"]);
  assert.deepEqual(christmasBonuses(4, false), ["Damage against Demi-Humans +10%", "Damage against Formless +10%",
    "a 1% chance on each kill of a Christmas Present", "HP from healing items +20%", "SP from healing items +20%"]);
  assert.deepEqual(christmasBonuses(5, true), ["Damage against Demi-Humans +20%", "Damage against Formless +20%",
    "a 2% chance on each kill of a Christmas Present", "HP from healing items +40%", "SP from healing items +40%",
    "immunity to Freezing"]);
});

test("ownBonuses_ShouldAddEachKindAtItsRankAndCapExp_WhenGivenCards", () => {
  const rank = (card: number) => (card === 11 ? 2 : 1);
  assert.deepEqual(ownBonuses(ALBUM, new Set([11, 12, 13]), rank),
    ["STR +2", "Poison resistance +3%", "EXP from Brutes +25%", "Damage from Insects -3%"]);
  assert.deepEqual(ownBonuses(ALBUM, new Set([11]), () => 1), ["STR +1", "Poison resistance +1.5%"]);
});

// The game's card ID ranges (album.txt's $@CardFirst and $@CardLast): 4801 is bit 800, 63001 bit 999 and 64201 bit 3996.
const RANGES = loadEvents().cardRanges;

test("cardRank_ShouldCountSparesByCardBit_WhenGivenSpares", () => {
  // 4803 (bit 802) has its foil in too, and 4804 (bit 803) its foil and elite card.
  const spares = Object.assign(Array(3997).fill(0), { 800: 1, 802: 4, 803: 5, 999: 3, 3996: 1 });
  assert.deepEqual([4802, 4801, 63001, 4803, 4804, 64201].map((card) => cardRank(ALBUM, spares, RANGES, card)),
    [1, 2, 3, 4, 5, 2]);
});

test("cardBonusTexts_ShouldDescribeOneCardsBonusesAtARank_WhenGivenARank", () => {
  assert.deepEqual(cardBonusTexts(ALBUM, 11, 1), ["STR +1", "Poison resistance +1.5%"]);
  assert.deepEqual(cardBonusTexts(ALBUM, 13, 5), ["EXP from Brutes +25%", "Damage from Insects -15%"]);
  assert.deepEqual(cardBonusTexts(ALBUM, 21, 1), []);
});

test("albumCopies_ShouldKeepCopiesOfAlbumCardsWithTheRankEachGives_WhenGivenCopiedItems", () => {
  // 1201 is a copy of an item the album doesn't take, such as a unique with more slots.
  assert.deepEqual(albumCopies(ALBUM, [[70011, 11], [80011, 11], [70012, 12], [1201, 1200]]),
    new Map([...COPIES, [70012, { card: 12, rank: 4 }]]));
});

test("topRank_ShouldBeFiveOnlyForCardsWithAnEliteVersion_WhenGivenCards", () => {
  assert.deepEqual([11, 12].map((card) => topRank(ALBUM, new Set([11]), card)), [5, 4]);
});

test("albumCards_ShouldSkipCardsTheAlbumNoLongerTakes_WhenGivenAlbumBits", () => {
  // Bits 25 to 27 of word 25 hold 4801, 4802 and 4803; the album takes only the first two.
  const words = [...Array(25).fill(0), 0b111 << 25];
  assert.deepEqual([...albumCards({ ...ALBUM, cards: { 4801: 0, 4802: 0 } }, words, RANGES)], [4801, 4802]);
});

// The Ember Road set, which belongs to no act, is empty and doesn't hold back the act's bonus.
test("albumBonuses_ShouldGiveTheSetsActsAndEveryCardsBonuses_WhenGivenAFullAct", () => {
  const { texts, mvps, elements, sizes } = albumBonuses(ALBUM, new Set([11, 12, 13, 14, 15, 21, 22]), () => 1, false);
  assert.equal(mvps, 1);
  assert.deepEqual(elements, ["Neutral", "Water", "Fire", "Dark"]);
  assert.deepEqual(sizes, [6, 1, 0]);
  assert.deepEqual(texts, ["+6% damage against Insects", "+20% resistance to Poison", "EXP +5%", "Max HP +3%",
    "Damage against the Neutral element +3%", "Damage against the Water element +3%",
    "Damage against the Fire element +3%", "Damage against the Dark element +3%", "Damage against small monsters +5%",
    "All stats +1", "EXP +3%", "Item Find +3%", "STR +1", "Poison resistance +1.5%", "EXP from Brutes +25%",
    "Damage from Insects -3%"]);
});

test("albumRequest_ShouldGiveTheGamesRequest_WhenGivenEachKindOfAlbumForm", () => {
  assert.deepEqual(albumRequest(ALBUM, COPIES, { action: "register" }), { kind: "AlbumRegister", arg: "" });
  assert.deepEqual(albumRequest(ALBUM, COPIES, { action: "register", card: "12" }),
    { kind: "AlbumRegister", arg: "12" });
  assert.deepEqual(albumRequest(ALBUM, COPIES, { action: "rank", card: "" }), { kind: "AlbumRank", arg: "" });
  assert.deepEqual(albumRequest(ALBUM, COPIES, { action: "rank", card: "70011" }), { kind: "AlbumRank", arg: "70011" });
  assert.deepEqual(albumRequest(ALBUM, COPIES, { action: "rank", card: "80011" }), { kind: "AlbumRank", arg: "80011" });
  assert.deepEqual(albumRequest(ALBUM, COPIES,
    { action: "trade", want: "13", spare1: "11", spare2: "11", spare3: "15" }),
    { kind: "AlbumTrade", arg: "13,11,11,15" });
  assert.deepEqual(albumRequest(ALBUM, COPIES, { action: "salvage", card: "rank3" }),
    { kind: "AlbumSalvage", arg: "rank3" });
  assert.deepEqual(albumRequest(ALBUM, COPIES, { action: "salvage", card: "11", count: "4" }),
    { kind: "AlbumSalvage", arg: "11,4" });
});

test("albumRequest_ShouldRefuseIt_WhenGivenAFormTheGameWouldNotTake", () => {
  const trade = { action: "trade", want: "13", spare1: "11", spare2: "12", spare3: "14" };
  // A foil or elite card only ranks its card up: the album never takes one in.
  for (const form of [{ action: "register", card: "99" }, { action: "rank", card: "toString" }, { action: "burn" },
    { action: "register", card: "70011" }, { action: "register", card: "80011" }, { action: "rank", card: "70012" },
    // A boss card, a Christmas card, a spare from another set and the wanted card itself as a spare.
    { ...trade, want: "15" }, { ...trade, want: "2", spare1: "1", spare2: "3", spare3: "4" },
    { ...trade, spare3: "21" }, { ...trade, spare3: "13" }, { ...trade, spare3: undefined },
    { action: "salvage", card: "11", count: "0" }, { action: "salvage", card: "11" }]) {
    assert.equal(albumRequest(ALBUM, COPIES, form), null, JSON.stringify(form));
  }
  // An MVP's regular card can't be had in a trade either.
  assert.equal(albumRequest({ ...ALBUM, cards: { ...ALBUM.cards, 13: 31 } }, COPIES, trade), null);
});

test("tradeOffer_ShouldPickACardTheSparesCanPayFor_WhenGivenStoredSpares", () => {
  const road = ALBUM.sets[1];
  // A missing card first, paid for with any of the set's spares, its boss card's too.
  assert.deepEqual(tradeOffer(ALBUM, road, new Set([11, 12, 15]), new Map([[11, 2], [15, 1]])),
    { want: 13, pay: [11, 11, 15], spares: 3 });
  // With every card held, not the one whose copies are the only spares.
  assert.deepEqual(tradeOffer(ALBUM, road, new Set([11, 12, 13, 14]), new Map([[11, 3]])),
    { want: 12, pay: [11, 11, 11], spares: 3 });
  assert.equal(tradeOffer(ALBUM, road, new Set([11]), new Map([[11, 2], [12, 5]])), null);
  // The Christmas set's cards come only from the event.
  assert.equal(tradeOffer(ALBUM, ALBUM.sets[0], new Set([1]), new Map([[1, 5]])), null);
});
