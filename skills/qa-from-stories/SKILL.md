---
name: qa-from-stories
description: Turn user stories with acceptance criteria into a test design, pytest tests, executed results and evidence, then open a PR. Use when asked to run QA, validate stories, or produce a test execution report.
triggers:
  - run qa
  - qa from stories
  - test execution report
---

# QA from user stories

## Inputs
- `specs/stories.md`: interface, rules and acceptance criteria (AC).
- `qa/golden/`: reference data and `expected.json`. Treat as READ-ONLY.

## Rules
- Never change `qa/golden/*` or expected values to make a test pass.
- Never derive expected results from the code under test.
- Never invent results. Report only what the test run produced.
- Mark any assumption not stated in the stories as "assumed".
- If a test fails because of a real defect, record it as a defect and do not hide it.

## Steps
1. **Analyse.** Read `specs/stories.md` and `src/`. Write `qa/design/requirements-analysis.md`:
   rules, acceptance criteria, ambiguities and assumptions.
2. **Design.** Write `qa/design/test-design.md`:
   - test conditions, including positive, negative and boundary cases
   - traceability table: story, AC, test case ID (TC-FS-001 ...)
   - test case table: ID, description, input, expected result
3. **Automate.** Write pytest tests in `qa/tests/`, one or more per test case.
   Put the TC ID in the test name or docstring. Use `qa/golden` data.
   Include negative tests, such as an unbalanced entry or an unknown account, which must raise `ValueError`.
4. **Execute.** Run:
   `python -m pytest -v qa/tests --junitxml=qa/evidence/junit.xml 2>&1 | tee qa/evidence/pytest-run.log`
   Use `set -o pipefail` so a failing test fails the step.
5. **Report.** Write `qa/evidence/test-execution-report.md`:
   execution ID, date, environment, summary (total, passed, failed, blocked, pass rate),
   results by TC ID, defects, observations.
6. **Summarise.** Write `qa/POC-summary.md`: objective, approach, coverage, limitations, next steps.
7. **CI.** Ensure `.github/workflows/tests.yml` runs the tests and uploads `qa/evidence/` as an artifact.
8. **Deliver.** Create a branch, commit, push and open a PR to the default branch.
   In the PR body, give the pass/fail counts and list every assumption.

## Output locations
| Artifact | Path |
|---|---|
| Requirements analysis | `qa/design/requirements-analysis.md` |
| Test design | `qa/design/test-design.md` |
| Tests | `qa/tests/` |
| Evidence | `qa/evidence/` |
| Summary | `qa/POC-summary.md` |

## Done when
- Every AC maps to at least one passing or reported test.
- Evidence files exist and match the actual run.
- The PR is open with assumptions listed.