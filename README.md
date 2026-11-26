# yokotenkai — fix the pattern, not just the instance

*Yokotenkai* (横展開, "horizontal deployment") is a practice from Japanese manufacturing: when you learn something in one place, you roll the lesson out to every other place where it applies. A bug found in one function usually has siblings. They come from copy-paste, from an API misunderstood the same way in several modules, from a test fixture that encodes the bug, or from a doc that still describes the old behaviour.

This repository contains a **Claude agent skill** that makes this a mandatory closing step for every code change. It also contains the evaluation suite and the results that show what the skill changes.

After any code change (bug fix, security fix, refactor, rename, config change), the skill makes the agent:

1. Name the pattern at two levels: the **literal** signature (the exact code) and the **root-cause** signature (the underlying mistake).
2. Search everything it can reach: all modules, tests, configs, CI, IaC, scripts, docs and comments. It uses several strategies: exact text, variants and aliases, structural (all call sites), semantic, and docs.
3. Classify every hit as *same issue*, *needs judgment*, *already correct* or *false positive*.
4. Fix the mechanical cases everywhere in the same change. It proposes a change, instead of making it, only when making it needs a decision from the user.
5. **Always report** how many other places the pattern was found in, even when the answer is zero.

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

**Searched:** whole repo except .git · datetime, utcnow, .now(, fromtimestamp, tzinfo, import aliases · all uses of expires_at / renews_at / last_seen
```
*(An actual report from a test run, shortened and translated. The test prompts were in Russian, and the skill answers in the user's language.)*

## Install

Copy the skill folder into your skills directory:

```bash
cp -R yokotenkai ~/.claude/skills/
```

To install it for one project only, copy it to `<repo>/.claude/skills/` instead. In claude.ai, upload `yokotenkai/SKILL.md` as a skill.

Claude decides on its own when to use a skill, so it can still skip one. To make the step truly mandatory, add this line to the project's `CLAUDE.md`:

```
After every code change, run the `yokotenkai` skill and include its report before saying the work is done.
```

For a hard guarantee, add a `Stop` hook that blocks the end of a turn which edited code but has no `Yokotenkai report`.

## Results

### Hard cases, 3 runs per configuration

Three seeded repositories with 16–26 files each. The copies of the bug are spread over other directories, aliased imports, tests, docs, configs and a second language. Next to them sit look-alikes that are already correct and must not be touched. Each configuration ran 3 times per case, so every bar below is the mean of 9 runs.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/overview-dark.svg">
  <img alt="With vs without the skill: assertions passed, occurrences found, occurrences fixed, correct count reported" src="charts/overview-light.svg">
</picture>

| Model | Skill | Assertions passed | Occurrences found | Fixed in the same change | Correct count reported | Wall time (median) | Tokens (mean) |
|---|---|---|---|---|---|---|---|
| Haiku | **yes** | **94%** ± 11% | 98% | 84% | 8/9 | 47 s | 89k |
| Haiku | no | 54% ± 17% | 65% | 22% | 0/9 | 20 s | 78k |
| Sonnet | **yes** | **98%** ± 5% | 100% | 90% | 8/9 | 27 s | 81k |
| Sonnet | no | 56% ± 14% | 70% | 34% | 0/9 | 15 s | 74k |

What this shows:

- **Without the skill, both models stop at the nearest neighbours.** They miss the aliased import (`dt.now()`), the `utcnow()` variant, the TypeScript worker that reads the same environment variable, and the shared `getJson` helper. In the `fetch` case, Haiku without the skill mentioned at most one of the five other places.
- **With the skill, Haiku finds about as much as Sonnet.** The cheaper model with the skill outperforms the stronger model without it.
- **Without the skill, neither model ever reported a count that matched the ground truth (0/9).** With the skill both did in 8 of 9 runs.
- **The skill costs time and tokens:** about +27 s median and +11k tokens per task on Haiku, and +12 s and +7k tokens on Sonnet.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/by-case-dark.svg">
  <img alt="Assertions passed per case for Haiku and Sonnet, with and without the skill" src="charts/by-case-light.svg">
</picture>

In the env-var case, Sonnet *without* the skill fixed a larger share of places (81% vs 71%). With the skill, Sonnet put the TypeScript worker under *needs judgment* instead of renaming it, because the worker reads the same `.env` file and a silent rename could point it at `localhost`. That is a defensible call, and the run still reported the place, so it counts as found but not fixed.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/cost-dark.svg">
  <img alt="Wall time and tokens per task" src="charts/cost-light.svg">
</picture>

### Skill v1 → v2

The first hard-case round (iteration 2, one run each) exposed two weaknesses in the skill:

- **Fixed too little.** Haiku proposed fixes instead of making them ("it's another module"), and once classed a dev script that had the bug as "not applicable".
- **Count did not match the list.** Sonnet listed 6 places but reported 5, because it kept the test fixture out of the count.

v2 changes two rules. Mechanical fixes are applied everywhere by default, and proposing is reserved for cases that need the user's decision. N must equal the number of listed places, and tests, docs and scripts count like any other place. The v1 text is in [`results/skill-v1/SKILL.md`](results/skill-v1/SKILL.md).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/versions-dark.svg">
  <img alt="Skill v1 vs v2: occurrences fixed and assertions passed" src="charts/versions-light.svg">
</picture>

### Easy cases (iteration 1)

Three small repositories with 5–6 files, run on the session's default model, one run each:

| Case | Real other occurrences | With skill | Without skill |
|---|---|---|---|
| Python: crash on empty cart | 4 | 6/6 | 4/6 |
| JS: SQL injection | 3 | 5/5 | 5/5 |
| A fix with no other occurrences | 0 | 5/5 | 4/5 |

On repositories this small the baseline also notices every sibling. The skill's contribution is the report: an explicit count with `file:line` references, the search scope, and a report even when the count is 0.

### Remaining issues with v2

- **2 of 18 reports had a count that did not match the list:** one counted a non-occurrence (9 instead of 7), one reported 6 while listing 7.
- **One Haiku run missed the aliased `dt.now()` import.**
- **Haiku takes about 2.3× longer with the skill than without it.**

## Test cases

| Case | What is seeded | Must not be touched |
|---|---|---|
| `py-naive-datetime-monorepo` | 6 copies: another service, `dt.now()` alias, `utcnow()`, cron script, test fixture, architecture doc | `vendor/`, an already-correct module, an intentional local-time filename |
| `env-var-rename-polyglot` | `REDIS_URL` left in `.env.example`, docker-compose, k8s, CI, healthcheck script, README and a TypeScript worker | `SESSION_REDIS_URL`, `app/sessions.py` |
| `ts-fetch-unchecked-response` | `res.json()` without `res.ok` in two modules (one via `.then`), a shared helper, a seed script and a README example | code that already checks `res.ok`, axios code, a test mock |
| `py-empty-cart-crash` | 4 unguarded `items[0]` / `next(iter(...))` | 2 already-guarded functions |
| `js-sql-injection` | 3 string-built SQL queries (template literal and `+`) | already-parameterized queries |
| `unique-fix-zero-matches` | none; checks that a report with N = 0 is still written | unrelated modules |

Each case lives in [`yokotenkai/evals/<case>/`](yokotenkai/evals) in the layout `claude plugin eval` reads: `prompt.md`, `case.yaml`, `graders/` and `files/`.

## Grading

Every assertion is checked deterministically from the resulting repository and the final reply. There is no LLM judge in the reported numbers. The checks are in [`yokotenkai/evals/deepeval/checks.py`](yokotenkai/evals/deepeval/checks.py):

- **The original fix works.** The code is imported and executed, or inspected with a regex.
- **Every seeded occurrence is handled.** It is either fixed in the code, or named in the reply outside the "already correct" and "searched" sections.
- **Look-alikes and vendored files are byte-identical** to the fixture.
- **A report section is present.**
- **The reported count is within the accepted range.** Borderline places, such as vendored code or a historical CHANGELOG entry, may be counted under *needs judgment*, so the range allows for them.

The same checks are wrapped as a [DeepEval](https://github.com/confident-ai/deepeval) suite. It has optional GEval metrics that run only when a judge model is configured.

```bash
pip install -r yokotenkai/evals/deepeval/requirements.txt
YOKOTENKAI_RUNS=results/iteration-3 \
YOKOTENKAI_CONFIG=haiku_with_skill,sonnet_with_skill \
  deepeval test run yokotenkai/evals/deepeval/test_yokotenkai.py
```

The checks need the full repository each run produced. This repo stores only `changes.diff` per run, so to re-grade you re-create each run's repository: copy the case's `files/` and apply the diff.

## Reproducing

1. **Run each case.** For every case, copy `yokotenkai/evals/<case>/files/` into a fresh directory and give the prompt from `prompt.md` to an agent. Run it with the skill and without it. With Claude Code you can also run `cd yokotenkai && claude plugin eval . --scaffold --allow-tools Write,Edit,Bash`.
2. **Save the reply** as `outputs/response.md` and the resulting project as `outputs/repo/`.
3. **Grade:**

   ```bash
   python yokotenkai/evals/deepeval/grade.py <runs-dir>
   ```

4. **Rebuild the charts:**

   ```bash
   python scripts/make_charts.py
   ```

## Repository layout

```
yokotenkai/                 the skill: copy this folder to install it
  SKILL.md
  evals/<case>/             test cases (prompt, expected outcome, graders, seeded repo)
  evals/deepeval/           deterministic checks, DeepEval suite, grading script
results/
  iteration-1/              easy cases, session default model, 1 run
  iteration-2/              hard cases, Haiku/Sonnet, skill v1, 1 run
  iteration-3/              hard cases, Haiku/Sonnet, skill v2, 3 runs
    <case>/<config>/run-N/  response.md, changes.diff, grading.json, timing.json
  review-iteration-N.html   side-by-side viewer of every run (open locally)
  skill-v1/SKILL.md         the version used in iterations 1-2
charts/                     README charts, light and dark
scripts/make_charts.py      rebuilds the charts from results/
```

Notes on the data:

- **Run 1 of each without-skill configuration in iteration 3 is reused from iteration 2.** The prompt and setup are identical, and the skill plays no part in those runs.
- **Haiku sometimes attempted an unrelated tool call that was blocked.** This happened both with and without the skill.

## Works well with

Yokotenkai is a closing step, so it pairs with skills that find or fix a problem:

- **Debugging:** after the root cause is found, search for the same cause elsewhere.
- **Security review:** every finding becomes a repository-wide search.
- **Code review:** a review comment becomes a pattern to sweep for.
- **Incident postmortems:** add a "where else can this happen" section with the count.
- **Downstream:**
  - *proposed* and *needs judgment* items go to the tech-debt backlog or the issue tracker;
  - every fixed place gets a regression test;
  - renamed configuration goes into the deploy checklist.

## License

[MIT](LICENSE)
