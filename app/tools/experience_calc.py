import re
from dataclasses import dataclass, field
from datetime import date
from typing import Iterable

PRESENT_WORDS = {"present", "current", "now", "ongoing", "today", "till date", "to date"}


@dataclass
class ExperienceResult:
    total_months: int = 0
    years: float = 0.0
    counted: int = 0                       
    skipped: list[str] = field(default_factory=list)  


def _month_index(year: int, month: int) -> int:
    """Turn a year and month (1-12) into one number so months can be compared and subtracted."""
    return year * 12 + (month - 1)


def _parse(value: str | None, today: date, is_end: bool) -> int | None:
    """Return a month index, or None if the text cannot be read."""
    if value is None:
        return None
    text = str(value).strip().lower()
    if text in PRESENT_WORDS:
        return _month_index(today.year, today.month)

    match = re.fullmatch(r"(\d{4})-(\d{1,2})", text)
    if match:
        year, month = int(match.group(1)), int(match.group(2))
        return _month_index(year, month) if 1 <= month <= 12 else None

    if re.fullmatch(r"\d{4}", text):
        return _month_index(int(text), 12 if is_end else 1)

    return None


def calculate_months(
    entries: Iterable[tuple[str | None, str | None, str]],
    today: date | None = None,
) -> ExperienceResult:
    """entries: (start_date, end_date, label) for each job or project."""
    today = today or date.today()
    now = _month_index(today.year, today.month)

    periods: list[tuple[int, int]] = []
    result = ExperienceResult()

    for start, end, label in entries:
        label = label or "(unnamed entry)"

        if start is None or not str(start).strip():
            result.skipped.append(f"{label}: missing start date")
            continue
        if end is None or not str(end).strip():
            result.skipped.append(f"{label}: missing end date")
            continue

        s = _parse(start, today, is_end=False)
        e = _parse(end, today, is_end=True)
        if s is None:
            result.skipped.append(f"{label}: unreadable start date '{start}'")
            continue
        if e is None:
            result.skipped.append(f"{label}: unreadable end date '{end}'")
            continue
        if s > now:
            result.skipped.append(f"{label}: starts in the future")
            continue

        e = min(e, now) 
        if e < s:
            result.skipped.append(f"{label}: ends before it starts")
            continue

        periods.append((s, e))
        result.counted += 1

    periods.sort()
    merged: list[list[int]] = []
    for s, e in periods:
        if merged and s <= merged[-1][1] + 1:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])

    result.total_months = sum(e - s + 1 for s, e in merged)
    result.years = round(result.total_months / 12, 1)
    return result


def resume_experience(resume, today: date | None = None) -> dict[str, ExperienceResult]:
    """Work out job time and project time for a parsed Resume. They are never added together."""
    jobs = [
        (
            e.start_date,
            e.end_date,
            " at ".join(x for x in (e.title, e.company) if x) or "(unnamed job)",
        )
        for e in resume.experience
    ]
    projects = [(p.start_date, p.end_date, p.name or "(unnamed project)") for p in resume.projects]

    return {
        "professional": calculate_months(jobs, today),
        "projects": calculate_months(projects, today),
    }