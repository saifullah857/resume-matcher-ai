"""Deterministic synthetic dataset generator.

Run with: uv run python -m resume_matcher.data.generate
"""

import argparse
import csv
import os
import random
from datetime import datetime, timedelta
from pathlib import Path

from resume_matcher.data.vocab import EDUCATION, ROLE_SKILLS, SKILL_VARIANTS

DEFAULT_SEED = 42
N_CANDIDATES = 300
N_JOBS = 60
N_APPLICATIONS = 1200

# Fixed six-month window. Never use datetime.now(): it breaks reproducibility.
WINDOW_START = datetime(2026, 1, 1)
WINDOW_END = datetime(2026, 6, 30, 23, 59, 59)

Row = dict[str, object]


def _rng(seed: int, stream: str) -> random.Random:
    """Return an independent random stream for one table."""
    return random.Random(f"{seed}:{stream}")


def _timestamp(rng: random.Random, start: datetime = WINDOW_START) -> str:
    """Return a random ISO timestamp between start and the window end."""
    seconds = int((WINDOW_END - start).total_seconds())
    return (start + timedelta(seconds=rng.randint(0, seconds))).isoformat()


def _messy(rng: random.Random, skill: str) -> str:
    """Write a skill the way a person might: alias and random casing."""
    text = rng.choice(SKILL_VARIANTS[skill])
    style = rng.choices([str, str.lower, str.upper], weights=[70, 20, 10])[0]
    return style(text)


def generate_candidates(seed: int) -> list[Row]:
    """Generate candidate profiles, about a quarter of them fresh graduates."""
    rng = _rng(seed, "candidates")
    rows: list[Row] = []
    for number in range(1, N_CANDIDATES + 1):
        role = rng.choice(list(ROLE_SKILLS))
        pool = ROLE_SKILLS[role]
        fresh = rng.random() < 0.25
        skills = rng.sample(pool, rng.randint(2, min(6, len(pool))))
        # Add skills from outside the role, as real resumes often do.
        others = [s for s in SKILL_VARIANTS if s not in pool]
        skills += rng.sample(others, rng.randint(0, 2))
        rows.append(
            {
                "candidate_id": f"C{number:04d}",
                "target_role": role,
                "education": rng.choice(EDUCATION),
                "experience_years": 0 if fresh else rng.randint(1, 8),
                "is_fresh_graduate": int(fresh),
                "skills": "; ".join(_messy(rng, s) for s in skills),
                "created_at": _timestamp(rng),
            }
        )
    return rows


def generate_jobs(seed: int) -> list[Row]:
    """Generate job postings with required and preferred skills."""
    rng = _rng(seed, "jobs")
    rows: list[Row] = []
    for number in range(1, N_JOBS + 1):
        role = rng.choice(list(ROLE_SKILLS))
        chosen = rng.sample(ROLE_SKILLS[role], 5)
        level = rng.choice(["Junior", "Mid", "Senior"])
        rows.append(
            {
                "job_id": f"J{number:03d}",
                "title": f"{level} {role}",
                "role": role,
                "min_experience_years": {"Junior": 0, "Mid": 2, "Senior": 5}[level],
                "required_skills": "; ".join(_messy(rng, s) for s in chosen[:3]),
                "preferred_skills": "; ".join(_messy(rng, s) for s in chosen[3:]),
                "posted_at": _timestamp(rng),
            }
        )
    return rows


def _canonical(skills: object) -> set[str]:
    """Map messy skill text back to canonical names (generator use only)."""
    lookup = {
        variant.lower(): name
        for name, variants in SKILL_VARIANTS.items()
        for variant in variants
    }
    return {lookup[part.lower()] for part in str(skills).split("; ")}


def _outcome(rng: random.Random, candidate: Row, job: Row) -> str:
    """Simulate a hiring outcome from skill fit, experience and noise."""
    have = _canonical(candidate["skills"])
    required = _canonical(job["required_skills"])
    preferred = _canonical(job["preferred_skills"])
    experienced = candidate["experience_years"] >= job["min_experience_years"]
    score = (
        0.65 * len(have & required) / len(required)
        + 0.20 * len(have & preferred) / len(preferred)
        + 0.15 * experienced
        + rng.gauss(0, 0.12)
    )
    if score >= 0.80:
        return "hired"
    if score >= 0.65:
        return "interviewed"
    if score >= 0.50:
        return "shortlisted"
    return "rejected"


def generate_applications(
    seed: int, candidates: list[Row], jobs: list[Row]
) -> list[Row]:
    """Generate unique candidate-job applications with outcomes."""
    rng = _rng(seed, "applications")
    seen: set[tuple[object, object]] = set()
    rows: list[Row] = []
    while len(rows) < N_APPLICATIONS:
        candidate = rng.choice(candidates)
        # People mostly apply to jobs in their own field.
        same_role = [j for j in jobs if j["role"] == candidate["target_role"]]
        job = rng.choice(same_role if same_role and rng.random() < 0.8 else jobs)
        pair = (candidate["candidate_id"], job["job_id"])
        if pair in seen:
            continue
        seen.add(pair)
        earliest = max(
            datetime.fromisoformat(str(candidate["created_at"])),
            datetime.fromisoformat(str(job["posted_at"])),
        )
        rows.append(
            {
                "application_id": f"A{len(rows) + 1:05d}",
                "candidate_id": pair[0],
                "job_id": pair[1],
                "applied_at": _timestamp(rng, earliest),
                "outcome": _outcome(rng, candidate, job),
            }
        )
    return rows


def _write_csv(path: Path, rows: list[Row]) -> None:
    """Write rows with LF endings so output is identical on every OS."""
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def generate_dataset(output_dir: Path, seed: int = DEFAULT_SEED) -> dict[str, int]:
    """Generate all three CSV files and return their row counts."""
    output_dir.mkdir(parents=True, exist_ok=True)
    candidates = generate_candidates(seed)
    jobs = generate_jobs(seed)
    tables = {
        "candidates": candidates,
        "jobs": jobs,
        "applications": generate_applications(seed, candidates, jobs),
    }
    for name, rows in tables.items():
        _write_csv(output_dir / f"{name}.csv", rows)
    return {name: len(rows) for name, rows in tables.items()}


def main() -> None:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(description="Generate synthetic data.")
    parser.add_argument(
        "--seed", type=int, default=int(os.getenv("DATA_SEED", DEFAULT_SEED))
    )
    parser.add_argument("--output-dir", type=Path, default=Path("data/sample"))
    args = parser.parse_args()
    for name, count in generate_dataset(args.output_dir, args.seed).items():
        print(f"{name}: {count} rows")
    print(f"Saved to {args.output_dir.as_posix()} (seed={args.seed})")


if __name__ == "__main__":
    main()
