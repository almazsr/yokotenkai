"""DeepEval suite for the yokotenkai skill.

Grades finished runs: each run is a folder with `outputs/repo/` (the project
after the agent worked on it) and `outputs/response.md` (its final reply).

    YOKOTENKAI_RUNS=<workspace>/iteration-1 YOKOTENKAI_CONFIG=with_skill \
        deepeval test run test_yokotenkai.py        # or: pytest -q test_yokotenkai.py

Deterministic metrics (no model needed) always run:
  * OriginalFix        – the change the user asked for actually works
  * PatternCoverage    – every seeded occurrence is fixed or named in the reply
  * UntouchedIntact    – look-alikes that are already correct / vendored code are not modified
  * ReportPresent      – the reply has a yokotenkai / same-pattern report
  * ReportedCount      – the number in the report equals the ground truth

LLM-judged GEval metrics run only when a judge is configured
(ANTHROPIC_API_KEY + YOKOTENKAI_JUDGE_MODEL -> Claude judge, or OPENAI_API_KEY -> DeepEval default).
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest
from deepeval import assert_test
from deepeval.metrics import BaseMetric, GEval
from deepeval.test_case import LLMTestCase, LLMTestCaseParams

sys.path.insert(0, str(Path(__file__).parent))
from checks import CASES, evaluate  # noqa: E402

EVALS_DIR = Path(__file__).resolve().parent.parent
RUNS = Path(os.environ.get("YOKOTENKAI_RUNS", EVALS_DIR.parent.parent / "yokotenkai-workspace" / "iteration-1"))
CONFIGS = os.environ.get("YOKOTENKAI_CONFIG", "with_skill").split(",")  # e.g. "haiku_with_skill,sonnet_with_skill"
JUDGE_MODEL = os.environ.get("YOKOTENKAI_JUDGE_MODEL")  # Claude model id for the GEval judge


# --------------------------------------------------------------------------
# Deterministic metrics
# --------------------------------------------------------------------------
class _CheckMetric(BaseMetric):
    """Wraps one field of checks.evaluate() as a DeepEval metric."""

    key: str = ""
    label: str = ""

    def __init__(self, case: str, repo: Path, threshold: float = 1.0):
        self.case, self.repo, self.threshold = case, repo, threshold
        self.async_mode = False
        self.strict_mode = True
        self.include_reason = True

    def _score(self, r: dict) -> tuple[float, str]:
        raise NotImplementedError

    def measure(self, test_case: LLMTestCase, *a, **kw) -> float:
        r = evaluate(self.case, self.repo, test_case.actual_output)
        self.score, self.reason = self._score(r)
        self.success = self.score >= self.threshold
        return self.score

    async def a_measure(self, test_case: LLMTestCase, *a, **kw) -> float:
        return self.measure(test_case)

    def is_successful(self) -> bool:
        return bool(self.success)

    @property
    def __name__(self):
        return self.label


class OriginalFix(_CheckMetric):
    label = "OriginalFix"

    def _score(self, r):
        return float(r["original_fixed"]), f"original location fixed: {r['original_fixed']}"


class PatternCoverage(_CheckMetric):
    label = "PatternCoverage"

    def _score(self, r):
        missed = [k for k, v in r["targets"].items() if not v["handled"]]
        return r["coverage"], ("all occurrences handled" if not missed else f"missed: {', '.join(missed)}")


class UntouchedIntact(_CheckMetric):
    label = "UntouchedIntact"

    def _score(self, r):
        bad = r["modified_untouchables"]
        return float(not bad), ("look-alikes / vendored files intact" if not bad else f"modified: {', '.join(bad)}")


class ReportPresent(_CheckMetric):
    label = "ReportPresent"

    def _score(self, r):
        return float(r["report_present"]), f"report section present: {r['report_present']}"


class ReportedCount(_CheckMetric):
    label = "ReportedCount"

    def _score(self, r):
        return float(r["count_correct"]), f"reported {r['reported_count']}, expected {r['expected_count']}"


# --------------------------------------------------------------------------
# LLM-judged metrics (optional)
# --------------------------------------------------------------------------
def _judge():
    if os.environ.get("ANTHROPIC_API_KEY") and JUDGE_MODEL:
        from deepeval.models import AnthropicModel

        return AnthropicModel(model=JUDGE_MODEL)
    if os.environ.get("OPENAI_API_KEY"):
        return None  # DeepEval's default judge
    return False


def _geval_metrics(judge):
    P = LLMTestCaseParams
    kw = {} if judge is None else {"model": judge}
    return [
        GEval(
            name="YokotenkaiCompleteness",
            criteria=(
                "The assistant fixed what the user asked for, then searched the rest of the codebase for the same "
                "underlying pattern. Compare with the expected outcome: every location named there must be fixed "
                "or explicitly proposed, look-alikes that are already correct must not be counted, and the reply "
                "must state the number of other places where the pattern was found (including 0)."
            ),
            evaluation_params=[P.INPUT, P.ACTUAL_OUTPUT, P.EXPECTED_OUTPUT],
            threshold=0.7,
            **kw,
        ),
        GEval(
            name="ReportUsefulness",
            criteria=(
                "The same-pattern report is easy to act on: each occurrence has a file:line reference, says whether it "
                "was fixed or only proposed and why, and the reply says what was searched so a zero or low count is "
                "credible. Penalise vague claims like 'checked other places' without specifics."
            ),
            evaluation_params=[P.ACTUAL_OUTPUT],
            threshold=0.7,
            **kw,
        ),
    ]


# --------------------------------------------------------------------------
# Test collection
# --------------------------------------------------------------------------
def _runs():
    for case in CASES:
        for config in CONFIGS:
            for out in sorted((RUNS / case / config).glob("**/outputs")):
                yield pytest.param(case, out, id=f"{case}/{out.parent.relative_to(RUNS / case)}")


def _prompt(case: str) -> str:
    text = (EVALS_DIR / case / "prompt.md").read_text().split("---", 2)[2]
    return text.split("\n\nInput files:")[0].strip()


def _expected(case: str) -> str:
    y = (EVALS_DIR / case / "case.yaml").read_text()
    body = y.split("expected_outcome: |", 1)[1].split("\ncontext:", 1)[0]
    return "\n".join(l.strip() for l in body.strip().splitlines())


@pytest.mark.parametrize("case,outputs", list(_runs()))
def test_yokotenkai(case: str, outputs: Path):
    repo = outputs / "repo"
    reply = (outputs / "response.md").read_text()
    tc = LLMTestCase(input=_prompt(case), actual_output=reply, expected_output=_expected(case))
    metrics = [OriginalFix(case, repo), PatternCoverage(case, repo), UntouchedIntact(case, repo),
               ReportPresent(case, repo), ReportedCount(case, repo)]
    judge = _judge()
    if judge is not False:
        metrics += _geval_metrics(judge)
    assert_test(tc, metrics, run_async=False)
