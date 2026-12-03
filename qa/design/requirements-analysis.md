# Requirements analysis — minifs

Source of truth: `specs/stories.md`. Code under test: `src/minifs/`.
Reference data: `qa/golden/` (read-only; `expected.json` is the only source of expected values).

## 1. Interface

| Element | Signature / form | Notes |
|---|---|---|
| `load_accounts(path)` | returns mapping `code -> {name, type}` | Accounts CSV columns `code,name,type` |
| `load_lines(path)` | returns list of ledger line dicts | Ledger CSV columns `date,entry_id,account,debit,credit` |
| `income_statement(accounts, lines, start, end)` | returns `revenue`, `expenses`, `net_income` as `Decimal` | `start` and `end` inclusive |
| `balance_sheet(accounts, lines, as_of)` | returns `assets`, `liabilities`, `equity`, `balanced` | transactions up to and including `as_of` |
| CLI | `PYTHONPATH=src python -m minifs.cli --accounts A.csv --lines L.csv --start D --end D` | prints JSON; amounts are strings |

Account types: `asset`, `liability`, `equity`, `revenue`, `expense`.
Ledger dates are ISO (`YYYY-MM-DD`). Blank debit/credit means zero.

## 2. Rules extracted from the stories

### US-1 Income statement for a period
- R1.1 `start` and `end` are both inclusive.
- R1.2 Revenue = credits − debits on revenue accounts.
- R1.3 Expenses = debits − credits on expense accounts.
- R1.4 Net income = revenue − expenses.
- R1.5 A period with no transactions yields zeros for all three values.

### US-2 Balance sheet as of a date
- R2.1 Transactions up to and including `as_of` are included.
- R2.2 Assets = debit balance of asset accounts.
- R2.3 Liabilities = credit balance of liability accounts.
- R2.4 Equity = credit balance of equity accounts + cumulative net income to date (current earnings).
- R2.5 `balanced` is true when assets = liabilities + equity; for any valid ledger and any date it is true.

### US-3 Input validation
- R3.1 Every entry (all lines sharing an `entry_id`) must have total debits = total credits, otherwise `ValueError`.
- R3.2 A line referencing an account code absent from the accounts file raises `ValueError`.
- R3.3 Validation applies to both `income_statement` and `balance_sheet`.

## 3. Acceptance criteria

| AC | Statement |
|---|---|
| US-1 AC1 | golden data, 2026-01-01..2026-01-31 → revenue 3500, expenses 1200, net income 2300 |
| US-1 AC2 | golden data, 2026-01-01..2026-01-15 → revenue 3000, expenses 0, net income 3000 |
| US-1 AC3 | period with no transactions → zeros |
| US-2 AC1 | golden data, as of 2026-01-31 → assets 12300, liabilities 0, equity 12300, balanced true |
| US-2 AC2 | golden data, as of 2026-01-01 → assets 10000, liabilities 0, equity 10000, balanced true |
| US-2 AC3 | any valid ledger and any date → balanced true |
| US-3 AC1 | entry with debit 100 / credit 90 → `ValueError` from both statements |
| US-3 AC2 | line with unknown account code → `ValueError` |

## 4. Ambiguities and assumptions

| ID | Ambiguity | Assumption (assumed unless the story states it) |
|---|---|---|
| A1 | Is the as-of date inclusive for the balance sheet? | Assumed inclusive, matching R2.1 and the US-2 AC2 result (E1 dated 2026-01-01 is included as of 2026-01-01). |
| A2 | What happens when `start > end` for the income statement? | Assumed to behave as an empty period and return zeros. The stories do not define an error. |
| A3 | Are dates compared as ISO strings or parsed dates? | Assumed ISO `YYYY-MM-DD` strings, so lexicographic comparison is equivalent to chronological order. Non-ISO dates are out of scope. |
| A4 | How are multi-line entries validated? | Assumed one entry = all lines sharing an `entry_id`, regardless of date or position; totals are summed across the whole file. |
| A5 | Does validation run before or after period filtering? | Assumed validation covers the whole ledger passed in, including lines outside the requested period (R3.1/R3.2 place no date limit). |
| A6 | Are negative amounts allowed? | Assumed yes; the rules are arithmetic and do not forbid them. |
| A7 | Are liability/equity transactions in the golden data? | No. The golden ledger has no liability and only one equity posting, so liability behaviour is exercised with constructed in-memory data derived from the rules, not from the code. |
| A8 | Return type of statement values | Assumed `Decimal` for the Python API (stated in the interface) and strings for CLI JSON (stated in the interface). |
| A9 | What is the default branch for the PR? | Assumed `pragati`, the repository default branch. |
| A10 | Does the CLI expose the balance sheet? | The interface shows only `--start/--end`; the CLI implementation also prints a balance sheet as of `--end`. Tested as implemented, noted as an interface observation. |
