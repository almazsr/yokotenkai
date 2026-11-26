---
name: yokotenkai
description: Mandatory follow-up step after ANY code change (bug fix, security fix, refactor, API/config change, rename, behaviour tweak). Extracts the pattern behind the change, searches the whole available context — code, tests, configs, scripts, docs, comments, other repos in the session — for the same pattern, fixes or proposes fixes there too, and ALWAYS reports to the user how many places the same pattern was found. Use it every time you edit code, before you tell the user the work is done, even if they did not ask for it and even when the change looks one-off. Also use it when the user says "yokotenkai", "横展開", "horizontal deployment", "apply this everywhere", "are there other places like this", "check for the same bug elsewhere", "поищи такое же везде" or similar.
---

# Yokotenkai (横展開) — fix the pattern, not just the instance

*Yokotenkai* is the Japanese manufacturing practice of taking a lesson learned in one place and rolling it out "horizontally" to every place where it applies. A bug found in one function is evidence that the same mistake was probably made elsewhere: copy-pasted code, a misunderstood API used the same way in several modules, a doc that describes the old behaviour. Fixing only the line in front of you leaves the rest of the iceberg.

This skill is a **mandatory closing step** for every code change. The change is not finished until you have looked for the same pattern everywhere you can reach and told the user what you found — including when you found nothing.

## When it runs

Run it after you make (or are shown) a code change and **before** you report the work as done:

- bug fixes and security fixes (highest value — bugs come in families)
- refactors, renames, API or signature changes (callers, docs and examples drift)
- config, dependency, CI, schema or migration changes
- behaviour changes (docs, tests, error messages, translations may still describe the old behaviour)
- a code review comment the user accepted ("good catch" → are there more?)

If the user asks only a question and nothing is changed, the skill does not apply. If several unrelated changes were made in one task, run the process for each distinct pattern.

## Step 1 — Name the pattern

Before searching, write down (for yourself) what the change really was, at two levels:

1. **Literal signature** — the concrete text that was wrong or changed: function/method names, call shapes, constants, config keys, regexes, SQL fragments, error strings.
2. **Root-cause signature** — the underlying mistake or idea, independent of spelling. Examples:
   - "user input concatenated into a SQL string" (not just `query("SELECT ... " + name)`)
   - "`datetime.now()` used where UTC is required"
   - "list index accessed without checking emptiness"
   - "timeout not passed to HTTP client"
   - "old name `getUserById` replaced by `findUser`"
   - "resource opened without being closed on the error path"

The root-cause signature is what makes yokotenkai worth doing: copies of a bug rarely look byte-identical. Also note what the **correct** form looks like, so you can tell hits that are already fine from hits that are broken.

## Step 2 — Decide the scope

Search everything you can reach that could carry the pattern, not only files of the same language:

- the whole repository (all packages/modules/services, not just the directory you edited)
- tests and fixtures (tests may encode the bug as expected behaviour)
- configs, IaC, CI pipelines, Dockerfiles, scripts, migrations
- documentation, READMEs, code comments, docstrings, examples, changelogs, API specs, i18n strings
- other repositories or files attached to this session, and text the user pasted

Skip vendored, generated and build-output directories (`node_modules`, `vendor`, `dist`, `build`, `.git`, lockfiles, minified bundles) unless the pattern lives there by nature. If the codebase is very large, say how you limited the scope.

## Step 3 — Search with several strategies

One grep is not enough — a single literal search misses the variants that matter most. Combine:

1. **Exact text** — the literal signature (grep / ripgrep). Include the old form if something was renamed.
2. **Variants** — different quoting, spacing, aliases, imports under another name, wrapper functions, other overloads, the same call in other languages of the repo (e.g. backend and frontend both computing the same thing).
3. **Structural** — every call site of the API involved, every implementation of the same interface, every sibling file created from the same template (e.g. `handlers/*.py`, other controllers, other migrations).
4. **Semantic** — places that implement the same idea differently. Read the candidates; don't only count grep hits. For a wide codebase, delegate a broad sweep to a search subagent if one is available.
5. **Text and docs** — documentation, comments, error messages, examples that describe or demonstrate the old/wrong behaviour.

Keep the list of queries you ran — it goes into the report, so a "0 found" is credible.

## Step 4 — Classify every hit

Look at each candidate in context and put it in exactly one bucket:

