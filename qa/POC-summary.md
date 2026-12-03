# POC summary — QA from stories for minifs

## Objective

Validate the `minifs` financial statements module against the user stories in `specs/stories.md`,
using `qa/golden/` as read-only reference data, and deliver the tests, evidence and report as a pull request.

## Approach

1. Read the stories and the code under test; recorded rules, acceptance criteria, ambiguities and assumptions in `qa/design/requirements-analysis.md`.
2. Designed positive, negative and boundary test cases with a story/AC traceability table in `qa/design/test-design.md`.
3. Automated 29 pytest tests in `qa/tests/` (income statement, balance sheet, validation, CLI).
4. Executed the suite with JUnit XML and a captured log in `qa/evidence/`.
5. Reported the run in `qa/evidence/test-execution-report.md`.
6. Added `.github/workflows/tests.yml` to run the suite in CI and upload `qa/evidence/`.

## Coverage

| Story | Acceptance criteria | Result |
|---|---|---|
| US-1 Income statement | AC1, AC2, AC3 + inclusive boundaries, sign rules, aggregation, Decimal types | 11 tests, all pass |
| US-2 Balance sheet | AC1, AC2, AC3 + as-of boundary, liabilities, current earnings, multi-line entries | 9 tests, all pass |
| US-3 Input validation | AC1, AC2 + multi-line imbalance, out-of-period unknown account, message content | 7 tests, all pass |
| CLI interface | JSON shape, string amounts, exit code | 2 tests, all pass |

All 29 tests passed (100%). No defects found.

## Assumptions

Every assumption is listed in `qa/design/requirements-analysis.md` (A1–A10) and repeated in the PR body:
as-of date inclusive, `start > end` yields zeros, ISO date strings, entries grouped by `entry_id` across the file,
validation over the whole ledger, negative amounts allowed, liability behaviour tested with constructed data,
`Decimal` API values and string CLI values, `pragati` as the default branch, and the CLI's extra balance-sheet block.

## Limitations

- Golden data has no liability postings, so liabilities are exercised only with constructed datasets derived from the rules.
- Non-ISO date formats and duplicate `entry_id` reuse across dates are out of scope; no story defines them.
- The CLI is tested through a subprocess against the golden files; interactive behaviour is not applicable.
- Only Python 3.13.15 on Linux was exercised locally; CI runs 3.11 and 3.13.

## Next steps

- Confirm the open assumptions (A1–A10) with the product owner and turn them into explicit acceptance criteria.
- Add golden fixtures with liability and refund postings so those paths are covered by reference data.
- Decide whether the CLI should expose the balance sheet as an option instead of always printing it.
- Add coverage measurement once the story set is stable.
