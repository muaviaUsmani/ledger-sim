# Ledger sim: rules for Claude Code

The spec is [docs/spec.md](docs/spec.md). Read its "Working rules" section before any work. The short version:

- Muavia decides; Claude Code implements and records.
- Write every design fork to `DECISIONS.md` before the code that depends on it runs. Surface pivots; don't absorb them.
- Never edit an invariant, threshold, or seed budget in `PREREG.md` without a Muavia-approved `DECISIONS.md` entry.
- Determinism: one `random.Random(seed)`, no wall clock, no `uuid4`, no iteration over unordered sets, `PYTHONHASHSEED=0`.
- Money is integer minor units. No floats.
- Scripts that write to `results/` refuse to overwrite published files.
- Before each milestone gate: Muavia writes `docs/explain-M<n>.md`, then Claude Code asks three questions about its code. The gate stays closed until he answers.
- Explain concepts inside the task, briefly, then continue.
- End every session by writing the next concrete action to `NEXT.md` in one line.
- Docs follow the Google developer documentation style guide.
- Postgres for this repo runs on host port 55432 (D-003). Never touch the host's own Postgres on 5432.
