"""Reproducibility and data quality tests."""

import csv
from pathlib import Path

import pytest

from resume_matcher.data.generate import (
    WINDOW_END,
    WINDOW_START,
    generate_dataset,
)
from resume_matcher.data.vocab import SKILL_VARIANTS

FILES = ["candidates.csv", "jobs.csv", "applications.csv"]
SAMPLE_DIR = Path(__file__).parents[1] / "data" / "sample"


def read(folder: Path, name: str) -> list[dict[str, str]]:
    with (folder / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


@pytest.fixture(scope="module")
def dataset(tmp_path_factory: pytest.TempPathFactory) -> Path:
    folder = tmp_path_factory.mktemp("data")
    generate_dataset(folder, seed=42)
    return folder


@pytest.mark.parametrize(
    ("name", "expected"),
    [("candidates.csv", 300), ("jobs.csv", 60), ("applications.csv", 1200)],
)
def test_row_counts(dataset: Path, name: str, expected: int) -> None:
    assert len(read(dataset, name)) == expected


def test_same_seed_gives_identical_files(dataset: Path, tmp_path: Path) -> None:
    generate_dataset(tmp_path, seed=42)
    for name in FILES:
        assert (tmp_path / name).read_bytes() == (dataset / name).read_bytes()


def test_different_seed_changes_data(dataset: Path, tmp_path: Path) -> None:
    generate_dataset(tmp_path, seed=7)
    for name in FILES:
        assert (tmp_path / name).read_bytes() != (dataset / name).read_bytes()


def test_committed_sample_is_up_to_date(dataset: Path) -> None:
    for name in FILES:
        assert (SAMPLE_DIR / name).read_bytes() == (dataset / name).read_bytes()


def test_references_and_unique_applications(dataset: Path) -> None:
    candidates = {r["candidate_id"] for r in read(dataset, "candidates.csv")}
    jobs = {r["job_id"] for r in read(dataset, "jobs.csv")}
    pairs = [
        (r["candidate_id"], r["job_id"]) for r in read(dataset, "applications.csv")
    ]
    assert all(c in candidates and j in jobs for c, j in pairs)
    assert len(pairs) == len(set(pairs))


def test_timestamps_are_ordered_and_span_six_months(dataset: Path) -> None:
    created = {
        r["candidate_id"]: r["created_at"] for r in read(dataset, "candidates.csv")
    }
    posted = {r["job_id"]: r["posted_at"] for r in read(dataset, "jobs.csv")}
    applications = read(dataset, "applications.csv")
    for row in applications:
        assert row["applied_at"] >= created[row["candidate_id"]]
        assert row["applied_at"] >= posted[row["job_id"]]
    stamps = [*created.values(), *posted.values()]
    stamps += [r["applied_at"] for r in applications]
    assert min(stamps) >= WINDOW_START.isoformat()
    assert max(stamps) <= WINDOW_END.isoformat()
    assert {s[:7] for s in stamps} == {f"2026-{m:02d}" for m in range(1, 7)}


def test_data_has_fresh_graduates_and_messy_skills(dataset: Path) -> None:
    rows = read(dataset, "candidates.csv")
    fresh = [r for r in rows if r["is_fresh_graduate"] == "1"]
    assert fresh
    assert all(r["experience_years"] == "0" for r in fresh)
    skills = [s for r in rows for s in r["skills"].split("; ")]
    canonical = set(SKILL_VARIANTS)
    assert any(s not in canonical for s in skills)
    assert any(s.islower() for s in skills)
    assert {"sklearn", "scikit-learn"} <= {s.lower() for s in skills}
