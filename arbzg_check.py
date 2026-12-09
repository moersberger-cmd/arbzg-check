"""Zero-dependency checker for German working time rules (ArbZG & JArbSchG).

Web app: https://dienstplanheld.moersbergerit.de/
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Shift:
    start: datetime
    end: datetime
    break_minutes: int = 0

    @property
    def net_work_minutes(self) -> int:
        total = int((self.end - self.start).total_seconds() // 60)
        return max(0, total - self.break_minutes)


@dataclass(frozen=True)
class Finding:
    code: str
    severity: str  # "error" or "warning"
    law: str
    message: str


def required_break_minutes(net_work_minutes: int, is_youth: bool = False) -> int:
    """Return statutory minimum break in minutes (§ 4 ArbZG / § 11 JArbSchG)."""
    if is_youth:
        if net_work_minutes > 360:  # > 6h
            return 60
        if net_work_minutes > 270:  # > 4.5h
            return 30
        return 0
    if net_work_minutes > 540:  # > 9h
        return 45
    if net_work_minutes > 360:  # > 6h
        return 30
    return 0


def check_shift(shift: Shift, *, is_youth: bool = False) -> list[Finding]:
    """Validate a single shift against ArbZG §§ 3, 4 or JArbSchG §§ 8, 11, 14."""
    if shift.end <= shift.start:
        raise ValueError("shift.end must be after shift.start")
    if shift.break_minutes < 0:
        raise ValueError("break_minutes must not be negative")

    findings: list[Finding] = []
    net = shift.net_work_minutes

    # 1. Mandatory break
    req_break = required_break_minutes(net, is_youth=is_youth)
    if shift.break_minutes < req_break:
        law = "§ 11 Abs. 1 JArbSchG" if is_youth else "§ 4 Satz 1 ArbZG"
        findings.append(
            Finding(
                code="BREAK_TOO_SHORT",
                severity="error",
                law=law,
                message=f"Pause {shift.break_minutes} Min. unterschreitet Mindestpause von {req_break} Min. bei {net/60:.2f} h Arbeitszeit.",
            )
        )

    # 2. Maximum daily working time
    if is_youth:
        if net > 480:
            findings.append(
                Finding(
                    code="MAX_DAILY_HOURS_EXCEEDED",
                    severity="error",
                    law="§ 8 Abs. 1 JArbSchG",
                    message=f"Arbeitszeit {net/60:.2f} h überschreitet 8,00 h für Jugendliche.",
                )
            )
        # Basic night work check (20:00 - 06:00)
        if shift.start.hour < 6 or shift.end.hour > 20 or (shift.end.hour == 20 and shift.end.minute > 0):
            findings.append(
                Finding(
                    code="YOUTH_NIGHT_WORK",
                    severity="warning",
                    law="§ 14 Abs. 1 JArbSchG",
                    message="Einsatz berührt den Zeitraum 20:00–06:00 Uhr (Branchenausnahmen nach § 14 Abs. 2 prüfen).",
                )
            )
    else:
        if net > 600:
            findings.append(
                Finding(
                    code="MAX_DAILY_HOURS_EXCEEDED",
                    severity="error",
                    law="§ 3 Satz 2 ArbZG",
                    message=f"Arbeitszeit {net/60:.2f} h überschreitet die Höchstgrenze von 10,00 h.",
                )
            )
        elif net > 480:
            findings.append(
                Finding(
                    code="OVER_8H_REQUIRES_COMPENSATION",
                    severity="warning",
                    law="§ 3 Satz 2 ArbZG",
                    message=f"Arbeitszeit {net/60:.2f} h über 8,00 h: Ausgleich innerhalb von 6 Monaten / 24 Wochen erforderlich.",
                )
            )

    return findings


def check_rest_period(
    previous: Shift,
    following: Shift,
    *,
    is_youth: bool = False,
    shortened_rest_allowed: bool = False,
) -> list[Finding]:
    """Check statutory rest period between two consecutive shifts (§ 5 ArbZG / § 13 JArbSchG)."""
    gap_minutes = int((following.start - previous.end).total_seconds() // 60)
    if gap_minutes < 0:
        return [
            Finding(
                code="SHIFT_OVERLAP",
                severity="error",
                law="Planungslogik",
                message="Die Folgeschicht beginnt vor dem Ende der vorherigen Schicht.",
            )
        ]

    if is_youth:
        min_hours, law = 12, "§ 13 JArbSchG"
    elif shortened_rest_allowed:
        min_hours, law = 10, "§ 5 Abs. 2 ArbZG"
    else:
        min_hours, law = 11, "§ 5 Abs. 1 ArbZG"

    if gap_minutes < min_hours * 60:
        return [
            Finding(
                code="REST_PERIOD_TOO_SHORT",
                severity="error",
                law=law,
                message=f"Ruhezeit {gap_minutes/60:.2f} h unterschreitet das Minimum von {min_hours} h.",
            )
        ]
    return []
