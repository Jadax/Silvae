import { test } from "node:test";
import assert from "node:assert/strict";
import { FREE_MONTHLY_LIMIT, entitlementActive, monthKey, nextMonthStart, usedThisMonth } from "../lib/quota.js";

test("monthKey buckets dates into UTC calendar months", () => {
  assert.equal(monthKey(new Date("2026-12-18T10:00:00Z")), "2026-12");
  assert.equal(monthKey(new Date("2026-12-31T23:59:59Z")), "2026-12");
  assert.equal(monthKey(new Date("2027-01-01T00:00:00Z")), "2027-01");
});

test("nextMonthStart rolls over the year correctly", () => {
  assert.equal(nextMonthStart(new Date("2026-12-18T10:00:00Z")).toISOString(), "2027-01-01T00:00:00.000Z");
  assert.equal(nextMonthStart(new Date("2027-02-02T10:00:00Z")).toISOString(), "2027-03-01T00:00:00.000Z");
});

test("entitlementActive handles active, expired and lifetime grants", () => {
  const now = new Date("2026-12-18T10:00:00Z");
  assert.equal(entitlementActive(undefined, now), false);
  assert.equal(entitlementActive({ plus: false }, now), false);
  assert.equal(entitlementActive({ plus: true, expiresAt: null }, now), true);
  assert.equal(entitlementActive({ plus: true, expiresAt: "2027-01-18T10:00:00Z" }, now), true);
  assert.equal(entitlementActive({ plus: true, expiresAt: "2026-12-01T10:00:00Z" }, now), false);
  assert.equal(entitlementActive({ plus: true, expiresAt: "not-a-date" }, now), false);
});

test("usedThisMonth resets when the month changes", () => {
  assert.equal(usedThisMonth(undefined, "2026-12"), 0);
  assert.equal(usedThisMonth({ month: "2026-11", count: 99 }, "2026-12"), 0);
  assert.equal(usedThisMonth({ month: "2026-12", count: 3 }, "2026-12"), 3);
  assert.equal(FREE_MONTHLY_LIMIT, 5);
});
