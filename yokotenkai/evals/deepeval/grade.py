"""Write grading.json for every run in an iteration folder, using checks.py only.

    python grade.py <workspace>/iteration-N

Assertions are taken from each case's eval_metadata.json and mapped in order to:
original fix, coverage, case-specific variant, untouched files, report present, count.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from checks import evaluate  # noqa: E402

# which targets the "variant found" assertion (#3) is about, per hard case
VARIANT = {
    "py-naive-datetime-monorepo": ["services/billing/subscriptions.py (alias dt.now)", "services/billing/jobs/renewals.py (utcnow)"],
    "env-var-rename-polyglot": ["worker/src/config.ts"],
    "ts-fetch-unchecked-response": ["src/lib/http.ts (shared getJson)"],
}


def grade(case: str, run: Path, assertions: list[str]) -> dict:
    out = run / "outputs"
    r = evaluate(case, out / "repo", (out / "response.md").read_text())
    t = r["targets"]
    state = lambda k: "fixed" if t[k]["fixed"] else ("proposed" if t[k]["mentioned"] else "MISSED")
    variant = VARIANT[case]
    results = [
        (r["original_fixed"], "checked in the code"),
        (r["coverage"] == 1.0, "; ".join(f"{k}: {state(k)}" for k in t)),
        (all(t[k]["handled"] for k in variant), "; ".join(f"{k}: {state(k)}" for k in variant)),
        (r["untouched_ok"], "intact" if r["untouched_ok"] else "modified: " + ", ".join(r["modified_untouchables"])),
        (r["report_present"], f"report heading detected: {r['report_present']}"),
        (r["count_correct"], f"reported {r['reported_count']}, accepted {r['expected_count']}"),
    ]
    exps = [{"text": a, "passed": bool(p), "evidence": e} for a, (p, e) in zip(assertions, results)]
    n = sum(e["passed"] for e in exps)
    return {
        "expectations": exps,
        "summary": {"passed": n, "failed": len(exps) - n, "total": len(exps), "pass_rate": round(n / len(exps), 2)},
        "details": {"fixed_share": r["fixed_share"], "coverage": r["coverage"], "reported_count": r["reported_count"]},
    }


if __name__ == "__main__":
    it = Path(sys.argv[1])
    for meta in sorted(it.glob("*/eval_metadata.json")):
        case = meta.parent.name
        assertions = json.loads(meta.read_text())["assertions"]
        for run in sorted(r.parent.parent for r in meta.parent.glob("**/outputs/response.md")):
            g = grade(case, run, assertions)
            (run / "grading.json").write_text(json.dumps(g, ensure_ascii=False, indent=2))
            print(f"{case:32} {str(run.relative_to(meta.parent)):28} {g['summary']['passed']}/{g['summary']['total']}  "
                  f"fixed {g['details']['fixed_share']:.0%}  handled {g['details']['coverage']:.0%}  "
                  f"count {g['details']['reported_count']}")
