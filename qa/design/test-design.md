# Test design — minifs

Inputs: `specs/stories.md`, `qa/golden/` (read-only), `qa/design/requirements-analysis.md`.
Test IDs use the form `TC-FS-NNN`. Each ID appears in the docstring of at least one test.

## 1. Test conditions

### Positive
- Income statement over a full month and a partial month with golden data.
- Income statement over a period with no transactions.
- Boundary: transactions exactly on `start` and exactly on `end` are included; the day before and the day after are excluded.
- Net revenue/expense behaviour with contra entries.
- Balance sheet at two golden dates, at a date before any transaction, and at a date after the last transaction.
- Balance sheet with liabilities and equity accounts.
- Balance sheet where equity consists only of current earnings.
- Multi-line balanced entries.
- CLI output values and JSON types.

### Negative
- Entry whose debits and credits differ → `ValueError` from both statements.
- Entry unbalanced by a small decimal amount (0.01) → `ValueError`.
- Line referencing an unknown account → `ValueError` from both statements.
- Unknown account on a line outside the requested period → `ValueError` (assumed validation scope).
- CLI with an unbalanced ledger → non-zero exit, no statement printed (assumed).

### Boundary
- Inclusive `start` and `end` dates.
- `as_of` equal to the first transaction date, one day before it, and the last transaction date.
- Empty period / empty ledger.
- Exact decimal arithmetic (0.1 + 0.2).

## 2. Traceability

| Story | Acceptance criterion / rule | Test case IDs |
|---|---|---|
| US-1 | AC1 | TC-FS-001, TC-FS-020 |
| US-1 | AC2 | TC-FS-002, TC-FS-004 |
| US-1 | AC3 | TC-FS-003 |
| US-1 | R1.1 inclusive period | TC-FS-004 |
| US-1 | R1.2 / R1.3 net revenue and expenses | TC-FS-005, TC-FS-006 |
| US-1 | R1.4 net income | TC-FS-001, TC-FS-002, TC-FS-003, TC-FS-005 |
| US-2 | AC1 | TC-FS-007 |
| US-2 | AC2 | TC-FS-008 |
| US-2 | AC3 balanced invariant | TC-FS-009 |
| US-2 | R2.1 as-of inclusion | TC-FS-010 |
| US-2 | R2.2 / R2.3 / R2.4 | TC-FS-011, TC-FS-012 |
| US-2 | R2.5 balanced formula | TC-FS-009, TC-FS-011 |
| US-3 | AC1 | TC-FS-013, TC-FS-016 |
| US-3 | AC2 | TC-FS-014, TC-FS-017 |
| US-3 | R3.1 multi-line entries | TC-FS-015 |
| Interface | Decimal return type | TC-FS-006 |
| Interface | CLI JSON (strings, bool) | TC-FS-018, TC-FS-019, TC-FS-020 |

Every acceptance criterion maps to at least one test case. No AC is untested.

## 3. Test cases

| ID | Description | Input | Expected result |
|---|---|---|---|
| TC-FS-001 | Income statement, full January (US-1 AC1) | Golden accounts + ledger, 2026-01-01..2026-01-31 | revenue 3500, expenses 1200, net_income 2300 |
| TC-FS-002 | Income statement, first half of January (US-1 AC2) | Golden data, 2026-01-01..2026-01-15 | revenue 3000, expenses 0, net_income 3000 |
| TC-FS-003 | Income statement, period with no transactions (US-1 AC3) | Golden data, 2025-12-01..2025-12-31 | revenue 0, expenses 0, net_income 0 |
| TC-FS-004 | Inclusive period boundaries | Custom ledger: entries on 2025-12-31, 2026-01-01, 2026-01-15, 2026-01-16; period 2026-01-01..2026-01-15 | revenue 500 (200 + 300), expenses 0, net_income 500 |
| TC-FS-005 | Contra entries reduce revenue and expenses | Custom ledger: revenue debit 100, revenue credit 50, expense credit 30, expense debit 80 | revenue −50, expenses 50, net_income −100 |
| TC-FS-006 | Exact decimal arithmetic and Decimal type | Custom ledger: revenue 0.1 and 0.2 | revenue Decimal('0.3'), exact equality, type Decimal |
| TC-FS-007 | Balance sheet as of 2026-01-31 (US-2 AC1) | Golden data, as_of 2026-01-31 | assets 12300, liabilities 0, equity 12300, balanced true |
| TC-FS-008 | Balance sheet as of 2026-01-01 (US-2 AC2) | Golden data, as_of 2026-01-01 | assets 10000, liabilities 0, equity 10000, balanced true |
| TC-FS-009 | Balanced invariant across dates (US-2 AC3) | Golden data, as_of ∈ {2025-12-31, 2026-01-01, 2026-01-15, 2026-01-31, 2026-02-28} | balanced true and assets = liabilities + equity at every date |
| TC-FS-010 | As-of inclusion boundary | Custom ledger with entries on 2026-01-01, 2026-01-31, 2026-02-01 | as_of 2026-01-30 → assets 1000; 2026-01-31 → 1500; 2026-02-01 → 2200; each balanced |
| TC-FS-011 | Liabilities and equity accounts included | Custom ledger: cash 5000 dr / AP 2000 cr / equity 3000 cr; revenue 1000; expense 300 | assets 5700, liabilities 2000, equity 3700, balanced true |
| TC-FS-012 | Equity includes cumulative net income only | Custom ledger with revenue 1000 and expense 400, no equity account | assets 600, liabilities 0, equity 600, balanced true |
| TC-FS-013 | Unbalanced entry rejected by both statements (US-3 AC1) | Custom ledger: entry E1 debit 100 / credit 90 | `ValueError` from `income_statement` and `balance_sheet` |
| TC-FS-014 | Unknown account rejected by both statements (US-3 AC2) | Custom ledger referencing account 9999 | `ValueError` from `income_statement` and `balance_sheet` |
| TC-FS-015 | Multi-line balanced entry accepted | Custom ledger: 3-line entry, debits 300 + 300, credit 600 | No error; statements return the expected amounts |
| TC-FS-016 | Unbalanced by 0.01 rejected | Custom ledger: debit 100.00 / credit 99.99 | `ValueError` |
| TC-FS-017 | Unknown account outside the period rejected | Custom ledger: unknown account dated 2025-12-31, period in January 2026 | `ValueError` (assumed validation scope AS-4) |
| TC-FS-018 | CLI JSON types and values | CLI on golden data, 2026-01-01..2026-01-31 | amounts are JSON strings "3500"/"1200"/"2300"/"12300"/"0"; balanced is JSON `true` |
| TC-FS-019 | CLI rejects unbalanced ledger | CLI with unbalanced ledger | Non-zero exit code, no income statement on stdout |
| TC-FS-020 | Golden expected.json oracle | Every scenario in `qa/golden/expected.json` | Values match the reference exactly |

## 4. Oracle policy

- Golden scenarios: expected values come from `qa/golden/expected.json` and `specs/stories.md`, never from the implementation.
- Custom-ledger scenarios: expected values are computed by hand from rules R1.1–R3.2 and written as literals in the test.
- `qa/golden/*` is read-only; no test writes to it.

## 5. Test data

- `qa/golden/accounts.csv`, `qa/golden/ledger.csv`, `qa/golden/expected.json` — unmodified.
- Custom ledgers are written to pytest `tmp_path` at run time and deleted with the temporary directory.
