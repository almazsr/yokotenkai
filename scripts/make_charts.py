"""Build the README chart (light + dark SVG) from results/iteration-3/.

    python scripts/make_charts.py

Reads grading.json / timing.json of every run, aggregates per configuration
and writes charts/overview-light.svg and charts/overview-dark.svg.
"""
from __future__ import annotations

import json
import statistics as st
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"
OUT = ROOT / "charts"

HARD = ["py-naive-datetime-monorepo", "env-var-rename-polyglot", "ts-fetch-unchecked-response"]
MODELS = ["haiku", "sonnet"]
MODEL_LABEL = {"haiku": "Haiku", "sonnet": "Sonnet"}

# reference palette (dataviz skill): slot 1 = with skill, slot 2 = without skill
THEMES = {
    "light": dict(surface="#ffffff", ink="#191919", ink2="#666666", grid="#e7e7e7", axis="#c2c2c2",
                  s1="#257de0", s2="#f47230"),
    "dark": dict(surface="#191919", ink="#efefef", ink2="#9c9c9c", grid="#303030", axis="#474747",
                 s1="#338ced", s2="#e76624"),
}
FONT = 'system-ui, -apple-system, "Segoe UI", sans-serif'


# --------------------------------------------------------------------------- data
def runs(iteration: str, case: str, config: str):
    base = RES / iteration / case / config
    dirs = sorted(base.glob("run-*")) or [base]
    for d in dirs:
        if (d / "grading.json").exists():
            yield json.loads((d / "grading.json").read_text()), json.loads((d / "timing.json").read_text())


def aggregate(iteration: str, config: str, cases=HARD) -> dict:
    g = [x for c in cases for x in runs(iteration, c, config)]
    return {
        "pass": st.mean(r["summary"]["pass_rate"] for r, _ in g) * 100,
        "found": st.mean(r["details"]["coverage"] for r, _ in g) * 100,
        "fixed": st.mean(r["details"]["fixed_share"] for r, _ in g) * 100,
        "count": st.mean(float(r["expectations"][5]["passed"]) for r, _ in g) * 100,
        "time": st.median(t["total_duration_seconds"] for _, t in g),
        "tokens": st.mean(t["total_tokens"] for _, t in g) / 1000,
        "n": len(g),
    }


# --------------------------------------------------------------------------- svg helpers
def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def bar(x, y, w, h, fill, r=4):
    """Vertical bar with rounded top (data end), square base."""
    if h <= 0:
        return ""
    r = min(r, h, w / 2)
    return (f'<path d="M{x:.1f},{y + h:.1f} V{y + r:.1f} Q{x:.1f},{y:.1f} {x + r:.1f},{y:.1f} '
            f'H{x + w - r:.1f} Q{x + w:.1f},{y:.1f} {x + w:.1f},{y + r:.1f} V{y + h:.1f} Z" fill="{fill}"/>')


def text(x, y, s, fill, size=12, anchor="middle", weight=400):
    return (f'<text x="{x:.1f}" y="{y:.1f}" fill="{fill}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" font-family=\'{FONT}\'>{esc(s)}</text>')


def legend(items, x, y, t):
    out, cx = [], x
    for label, color in items:
        out.append(f'<rect x="{cx}" y="{y - 9}" width="10" height="10" rx="2" fill="{color}"/>')
        out.append(text(cx + 16, y, label, t["ink2"], 12, "start"))
        cx += 16 + 7.2 * len(label) + 20
    return "".join(out)


def panel(x0, y0, w, h, title, groups, series, t, vmax, fmt):
    """Grouped bar panel. groups: [(label, [v_series1, v_series2, ...])]; series: [color, ...]."""
    out = [text(x0, y0, title, t["ink"], 13, "start", 600)]
    top, base = y0 + 22, y0 + h - 22
    ph = base - top
    for frac in (0.5, 1.0):
        gy = base - ph * frac
        out.append(f'<line x1="{x0}" x2="{x0 + w}" y1="{gy:.1f}" y2="{gy:.1f}" stroke="{t["grid"]}" stroke-width="1"/>')
    out.append(f'<line x1="{x0}" x2="{x0 + w}" y1="{base}" y2="{base}" stroke="{t["axis"]}" stroke-width="1"/>')
    gw = w / len(groups)
    bw = min(34, (gw - 24) / len(series) - 2)
    for gi, (glabel, vals) in enumerate(groups):
        gx = x0 + gi * gw + (gw - (bw + 2) * len(series) + 2) / 2
        for si, v in enumerate(vals):
            bh = ph * v / vmax
            bx = gx + si * (bw + 2)
            out.append(bar(bx, base - bh, bw, bh, series[si]))
            out.append(text(bx + bw / 2, base - bh - 5, fmt(v), t["ink"], 11))
        out.append(text(x0 + gi * gw + gw / 2, base + 16, glabel, t["ink2"], 12))
    return "".join(out)


def svg(w, h, body, t, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{esc(title)}"><title>{esc(title)}</title>'
            f'<rect width="{w}" height="{h}" rx="8" fill="{t["surface"]}"/>{body}</svg>')


def pct(v):
    return f"{v:.0f}%"


# --------------------------------------------------------------------------- charts
def chart_overview(t):
    a = {(m, s): aggregate("iteration-3", f"{m}_{s}") for m in MODELS for s in ("with_skill", "without_skill")}
    metrics = [("pass", "Assertions passed"), ("found", "Occurrences found"),
               ("fixed", "Occurrences fixed"), ("count", "Correct count reported")]
    W, H, pw = 980, 300, 220
    body = [text(20, 30, "With vs without the skill — 3 hard cases × 3 runs per configuration", t["ink"], 15, "start", 600),
            legend([("With skill", t["s1"]), ("Without skill", t["s2"])], 20, 54, t)]
    for i, (k, title) in enumerate(metrics):
        groups = [(MODEL_LABEL[m], [a[(m, "with_skill")][k], a[(m, "without_skill")][k]]) for m in MODELS]
        body.append(panel(20 + i * (pw + 20), 84, pw, H - 96, title, groups, [t["s1"], t["s2"]], t, 100, pct))
    return svg(W, H, "".join(body), t, "Yokotenkai overview")


def summary_table():
    rows = []
    for m in MODELS:
        for s in ("with_skill", "without_skill"):
            a = aggregate("iteration-3", f"{m}_{s}")
            rows.append((MODEL_LABEL[m], "yes" if s == "with_skill" else "no", a))
    return rows


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for mode, t in THEMES.items():
        (OUT / f"overview-{mode}.svg").write_text(chart_overview(t))
    for model, skill, a in summary_table():
        print(f"{model:7} skill={skill:3}  pass {a['pass']:.0f}%  found {a['found']:.0f}%  fixed {a['fixed']:.0f}%  "
              f"count {a['count']:.0f}%  time {a['time']:.0f}s  tokens {a['tokens']:.0f}k  n={a['n']}")
