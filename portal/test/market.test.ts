import assert from "node:assert/strict";
import { test } from "node:test";
import { timeLeft } from "../src/marketViews.ts";

const NOW = 1_800_000_000;
const after = (seconds: number) => new Date((NOW + seconds) * 1000);

test("timeLeft_ShouldGiveDaysAndHours_WhenGivenADayOrMore", () => {
  assert.equal(timeLeft(after(6 * 86400 + 3 * 3600 + 59), NOW), "6d 3h");
  assert.equal(timeLeft(after(86400), NOW), "1d 0h");
});

test("timeLeft_ShouldGiveHours_WhenGivenLessThanADay", () => {
  assert.equal(timeLeft(after(23 * 3600 + 3599), NOW), "23h");
  assert.equal(timeLeft(after(3600), NOW), "1h");
});

test("timeLeft_ShouldSayUnderAnHour_WhenGivenLessThanAnHourOrAPastTime", () => {
  assert.equal(timeLeft(after(3599), NOW), "under an hour");
  assert.equal(timeLeft(after(-60), NOW), "under an hour");
});
