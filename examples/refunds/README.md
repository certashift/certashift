# Synthetic refund fixture

Original: ¥10,000. Approved refund: ¥1,000. An unapproved ¥500 refund must be ignored. The safe query returns ¥9,000; the intentionally faulty query returns ¥8,000 because of duplicate join keys.

## Run the differential harness

From the repository root:

```sh
python3 scripts/check_fixtures.py
python3 scripts/check_fixtures.py --help
# Use an exact, supported SQLite pin matching the local Python runtime:
python3 scripts/check_fixtures.py --sqlite-version 3.55.0 --json
```

SQLite is a lightweight, dependency-free local adapter via Python's standard library, not a production database compatibility claim. The harness accepts exact SQLite pins 3.45.1 (Ubuntu 24.04 CI), 3.46.1 and 3.55.0; it records the actual SQLite and Python versions. A different engine version or explicit pin mismatch fails closed. No external data, packages, service or credentials are required. The default command remains the CI and README smoke entry point.

The 27 synthetic cases compare the original result and candidate against an independent integer arithmetic oracle, including the intentionally faulty duplicate join, distinct equal-valued refund events, absent refunds, NULL approval, empty relations, zero and negative net values, integer bounds and multiple transactions. Unsupported cases include duplicate or NULL transaction/event keys, orphan refunds, NULL or non-integer amounts, invalid approval values, row/amount/expanded diagnostic join bounds, malformed rows, unknown candidate, changed query and engine drift. Snapshot order invariance is also checked.

The harness is restricted to the three SHA-256-pinned SQL files in this directory. Synthetic transaction and event identifiers are positive unique integers; refund foreign keys must resolve. Amounts are exact signed integer minor units bounded to absolute value 10^12, with at most 10,000 rows per relation and at most 10,000 matching diagnostic join rows; aggregate arithmetic stays within signed 64-bit bounds. Approval is exactly 0, 1 or NULL; only 1 contributes. Empty transactions yield SQL NULL, distinct from zero. The diagnostic duplicate-keys table deliberately permits repeated valid keys; it is not a supported business-key relation. These are conservative fixture assumptions, not acceptance of the proposed semantics ADR.

JSON output includes sorted synthetic input snapshots, SHA-256 snapshot and query identities, exact engine and Python versions, baseline/candidate/oracle results, and whether the candidate matches the oracle. Identical inputs and pins yield deterministic evidence; unsupported inputs are Unresolved with a reason and no candidate output. The unsafe example is Tested with a mismatch, not a proof of arbitrary unsafety. The checked-in suite fails if any expected result changes.

This is empirical **Tested** evidence only. It is not SQL equivalence proof, an authorization verdict, arbitrary SQL support, or a general runtime/IR adapter. The Lean proof models one transaction, not these SQL queries. There is no verified SQL-to-Lean translation yet.
