# Test execution report — minifs

| Field | Value |
|---|---|
| Execution ID | RUN-20261203-181456 |
| Date (UTC) | 2026-12-03T18:14:56Z |
| Repository | pragatiray2017/poc-fs-automate |
| Base commit | `300ef753ed7227f4729e9667c543d1c86d55c83f` (branch `pragati`) |
| Code under test | `src/minifs` |
| Reference data | `qa/golden` (read-only, unmodified) |
| OS | Linux 6.8.0-1055-gke x86_64 |
| Python | 3.13.15 |
| pytest | 9.2.0 |
| Command | `python -m pytest -v qa/tests --junitxml=qa/evidence/junit.xml` |
| Raw output | `qa/evidence/pytest-run.log` |
| JUnit XML | `qa/evidence/junit.xml` |

## Summary

| Metric | Count |
|---|---|
| Total tests | 29 |
| Passed | 29 |
| Failed | 0 |
| Errors | 0 |
| Skipped | 0 |
| Blocked | 0 |
| Pass rate | 100% |

Wall time: 0.158 s.

## Results by test case

| TC ID | Test | AC / rule | Result |
|---|---|---|---|
| TC-FS-001 | `test_tc_fs_001_income_statement_full_january` | US-1 AC1 | PASS |
| TC-FS-002 | `test_tc_fs_002_income_statement_first_half_of_january` | US-1 AC2 | PASS |
| TC-FS-003 | `test_tc_fs_003_income_statement_empty_period` | US-1 AC3 | PASS |
| TC-FS-004 | `test_tc_fs_004_income_statement_single_day` | R1.1 end boundary | PASS |
| TC-FS-005 | `test_tc_fs_005_income_statement_start_date_inclusive` | R1.1 start boundary | PASS |
| TC-FS-006 | `test_tc_fs_006_revenue_is_credits_minus_debits` | R1.2 | PASS |
| TC-FS-007 | `test_tc_fs_007_expenses_are_debits_minus_credits` | R1.3 | PASS |
| TC-FS-008 | `test_tc_fs_008_income_statement_start_after_end` | A2 (assumed) | PASS |
| TC-FS-009 | `test_tc_fs_009_income_statement_values_are_decimal` | Interface | PASS |
| TC-FS-010 | `test_tc_fs_010_income_statement_aggregates_accounts` | R1.2, R1.3 | PASS |
| TC-FS-011 | `test_tc_fs_011_blank_amounts_load_as_zero` | Interface | PASS |
| TC-FS-012 | `test_tc_fs_012_balance_sheet_as_of_january_31` | US-2 AC1 | PASS |
| TC-FS-013 | `test_tc_fs_013_balance_sheet_as_of_january_1` | US-2 AC2 | PASS |
| TC-FS-014 | `test_tc_fs_014_balance_sheet_as_of_date_inclusive` | R2.1 | PASS |
| TC-FS-015 | `test_tc_fs_015_balance_sheet_before_any_transaction` | R2.1 | PASS |
| TC-FS-016 | `test_tc_fs_016_liabilities_are_credit_balances` | R2.3 | PASS |
| TC-FS-017 | `test_tc_fs_017_equity_includes_current_earnings` | R2.4 | PASS |
| TC-FS-018 | `test_tc_fs_018_balance_sheet_stays_balanced_on_every_date` | US-2 AC3 | PASS |
| TC-FS-019 | `test_tc_fs_019_balance_sheet_return_types` | Interface | PASS |
| TC-FS-020 | `test_tc_fs_020_multi_line_entry_is_balanced` | R3.1 | PASS |
| TC-FS-021 | `test_tc_fs_021_unbalanced_entry_raises_from_income_statement` | US-3 AC1 | PASS |
| TC-FS-022 | `test_tc_fs_022_unbalanced_entry_raises_from_balance_sheet` | US-3 AC1 | PASS |
| TC-FS-023 | `test_tc_fs_023_unknown_account_raises[income]` | US-3 AC2 | PASS |
| TC-FS-023 | `test_tc_fs_023_unknown_account_raises[balance]` | US-3 AC2 | PASS |
| TC-FS-024 | `test_tc_fs_024_unbalanced_multi_line_entry_raises` | R3.1 | PASS |
| TC-FS-025 | `test_tc_fs_025_unknown_account_outside_period_raises` | A5 (assumed) | PASS |
| TC-FS-026 | `test_tc_fs_026_validation_message_names_the_problem` | R3.1, R3.2 | PASS |
| TC-FS-027 | `test_tc_fs_027_cli_prints_golden_values_as_strings` | CLI contract | PASS |
| TC-FS-028 | `test_tc_fs_028_cli_exits_successfully_on_valid_input` | CLI contract | PASS |

## Defects

None. No test exposed a behaviour that contradicts `specs/stories.md` or `qa/golden/expected.json`.

## Observations

1. The CLI prints a `balance_sheet` block as of `--end` in addition to the `income_statement`. The interface section of the stories only lists `--start/--end`, so this extra output is recorded as an interface observation (A10), not a defect.
2. `validate()` runs over the whole ledger passed in, before period filtering. This satisfies R3.1/R3.2 under assumption A5, and TC-FS-025 confirms it.
3. Dates are compared as ISO strings. This is correct for `YYYY-MM-DD` input (A3); non-ISO formats were not tested and are out of scope.
4. Entries are grouped by `entry_id` across the whole file, not per date (A4). TC-FS-020 covers a three-line entry; no story defines duplicate `entry_id` reuse on different dates.
5. Expected values came from `specs/stories.md` and `qa/golden/expected.json`. Constructed datasets for liability and refund scenarios were derived from the stated rules, not from the implementation.

## Reproduce

```
python -m pytest -v qa/tests --junitxml=qa/evidence/junit.xml
```
