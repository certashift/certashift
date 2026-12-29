# ADR 0003 — Initial bounded SQL semantics

- Status: **Proposed**; independent review required before acceptance.
- Work item: [#3](https://github.com/certashift/certashift/issues/3).
- Scope version: `refund-sql-v0`. This is a design boundary, not a claim of implemented SQL support.

## Context and decision

The first vertical slice compares the synthetic refund queries under a change contract.
Use an explicitly typed, finite, SQLite-compatible relational subset, independent of
SQLite's permissive coercions. The future compiler must reject anything it cannot
interpret exactly; never infer semantics by running arbitrary user SQL. Other
engines/dialects require separate adapter and correspondence work.

The initial model is deliberately small enough to inspect, exercise locally and
later encode in Lean. Prefer an explicit unresolved result to extending the
language implicitly. Treat these bounds and choices as proposed defaults, not
measured scale limits or implemented guarantees.

## Supported shape and relational semantics (proposed)

| Construct | Boundary |
| --- | --- |
| Source | Named, schema-declared base relations; finite **bags** (multisets) of typed rows. No reliance on physical row order. |
| Projection | Named/qualified columns, integer literals, explicit aliases; no wildcard or ambiguous/duplicate output names. |
| Filter | Equality of same-typed integer operands, including `approved = 1`; `IS NULL` / `IS NOT NULL`; `AND`, `OR`, `NOT` with SQL three-valued logic. |
| Expressions | Integer addition/subtraction, exact literals and two-argument same-type `COALESCE`; strict typing, no implicit casts. |
| Join | One `INNER JOIN` or `LEFT JOIN` at a query level; equality of one declared non-null key to a unique right-side key (or the key of a grouped right-side derived relation). No fan-out in the accepted shape. |
| Aggregation | `SUM` of an integer expression; optionally a single non-null key in `GROUP BY`. A grouped projection may contain only its key and aggregate. No nested aggregate, aggregate filter or `DISTINCT`. |
| Derived relation | At most one noncorrelated grouped right-side subquery, using only the above source, filter, projection and aggregation. |
| Output | Unordered bag with explicit column names, types and NULL eligibility. The refund example's global aggregate returns exactly one row. |

Duplicates are preserved by projection and selection; each qualifying refund
row contributes once to its group's sum, including equal-valued rows. Duplicate
logical refund events are a data-quality violation, not something SQL silently
deduplicates. No `DISTINCT` or implicit set conversion. The contract must identify
the source event identity or explicitly justify the one-row-per-event assumption;
the current small fixture does not establish it for real data.

A left join emits exactly one null-extended right row when no key matches. An
inner join emits no row in that case. Right-key uniqueness is a required
assumption/evidence obligation, not a heuristic based on sample data.
Preaggregating refunds by transaction key ensures one row per nonempty
approved group; a raw refunds-to-transactions join with arbitrary fan-out is
outside this subset. Join coverage and preservation of left-side grain must be
checked whenever an invariant depends on them.

### NULL and empty results

Use SQL truth values true, false and unknown; comparison with NULL is unknown.
`NOT unknown = unknown`; false AND unknown is false, true OR unknown is true,
otherwise combining unknown with true (AND) or false (OR) is unknown. WHERE
keeps only true. Arithmetic with NULL returns NULL; COALESCE returns the first
non-null value, or NULL when both are NULL. SUM omits NULL inputs, returns
NULL if all inputs are NULL or there are zero inputs, and otherwise returns
their exact sum. Grouping zero rows emits no groups; a global SUM emits one
NULL result. Do not translate NULL to zero automatically.

For the refund slice, approval may be 0, 1 or NULL (unknown is not approved);
refund amounts and transaction amounts are non-null. Explicit
`COALESCE(r.refund, 0)` means no qualifying refund at a transaction, not a
general convention that missing money is zero.

### Numeric and schema boundary

- Input relations each have at most 10,000 rows, a declared bound for v0, not a
  measured performance target. The initial join must preserve the left grain.
- Every supported numeric input/literal has absolute magnitude at most
  10^12; use signed integer money in one declared currency and scale
  (e.g., JPY integer yen, or USD integer cents). Source decimals are admitted
  only via separately validated exact conversion to minor units, with no
  rounding, mixed currencies or scales, SQL decimal literals, float/NaN,
  division, multiplication, or implicit conversion. Fixed-scale SQL DECIMAL
  itself is deferred.
- Each arithmetic operation and SUM, including intermediate group sums, must
  fit signed 64-bit range exactly. Model using mathematical Int with explicit
  bounds; never assume Lean Int implies machine or database overflow safety.
  For the single refund shape, each input relation's absolute sum is at most
  10^16 and the difference of those sums is bounded by 2 * 10^16, below
  the positive signed 64-bit maximum. Arbitrary expression trees still need
  their own intermediate bound checks; inability to establish them is unresolved.
- Transaction key is non-null and unique. Refund transaction key is non-null
  and must refer to an existing transaction. Approval values outside
  {0, 1, NULL}, missing/invalid types, amount NULL, out-of-bound quantities,
  unknown event identity assumptions, or referential/key violations require
  unresolved/review, not coercion or acceptance.

## Worked contract boundary

`examples/refunds/original.sql` sums transaction amounts. The safe candidate
`examples/refunds/safe.sql` filters approved refunds, groups by transaction
key, left joins at transaction grain and deducts the explicit default-zero
approved total. The intentionally faulty `examples/refunds/faulty.sql`
duplicates refund deductions; its scalar subquery and raw non-unique join are
outside the grammar. It may be tested empirically but must not be accepted
as a verified query. On the existing fixture the three outputs are 10000,
9000 and 8000 respectively.

Proposed obligation: every transaction contributes exactly once, and the
deduction equals the sum of its approved, valid refund events only. This
does not prove refunds are legitimate, sufficient balances, or data completeness.
Negative net amounts are allowed by this semantic model; any business rule
prohibiting them must be explicitly contracted. If no transactions exist the
output is NULL, not zero. A contract wishing to change that behavior needs
a separate explicit obligation.

## Deliberate rejection and failure policy

Unsupported: unions/set operations, DISTINCT, sorting/order/limit, windows,
recursive or other CTEs, correlated/scalar subqueries, unbounded many-to-many
joins, outer joins other than left, non-key or composite joins, multiple joins
per level, arbitrary functions, text/collation, temporal types/time zones,
floating point, casts/coercion, dynamic SQL, DML/DDL, side effects, engine
extensions, and syntax not listed above. No permissive parser fallback.

Unknown syntax, invalid or missing assumption evidence, failed correspondence
between SQL and typed IR, overflow risk, timeouts or absent proof are unresolved
and require review. A validated counterexample to a required obligation is
refuted and blocks. Finite tests produce tested evidence only. The current
Lean declarations in `proofs/CertaShift.lean` prove two statements about an
individual transaction with one refund and Boolean approval; they do not prove
these SQL queries, bags, NULLs, aggregation, typed IR, or the numeric assumptions.
A later theorem must actually cover those aspects and bind evidence to the
reviewed SQL, contract, model and tool revisions. No empty-obligation allowance.

## Reproducible examples and future acceptance

Run the existing baseline fixture from repository root:
`python3 scripts/check_fixtures.py`. The following standalone Python 3
diagnostic uses only the standard library and the checked-in original/safe SQL.
It tests representative data under the proposed assumptions, not a parser or
proof. Copy the block into a terminal at repository root (or extract it and
run it with Python). All inputs are synthetic.

```python
from pathlib import Path
import sqlite3

root = Path("examples/refunds")
original = (root / "original.sql").read_text()
safe = (root / "safe.sql").read_text()
b = 10**12
cases = [
    ("empty", [], [], None, None),
    ("no refund", [(1, 100)], [], 100, 100),
    ("unapproved", [(1, 100)], [(1, 10, 0)], 100, 100),
    ("unknown approval", [(1, 100)], [(1, 10, None)], 100, 100),
    ("equal distinct refund events", [(1, 100)],
     [(1, 10, 1), (1, 10, 1)], 100, 80),
    ("multiple keys", [(1, 100), (2, 80)],
     [(1, 10, 1), (1, 30, 0), (2, 20, 1)], 180, 150),
    ("negative net", [(1, 5)], [(1, 6, 1)], 5, -1),
    ("input bound", [(1, b)], [(1, b, 1)], b, 0),
    ("zero", [(1, 0)], [], 0, 0),
    ("row and group bounds", [(i, b) for i in range(10000)],
     [(0, b, 1)] * 10000, 10000 * b, 0),
]
for name, transactions, refunds, expected_old, expected_new in cases:
    with sqlite3.connect(":memory:") as conn:
        conn.executescript("""
            CREATE TABLE transactions(id INTEGER PRIMARY KEY,
                                      amount INTEGER NOT NULL);
            CREATE TABLE refunds(transaction_id INTEGER, amount INTEGER,
                                 approved INTEGER);
        """)
        conn.executemany("INSERT INTO transactions VALUES (?,?)", transactions)
        conn.executemany("INSERT INTO refunds VALUES (?,?,?)", refunds)
        got = (conn.execute(original).fetchone()[0],
               conn.execute(safe).fetchone()[0])
        assert got == (expected_old, expected_new), (name, got)
        print(name, got)
# Diagnostic queries aren't additional supported grammar.
with sqlite3.connect(":memory:") as conn:
    got = conn.execute(
        "SELECT NULL = 1, NOT NULL, 0 AND NULL, 1 OR NULL, "
        "NULL + 1, COALESCE(NULL, 0), SUM(NULL)"
    ).fetchone()
    assert got == (None, None, 0, 1, None, 0, None), got
    print("NULL/three-valued logic", got)
print(f"{len(cases) + 1} diagnostic cases passed")
```

The maximum group example assumes 10,000 distinct events of equal value,
not 10,000 copies of one event. This is an arithmetic diagnostic, not event
identity validation. No production data or paid services.

Before automated approval is enabled, the compiler/contract/manifest tickets
must turn the following into negative and positive tests, with explicit
expected dispositions:

| Scenario | Expected boundary behavior |
| --- | --- |
| Approved, unapproved, NULL approval, no refunds, equal-valued events, empty relation | Preserve exact semantics as above; tests alone cannot auto-approve |
| Nonunique join key, orphan refund key, invalid approval, NULL amount, duplicate event, unknown grain | Unresolved on invalid/missing assumption evidence |
| 10,001 rows, magnitude 10^12 + 1, intermediate signed-64-bit overflow | Unresolved on invalid/missing bound evidence |
| Unsupported syntax (including faulty fixture), ambiguous column, implicit cast, missing binding | Unresolved; no automatic allowance |
| Supported model with a validated counterexample to an invariant | Refuted; block |
| Formal evidence with missing source/contract/model binding or runtime requirement | Unresolved; no automatic allowance |

## Consequences and follow-up

Contract schema (#4), compiler and Lean model work must refer to this ADR
after review; they must explicitly encode types, keys/grain, bounds, assumptions,
NULL and unsupported-syntax behavior. Adapters must demonstrate correspondence
or report unresolved. Any extension requires a reviewed scope change with
boundary tests. No changes to the current proof, runtime or site in this
design-only ticket. Rollback: revert the ADR through a linked PR if the review
rejects its assumptions, before dependent implementation proceeds.
