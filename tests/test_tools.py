from datetime import date
from types import SimpleNamespace

from app.tools.experience_calc import calculate_months, resume_experience
from app.tools.skill_normalizer import normalize_skill, normalize_skills

TODAY = date(2026, 12, 7)

def test_spellings_map_to_one_name():
    for spelling in ["React", "React.js", "ReactJS", "react", " REACT JS "]:
        assert normalize_skill(spelling).canonical == "React"


def test_similar_names_stay_apart():
    assert normalize_skill("Java").canonical != normalize_skill("JavaScript").canonical
    assert normalize_skill("C").canonical == "C"
    assert normalize_skill("C++").canonical == "C++"
    assert normalize_skill("C#").canonical == "C#"


def test_unknown_skill_kept_as_written_and_flagged():
    s = normalize_skill("Recursion (C++)")
    assert s.canonical == "Recursion (C++)"
    assert s.recognized is False


def test_list_is_deduplicated_and_reports_unknowns():
    r = normalize_skills(["React.js", "ReactJS", "Redis", "Arrays", "arrays", ""])
    assert r.canonical == ["React", "Redis", "Arrays"]
    assert r.unrecognized == ["Arrays"]


def test_your_resume_skills():
    r = normalize_skills(["React.js", "Express.js", "Prisma ORM", "Groq AI API", "Node.js"])
    assert r.unrecognized == []


def test_single_period_counts_inclusive_months():
    r = calculate_months([("2024-01", "2024-01", "a")], TODAY)
    assert r.total_months == 1


def test_overlap_counts_once():
    r = calculate_months([("2024-01", "2024-12", "a"), ("2024-07", "2025-06", "b")], TODAY)
    assert r.total_months == 18


def test_gap_not_counted():
    r = calculate_months([("2024-01", "2024-03", "a"), ("2024-07", "2024-09", "b")], TODAY)
    assert r.total_months == 6


def test_back_to_back_merge():
    r = calculate_months([("2024-01", "2024-06", "a"), ("2024-07", "2024-12", "b")], TODAY)
    assert r.total_months == 12


def test_present_uses_today():
    r = calculate_months([("2026-06", "Present", "a")], TODAY)
    assert r.total_months == 7  # Jun to Dec 2026 inclusive


def test_year_only_dates():
    r = calculate_months([("2024", "2024", "a")], TODAY)
    assert r.total_months == 12  # Jan to Dec


def test_future_end_is_cut_back():
    r = calculate_months([("2026-10", "2027-06", "a")], TODAY)
    assert r.total_months == 3  # Oct, Nov, Dec 2026


def test_bad_dates_are_skipped_and_reported():
    r = calculate_months(
        [
            ("2024-01", "2024-06", "good"),
            (None, "2024-06", "no start"),
            ("2024-01", None, "no end"),
            ("June 2024", "2024-08", "odd format"),
            ("2025-06", "2025-01", "backwards"),
            ("2027-01", "2027-06", "future"),
        ],
        TODAY,
    )
    assert r.total_months == 6
    assert r.counted == 1
    assert len(r.skipped) == 5


def test_no_jobs_means_zero():
    r = calculate_months([], TODAY)
    assert r.total_months == 0 and r.years == 0.0


def test_jobs_and_projects_kept_separate():
    resume = SimpleNamespace(
        experience=[],
        projects=[
            SimpleNamespace(name="Job Tracker", start_date="2026-06", end_date="2026-07"),
            SimpleNamespace(name="AI Flashcard App", start_date="2026-05", end_date="2026-06"),
        ],
    )
    out = resume_experience(resume, TODAY)
    assert out["professional"].total_months == 0
    assert out["projects"].total_months == 3  