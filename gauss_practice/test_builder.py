"""Assemble a 25-question mock Gauss test from question_bank.json."""

import json
import random
from pathlib import Path

BANK_PATH = Path(__file__).parent / "question_bank.json"

PART_SIZES = {"A": 10, "B": 10, "C": 5}
MAX_TOPIC_REPEATS = 2  # no more than 2 questions of the same topic in the final 25


def _load_bank():
    with open(BANK_PATH, encoding="utf-8") as f:
        return json.load(f)


def _sample_part(pool: list, n: int, topic_counts: dict) -> list:
    """
    Sample n questions from pool, enforcing the topic-repeat cap.
    Shuffles pool first for variety, then greedily picks while respecting the cap.
    """
    random.shuffle(pool)
    chosen = []
    for q in pool:
        if len(chosen) == n:
            break
        if topic_counts.get(q["topic"], 0) < MAX_TOPIC_REPEATS:
            chosen.append(q)
            topic_counts[q["topic"]] = topic_counts.get(q["topic"], 0) + 1

    if len(chosen) < n:
        raise ValueError(
            f"Not enough variety in question bank to generate a test "
            f"(needed {n}, got {len(chosen)} with topic cap {MAX_TOPIC_REPEATS})."
        )
    return chosen


def build_test() -> list:
    """Return a list of 25 question dicts ready for the UI."""
    bank = _load_bank()

    by_part = {"A": [], "B": [], "C": []}
    for q in bank:
        if q["part"] in by_part:
            by_part[q["part"]].append(q)

    # Check we have enough questions in each pool
    for part, size in PART_SIZES.items():
        if len(by_part[part]) < size:
            raise ValueError(
                f"Part {part} pool has only {len(by_part[part])} questions "
                f"but needs at least {size}."
            )

    topic_counts: dict = {}
    test_questions = []

    for part in ("A", "B", "C"):
        chosen = _sample_part(by_part[part], PART_SIZES[part], topic_counts)
        # Shuffle within part so order varies between tests
        random.shuffle(chosen)
        test_questions.extend(chosen)

    return test_questions


if __name__ == "__main__":
    questions = build_test()
    print(f"Generated test with {len(questions)} questions.")
    counts = {}
    topics = {}
    for q in questions:
        counts[q["part"]] = counts.get(q["part"], 0) + 1
        topics[q["topic"]] = topics.get(q["topic"], 0) + 1
    print(f"Part counts: {counts}")
    print(f"Topic distribution: {topics}")
    max_topic = max(topics.values())
    print(f"Max questions per topic: {max_topic} (cap is {MAX_TOPIC_REPEATS})")
    assert counts == {"A": 10, "B": 10, "C": 5}, "Wrong part split!"
    assert max_topic <= MAX_TOPIC_REPEATS, "Topic cap violated!"
    print("All assertions passed.")
