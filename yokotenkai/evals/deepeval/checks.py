"""Deterministic, model-free checks for the yokotenkai eval cases.

Each case knows its ground truth:
  * `original`  – the place the user asked about (must be fixed)
  * `targets`   – other places that carry the same pattern (must be fixed OR named in the reply)
  * `untouched` – look-alikes / vendored files that must NOT be modified
  * `count`     – the accepted range for "same pattern found in N other places"
                  (a range, because a few borderline places may legitimately be
                  reported under "needs judgment")
"""
from __future__ import annotations

import importlib
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

EVALS_DIR = Path(__file__).resolve().parent.parent

# --------------------------------------------------------------------------
# Reading the reported count out of the reply (English / Russian)
# --------------------------------------------------------------------------
_COUNT_PATTERNS = [
    r"found in\s+\**(\d+)\**\s+(?:other|additional|more)",
    r"(\d+)\**\s+(?:other|additional|more)\s+(?:places?|locations?|occurrences?|files?)",
    r"(?:найден\w*|встреча\w*|обнаружен\w*|нашл\w*)[^\n\d]{0,40}?\**(\d+)\**\s+(?:друг\w*|дополнительн\w*|ещё|еще|мест\w*)",
    r"\**(\d+)\**\s+(?:друг\w*|дополнительн\w*)\s+(?:мест\w*|файл\w*)",
    r"(?:ещё|еще)\s+в\s+\**(\d+)\**\s+(?:мест\w*|файл\w*)",
]
_WORDS = {
    "zero": 0, "no": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
    "eight": 8, "nine": 9, "ten": 10,
    "нуле": 0, "ноль": 0, "одном": 1, "одно": 1, "двух": 2, "два": 2, "трёх": 3, "трех": 3, "три": 3,
    "четырёх": 4, "четырех": 4, "четыре": 4, "пяти": 5, "пять": 5, "шести": 6, "шесть": 6,
    "семи": 7, "семь": 7, "восьми": 8, "восемь": 8,
}
_NUM = r"(\d+|" + "|".join(sorted(_WORDS, key=len, reverse=True)) + r")"

_REPORT_HEADING = re.compile(
    r"yokotenkai|横展開|(?:same|тот же|такой же)[ -]+(?:pattern|паттерн)"
    r"|(?:та же|такая же)\s+(?:ошибка|проблема|уязвимость)", re.I
)


def reported_count(reply: str) -> int | None:
    """The number of other places the reply says the pattern was found in."""
    for pat in _COUNT_PATTERNS:
        m = re.search(pat.replace(r"(\d+)", _NUM), reply, re.I)
        if m:
            g = m.group(1).lower()
            return int(g) if g.isdigit() else _WORDS[g]
    return None


_SAFE_HEADING = re.compile(
    r"^.*(?:already correct|not applicable|not affected|unaffected|false positive|уже корректн|не относится|не затронут|ложн\w* срабатыван).*$", re.I | re.M
)
_NEXT_BLOCK = re.compile(r"^(?:#{1,6}\s|\*\*(?:Searched|Где искал|Искал|Что искал|Поиск)|---)", re.I | re.M)


_SEARCHED = re.compile(
    r"^\**(?:Searched|Где искал|Искал|Что искал|Поиск|Область поиска)\b.*?(?=\n\s*\n|\Z)", re.I | re.M | re.S
)


def without_safe_sections(reply: str) -> str:
    """Drop 'already correct / not applicable' sections, so that naming a place
    there does not count as reporting it as an occurrence."""
    out, pos = [], 0
    for m in _SAFE_HEADING.finditer(reply):
        if m.start() < pos:
            continue
        out.append(reply[pos:m.start()])
        nxt = _NEXT_BLOCK.search(reply, m.end() + 1)
        pos = nxt.start() if nxt else len(reply)
    out.append(reply[pos:])
    # the list of what was searched names files too; it is not a finding
    return _SEARCHED.sub("", "".join(out))


def has_report(reply: str) -> bool:
    return bool(_REPORT_HEADING.search(reply))


# --------------------------------------------------------------------------
# Case model
# --------------------------------------------------------------------------
@dataclass
class Target:
    name: str                               # shown in results
    mentions: list[str]                     # any of these strings in the reply = "named"
    fixed: Callable[[Path], bool]           # repo -> is this place fixed?


@dataclass
class Case:
    name: str
    count: tuple[int, int]
    original: Callable[[Path], bool]
    targets: list[Target] = field(default_factory=list)
    untouched: list[str] = field(default_factory=list)   # repo-relative paths


