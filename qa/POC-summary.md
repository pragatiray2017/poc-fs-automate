# POC summary — QA for minifs

## Objective

Validate the `minifs` financial-statement library against the user stories in
`specs/stories.md`, using `qa/golden/` as a read-only oracle, and deliver the
design, automated tests, execution evidence and a summary in one pull request.

## Approach

1. **Requirements analysis** (`qa/design/requirements-analysis.md`): extracted
   rules R1.1–R3.2, eight acceptance criteria, eight ambiguities and twelve
   assumptions (AS-1 to AS-12). Nothing was inferred from the implementation.
2. **Test design** (`qa/design/test-design.md`): 20 test cases covering positive,
   negative and boundary conditions, with a full traceability table from story/AC
   to TC ID. Every AC maps to at least one test case.
3. **Automation** (`qa/tests/`): 28 pytest items in five modules plus a
   `conftest.py`. Golden scenarios read `qa/golden/` directly; custom-ledger
   scenarios are written to `tmp_path` with expected values hand-computed from
   the rules. Negative tests assert `ValueError` for unbalanced entries and
   unknown accounts, from both statement functions.
4. **Execution** (`qa/evidence/`): the suite was run with
   `python -m pytest -v qa/tests --junitxml=qa/evidence/junit.xml` under
   `set -o pipefail`. Log and JUnit XML are committed as evidence.
5. **CI** (`.github/workflows/tests.yml`): runs the same command on push and pull
   request and uploads `qa/evidence/` as a build artifact.

## Coverage

| Story | Acceptance criteria covered | Test cases |
|---|---|---|
| US-1 Income statement | AC1, AC2, AC3 + period rules | TC-FS-001 … TC-FS-006, TC-FS-020 |
| US-2 Balance sheet | AC1, AC2, AC3 + inclusion/equity rules | TC-FS-007 … TC-FS-012, TC-FS-020 |
| US-3 Validation | AC1, AC2 + multi-line entries | TC-FS-013 … TC-FS-017, TC-FS-019 |
| Interface | Decimal values, CLI JSON types | TC-FS-006, TC-FS-018 |

Result: **28/28 test items passed, 20/20 test case IDs passed, 0 defects**.

## Assumptions

All assumptions are marked "assumed" in the requirements analysis. Summary:

1. **AS-1** Dates are ISO `YYYY-MM-DD` strings.
2. **AS-2** `start`, `end`, `as_of` are strings, not `datetime.date` objects.
3. **AS-3** Blank debit/credit means zero.
4. **AS-4** Validation covers the whole ledger, including entries outside the requested period.
5. **AS-5** Unknown-account `ValueError` is raised by the statement functions, not by `load_lines`.
6. **AS-6** Statement functions return only the amount fields; `start`/`end`/`as_of` in `expected.json` are scenario metadata.
7. **AS-7** `balanced` is a Python `bool`, serialised as JSON `true`/`false`.
8. **AS-8** Revenue and expenses are net figures, so contra entries reduce them.
9. **AS-9** No rounding or quantisation is applied.
10. **AS-10** An empty ledger (header only) is valid and yields zeros.
11. **AS-11** The CLI uses `--end` as the balance-sheet as-of date.
12. **AS-12** The CLI exits non-zero on invalid input rather than printing a statement.

## Limitations

- Only the five account types named in the stories are exercised.
- No tests for non-ISO dates, non-numeric amounts, duplicate account codes,
  unknown account types, multi-currency, rounding policy or closing entries.
- No performance, concurrency or large-file testing.
- The CLI schema and exit codes are assumed, because the stories do not define them.
- The exploratory randomised check of the `balanced` invariant is not part of the
  committed suite; TC-FS-009 is the reproducible check.
- Tests assert the amount fields, not the exact return dictionary, because the
  stories do not define the full output schema (A1).

## Next steps

1. Confirm or correct assumptions AS-4, AS-6 and AS-12 with the product owner;
   update tests if the agreed behaviour differs.
2. Add stories for invalid date formats, unknown account types and rounding,
   then extend the suite.
3. Consider asserting the full return schema once it is specified.
4. Keep `qa/golden/` read-only and extend it with additional balanced scenarios.
