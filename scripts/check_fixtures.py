"""Bounded differential checks for the checked-in synthetic refund SQL (issue #13)."""

import argparse
import hashlib
import json
import sqlite3
import sys
from collections import Counter
from contextlib import closing
from pathlib import Path

FIXTURE = Path(__file__).resolve().parents[1] / "examples" / "refunds"
# Exact engine versions; changing these pins requires running the entire suite.
SQLITE_PINS = ("3.45.1", "3.46.1", "3.55.0")
QUERY_PINS = {
    "original": "691fc2be2ae9d330bc4c7af2ee60fd24a64478b7cec3478f596d6125a407b136",
    "safe": "06748bfb4c6eb6c8891a7093d8ae036a01a83935a8a895cfd0035c9e4158bc01",
    "faulty": "ca239076bf55187d2e4fb04a9bdfb245f01101c453aae820d7b34ba9a7c2d0ba",
}
MAX_ROWS = 10_000
MAX_INT = 10**12


class Unsupported(ValueError):
    """Input or query is outside this fixture-only adapter."""


def require(condition, reason):
    if not condition:
        raise Unsupported(reason)


def bounded_int(value):
    return type(value) is int and abs(value) <= MAX_INT


def snapshot(transactions, refunds, duplicate_keys):
    """Refund tuples include synthetic event identity, not present in source SQL."""
    for rows, width in ((transactions, 2), (refunds, 4), (duplicate_keys, 1)):
        require(type(rows) in (tuple, list) and len(rows) <= MAX_ROWS, "row bound")
        require(all(type(row) in (tuple, list) and len(row) == width for row in rows),
                "row shape")
    ids = set()
    for key, amount in transactions:
        require(bounded_int(key) and key > 0 and key not in ids, "transaction key")
        require(bounded_int(amount), "transaction amount")
        ids.add(key)
    events = set()
    for event, key, amount, approved in refunds:
        require(bounded_int(event) and event > 0 and event not in events, "event key")
        require(bounded_int(key) and key in ids, "refund foreign key")
        require(bounded_int(amount), "refund amount")
        require(approved is None or (type(approved) is int and approved in (0, 1)),
                "approval domain")
        events.add(event)
    for (key,) in duplicate_keys:
        require(bounded_int(key) and key in ids, "diagnostic join key")
    # Bound the diagnostic join expansion as well as each input relation.
    counts = Counter(key for (key,) in duplicate_keys)
    require(sum(counts[key] for _, key, _, approved in refunds if approved == 1)
            <= MAX_ROWS, "diagnostic join row bound")
    # Independent event IDs allow two genuine, equal-valued refunds.
    return {"transactions": sorted(map(tuple, transactions)),
            "refunds": sorted(map(tuple, refunds)),
            "duplicate_keys": sorted(map(tuple, duplicate_keys))}


def query(name, root):
    require(name in QUERY_PINS, "unknown query")
    raw = (root / f"{name}.sql").read_bytes()
    require(hashlib.sha256(raw).hexdigest() == QUERY_PINS[name], "query pin mismatch")
    return raw.decode("utf-8")


def scalar(db, sql):
    rows = db.execute(sql).fetchall()
    require(len(rows) == 1 and len(rows[0]) == 1, "unexpected result shape")
    value = rows[0][0]
    require(value is None or type(value) is int, "non-exact result")
    return value


def compare(candidate, transactions, refunds, duplicate_keys=(), *,
            root=FIXTURE, expected_version=None):
    """No arbitrary SQL; no result is a proof or an authorization decision."""
    version = sqlite3.sqlite_version
    result = {"engine": "sqlite", "engine_version": version,
              "python_version": sys.version.split()[0], "candidate": candidate}
    try:
        require(version in SQLITE_PINS, "unqualified SQLite version")
        require(expected_version is None or version == expected_version, "engine pin mismatch")
        require(candidate in ("safe", "faulty"), "unsupported candidate")
        data = snapshot(transactions, refunds, duplicate_keys)
        original_sql = query("original", root)
        candidate_sql = query(candidate, root)
        encoded = json.dumps(data, sort_keys=True, separators=(",", ":")).encode()
        base = sum(amount for _, amount in data["transactions"]) if transactions else None
        oracle = None if base is None else base - sum(
            amount for _, _, amount, approved in data["refunds"] if approved == 1)
        # Bounds guarantee all sums and differences stay below signed 64-bit limits.
        with closing(sqlite3.connect(":memory:")) as db:
            db.executescript("""
                CREATE TABLE transactions(id INTEGER PRIMARY KEY, amount INTEGER NOT NULL);
                CREATE TABLE refunds(event_id INTEGER PRIMARY KEY,
                    transaction_id INTEGER NOT NULL, amount INTEGER NOT NULL, approved INTEGER);
                CREATE TABLE duplicate_keys(transaction_id INTEGER NOT NULL);
            """)
            db.executemany("INSERT INTO transactions VALUES (?, ?)", data["transactions"])
            db.executemany("INSERT INTO refunds VALUES (?, ?, ?, ?)", data["refunds"])
            db.executemany("INSERT INTO duplicate_keys VALUES (?)", data["duplicate_keys"])
            actual_base = scalar(db, original_sql)
            actual = scalar(db, candidate_sql)
        require(actual_base == base, "baseline/oracle disagreement")
        return dict(result, status="Tested", snapshot=data,
                    snapshot_sha256=hashlib.sha256(encoded).hexdigest(),
                    query_sha256={name: QUERY_PINS[name] for name in ("original", candidate)},
                    baseline=actual_base, candidate_value=actual, oracle=oracle,
                    matches_oracle=actual == oracle)
    except (Unsupported, OSError, sqlite3.Error) as err:
        return dict(result, status="Unresolved", reason=str(err))


