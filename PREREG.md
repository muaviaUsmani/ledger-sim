# Pre-registration

This file fixes the bug list, seed budgets, pass thresholds, invariants, and TLA+ model bounds **before** the simulator runs against a buggy build.
Once committed, these values are applied mechanically, even when they fire against the project.
Changing any value requires a `DECISIONS.md` entry that Muavia approved.

**Status:** empty skeleton (M0). Nothing here is ratified yet.

## Invariants

To be drafted by Claude Code during M1 and ratified one by one by Muavia before M1 closes.

| ID | Invariant | Ratified |
| --- | --- | --- |
| L1 | | No |
| L2 | | No |
| L3 | | No |
| L4 | | No |
| L5 | | No |
| L6 | | No |
| R1 | | No |
| R2 | | No |
| R3 | | No |
| R4 | | No |

## Planted bugs

To be committed before M2 starts.

## Seed budgets and thresholds

To be committed before M2 starts. Spec proposals, not yet confirmed:

- Seed budget: 2,000 seeds per bug.
- Replay: the failing seed reproduces the same failure, byte for byte, in two further runs.
- False positives: the fixed build passes 10,000 seeds with zero violations.

## TLA+ properties and model bounds

To be committed before TLC first runs (F1).
