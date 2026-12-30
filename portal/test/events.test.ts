import assert from "node:assert/strict";
import { test } from "node:test";
import { albumHas, CALENDAR, eventState, loadEvents } from "../src/events.ts";
import { GUIDE_ORDER } from "../src/guides.ts";

const at = (year: number, month: number, day: number) => Date.UTC(year, month, day) / 1000;

test("eventState_ShouldGiveTheMonthsLastDay_WhenGivenATimeInTheEventsMonth", () => {
  assert.deepEqual(eventState(11, at(2026, 11, 1)), { running: true, last: new Date(Date.UTC(2026, 11, 31)) });
});

test("eventState_ShouldGiveThisYearsStart_WhenGivenATimeBeforeTheEventsMonth", () => {
  assert.deepEqual(eventState(11, at(2026, 10, 30)), { running: false, from: new Date(Date.UTC(2026, 11, 1)) });
});

test("eventState_ShouldGiveNextYearsStart_WhenGivenATimeAfterTheEventsMonth", () => {
  assert.deepEqual(eventState(1, at(2027, 2, 1)), { running: false, from: new Date(Date.UTC(2028, 1, 1)) });
});

test("loadEvents_ShouldGiveOnlyEventsTheCalendarHas_WhenCalled", () => {
  assert.deepEqual(loadEvents().events.filter((event) => !CALENDAR[event.key]), []);
});

// The Events page links each event to the guide named after its key.
test("CALENDAR_ShouldHaveAGuideForEachEvent_WhenCalled", () => {
  assert.deepEqual(Object.keys(CALENDAR).filter((key) => !GUIDE_ORDER.includes(key)), []);
});

test("albumHas_ShouldCountBitsAcrossRanges_WhenGivenACardInALaterRange", () => {
  const ranges = loadEvents().cardRanges;
  // 63002 is bit 1000 (word 32, bit 8), and 64201 bit 3996 (word 128, bit 28).
  const words = Object.assign(Array(129).fill(0), { 32: 1 << 8, 128: 1 << 28 });
  assert.equal(albumHas(words, ranges, 63002), true);
  assert.equal(albumHas(words, ranges, 64201), true);
  assert.equal(albumHas(words, ranges, 63001), false);
  assert.equal(albumHas(words, ranges, 5000), false);
});
