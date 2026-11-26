# Decisions

This file records every design fork, with reasons, before the code that depends on it runs.
Muavia decides. Claude Code proposes and records.

Each entry has a status:

- **Proposed:** Claude Code wrote it. Muavia has not ratified it yet.
- **Accepted:** Muavia ratified it.
- **Superseded:** a later entry replaced it.

Any change to an invariant, threshold, or seed budget needs an entry here that Muavia approved.

---

## D-001: Default stack

**Status:** Accepted (spec default, ratified by Muavia 2026-11-26)

**Decision:** Python 3.12, psycopg 3, plain SQL with no ORM in the core, pytest and Hypothesis, Docker Compose with Postgres 16.

**Reasons:**

- Plain SQL keeps isolation levels and row locks visible. An ORM would hide exactly the behavior the planted bugs depend on.
- psycopg 3 gives explicit transaction control and server-side parameter binding.
- Hypothesis stateful tests serve as the cheaper baseline bug finder the spec asks for.

**Alternatives considered:** SQLAlchemy Core (hides less than the ORM, but adds a layer for no gain here); asyncpg (faster, but the simulator is single-threaded, so async adds nothing until the M4 load test).

---

## D-002: Data formats

**Status:** Accepted (spec default, ratified by Muavia 2026-11-26)

**Decision:**

- In-process calls pass frozen dataclasses. No serialization.
- Commit records are `jsonb` with canonical encoding: sorted keys, integers only, separators `(",", ":")`.
- Traces and results are JSONL, gzipped when saved.
- Outbox payloads start as JSON. Protobuf is a stretch item after the M3 gate.

**Reasons:** canonical encoding keeps traces byte-identical across runs, which the determinism self-check requires. No format changes for speed without profiling first.

---

## D-003: Host port for the Docker Postgres

**Status:** Accepted (ratified by Muavia 2026-11-26)

**Decision:** the Compose Postgres listens on host port `55432`, not `5432`.

**Reason:** a Postgres installed on the host already listens on `5432` on this machine. Using a different port avoids connecting to the wrong server by accident, which would silently break the "everything runs in Docker" rule.

---

## D-004: Python environment tooling

**Status:** Accepted (ratified by Muavia 2026-11-26)

**Decision:** a plain `venv` built from `python3.12`, with dependencies declared in `pyproject.toml` and installed by `make venv`. No uv or Poetry.

**Reason:** `uv` is not installed here, and the standard library `venv` adds no new tool. Revisit if dependency pinning becomes a problem (a lock file would then be worth it).

---

## D-005: Session-one schema scope

**Status:** Accepted (ratified by Muavia 2026-11-26)

**Decision:** session one creates only `accounts`, `transfers`, and `entries`. `payments`, `outbox`, and `sim_commit_log` arrive in M1 and later.

Details:

- Money is `bigint` minor units. A `CHECK` rejects zero-amount entries.
- `transfers` already carries the `UNIQUE (client_id, idempotency_key)` constraint, because the fixed build is the default and B1 removes the constraint behind a flag.
- `accounts.cached_balance` exists but stays unused until planted bug B3.
- Account balance is derived as `SUM(entries.amount)`. The cached column is not the source of truth.
- One `external` account with `allow_overdraft = true` funds the system, so customer accounts can start at zero and still never go negative.

**Reason:** smallest schema that lets the session-one script assert double entry and zero-sum balances, without committing early to payment-table design.
