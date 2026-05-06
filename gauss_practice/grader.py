"""Score a completed test."""

from __future__ import annotations


def grade(questions: list, answers: dict) -> dict:
    """
    questions: list of question dicts (from test_builder.build_test)
    answers:   {question_index: letter_chosen}  e.g. {0: "A", 3: "C"}

    Returns a dict:
      total       – total marks earned
      max_total   – maximum possible (150)
      parts       – {"A": {"earned": x, "max": 50}, "B": ..., "C": ...}
      per_question – list of dicts with keys: index, id, part, marks,
                     earned, chosen, correct, is_correct
    """
    part_max = {"A": 0, "B": 0, "C": 0}
    part_earned = {"A": 0, "B": 0, "C": 0}
    per_question = []
    total = 0

    for i, q in enumerate(questions):
        part = q["part"]
        marks = q["marks"]
        part_max[part] += marks

        chosen = answers.get(i)
        is_correct = chosen == q["correct"]
        earned = marks if is_correct else 0
        total += earned
        part_earned[part] += earned

        per_question.append(
            {
                "index": i,
                "id": q["id"],
                "part": part,
                "marks": marks,
                "earned": earned,
                "chosen": chosen,
                "correct": q["correct"],
                "is_correct": is_correct,
            }
        )

    return {
        "total": total,
        "max_total": sum(part_max.values()),
        "parts": {
            p: {"earned": part_earned[p], "max": part_max[p]}
            for p in ("A", "B", "C")
        },
        "per_question": per_question,
    }


if __name__ == "__main__":
    from test_builder import build_test

    questions = build_test()

    # Simulate: get every question right
    all_correct = {i: q["correct"] for i, q in enumerate(questions)}
    result = grade(questions, all_correct)
    assert result["total"] == result["max_total"] == 150, f"Expected 150, got {result}"

    # Simulate: answer nothing
    result_blank = grade(questions, {})
    assert result_blank["total"] == 0

    # Simulate: get only Part A right
    part_a_only = {i: q["correct"] for i, q in enumerate(questions) if q["part"] == "A"}
    result_a = grade(questions, part_a_only)
    assert result_a["parts"]["A"]["earned"] == 50
    assert result_a["parts"]["B"]["earned"] == 0
    assert result_a["parts"]["C"]["earned"] == 0
    assert result_a["total"] == 50

    print(f"All grader tests passed. Max score = {result['max_total']}")
    print(f"Parts breakdown (all correct): {result['parts']}")