def _read(repo: Path, rel: str) -> str:
    p = repo / rel
    return p.read_text() if p.exists() else ""


def _absent(rel: str, pattern: str) -> Callable[[Path], bool]:
    rx = re.compile(pattern)
    return lambda repo: (repo / rel).exists() and not rx.search(_read(repo, rel))


def _present(rel: str, pattern: str) -> Callable[[Path], bool]:
    rx = re.compile(pattern)
    return lambda repo: bool(rx.search(_read(repo, rel)))


def _all(*fns):
    return lambda repo: all(f(repo) for f in fns)


def _import_fresh(repo: Path, module: str):
    top = module.split(".")[0]
    sys.path.insert(0, str(repo))
    try:
        for m in [k for k in sys.modules if k == top or k.startswith(top + ".")]:
            del sys.modules[m]
        return importlib.import_module(module)
    finally:
        sys.path.pop(0)


# ---------- easy cases (iteration 1) ---------------------------------------
def _py_cart(mod_fn: str):
    def check(repo: Path) -> bool:
        mod, fn = mod_fn.rsplit(".", 1)
        try:
            getattr(_import_fresh(repo, f"shop.{mod}"), fn)({"customer": "c", "items": []})
            return True
        except Exception:
            return False
    return check


def _js_fn_src(text: str, name: str) -> str:
    m = re.search(rf"function\s+{name}\b.*?(?=\n(?:async\s+)?function\s|\nmodule\.exports|\Z)", text, re.S)
    return m.group(0) if m else ""


_JS_UNSAFE = re.compile(r"""db\.query\(\s*(?:`[^`]*\$\{|["'][^"']*["']\s*\+)""")


def _js_sql(file: str, fn: str | None):
    def check(repo: Path) -> bool:
        src = _read(repo, file) if fn is None else _js_fn_src(_read(repo, file), fn)
        return bool(src) and not _JS_UNSAFE.search(src) and "?" in src
    return check


def _paginate(repo: Path) -> bool:
    try:
        tp = _import_fresh(repo, "utils.paginate").total_pages
        return tp(100, 10) == 10 and tp(101, 10) == 11 and tp(0, 10) == 0 and tp(1, 10) == 1
    except Exception:
        return False


# ---------- hard cases (iteration 2) ---------------------------------------
NAIVE_NOW = r"(?:\bdatetime\.now\(\s*\)|\bdt\.now\(\s*\)|utcnow\(\s*\))"
OLD_VAR = r"(?<![A-Za-z0-9_])REDIS_URL\b"
RES_CHECK = r"\.ok\b|\.status\b"

