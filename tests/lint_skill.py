"""Lint the package: both rule sets, router, fixtures, docs."""

import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from detect_language import detect  # noqa: E402

REQUIRED = [
    "id", "num", "family", "title", "severity", "locale",
    "signal", "condition", "related",
]
SEVERITIES = {"high", "medium", "low"}
LOCALES = {
    "zh": {"zh-only", "shared", "en-adapted"},
    "en": {"en-only", "shared"},
}
FAMILY_RANGE = {"zh": list("ABCDEF"), "en": list("GHIJK")}
EXAMPLE_MARKERS = ("**改写前：**", "**改写后：**", "**保留：**", "**Before:**", "**After:**", "**Keep:**")
SKILL_MAX_CHARS = 3000


def norm(text):
    return re.sub(r"\s+", "", text)


def check_rules(lang):
    errors = []
    data = json.loads((ROOT / "references" / lang / "rules.json").read_text(encoding="utf-8"))
    rules = data["rules"]
    families = [f["id"] for f in data["families"]]
    if families != FAMILY_RANGE[lang]:
        errors.append(f"{lang}: families must be {FAMILY_RANGE[lang]}, got {families}")
    if lang == "zh" and len(rules) != 31:
        errors.append(f"zh: expected 31 rules, got {len(rules)}")
    if lang == "en" and len(rules) != 24:
        errors.append(f"en: expected 24 rules, got {len(rules)}")

    by_id = {}
    for r in rules:
        rid = r.get("id", "?")
        if rid in by_id:
            errors.append(f"{lang}/{rid}: duplicate id")
        by_id[rid] = r

    for r in rules:
        rid = r.get("id", "?")
        for field in REQUIRED:
            if field not in r:
                errors.append(f"{lang}/{rid}: missing field {field}")
        if "examples" in r:
            errors.append(f"{lang}/{rid}: examples field is not allowed")
        if not re.fullmatch(r"[A-K][1-9][0-9]*", str(rid)):
            errors.append(f"{lang}/{rid}: bad id format")
        if str(rid)[:1] != r.get("family"):
            errors.append(f"{lang}/{rid}: id prefix does not match family")
        if r.get("severity") not in SEVERITIES:
            errors.append(f"{lang}/{rid}: bad severity")
        if r.get("locale") not in LOCALES[lang]:
            errors.append(f"{lang}/{rid}: bad locale {r.get('locale')}")
        if not isinstance(r.get("signal"), list) or not r["signal"]:
            errors.append(f"{lang}/{rid}: signal must be non-empty list")
        if not str(r.get("condition", "")).strip():
            errors.append(f"{lang}/{rid}: empty condition")
        rel = r.get("related", [])
        if not isinstance(rel, list):
            errors.append(f"{lang}/{rid}: related must be a list")
            continue
        for target in rel:
            if target == rid:
                errors.append(f"{lang}/{rid}: related points to itself")
            elif target not in by_id:
                errors.append(f"{lang}/{rid}: related target {target} does not exist")
            elif rid not in by_id[target].get("related", []):
                errors.append(f"{lang}/{rid}: related {target} is not symmetric")

    nums = sorted(r.get("num") for r in rules)
    if nums != list(range(1, len(rules) + 1)):
        errors.append(f"{lang}: num must be 1..N without gaps")

    md = (ROOT / "references" / lang / "rules.md").read_text(encoding="utf-8")
    for marker in EXAMPLE_MARKERS:
        if marker in md:
            errors.append(f"{lang}/rules.md still contains example marker {marker}")
    return errors, data


