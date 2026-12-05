# Test execution report — minifs (re-run 2026-12-05)

## 1. Identification

| Field | Value |
|---|---|
| Execution ID | QA-RUN-20261205-01 |
| Date | 2026-12-05 |
| Repository | pragatiray2017/poc-fs-automate |
| Baseline branch | `pragati` at `ffa94a1` (unchanged) |
| Work branch | `qa/minifs-rerun-20261205` |
| Requirement baseline | `specs/stories.md` |
| Oracle | `qa/golden/expected.json`, `specs/stories.md` |
| Test design | `qa/design/test-design.md` |
| Data | `qa/golden/` used read-only and unmodified |

## 2. Environment

| Field | Value |
|---|---|
| OS | Linux |
| Python | 3.13.15 (`/usr/local/bin/python3`) |
| pytest | 9.2.0 (pluggy 1.7.0) |
| Command | `set -o pipefail; python -m pytest -v qa/tests --junitxml=qa/evidence/junit.xml 2>&1 \| tee qa/evidence/pytest-run.log` |
| Working directory | repository root |

## 3. Summary

| Metric | Value |
|---|---|
| Test items collected | 28 |
| Passed | 28 |
| Failed | 0 |
| Errors | 0 |
| Skipped / blocked | 0 |
| Pass rate | 100% |
| Test case IDs covered | 20 / 20 |
| Defects found | 0 |

Machine-readable evidence: `qa/evidence/junit.xml`
(`tests="28" failures="0" errors="0" skipped="0"`).
Full console log: `qa/evidence/pytest-run.log`.

## 4. Coverage by story

| Story | Acceptance criteria | Test cases | Result |
|---|---|---|---|
| US-1 Income statement | AC1, AC2, AC3 + inclusive period boundaries, sign rules, aggregation | TC-FS-001 … TC-FS-006, TC-FS-020 | 11 pass |
| US-2 Balance sheet | AC1, AC2, AC3 + inclusive as-of date, equity/current-earnings rules | TC-FS-007 … TC-FS-012, TC-FS-020 | 11 pass |
| US-3 Input validation | AC1, AC2 + multi-line entries | TC-FS-013 … TC-FS-017, TC-FS-019 | 6 pass |
| Interface | Decimal amounts, CLI JSON string types | TC-FS-006, TC-FS-018 | 2 pass |

Every acceptance criterion in `specs/stories.md` maps to at least one executed test
case (see the traceability table in `qa/design/test-design.md`).

## 5. Assumptions

The stories leave some behaviour unspecified. The suite asserts the following
assumptions; each is marked "assumed" in `qa/design/requirements-analysis.md`.

1. **AS-1** Dates are ISO `YYYY-MM-DD` strings.
2. **AS-2** `start`, `end`, and `as_of` are strings, not `datetime.date` objects.
3. **AS-3** A blank debit or credit cell means zero.
4. **AS-4** Validation covers the whole ledger, including entries outside the requested period.
5. **AS-5** An unknown-account `ValueError` is raised by the statement functions, not by `load_lines`.
6. **AS-6** Statement functions return only the amount fields; `start`/`end`/`as_of` in `expected.json` are scenario metadata.
7. **AS-7** `balanced` is a Python `bool`, serialised as JSON `true`/`false`.
8. **AS-8** Revenue and expenses are net figures, so contra entries reduce them.
9. **AS-9** No rounding or quantisation is applied to `Decimal` results.
10. **AS-10** An empty ledger (header only) is valid and yields zeros.
11. **AS-11** The CLI uses `--end` as the balance-sheet as-of date.
12. **AS-12** The CLI exits non-zero on invalid input rather than printing a statement.

## 6. Observations

- All 28 items pass on the current `pragati` baseline; no regressions were observed.
- `qa/golden/` was read only. `git status` shows no modification to the golden data.
- This run re-executed the existing suite in `qa/tests/`; it did not add or alter
  test logic or application code.

## 7. Conclusion

QA from stories for `minifs` passes: 28/28 test items, 20/20 test cases, 0 defects,
100% pass rate against the `qa/golden/` oracle and the `specs/stories.md` rules.
