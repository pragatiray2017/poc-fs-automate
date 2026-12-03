# Test execution report — minifs

## 1. Identification

| Field | Value |
|---|---|
| Execution ID | QA-RUN-20261203-01 |
| Date | 2026-12-03 |
| Repository | pragatiray2017/poc-fs-automate |
| Branch | pragati (baseline commit 300ef75) |
| Requirement baseline | `specs/stories.md` |
| Oracle | `qa/golden/expected.json`, `specs/stories.md` |
| Test design | `qa/design/test-design.md` |

## 2. Environment

| Field | Value |
|---|---|
| OS | Linux |
| Python | 3.13.15 (`/usr/local/bin/python`) |
| pytest | 9.2.0 |
| pluggy | 1.7.0 |
| Command | `set -o pipefail; python -m pytest -v qa/tests --junitxml=qa/evidence/junit.xml 2>&1 \| tee qa/evidence/pytest-run.log` |
| Working directory | repository root |
| Data | `qa/golden/` (unmodified) |

## 3. Summary

| Metric | Value |
|---|---|
| Total test items | 28 |
| Passed | 28 |
| Failed | 0 |
| Blocked | 0 |
| Skipped | 0 |
| Pass rate | 100% |
| Test case IDs | 20 |
| Test case IDs passed | 20 |
| Defects found | 0 |
| Wall time | 0.16 s |

Every acceptance criterion in `specs/stories.md` maps to at least one executed test
(see `qa/design/test-design.md`, section 2).

## 4. Results by test case ID

| TC ID | Covers | Test items | Passed | Failed | Result |
|---|---|---|---|---|---|
| TC-FS-001 | US-1 AC1 | 1 | 1 | 0 | Pass |
| TC-FS-002 | US-1 AC2 | 1 | 1 | 0 | Pass |
| TC-FS-003 | US-1 AC3 | 1 | 1 | 0 | Pass |
| TC-FS-004 | US-1 R1.1 inclusive period | 1 | 1 | 0 | Pass |
| TC-FS-005 | US-1 R1.2/R1.3 contra entries | 1 | 1 | 0 | Pass |
| TC-FS-006 | Interface: exact Decimal | 1 | 1 | 0 | Pass |
| TC-FS-007 | US-2 AC1 | 1 | 1 | 0 | Pass |
| TC-FS-008 | US-2 AC2 | 1 | 1 | 0 | Pass |
| TC-FS-009 | US-2 AC3 balanced invariant | 5 | 5 | 0 | Pass |
| TC-FS-010 | US-2 R2.1 as-of inclusion | 1 | 1 | 0 | Pass |
| TC-FS-011 | US-2 R2.2/R2.3/R2.4 | 1 | 1 | 0 | Pass |
| TC-FS-012 | US-2 R2.4 current earnings | 1 | 1 | 0 | Pass |
| TC-FS-013 | US-3 AC1 unbalanced entry | 1 | 1 | 0 | Pass |
| TC-FS-014 | US-3 AC2 unknown account | 1 | 1 | 0 | Pass |
| TC-FS-015 | US-3 R3.1 multi-line entry | 1 | 1 | 0 | Pass |
| TC-FS-016 | US-3 AC1 0.01 imbalance | 1 | 1 | 0 | Pass |
| TC-FS-017 | US-3 AC2 ledger-wide validation (assumed AS-4) | 1 | 1 | 0 | Pass |
| TC-FS-018 | Interface: CLI JSON types | 1 | 1 | 0 | Pass |
| TC-FS-019 | US-3 AC1 via CLI (assumed AS-12) | 1 | 1 | 0 | Pass |
| TC-FS-020 | Golden `expected.json` oracle | 5 | 5 | 0 | Pass |

Raw evidence: `qa/evidence/pytest-run.log`, `qa/evidence/junit.xml`.

## 5. Defects

None. No test failed, so no defect was raised.

## 6. Observations

1. **No functional defect found.** All golden values in `expected.json` and all
   story acceptance criteria were reproduced by the implementation on the first run.
2. **Output shape (assumption A1 / AS-6).** `qa/golden/expected.json` carries
   `start`/`end`/`as_of` echo fields. The Python functions return only the amount
   fields defined by the stories. The tests therefore compare amounts, not the whole
   dictionary. This is a documentation ambiguity, not a failure.
3. **Validation scope (assumption AS-4).** TC-FS-017 confirms that a bad entry
   outside the requested period still raises `ValueError`. This is the assumed
   behaviour; the stories do not state the scope explicitly.
4. **CLI failure mode (assumption AS-12).** On an unbalanced ledger the CLI exits
   with code 1 and a Python traceback; no statement is printed. This was observed
   and asserted in TC-FS-019 as an assumed behaviour, not as a stated requirement.
5. **Exploratory check (not part of the committed suite).** Before writing the
   suite, 300 randomly generated balanced ledgers were evaluated at five as-of
   dates; the `balanced` invariant held in every case. This is supporting evidence
   for US-2 AC3, not a substitute for TC-FS-009.
6. **No rounding or quantisation** is applied; Decimal values are exact
   (TC-FS-006 confirms 0.1 + 0.2 = 0.3 exactly).

## 7. Verdict

The implementation satisfies every acceptance criterion in `specs/stories.md`
for the tested scenarios. QA status: **PASS** (28/28 test items, 20/20 test case IDs).
