"""Detect input language and report which rule set to load."""

import argparse
import json
import re
import sys
from pathlib import Path

FENCE = re.compile(r"^```[^\n]*\n.*?^```[ \t]*$", re.M | re.S)
INLINE_CODE = re.compile(r"(?<!`)`[^`\n]+`(?!`)")
CJK = re.compile(r"[\u3400-\u9fff]")
WORD = re.compile(r"[A-Za-z]+")


def strip_code(text):
    text = FENCE.sub("", text)
    text = INLINE_CODE.sub("", text)
    return text


def detect(text):
    body = strip_code(text)
    han = len(CJK.findall(body))
    words = len(WORD.findall(body))
    if han >= 6 and words >= 4 and han <= words * 4 and words <= han * 4:
        lang = "mixed"
    elif han >= 20 and han > words * 1.5:
        lang = "zh"
    elif words >= 30 and words > han * 1.5:
        lang = "en"
    elif han > 0 and han >= words:
        lang = "zh"
    elif words > 0:
        lang = "en"
    else:
        lang = "unknown"

    if lang == "zh":
        sets = ["references/zh/rules.md", "references/zh/genres.md"]
    elif lang == "en":
        sets = ["references/en/rules.md", "references/en/genres.md"]
    elif lang == "mixed":
        sets = [
            "references/zh/rules.md", "references/zh/genres.md",
            "references/en/rules.md", "references/en/genres.md",
        ]
    else:
        sets = []
    notes = {
        "zh": "Chinese rule set selected.",
        "en": "English rule set selected.",
        "mixed": "Apply both rule sets by paragraph; code and protected data were excluded from detection.",
        "unknown": "No prose detected; ask the user to specify a language.",
    }
    return {
        "language": lang,
        "cjk_chars": han,
        "latin_words": words,
        "rule_sets": sets,
        "note": notes[lang],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", type=Path, help="text file; omit to read stdin")
    parser.add_argument("--lang", choices=["zh", "en"], help="override detection")
    args = parser.parse_args()

    text = args.file.read_text(encoding="utf-8") if args.file else sys.stdin.read()
    result = detect(text)
    if args.lang:
        lang = args.lang
        result["language"] = lang
        result["overridden"] = True
        result["rule_sets"] = [f"references/{lang}/rules.md", f"references/{lang}/genres.md"]
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
