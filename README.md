# Cloud TPM Gate — AI & Cloud Release Readiness

- **Project ID:** `P21` (Wave 5 — Project Manager)
- **Mapped JDs:** JD-25 (Google AI & Cloud TPM)
- **Security Policy:** [SECURITY.md](./SECURITY.md)

## Executive Problem Statement
AI/Cloud launches slip or ship with unverified safety/P0 risks without automated release-readiness gates.

## Architecture
FastAPI + SQLite Release Gate + GitHub REST API + React/TypeScript/Zod UI

## Quickstart
```bash
docker compose -f infra/docker-compose.yml up --build
```

## Measured `/evals` Benchmarks (`python -m pytest evals/ -v`)
| Metric | Measured Result |
|---|---|
| Golden Scenarios (`evals/golden_cases.json`) | `32 / 32` (`100.0%`) |
| Schema Adherence (Pydantic + Zod) | `100.0%` |
| Latency `p50` / `p95` | `8.51 ms` / `10.7 ms` |

## Interview Case-Study Talking Points
Enforce zero-P0 and >=95% eval pass thresholds before production rollout.
