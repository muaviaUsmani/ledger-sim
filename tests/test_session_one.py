import psycopg
import pytest

from ledger import db
from scripts import random_transfers


@pytest.fixture
def conn():
    with db.connect() as c:
        yield c


def test_postgres_is_16(conn):
    (version,) = conn.execute("SHOW server_version_num").fetchone()
    assert int(version) // 10000 == 16


def test_1000_transfers_balance(conn):
    result = random_transfers.run(conn, seed=42, n=1000)
    assert result.transfers == 1000
    assert sum(result.balances.values()) == 0


def test_same_seed_same_books(conn):
    a = random_transfers.run(conn, seed=7, n=200)
    b = random_transfers.run(conn, seed=7, n=200)
    assert a.checksum == b.checksum


def test_different_seed_different_books(conn):
    a = random_transfers.run(conn, seed=7, n=200)
    b = random_transfers.run(conn, seed=8, n=200)
    assert a.checksum != b.checksum


def test_check_catches_unbalanced_transfer(conn):
    random_transfers.run(conn, seed=1, n=10)
    with conn.transaction():
        conn.execute("INSERT INTO transfers (client_id, idempotency_key) VALUES ('bad', 'k')")
        conn.execute(
            "INSERT INTO entries (transfer_id, account_id, amount) "
            "SELECT id, 2, 5 FROM transfers WHERE client_id = 'bad'"
        )
    with pytest.raises(AssertionError, match="do not sum to zero"):
        random_transfers.check(conn)


def test_idempotency_key_is_unique(conn):
    db.reset_schema(conn)
    conn.execute("INSERT INTO transfers (client_id, idempotency_key) VALUES ('c', 'k')")
    with pytest.raises(psycopg.errors.UniqueViolation):
        conn.execute("INSERT INTO transfers (client_id, idempotency_key) VALUES ('c', 'k')")