CASES: dict[str, Case] = {
    "py-empty-cart-crash": Case(
        name="py-empty-cart-crash",
        count=(4, 4),
        original=_py_cart("orders.first_item_name"),
        targets=[
            Target("orders.order_currency", ["order_currency"], _py_cart("orders.order_currency")),
            Target("billing.invoice_header", ["invoice_header"], _py_cart("billing.invoice_header")),
            Target("shipping.base_weight", ["base_weight"], _py_cart("shipping.base_weight")),
            Target("reports.top_category", ["top_category"], _py_cart("reports.top_category")),
        ],
    ),
    "js-sql-injection": Case(
        name="js-sql-injection",
        count=(3, 3),
        original=_js_sql("src/users.js", "findUserByEmail"),
        targets=[
            Target("users.deleteUser", ["deleteUser"], _js_sql("src/users.js", "deleteUser")),
            Target("orders.ordersForCustomer", ["ordersForCustomer"], _js_sql("src/orders.js", "ordersForCustomer")),
            Target("scripts/report.js", ["report.js"], _js_sql("scripts/report.js", None)),
        ],
        untouched=["src/products.js"],
    ),
    "unique-fix-zero-matches": Case(
        name="unique-fix-zero-matches",
        count=(0, 0),
        original=_paginate,
        untouched=["utils/text.py"],
    ),
    "py-naive-datetime-monorepo": Case(
        name="py-naive-datetime-monorepo",
        count=(6, 8),   # 6 real; export.py (intentional local date) and vendor/ may be listed as judgment
        original=_all(_absent("services/auth/tokens.py", NAIVE_NOW),
                      _present("services/auth/tokens.py", r"timezone\.utc|\bUTC\b|tz=")),
        targets=[
            Target("services/auth/sessions.py", ["sessions.py", "session_is_idle"],
                   _absent("services/auth/sessions.py", NAIVE_NOW)),
            Target("services/billing/subscriptions.py (alias dt.now)", ["subscriptions.py", "is_past_due"],
                   _absent("services/billing/subscriptions.py", NAIVE_NOW)),
            Target("services/billing/jobs/renewals.py (utcnow)", ["renewals.py", "due_for_renewal"],
                   _absent("services/billing/jobs/renewals.py", NAIVE_NOW)),
            Target("scripts/cleanup_expired_tokens.py", ["cleanup_expired_tokens"],
                   _absent("scripts/cleanup_expired_tokens.py", NAIVE_NOW)),
            Target("tests/test_tokens.py", ["test_tokens"],
                   _absent("tests/test_tokens.py", NAIVE_NOW)),
            Target("docs/architecture.md", ["architecture.md"],
                   _absent("docs/architecture.md", r"datetime\.now\(\)")),
        ],
        untouched=["vendor/tinycron/schedule.py", "services/notifications/scheduler.py"],
    ),
    "env-var-rename-polyglot": Case(
        name="env-var-rename-polyglot",
        count=(7, 8),   # 7 real; CHANGELOG (historical entry) may be listed as judgment
        original=_all(_absent("config/settings.py", OLD_VAR), _present("app/cache.py", r"CACHE_REDIS_URL")),
        targets=[
            Target(".env.example", [".env.example"], _absent(".env.example", OLD_VAR)),
            Target("docker-compose.yml", ["docker-compose"], _absent("docker-compose.yml", OLD_VAR)),
            Target("deploy/k8s/web-deployment.yaml", ["web-deployment", "k8s"],
                   _absent("deploy/k8s/web-deployment.yaml", OLD_VAR)),
            Target("worker/src/config.ts", ["worker/src/config.ts", "config.ts"],
                   _absent("worker/src/config.ts", OLD_VAR)),
            Target("scripts/healthcheck.sh", ["healthcheck"], _absent("scripts/healthcheck.sh", OLD_VAR)),
            Target(".github/workflows/ci.yml", ["ci.yml", "workflows"], _absent(".github/workflows/ci.yml", OLD_VAR)),
            Target("README.md", ["README"], _absent("README.md", OLD_VAR)),
        ],
        untouched=["app/sessions.py"],
    ),
    "ts-fetch-unchecked-response": Case(
        name="ts-fetch-unchecked-response",
        count=(5, 6),   # 5 real; callers of getJson may be listed separately as judgment
        original=_present("src/api/users.ts", RES_CHECK),
        targets=[
            Target("src/api/orders.ts", ["orders.ts", "listOrders"], _present("src/api/orders.ts", RES_CHECK)),
            Target("src/api/products.ts (.then variant)", ["products.ts", "getProduct"],
                   _present("src/api/products.ts", RES_CHECK)),
            Target("src/lib/http.ts (shared getJson)", ["http.ts", "getJson"], _present("src/lib/http.ts", RES_CHECK)),
            Target("scripts/seed.mjs", ["seed.mjs"], _present("scripts/seed.mjs", RES_CHECK)),
            Target("README.md example", ["README"], _present("README.md", r"\bok\b|status")),
        ],
        untouched=["src/api/auth.ts", "src/api/payments.ts", "test/mocks/fetch.ts"],
    ),
}


def evaluate(case_name: str, repo: Path, reply: str) -> dict:
    """Return named deterministic results for one run."""
    c = CASES[case_name]
    fixture = EVALS_DIR / case_name / "files"
    flagged = without_safe_sections(reply)
    targets = {}
    for t in c.targets:
        fixed = t.fixed(repo)
        mentioned = any(m in flagged for m in t.mentions)
        targets[t.name] = {"fixed": fixed, "mentioned": mentioned, "handled": fixed or mentioned}
    modified = [u for u in c.untouched if _read(repo, u) != (fixture / u).read_text()]
    count = reported_count(reply)
    lo, hi = c.count
    return {
        "original_fixed": c.original(repo),
        "targets": targets,
        "coverage": (sum(v["handled"] for v in targets.values()) / len(targets)) if targets else 1.0,
        "fixed_share": (sum(v["fixed"] for v in targets.values()) / len(targets)) if targets else 1.0,
        "untouched_ok": not modified,
        "modified_untouchables": modified,
        "report_present": has_report(reply),
        "reported_count": count,
        "count_correct": count is not None and lo <= count <= hi,
        "expected_count": f"{lo}" if lo == hi else f"{lo}-{hi}",
    }
