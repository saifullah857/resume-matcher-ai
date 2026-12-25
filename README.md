# Resume Matcher AI

Applied AI & Machine Learning Internship Project. CPU-only, no paid API keys.

**Status:** Week 1, Task 1 (repository setup and synthetic dataset).

## Setup (Windows PowerShell)

```powershell
uv sync
uv run python -m resume_matcher.data.generate
uv run pytest
uv run ruff check .
```

To use settings from `.env`:

```powershell
Copy-Item .env.example .env
uv run --env-file .env python -m resume_matcher.data.generate
```

## Dataset (`data/sample/`)

| File | Rows | Contents |
|---|---|---|
| `candidates.csv` | 300 | Role, education, experience, raw skills |
| `jobs.csv` | 60 | Title, minimum experience, required and preferred skills |
| `applications.csv` | 1,200 | Candidate, job, date, outcome |

Timestamps cover January to June 2026. The default seed is 42.

## Limitations

- All data is synthetic and does not represent real hiring behaviour.
- Outcomes are simulated from skill overlap, experience and noise. A model
  scoring well on them only shows it recovered this rule.
- No names, gender, age or ethnicity are generated.
