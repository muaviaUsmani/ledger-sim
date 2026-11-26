"""Session one: apply N random transfers from a fixed seed, then check the books.

Usage:
    python -m scripts.random_transfers --seed 42 --n 1000

Checks after the run:
    * every transfer's entries sum to zero (double entry, the seed of invariant L1)
    * all account balances sum to zero
    * no non-overdraftable account is negative (the seed of invariant L2)
    * Postgres balances equal an in-memory oracle computed from the same seed
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from dataclasses import dataclass

import psycopg

from ledger import db

EXTERNAL = 1
# (id, kind, allow_overdraft). A list, not a set: iteration order must be fixed.
ACCOUNTS: list[tuple[int, str, bool]] = [
    (EXTERNAL, "external", True),
    *[(i, "customer", False) for i in range(2, 7)],
    *[(i, "merchant", False) for i in range(7, 10)],
]
MAX_AMOUNT = 10_000  # minor units, i.e. 100.00


@dataclass(frozen=True)
class Result:
    seed: int
    transfers: int
    balances: dict[int, int]
    checksum: str


def _pick_transfer(rng: random.Random, balances: dict[int, int]) -> tuple[int, int, int]:
    """Choose (source, destination, amount) so no non-overdraft account goes negative."""
    overdraft = {aid: od for aid, _, od in ACCOUNTS}
    funded = [aid for aid, _, od in ACCOUNTS if od or balances[aid] > 0]
    src = rng.choice(funded)
    dst = rng.choice([aid for aid, _, _ in ACCOUNTS if aid != src])
    cap = MAX_AMOUNT if overdraft[src] else min(MAX_AMOUNT, balances[src])
    return src, dst, rng.randint(1, cap)


def run(conn: psycopg.Connection, seed: int, n: int) -> Result:
    db.reset_schema(conn)
    with conn.transaction():
        with conn.cursor() as cur:
            cur.executemany(
                "INSERT INTO accounts (id, kind, allow_overdraft) VALUES (%s, %s, %s)",
                ACCOUNTS,
            )

    rng = random.Random(seed)
    oracle = {aid: 0 for aid, _, _ in ACCOUNTS}

    for i in range(n):
        src, dst, amount = _pick_transfer(rng, oracle)
        with conn.transaction():
            (tid,) = conn.execute(
                "INSERT INTO transfers (client_id, idempotency_key) VALUES (%s, %s) RETURNING id",
                (f"script-{seed}", f"t-{i}"),
            ).fetchone()
            with conn.cursor() as cur:
                cur.executemany(
                    "INSERT INTO entries (transfer_id, account_id, amount) VALUES (%s, %s, %s)",
                    [(tid, src, -amount), (tid, dst, amount)],
                )
        oracle[src] -= amount
        oracle[dst] += amount

    balances = check(conn)
    assert balances == oracle, f"Postgres disagrees with oracle: {balances} != {oracle}"

    canonical = json.dumps(balances, sort_keys=True, separators=(",", ":"))  # D-002
    checksum = hashlib.sha256(canonical.encode()).hexdigest()
    return Result(seed=seed, transfers=n, balances=balances, checksum=checksum)


def check(conn: psycopg.Connection) -> dict[int, int]:
    """Assert the books balance. Returns balance per account id."""
    unbalanced = conn.execute(
        "SELECT transfer_id, SUM(amount) FROM entries GROUP BY transfer_id HAVING SUM(amount) <> 0"
    ).fetchall()
    assert not unbalanced, f"transfers whose entries do not sum to zero: {unbalanced}"

    rows = conn.execute(
        """
        SELECT a.id, a.allow_overdraft, COALESCE(SUM(e.amount), 0)::bigint
        FROM accounts a LEFT JOIN entries e ON e.account_id = a.id
        GROUP BY a.id ORDER BY a.id
        """
    ).fetchall()
    balances = {aid: bal for aid, _, bal in rows}

    assert sum(balances.values()) == 0, f"balances do not sum to zero: {balances}"
    negative = [aid for aid, od, bal in rows if not od and bal < 0]
    assert not negative, f"non-overdraftable accounts below zero: {negative}"
    return balances


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--n", type=int, default=1000)
    args = parser.parse_args()

    with db.connect() as conn:
        result = run(conn, args.seed, args.n)
    print(f"seed={result.seed} transfers={result.transfers} checksum={result.checksum[:16]}")
    print("balances:", result.balances)
    print("OK: double entry holds, balances sum to zero, no overdrafts")


if __name__ == "__main__":
    main()
