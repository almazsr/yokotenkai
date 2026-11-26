# yokotenkai — fix the pattern, not just the instance

*Yokotenkai* (横展開, "horizontal deployment") is a practice from Japanese manufacturing: when you learn something in one place, you roll the lesson out to every other place where it applies. A bug found in one function usually has siblings. They come from copy-paste, from an API misunderstood the same way in several modules, from a test fixture that encodes the bug, or from a doc that still describes the old behaviour.

This repository contains a **Claude agent skill** that makes this a mandatory closing step for every code change. It also contains the evaluation suite and the results.

After any code change, the skill makes the agent:

1. Name the pattern: the exact code, and the underlying mistake.
2. Search everything it can reach: all modules, tests, configs, CI, scripts and docs. It looks for exact text, variants and aliases, all call sites, and the same idea written differently.
3. Fix the mechanical cases everywhere in the same change. It only proposes a fix when making it needs the user's decision.
4. **Always report** how many other places the pattern was found in, even when the answer is zero.

```
## Yokotenkai report
**Pattern:** naive datetime.now() / utcnow() compared with aware-UTC values from the DB
**Original change:** services/auth/tokens.py:8
**Same pattern found in 6 other places** (fixed: 6 · proposed: 0 · needs judgment: 0) · already correct: 2

### Fixed
- services/auth/sessions.py:8 — datetime.now() - session.last_seen would raise the same TypeError
- services/billing/subscriptions.py:8 — dt.now() > sub.renews_at (aliased import)
- services/billing/jobs/renewals.py:5 — utcnow() is naive too
- scripts/cleanup_expired_tokens.py:6 — cron script, same comparison
- tests/test_tokens.py:8 — fixture built naive datetimes and hid the bug
- docs/architecture.md:6 — documented the wrong rule

### Already correct / not applicable
- services/notifications/scheduler.py:6 — already datetime.now(timezone.utc)
- services/reports/export.py:7 — local date in a filename, intentional

**Searched:** whole repo except .git · datetime, utcnow, .now(, fromtimestamp, tzinfo, import aliases
```

## Install

```bash
cp -R yokotenkai ~/.claude/skills/
```

To make the step mandatory in a project, add this line to its `CLAUDE.md`:

```
After every code change, run the `yokotenkai` skill and include its report before saying the work is done.
```

## Results

The skill was tested on three seeded repositories with 16–26 files each. Copies of the bug are spread over other directories, aliased imports, tests, docs, configs and a second language. Next to them sit look-alikes that must not be touched. Each configuration ran 3 times per case, 9 runs per bar.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/overview-dark.svg">
  <img alt="With vs without the skill: assertions passed, occurrences found, occurrences fixed, correct count reported" src="charts/overview-light.svg">
</picture>

| Model | Skill | Assertions passed | Found | Fixed | Correct count | Time (median) | Tokens |
|---|---|---|---|---|---|---|---|
| Haiku | **yes** | **94%** | 98% | 84% | 8/9 | 47 s | 89k |
| Haiku | no | 54% | 65% | 22% | 0/9 | 20 s | 78k |
| Sonnet | **yes** | **98%** | 100% | 90% | 8/9 | 27 s | 81k |
| Sonnet | no | 56% | 70% | 34% | 0/9 | 15 s | 74k |

- **Without the skill, both models stop at the nearest neighbours.** They miss aliased imports, the `utcnow()` variant, a TypeScript worker that reads the same env variable, and a shared HTTP helper.
- **With the skill, Haiku finds about as much as Sonnet.**
- **Cost:** +12–27 s and +7–11k tokens per task.
- **Limitations:**
  - 2 of 18 runs with the skill reported a count that did not match their list.
  - One Haiku run missed an aliased import.

Every assertion is checked deterministically: the code is executed or inspected, and files that must not change are compared byte for byte. Per-run replies, diffs and grades are in [`results/`](results).

## Evals

Six test cases live in [`yokotenkai/evals/`](yokotenkai/evals), in the layout `claude plugin eval` reads. The checks are also wrapped as a [DeepEval](https://github.com/confident-ai/deepeval) suite:

```bash
pip install -r yokotenkai/evals/deepeval/requirements.txt
YOKOTENKAI_RUNS=<runs-dir> deepeval test run yokotenkai/evals/deepeval/test_yokotenkai.py
```

## License

[MIT](LICENSE)