def check_cases(data):
    errors = []
    items = data["cases"]
    seen = set()
    by_lang = {"zh": {}, "en": {}}
    for c in items:
        cid = c.get("id", "?")
        lang = c.get("lang")
        if cid in seen:
            errors.append(f"case {cid}: duplicate id")
        seen.add(cid)
        if lang not in ("zh", "en"):
            errors.append(f"case {cid}: bad lang {lang}")
            continue
        for field in ("id", "request", "input", "expect"):
            if field not in c:
                errors.append(f"case {cid}: missing field {field}")
        exp = c.get("expect") or {}
        must = exp.get("must_keep")
        forbid = exp.get("forbid_add")
        if not isinstance(must, list) or not must:
            errors.append(f"case {cid}: expect.must_keep must be a non-empty list")
        if not isinstance(forbid, list):
            errors.append(f"case {cid}: expect.forbid_add must be a list")
        if not str(exp.get("focus", "")).strip():
            errors.append(f"case {cid}: expect.focus is empty")
        for m in must or []:
            for f in forbid or []:
                if f and f in m:
                    errors.append(f"case {cid}: forbid_add {f!r} overlaps must_keep {m!r}")
        n = norm(c.get("input", ""))
        if len(n) >= 12:
            for other, other_n in by_lang[lang].items():
                if len(other_n) >= 12 and (n == other_n or n in other_n or other_n in n):
                    errors.append(f"case {cid}: input overlaps with case {other} in the same language")
        by_lang[lang][cid] = n
    counts = Counter(c.get("lang") for c in items)
    if counts["zh"] < 18 or counts["en"] < 10:
        errors.append(f"fixture coverage too small: {dict(counts)}")
    return errors, counts


def check_docs():
    errors = []
    text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    body = text
    if not text.startswith("---"):
        errors.append("SKILL.md: missing frontmatter")
    else:
        fm = text.split("---", 2)[1]
        for key in ("name:", "description:", "allowed-tools:", "metadata:"):
            if key not in fm:
                errors.append(f"SKILL.md: frontmatter missing {key}")
        body = text.split("---", 2)[2]
    for heading in ("## 语言路由", "## 约束优先级", "## 工作流程", "## 输出", "## 交付前核对"):
        if heading not in body:
            errors.append(f"SKILL.md: missing section {heading}")
    for ref in (
        "references/zh/rules.md", "references/zh/genres.md",
        "references/en/rules.md", "references/en/genres.md",
        "references/file-mode.md", "references/voice.md",
        "scripts/detect_language.py",
    ):
        if ref in body and not (ROOT / ref).exists():
            errors.append(f"SKILL.md: referenced file missing {ref}")
    chars = len(text)
    if chars > SKILL_MAX_CHARS:
        errors.append(f"SKILL.md: {chars} chars exceeds budget {SKILL_MAX_CHARS}")
    return errors, chars


def check_router():
    errors = []
    cases = [
        ("这次更新带来了创新、突破和全新的可能。它新增导出、搜索和批量重命名。", "zh"),
        ("This update serves as a testament to innovation. It adds export, search, and batch rename.", "en"),
        ("本文讨论导出限制。It supports CSV, JSON and Markdown, and the export path is shown below.", "mixed"),
        ("本文讨论导出限制。It supports CSV and JSON.", "mixed"),
        ("# Guide\n\n```python\ndef export():\n    return 'ready'\n```\n\n先保存文件，再关闭窗口。未保存的修改会丢失。", "zh"),
    ]
    for text, want in cases:
        got = detect(text)["language"]
        if got != want:
            errors.append(f"router: expected {want}, got {got} for {text[:24]!r}")
    return errors


def main():
    errors = []
    zh_errors, zh_data = check_rules("zh")
    en_errors, en_data = check_rules("en")
    errors += zh_errors + en_errors

    cases_data = json.loads((ROOT / "tests" / "cases.json").read_text(encoding="utf-8"))
    e, counts = check_cases(cases_data)
    errors += e

    e, chars = check_docs()
    errors += e

    errors += check_router()

    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "build_rules.py"), "--check"],
        capture_output=True, text=True, encoding="utf-8", cwd=str(ROOT),
    )
    if proc.returncode != 0:
        errors.append("rules.md out of sync; run scripts/build_rules.py")

    result = {
        "passed": not errors,
        "errors": errors,
        "stats": {
            "zh_rules": len(zh_data["rules"]),
            "en_rules": len(en_data["rules"]),
            "cases": dict(counts),
            "skill_chars": chars,
        },
    }
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
