import test from "node:test";
import assert from "node:assert/strict";
import { checkShift, checkRestPeriod, requiredBreakMinutes } from "../arbzg-check.mjs";

test("requiredBreakMinutes matches § 4 ArbZG and § 11 JArbSchG", () => {
  assert.equal(requiredBreakMinutes(360), 0);
  assert.equal(requiredBreakMinutes(361), 30);
  assert.equal(requiredBreakMinutes(541), 45);
  assert.equal(requiredBreakMinutes(361, { isYouth: true }), 60);
});

test("checkShift detects missing break and >10h limit", () => {
  const findings = checkShift({
    start: "2026-12-10T07:00:00",
    end: "2026-12-10T18:00:00",
    breakMinutes: 30,
  });
  const codes = new Set(findings.map((f) => f.code));
  assert.ok(codes.has("BREAK_TOO_SHORT"));
  assert.ok(codes.has("MAX_DAILY_HOURS_EXCEEDED"));
});

test("checkRestPeriod flags <11h rest", () => {
  const res = checkRestPeriod(
    { start: "2026-12-10T14:00:00", end: "2026-12-10T23:00:00" },
    { start: "2026-12-11T08:00:00", end: "2026-12-11T16:30:00" }
  );
  assert.equal(res[0].code, "REST_PERIOD_TOO_SHORT");
});
