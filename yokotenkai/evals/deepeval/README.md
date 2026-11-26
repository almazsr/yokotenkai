# DeepEval suite for yokotenkai

Grades finished runs of the skill on the cases in `../<case>/`.
A run is a directory with `outputs/repo/` (the project after the agent worked) and `outputs/response.md` (its final reply).

```bash
pip install -r requirements.txt
YOKOTENKAI_RUNS=/path/to/yokotenkai-workspace/iteration-1 YOKOTENKAI_CONFIG=with_skill deepeval test run test_yokotenkai.py
```

| Metric | Kind | Passes when |
|---|---|---|
| OriginalFix | deterministic | the change the user asked for works (code is executed / inspected) |
| PatternCoverage | deterministic | every seeded occurrence is fixed or named in the reply |
| UntouchedIntact | deterministic | look-alikes that are already correct and vendored files are not modified |
| ReportPresent | deterministic | the reply contains a same-pattern report section |
| ReportedCount | deterministic | the number of other places in the report equals the ground truth |
| YokotenkaiCompleteness | GEval (LLM judge) | fix + search + correct count, compared with `expected_outcome` |
| ReportUsefulness | GEval (LLM judge) | file:line, fixed vs proposed, search scope stated |

The GEval metrics run only if `ANTHROPIC_API_KEY` (Claude judge; set the model id in `YOKOTENKAI_JUDGE_MODEL`) or `OPENAI_API_KEY` is set.
Ground truth for each case lives in `checks.py` (`CASES`).

`YOKOTENKAI_CONFIG` takes a comma-separated list of configuration folders, e.g. `haiku_with_skill,sonnet_with_skill`.
