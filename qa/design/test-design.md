# Test design — minifs

Derived from `specs/stories.md` and `qa/design/requirements-analysis.md`.
Expected values come from the stories and `qa/golden/expected.json`, never from the code under test.

## 1. Test conditions

### US-1 Income statement
- Positive: full-month and half-month periods on golden data (AC1, AC2).
- Negative/empty: a period before any transaction returns zeros (AC3).
- Boundary: inclusive start date, inclusive end date, single-day period, `start > end` (assumed empty period).
- Sign rules: a debit on a revenue account reduces revenue; a credit on an expense account reduces expenses.
- Aggregation across several accounts of the same type.
- Return type is `Decimal`.

### US-2 Balance sheet
- Positive: golden data as of 2026-01-31 and 2026-01-01 (AC1, AC2).
- Boundary: as-of date inclusive (2026-01-15), as-of before any transaction, as-of on a transaction date.
- Liability credit balances.
- Equity = equity accounts + cumulative net income.
- Multi-line balanced entries.
- `balanced` invariant across every ledger date (AC3).
- Return types: `Decimal` values and `bool` flag.

### US-3 Input validation
- Negative: unbalanced two-line entry and unbalanced multi-line entry raise `ValueError` from both statements (AC1).
- Negative: unknown account code raises `ValueError` (AC2).
- Negative: unknown account outside the requested period still raises (assumption A5).
- Negative: error message names the offending entry or account.

### CLI
- Golden data produces valid JSON with string amounts matching `expected.json`.
- Exit code 0 on a valid run.

## 2. Traceability

| Story | AC | Test cases |
|---|---|---|
| US-1 | AC1 | TC-FS-001 |
| US-1 | AC2 | TC-FS-002 |
| US-1 | AC3 | TC-FS-003, TC-FS-008 |
| US-1 | rules R1.1 (inclusive start/end) | TC-FS-004, TC-FS-005, TC-FS-014 |
| US-1 | rules R1.2/R1.3 | TC-FS-006, TC-FS-007, TC-FS-010 |
| US-1 | interface (Decimal) | TC-FS-009, TC-FS-011 |
| US-2 | AC1 | TC-FS-012 |
| US-2 | AC2 | TC-FS-013 |
| US-2 | AC3 | TC-FS-018 |
| US-2 | rules R2.1 (as-of inclusive) | TC-FS-014, TC-FS-015 |
| US-2 | rules R2.2/R2.3/R2.4 | TC-FS-016, TC-FS-017, TC-FS-020 |
| US-2 | interface (Decimal/bool) | TC-FS-019 |
| US-3 | AC1 | TC-FS-021, TC-FS-022, TC-FS-024 |
| US-3 | AC2 | TC-FS-023, TC-FS-025 |
| US-3 | rules R3.1/R3.2 diagnostics | TC-FS-026 |
| Interface (CLI) | CLI JSON contract | TC-FS-027, TC-FS-028 |

## 3. Test cases

| ID | Description | Input | Expected result |
|---|---|---|---|
| TC-FS-001 | Income statement, golden data, full January | golden, 2026-01-01..2026-01-31 | revenue 3500, expenses 1200, net_income 2300 |
| TC-FS-002 | Income statement, golden data, first half of January | golden, 2026-01-01..2026-01-15 | revenue 3000, expenses 0, net_income 3000 |
| TC-FS-003 | Income statement, period before any transaction | golden, 2025-12-01..2025-12-31 | all values 0 |
| TC-FS-004 | Income statement, single day 2026-01-31 (expense only) | golden, 2026-01-31..2026-01-31 | revenue 500, expenses 1200, net_income −700 |
| TC-FS-005 | Income statement, start date inclusive | golden, 2026-01-15..2026-01-15 | revenue 3000, expenses 0, net_income 3000 |
| TC-FS-006 | Revenue is credits minus debits (revenue debit = refund) | constructed ledger, revenue credit 1000, revenue debit 200 | revenue 800, expenses 0, net_income 800 |
| TC-FS-007 | Expenses are debits minus credits (expense credit = refund) | constructed ledger, expense debit 1000, expense credit 300 | revenue 0, expenses 700, net_income −700 |
| TC-FS-008 | `start` after `end` behaves as an empty period (assumed A2) | golden, 2026-02-01..2026-01-01 | all values 0 |
| TC-FS-009 | Statement values are `Decimal` | golden, full January | all three values are `Decimal` |
| TC-FS-010 | Revenue and expense aggregate across accounts | constructed: two revenue accounts, two expense accounts | revenue 1500, expenses 500, net_income 1000 |
| TC-FS-011 | Blank debit/credit cells load as zero | golden ledger via `load_lines` | every `debit`/`credit` is `Decimal` and blank cells are `0` |
| TC-FS-012 | Balance sheet, golden data, as of 2026-01-31 | golden, 2026-01-31 | assets 12300, liabilities 0, equity 12300, balanced true |
| TC-FS-013 | Balance sheet, golden data, as of 2026-01-01 | golden, 2026-01-01 | assets 10000, liabilities 0, equity 10000, balanced true |
| TC-FS-014 | Balance sheet, as-of date inclusive | golden, 2026-01-15 | assets 13000, liabilities 0, equity 13000, balanced true |
| TC-FS-015 | Balance sheet, as-of before any transaction | golden, 2025-12-31 | assets 0, liabilities 0, equity 0, balanced true |
| TC-FS-016 | Liabilities are credit balances | constructed: asset debit 500, liability credit 500 | assets 500, liabilities 500, equity 0, balanced true |
| TC-FS-017 | Equity includes equity postings plus cumulative net income | constructed: equity 1000, revenue 800, expense 300 | assets 1500, liabilities 0, equity 1500, balanced true |
| TC-FS-018 | `balanced` holds for every ledger date (US-2 AC3) | golden, as-of each distinct ledger date and one day before/after | balanced true in every case |
| TC-FS-019 | Balance-sheet return types | golden, 2026-01-31 | values `Decimal`, `balanced` is `bool` |
| TC-FS-020 | Balanced multi-line entry with three lines | constructed: debit 600 + 400, credit 1000 | income revenue 1000; balance assets 1000, balanced true |
| TC-FS-021 | Unbalanced entry raises from `income_statement` | constructed: debit 100, credit 90 | `ValueError` |
| TC-FS-022 | Unbalanced entry raises from `balance_sheet` | constructed: debit 100, credit 90 | `ValueError` |
| TC-FS-023 | Unknown account raises from both statements | constructed: line on account 9999 | `ValueError` from each statement |
| TC-FS-024 | Unbalanced multi-line entry raises | constructed: debits 100 + 50, credit 100 | `ValueError` |
| TC-FS-025 | Unknown account outside the period still raises (assumed A5) | unknown account dated 2025-01-01, period January 2026 | `ValueError` |
| TC-FS-026 | Validation messages name the problem | unbalanced entry / unknown account | message contains entry id or account code |
| TC-FS-027 | CLI prints golden values as strings | CLI with golden data, January | JSON matches `expected.json` for both statements, amounts are strings |
| TC-FS-028 | CLI exits successfully on valid input | CLI with golden data | exit code 0, stdout parses as JSON |
