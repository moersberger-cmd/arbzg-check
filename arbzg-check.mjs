/**
 * Zero-dependency ESM checker for German working time rules (ArbZG & JArbSchG).
 * Web app: https://dienstplanheld.moersbergerit.de/
 */

export function requiredBreakMinutes(netWorkMinutes, { isYouth = false } = {}) {
  if (isYouth) {
    if (netWorkMinutes > 360) return 60;
    if (netWorkMinutes > 270) return 30;
    return 0;
  }
  if (netWorkMinutes > 540) return 45;
  if (netWorkMinutes > 360) return 30;
  return 0;
}

export function checkShift({ start, end, breakMinutes = 0 }, { isYouth = false } = {}) {
  const s = new Date(start);
  const e = new Date(end);
  if (Number.isNaN(s.getTime()) || Number.isNaN(e.getTime()) || e <= s) {
    throw new Error("end must be a valid timestamp after start");
  }
  if (breakMinutes < 0) throw new Error("breakMinutes must not be negative");

  const net = Math.max(0, Math.floor((e - s) / 60000) - breakMinutes);
  const findings = [];

  const req = requiredBreakMinutes(net, { isYouth });
  if (breakMinutes < req) {
    findings.push({
      code: "BREAK_TOO_SHORT",
      severity: "error",
      law: isYouth ? "§ 11 Abs. 1 JArbSchG" : "§ 4 Satz 1 ArbZG",
      message: `Pause ${breakMinutes} Min. unterschreitet Mindestpause von ${req} Min.`,
    });
  }

  if (isYouth) {
    if (net > 480) {
      findings.push({
        code: "MAX_DAILY_HOURS_EXCEEDED",
        severity: "error",
        law: "§ 8 Abs. 1 JArbSchG",
        message: `Arbeitszeit ${(net / 60).toFixed(2)} h überschreitet 8,00 h für Jugendliche.`,
      });
    }
  } else if (net > 600) {
    findings.push({
      code: "MAX_DAILY_HOURS_EXCEEDED",
      severity: "error",
      law: "§ 3 Satz 2 ArbZG",
      message: `Arbeitszeit ${(net / 60).toFixed(2)} h überschreitet 10,00 h.`,
    });
  } else if (net > 480) {
    findings.push({
      code: "OVER_8H_REQUIRES_COMPENSATION",
      severity: "warning",
      law: "§ 3 Satz 2 ArbZG",
      message: `Arbeitszeit ${(net / 60).toFixed(2)} h über 8,00 h (Ausgleichspflicht beachten).`,
    });
  }

  return findings;
}

export function checkRestPeriod(previous, following, { isYouth = false, shortenedRestAllowed = false } = {}) {
  const prevEnd = new Date(previous.end);
  const nextStart = new Date(following.start);
  const gapMin = Math.floor((nextStart - prevEnd) / 60000);
  if (gapMin < 0) {
    return [{ code: "SHIFT_OVERLAP", severity: "error", law: "Planungslogik", message: "Schichten überschneiden sich." }];
  }
  const minHours = isYouth ? 12 : shortenedRestAllowed ? 10 : 11;
  const law = isYouth ? "§ 13 JArbSchG" : shortenedRestAllowed ? "§ 5 Abs. 2 ArbZG" : "§ 5 Abs. 1 ArbZG";
  if (gapMin < minHours * 60) {
    return [
      {
        code: "REST_PERIOD_TOO_SHORT",
        severity: "error",
        law,
        message: `Ruhezeit ${(gapMin / 60).toFixed(2)} h unterschreitet ${minHours} h.`,
      },
    ];
  }
  return [];
}