| Bucket | Meaning |
|---|---|
| **Same issue** | The same defect / outdated pattern, and the same fix applies |
| **Needs judgment** | Looks like the pattern, but context differs (different invariants, public API, risky area, unclear intent) |
| **Already correct** | Matches the search but is already written the right way, or is safe by context |
| **False positive** | Textual match only, unrelated |

Exclude the original location you changed from the counts; report it separately.

## Step 5 — Act

- **Same issue, mechanical fix**: apply the same fix now, in the same change, wherever it is in the repository — another module, another service, a script, a test, a doc. Fixing the pattern everywhere at once is the whole point of yokotenkai; "the user only mentioned one file" or "it's a different domain" is not a reason to leave a known copy of the bug behind. Keep the fix consistent with the original one.
- **Propose instead of editing** only when applying it needs a decision you can't make: vendored or generated code, a visible behaviour change of a public API or another team's service, an unclear correct value (e.g. what an empty cart's weight should be), or the user explicitly limited the scope. Give the exact change (file:line + short diff) and ask.
- **Needs judgment**: explain briefly what is different and what you recommend; ask.
- Update tests and docs that encoded the old pattern when you apply a fix; add a test for the new occurrences if the original fix had one.
- After applying fixes, re-run the relevant tests/build if the project has them, and say so in the report.

If the user has said "only propose, don't edit" (or "apply everything"), follow that instead of the defaults above.

## Step 6 — Report (always, even when the count is zero)

Reporting is the non-negotiable part: the user relies on it to know the change is complete. Write the report in the language the user is using. Use this structure:

```
## Yokotenkai report
**Pattern:** <one line: root-cause signature>
**Original change:** <file:line>
**Same pattern found in N other places** (fixed: A · proposed: B · needs judgment: C) · already correct: D

### Fixed
- path/to/file.ext:123 — <what was changed>

### Proposed (not applied)
- path/to/other.ext:45 — <the suggested change and why it wasn't applied automatically>

### Needs judgment
- path/to/x.ext:78 — <what differs, recommendation>

### Already correct / not applicable
- path/to/y.ext:9 — <why it's fine>   (summarise if there are many)

**Searched:** <scope> · <queries / strategies used> · <excluded dirs>
```

Rules for the count:

- **N = fixed + proposed + needs judgment** — the places where the pattern actually occurs, excluding the original location. N must equal the number of bullets in those three sections; tests, docs, scripts, CI and config files count like any other place. "Already correct" and false positives are not part of N but are listed (or summarised) so the user can see they were checked.
- "Already correct / not applicable" is only for places that do **not** have the defect. A dev script, a test fixture or a doc example that has the defect is an occurrence: count it, then fix or propose it.
- If N = 0, still emit the report: "**Same pattern found in 0 other places**", followed by what was searched. Never skip the report because nothing was found.
- Use `file:line` references so the user can jump to each place.
- Keep it compact: one line per location; group long lists by directory.

## Example

User: "Fix the crash in `orders/service.py` when the cart is empty."

You fix `items[0]` → guard for empty list. Then:

- Literal signature: `items[0]`, `cart.items[0]`; root cause: "first element accessed without emptiness check on a collection that can be empty".
- Search: `rg '\[0\]'` in `orders/`, `billing/`, `api/`; all users of `cart.items`; `.first()` / `next(iter(...))` without defaults; docs for the empty-cart response.
- Result:

```
## Yokotenkai report
**Pattern:** first element of a possibly-empty collection accessed without a check
**Original change:** orders/service.py:88
**Same pattern found in 3 other places** (fixed: 2 · proposed: 1 · needs judgment: 0) · already correct: 4

### Fixed
- orders/service.py:131 — `cart.items[0].currency` → guarded, returns default currency
- billing/invoice.py:52 — same guard added; test added in tests/billing/test_invoice.py

### Proposed (not applied)
- api/v1/legacy_orders.py:40 — same crash path in the deprecated v1 API; public behaviour would change (404 → 200 with empty body), so confirm first

### Already correct / not applicable
- 4 places in orders/ and reports/ already check `if not items` before indexing

**Searched:** whole repo except node_modules/, dist/ · `\[0\]`, `.items[0]`, `.first()`, `next(iter(` · all usages of `Cart.items` · docs/api/*.md
```
