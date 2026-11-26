# Ledger sim

A Postgres-backed payments ledger and a deterministic simulator that finds correctness bugs in it, including stale-read bugs from one primary and two read replicas. Any failing run replays exactly from one integer seed.

**Status:** M0 (setup). Results tables arrive as milestones close. The full plan is in [docs/spec.md](docs/spec.md).

## Run it

You need Docker and Python 3.12.

```bash
make test       # start Postgres 16 in Docker, install deps, run tests
make session1   # apply 1,000 seeded random transfers and check the books
make down       # stop Postgres and delete its volume
```

Postgres listens on host port `55432` (see `DECISIONS.md` D-003).

## Project files

- `DECISIONS.md`: every design fork, with reasons.
- `PREREG.md`: invariants, bug list, seed budgets, and thresholds, fixed before the simulator runs.
- `NEXT.md`: the next concrete action, in one line.
