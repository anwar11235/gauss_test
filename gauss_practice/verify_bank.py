"""Sanity-check question_bank.json. Run with: python verify_bank.py"""

import json
import sys
from pathlib import Path

BANK_PATH = Path(__file__).parent / "question_bank.json"
REQUIRED_FIELDS = {"id", "part", "topic", "question", "choices", "correct", "solution", "marks"}
VALID_PARTS = {"A", "B", "C"}
VALID_CORRECT = {"A", "B", "C", "D", "E"}
MARKS_BY_PART = {"A": 5, "B": 6, "C": 8}
MIN_COUNTS = {"A": 30, "B": 30, "C": 20}
MIN_TOPICS = 5

GREEN = "\033[92m"
RED = "\033[91m"
RESET = "\033[0m"

failures = []


def fail(msg):
    failures.append(msg)


def _check_dollar_parity(loc: str, field: str, text: str):
    """Warn if a string has an odd number of unescaped $ signs (unclosed LaTeX).

    Strips \\$ (LaTeX-escaped literal dollar, e.g. in currency like $\\$40$)
    before counting so only math-delimiter dollars are counted.
    """
    cleaned = text.replace("\\$", "")  # remove \$ (literal dollar in math mode)
    count = cleaned.count("$")
    if count % 2 != 0:
        fail(f"{loc}: {field} has {count} unescaped '$' sign(s) — LaTeX may be unclosed and will render as raw text")


def check():
    with open(BANK_PATH, encoding="utf-8") as f:
        bank = json.load(f)

    ids_seen = {}
    counts = {"A": 0, "B": 0, "C": 0}
    topics_by_part = {"A": set(), "B": set(), "C": set()}

    for i, q in enumerate(bank):
        loc = f"[{i}] id={q.get('id', '?')}"

        # 1. Required fields
        missing = REQUIRED_FIELDS - q.keys()
        if missing:
            fail(f"{loc}: missing fields {missing}")
            continue  # skip further checks on this entry

        qid = q["id"]

        # 2. correct is valid
        if q["correct"] not in VALID_CORRECT:
            fail(f"{loc}: correct={q['correct']!r} is not A-E")

        # 3. choices has exactly 5 entries
        if len(q["choices"]) != 5:
            fail(f"{loc}: choices has {len(q['choices'])} entries (need 5)")

        # 4. marks matches part
        expected_marks = MARKS_BY_PART.get(q["part"])
        if expected_marks is None:
            fail(f"{loc}: part={q['part']!r} is not A/B/C")
        elif q["marks"] != expected_marks:
            fail(f"{loc}: marks={q['marks']} but part {q['part']} needs {expected_marks}")

        # 5. id is unique
        if qid in ids_seen:
            fail(f"{loc}: duplicate id (also at index {ids_seen[qid]})")
        else:
            ids_seen[qid] = i

        # 6. count per part
        if q["part"] in counts:
            counts[q["part"]] += 1
            topics_by_part[q["part"]].add(q["topic"])

        # 8. verify expression (arithmetic self-check)
        if "verify" in q:
            try:
                result = eval(q["verify"])  # noqa: S307 — intentional, local dev tool
                if not result:
                    fail(f"{loc}: verify expression is False: {q['verify']!r}")
            except Exception as exc:
                fail(f"{loc}: verify expression raised {exc}: {q['verify']!r}")

        # 9. LaTeX $ parity — unclosed $ renders as raw text in Streamlit
        _check_dollar_parity(loc, "question", q["question"])
        _check_dollar_parity(loc, "solution", q["solution"])
        for ci, choice in enumerate(q["choices"]):
            _check_dollar_parity(loc, f"choices[{ci}]", choice)

    # 6. minimum counts per part
    for part, minimum in MIN_COUNTS.items():
        if counts[part] < minimum:
            fail(f"Part {part}: only {counts[part]} questions (need >= {minimum})")

    # 7. distinct topics per part
    for part, topics in topics_by_part.items():
        if len(topics) < MIN_TOPICS:
            fail(f"Part {part}: only {len(topics)} distinct topics (need >= {MIN_TOPICS})")


def main():
    if not BANK_PATH.exists():
        print(f"{RED}ERROR: {BANK_PATH} not found.{RESET}")
        sys.exit(1)

    check()

    if failures:
        print(f"{RED}FAILED — {len(failures)} issue(s) found:{RESET}")
        for f in failures:
            print(f"  {RED}FAIL: {f}{RESET}")
        sys.exit(1)
    else:
        print(f"{GREEN}PASS: question_bank.json passed all checks.{RESET}")


if __name__ == "__main__":
    main()
