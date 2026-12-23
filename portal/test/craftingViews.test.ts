import assert from "node:assert/strict";
import { test } from "node:test";
import { loadCrafting, type GearReview } from "../src/crafting.ts";
import { bonusQuality, craftingPage, shardOutcome } from "../src/craftingViews.ts";
import { loadDatabase } from "../src/database.ts";

const DATA = loadCrafting();
const REVIEW: GearReview = { fixed: false, unique: false, tier: 1, rolls: 1, bonuses: [], corruption: null, scale: 0, rolledScale: 0,
  rank: 0, canSocket: false };
const bonuses = (n: number) => Array.from({ length: n }, (_, i) => ({ option: i + 1, value: 1, best: null }));
const [AWAKENING, GROWTH, ASCENSION, TURMOIL, RADIANT, CORRUPTION, SOCKET] = DATA.materials.shards;

test("shardOutcome_ShouldNameTheBonusItAdds_WhenGivenEachBonusCount", () => {
  assert.equal(shardOutcome(DATA, AWAKENING, REVIEW), "Adds the item's first bonus.");
  assert.equal(shardOutcome(DATA, GROWTH, { ...REVIEW, bonuses: bonuses(1) }), "Adds a second bonus.");
  assert.equal(shardOutcome(DATA, ASCENSION, { ...REVIEW, bonuses: bonuses(2) }), "Adds a third bonus.");
  assert.equal(shardOutcome(DATA, ASCENSION, { ...REVIEW, bonuses: bonuses(3) }), "Adds a fourth bonus.");
  assert.match(shardOutcome(DATA, TURMOIL, { ...REVIEW, bonuses: bonuses(4) }), /^Takes away one bonus at random/);
  assert.equal(shardOutcome(DATA, SOCKET, REVIEW), "Opens another card slot.");
});

test("shardOutcome_ShouldRerollWithinTheRangesAndWarnOfCorruption_WhenGivenAUnique", () => {
  const unique = { ...REVIEW, fixed: true, unique: true, tier: null };
  assert.equal(shardOutcome(DATA, RADIANT, unique), "Rerolls its bonuses within their ranges.");
  assert.match(shardOutcome(DATA, RADIANT, { ...REVIEW, bonuses: bonuses(2) }), /keeps the bonuses themselves/);
  assert.match(shardOutcome(DATA, CORRUPTION, unique), /no shard or Essence will ever change it again\.$/);
});

test("bonusQuality_ShouldRateTheAverageShareOfTheBest_WhenGivenBonusesWithABest", () => {
  const rated = (...pairs: [number, number][]) => bonusQuality({ ...REVIEW,
    bonuses: pairs.map(([value, best], option) => ({ option, value, best })) });
  assert.equal(rated([20, 20], [18, 20]), "Excellent");
  assert.equal(rated([15, 20]), "Good");
  assert.equal(rated([10, 20], [6, 20]), "Fair");
  assert.equal(rated([2, 20]), "Low");
  assert.equal(rated([40, 20]), "Excellent");
});

test("craftingPage_ShouldLeaveOutTheOdds_WhenGivenASkillCatalystAndNoCharacter", () => {
  const [force] = DATA.catalysts.find(([, group]) => group.includes(DATA.families.find((f) => f.skill)!.options[0]))!;
  const body = String(craftingPage(DATA, loadDatabase(), { pool: 0, tier: 6, catalyst: force, second: null }, null, null, null,
    { gear: null, job: null, tab: "bonuses" }));
  assert.match(body, /one new bonus in three is for one of your class line's\s+skills/);
  assert.doesNotMatch(body, /<th>With /);
  assert.doesNotMatch(body, /Its group's bonuses on this gear/);
});

test("bonusQuality_ShouldGiveNull_WhenGivenNoBonusWithABest", () => {
  assert.equal(bonusQuality(REVIEW), null);
  assert.equal(bonusQuality({ ...REVIEW, bonuses: bonuses(2) }), null);
});
