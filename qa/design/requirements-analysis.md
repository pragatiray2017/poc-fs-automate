# Requirements analysis — minifs

Source of truth: `specs/stories.md`, `qa/golden/` (read-only reference data).
Code under test: `src/minifs/statements.py`, `src/minifs/cli.py`.

## 1. Interface under test

| Item | Detail |
|---|---|
| Python API | `load_accounts(path)`, `load_lines(path)`, `income_statement(accounts, lines, start, end)`, `balance_sheet(accounts, lines, as_of)` |
| CLI | `PYTHONPATH=src python -m minifs.cli --accounts A.csv --lines L.csv --start YYYY-MM-DD --end YYYY-MM-DD` |
| Accounts CSV | `code,name,type`; type ∈ {asset, liability, equity, revenue, expense} |
| Ledger CSV | `date,entry_id,account,debit,credit`; ISO dates; blank amount = zero |
| Amount type | `Decimal` in Python, strings in CLI JSON |

## 2. Business rules extracted from the stories

### US-1 — Income statement for a period
- R1.1 The period is inclusive at both ends: `start <= date <= end`.
- R1.2 Revenue = credits − debits on `revenue` accounts.
- R1.3 Expenses = debits − credits on `expense` accounts.
- R1.4 Net income = revenue − expenses.
- R1.5 A period with no transactions yields zero for all three values.

### US-2 — Balance sheet as of a date
- R2.1 Transactions up to and including `as_of` are included (`date <= as_of`).
- R2.2 Assets = debit balance of `asset` accounts.
- R2.3 Liabilities = credit balance of `liability` accounts.
- R2.4 Equity = credit balance of `equity` accounts + cumulative net income to date
  (current earnings, i.e. revenue − expenses from the beginning of the ledger through `as_of`).
- R2.5 `balanced` is true when assets = liabilities + equity.

### US-3 — Input validation
- R3.1 Every entry (all lines sharing an `entry_id`) must have total debits = total credits,
  otherwise `ValueError`.
- R3.2 A line referencing an account code absent from the accounts file raises `ValueError`.

## 3. Acceptance criteria (verbatim intent)

| ID | Criterion |
|---|---|
| US-1 AC1 | Golden data, 2026-01-01..2026-01-31 → revenue 3500, expenses 1200, net income 2300 |
| US-1 AC2 | Golden data, 2026-01-01..2026-01-15 → revenue 3000, expenses 0, net income 3000 |
| US-1 AC3 | A period with no transactions → zeros |
| US-2 AC1 | Golden data, as of 2026-01-31 → assets 12300, liabilities 0, equity 12300, balanced true |
| US-2 AC2 | Golden data, as of 2026-01-01 → assets 10000, liabilities 0, equity 10000, balanced true |
| US-2 AC3 | Any valid ledger, any date → balanced is true |
| US-3 AC1 | Entry with debit 100 / credit 90 → `ValueError` from both statements |
| US-3 AC2 | Line with unknown account code → `ValueError` |

## 4. Reference data

`qa/golden/ledger.csv` contains four balanced entries:

| Entry | Date | Lines |
|---|---|---|
| E1 | 2026-01-01 | Cash 10000 dr / Owner Equity 10000 cr |
| E2 | 2026-01-15 | Cash 3000 dr / Sales Revenue 3000 cr |
| E3 | 2026-01-31 | Rent Expense 1200 dr / Cash 1200 cr |
| E4 | 2026-01-31 | Accounts Receivable 500 dr / Sales Revenue 500 cr |

`qa/golden/expected.json` holds the expected values for three income-statement
scenarios and two balance-sheet scenarios. It is used as the oracle and is never modified.

## 5. Ambiguities found in the stories

| ID | Ambiguity | Resolution used |
|---|---|---|
| A1 | `expected.json` includes `start` / `end` / `as_of` echo fields; the stories do not state that the Python functions return them. | Treated as scenario metadata, not required output. Tests compare the amount fields defined by the ACs. |
| A2 | US-3 does not say whether validation happens in `load_lines` or in the statement functions. | Tests require `ValueError` from `income_statement` and `balance_sheet` (US-3 AC1 says "from both statements"). |
| A3 | US-3 does not state the validation scope when a period is requested. | Assumed: the whole ledger is validated regardless of the requested period. |
| A4 | Date values are "ISO dates"; no statement about non-ISO input or `datetime.date` objects. | Assumed: callers pass `YYYY-MM-DD` strings. |
| A5 | No statement about contra entries (debit to revenue, credit to expense). | Assumed from R1.2/R1.3: amounts are net, so contra entries reduce the totals. |
| A6 | No statement about rounding/quantization. | Assumed: exact `Decimal` arithmetic, no rounding. |
| A7 | CLI output schema and exit code on invalid input are not specified. | Assumed: CLI prints the JSON documented by the Interface; invalid input exits non-zero. Recorded as an observation, not a hard requirement. |
| A8 | No statement about empty ledgers (header only). | Assumed valid and equivalent to "no transactions". |

## 6. Assumptions (all marked "assumed")

1. **AS-1** Dates are ISO `YYYY-MM-DD` strings; lexicographic comparison equals chronological comparison.
2. **AS-2** `start`, `end`, `as_of` are strings, not `datetime.date` objects.
3. **AS-3** Blank `debit`/`credit` means zero (stated in the stories, restated for completeness).
4. **AS-4** Validation covers every entry in the ledger file, including entries outside the requested period.
5. **AS-5** `ValueError` for an unknown account is raised when a statement function is called, not at load time.
6. **AS-6** Statement functions return only the amount fields; `start`/`end`/`as_of` are not part of the return value.
7. **AS-7** `balanced` is a Python `bool` and serialises to JSON `true`/`false`.
8. **AS-8** `revenue`/`expenses` are net figures; contra entries reduce them.
9. **AS-9** No rounding or quantization is applied.
10. **AS-10** An empty ledger (header row only) is valid and yields zeros.
11. **AS-11** The CLI uses `--end` as the balance-sheet as-of date.
12. **AS-12** On invalid input the CLI exits non-zero (Python default behaviour) rather than printing a statement.

## 7. Risks / areas not covered by the stories

- Concurrent or streaming input, very large files, performance.
- Non-ISO dates, non-numeric amounts, duplicate account codes, unknown account types.
- Multi-currency, rounding policy, closing entries.
- Authentication/authorisation: not applicable to this library.

These are recorded as limitations in `qa/POC-summary.md`; no tests assert behaviour there.