def check(condition, description):
    if not condition:
        raise AssertionError(description)


def run_suite(expected_version=None):
    tx = ((1, 10000),)
    rf = ((1, 1, 1000, 1), (2, 1, 500, 0))
    keys = ((1,), (1,))
    results = {}

    def test(label, candidate, transactions, refunds, expected, *, joins=(), matches=True):
        result = compare(candidate, transactions, refunds, joins, expected_version=expected_version)
        check(result["status"] == "Tested", f"{label}: {result}")
        check(result["candidate_value"] == expected and result["matches_oracle"] == matches,
              f"{label}: {result}")
        results[label] = result
        return result

    sample = test("safe", "safe", tx, rf, 9000, joins=keys)
    test("faulty", "faulty", tx, rf, 8000, joins=keys, matches=False)
    check(sample["baseline"] == 10000, "sample baseline")
    test("no_refunds", "safe", tx, (), 10000)
    test("null_approval", "safe", tx, ((1, 1, 1000, None),), 10000)
    test("empty", "safe", (), (), None)
    test("zero", "safe", ((1, 0),), (), 0)
    test("distinct_equal_events", "safe", tx, ((1, 1, 6000, 1), (2, 1, 6000, 1)), -2000)
    test("exact_bounds", "safe", ((1, MAX_INT), (2, MAX_INT)),
         ((1, 1, MAX_INT - 1, 1),), MAX_INT + 1)
    test("unrefunded_transaction", "safe", ((1, 1000), (2, 300)),
         ((1, 1, 100, 1),), 1200)
    check(compare("safe", tx, tuple(reversed(rf)), keys, expected_version=expected_version)
          == sample, "order-independent evidence")

    invalid = {
        "duplicate_transaction": (tx + tx, rf),
        "null_transaction_key": (((None, 10),), ()),
        "duplicate_event": (tx, rf + rf),
        "null_event_key": (tx, ((None, 1, 100, 1),)),
        "orphan_refund": (tx, ((1, 2, 100, 1),)),
        "null_transaction_amount": (((1, None),), ()),
        "null_refund_amount": (tx, ((1, 1, None, 1),)),
        "floating_amount": (tx, ((1, 1, 0.1, 1),)),
        "bool_amount": (((1, True),), ()),
        "approval_domain": (tx, ((1, 1, 100, 2),)),
        "bool_approval": (tx, ((1, 1, 100, True),)),
        "amount_bound": (((1, MAX_INT + 1),), ()),
        "row_bound": (tx * (MAX_ROWS + 1), ()),
        "row_shape": (tx, ((1, 1, 100),)),
    }
    for label, (transactions, refunds) in invalid.items():
        results[label] = compare("safe", transactions, refunds, expected_version=expected_version)
    oversized = compare("faulty", tx, ((1, 1, MAX_INT, 1), (2, 1, MAX_INT, 1)),
                        ((1,),) * (MAX_ROWS // 2 + 1))
    check(oversized.get("reason") == "diagnostic join row bound" and
          "candidate_value" not in oversized, "diagnostic join expansion")
    results["diagnostic_join_bound"] = oversized
    results["unknown_candidate"] = compare("arbitrary", tx, rf)
    results["engine_drift"] = compare("safe", tx, rf, expected_version="0.0.0")
    for label in (*invalid, "unknown_candidate", "engine_drift"):
        result = results[label]
        check(result["status"] == "Unresolved" and "candidate_value" not in result, label)
    # Verify a changed SQL file is rejected before execution.
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as directory:
        root = Path(directory)
        (root / "original.sql").write_bytes((FIXTURE / "original.sql").read_bytes())
        (root / "safe.sql").write_text("SELECT 123;", encoding="utf-8")
        result = compare("safe", tx, rf, root=root)
        check(result.get("reason") == "query pin mismatch" and "candidate_value" not in result,
              "changed query must not execute")
        results["changed_query"] = result
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sqlite-version", choices=SQLITE_PINS, help="require this exact engine pin")
    parser.add_argument("--json", action="store_true", help="emit deterministic synthetic evidence")
    args = parser.parse_args()
    results = run_suite(args.sqlite_version)
    if args.json:
        print(json.dumps(results, indent=2, sort_keys=True))
    else:
        print("original: 10000 (expected 10000)")
        print("safe: 9000 (expected 9000)")
        print("faulty: 8000 (expected 8000)")
        print(f"SQLite {sqlite3.sqlite_version}: {len(results)} cases passed; "
              "Tested evidence only, unsupported cases Unresolved")


if __name__ == "__main__":
    main()
