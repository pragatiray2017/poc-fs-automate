
label test

## OpenHands label automation

Adding a label to a pull request starts an OpenHands Cloud conversation
(see `.github/workflows/openhands-labels.yml`). Requires the repo secret `OPENHANDS_API_KEY`.

| Label | What OpenHands does |
|---|---|
| `openhands-review` | Reviews the PR against `specs/stories.md` and comments findings |
| `openhands-golden` | Runs `qa/tests` and compares results to the golden values; reports mismatches |

`needs-qa lead-review` is a manual merge gate and does not trigger OpenHands.

label test testing PR
