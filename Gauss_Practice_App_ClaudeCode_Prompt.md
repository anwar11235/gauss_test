# Claude Code Prompt — Build a Local Gauss Math Practice App

## Goal
Build a lightweight, **fully offline** desktop web application that lets a Grade 7 student practice for the University of Waterloo Gauss Math Contest. She should be able to (1) generate a fresh 25-question mock test on demand, (2) work through it via a clean GUI with multiple-choice answers and a timer, (3) submit and immediately see her score, and (4) drill into worked solutions for each question — including the ones she got wrong.

Optimize for: **correctness of the questions**, **clean readable UI for a 12-year-old**, and **easy for a parent to extend later** (add questions, tweak difficulty, etc.). De-prioritize: visual polish beyond "clean and clear", any cloud/multi-user features, anything requiring internet.

---

## Tech Stack (Required)

- **Python 3.10+**
- **Streamlit** for the GUI — chosen because it runs locally with one command, has built-in LaTeX math rendering, and the user already knows it
- **JSON** files for the question bank and any persisted state
- **No external API calls.** No OpenAI, no Anthropic, no internet calls of any kind at runtime. Everything must work fully offline.
- **No database.** JSON files are fine.

---

## Functional Requirements

### Test Format (must match the real Gauss Contest)

- **25 multiple-choice questions**, 5 options each (A through E)
- **Three parts:**
  - Part A: questions 1–10, **5 marks each**
  - Part B: questions 11–20, **6 marks each**
  - Part C: questions 21–25, **8 marks each**
- **Total: 150 marks**
- **Timer:** 60-minute countdown, displayed in the header. **Do not auto-submit** when it hits zero — just show "Time's up!" and let her keep working or submit when she's ready (this is for practice, not real exam conditions).
- No penalty for wrong answers (so don't deduct).

### Question Bank — This Is the Hard Part

The single biggest risk in this app is bad questions: ambiguous wording, wrong "correct" answers, off-by-one errors, or questions that are way too easy or too hard. Treat this as the core deliverable.

**Build the bank as a JSON file (`question_bank.json`) with at least:**
- 30 Part A questions (easy)
- 30 Part B questions (medium)
- 20 Part C questions (hard)

**Each entry must have this exact schema:**
```json
{
  "id": "A001",
  "part": "A",
  "topic": "arithmetic",
  "question": "Question text here. Use LaTeX with $...$ for any math.",
  "choices": ["choice A", "choice B", "choice C", "choice D", "choice E"],
  "correct": "C",
  "solution": "Step-by-step worked solution, also using LaTeX where helpful.",
  "marks": 5
}
```

**Topic coverage** — distribute questions across these topics so a generated test doesn't end up with 8 percentage problems:
- arithmetic (BEDMAS, multi-step)
- fractions and decimals (comparison, conversion, operations)
- percentages
- ratios and proportions
- perimeter, area, and volume
- basic algebra (one-variable equations)
- sequences and patterns
- probability
- counting and combinatorics
- number theory (divisibility, factors, primes, remainders)
- clock and calendar problems
- logic / set problems (inclusion-exclusion at a basic level)
- geometry (angles, triangles, circles using $\pi \approx 3.14$)

**No more than 3 questions per topic per part.** When the user clicks "Generate New Test," sample:
- 10 from Part A pool, 10 from Part B pool, 5 from Part C pool
- Ensure no more than 2 questions of the same topic appear in the final 25-question test
- Shuffle within each part so order varies between tests

**You must hand-author every question and verify it.** Do not generate questions at runtime via AI. Do not write a question whose answer you have not personally checked.

### Sample Questions (Use These to Calibrate Difficulty and Style)

These are real samples at the right level for each part. Match this tone, length, and difficulty:

**Part A example (5 marks):**
> The value of $8 + 6 \times 5 - 4 \div 2$ is
> (A) 32  (B) 33  (C) 34  (D) 36  (E) 37
> *Answer: D. Apply BEDMAS: $6 \times 5 = 30$, $4 \div 2 = 2$, then $8 + 30 - 2 = 36$.*

**Part B example (6 marks):**
> The sum of two numbers is 50 and their difference is 12. What is the larger number?
> (A) 19  (B) 25  (C) 28  (D) 31  (E) 38
> *Answer: D. Let the numbers be $x$ and $y$ with $x + y = 50$ and $x - y = 12$. Adding gives $2x = 62$, so $x = 31$.*

**Part C example (8 marks):**
> In a tournament, each team plays every other team exactly once. If 21 games were played, how many teams were in the tournament?
> (A) 6  (B) 7  (C) 8  (D) 9  (E) 10
> *Answer: B. With $n$ teams, the number of games is $\frac{n(n-1)}{2}$. Setting this to 21 gives $n(n-1) = 42$, so $n = 7$.*

### UI Flow

**Screen 1 — Landing**
- Title: "Gauss Practice"
- Single primary button: "Start New Test"
- Below it, in smaller text: a count of total tests taken so far and last score (read from a small `history.json` if it exists)

**Screen 2 — Test in Progress**
- Header: question number ("Question 12 of 25"), part label ("Part B — 6 marks"), countdown timer
- Body: question text (rendered with LaTeX), then 5 radio-button options labeled (A) through (E)
- Below options: "Mark for review" checkbox
- Footer navigation: "← Previous" and "Next →" buttons
- Sidebar: a 5×5 grid of question numbers showing status — **green** = answered, **yellow** = marked for review, **light grey** = unanswered. Clicking a number jumps to that question.
- Persistent "Submit Test" button at the bottom of the sidebar with a confirm dialog ("Are you sure? You have N unanswered questions.")

**Screen 3 — Results**
- Big top-line score: "112 / 150" with a friendly message ("Great effort!")
- Breakdown by part: a small table showing Part A: x/50, Part B: y/60, Part C: z/40
- A per-question review list, one row per question, expandable:
  - Question number, marks, ✓ or ✗, her answer, correct answer
  - Click to expand → full question text + her answer + correct answer + worked solution
- Two buttons at the bottom: "Try Another Test" (returns to Screen 1) and "Review Wrong Answers Only" (filters the review list)

### Edge Cases to Handle Explicitly

- She clicks "Submit" without answering all questions → confirm dialog with count of unanswered
- She clicks "Start New Test" while a test is in progress → confirm "This will discard your current test. Continue?"
- She refreshes the browser mid-test → state is preserved (use Streamlit's `st.session_state`)
- Timer hits zero → show "Time's up!" banner, don't auto-submit
- The question bank doesn't have enough variety to generate a test (shouldn't happen, but defensively) → show a clear error

---

## File Structure

```
gauss_practice/
├── app.py                # Streamlit entry point — main UI
├── test_builder.py       # Logic to assemble a 25-question test from the bank
├── grader.py             # Scoring logic (computes total + per-part breakdown)
├── question_bank.json    # The hand-authored question bank (≥80 questions)
├── verify_bank.py        # Standalone script that sanity-checks the bank
├── history.json          # (Auto-created) Stores past test scores
├── requirements.txt      # streamlit (pin to a recent stable version)
└── README.md             # Install + run instructions
```

### `verify_bank.py` Requirements

This script is critical. It loads `question_bank.json` and asserts:
1. Every entry has all required fields (`id`, `part`, `topic`, `question`, `choices`, `correct`, `solution`, `marks`)
2. `correct` is one of A/B/C/D/E
3. `choices` has exactly 5 entries
4. `marks` matches the part (A=5, B=6, C=8)
5. `id` is unique across the bank
6. Each part has the minimum required count (30/30/20)
7. There are at least 5 distinct topics represented in each part
8. **For arithmetic-only questions** (where you can mark them with a `verify` field containing a Python expression), evaluate the expression and assert the result matches the choice at `correct`. Example: a question "What is 25% of 80?" could include `"verify": "0.25 * 80 == 20"`.

The script should print a green ✓ summary or list every failure.

---

## Quality Bar

- **Math rendering:** Use Streamlit's LaTeX support. Fractions like $\frac{3}{4}$, exponents like $x^2$, and Greek letters like $\pi$ must render as proper math, not raw text.
- **Readability:** Default font size should feel comfortable for a 12-year-old — slightly larger than typical Streamlit defaults. Use clear contrast. Avoid Streamlit's default cluttered hamburger menu (hide it via `st.set_page_config`).
- **No emoji clutter** in the test itself (questions should look serious, like a real contest). Friendly emoji are fine on the landing and results screens.
- **Performance:** App should feel instant — generating a new test, navigating between questions, and grading should all complete in well under a second.

---

## Out of Scope (Do Not Build)

- User accounts, authentication, profiles
- Cloud sync, multi-device support
- Difficulty adaptation, spaced repetition, or "weakness analysis"
- A separate solutions PDF export — solutions live in the app
- Custom question editor / admin panel — adding questions means editing the JSON directly
- Anything that calls an external API or requires internet at runtime

---

## Acceptance Criteria

The build is complete when **all** of these are true:

1. Running `pip install -r requirements.txt` then `streamlit run app.py` opens the app in the browser with no errors.
2. Clicking "Start New Test" produces a 25-question test with the correct part split (10/10/5) and mark values (5/6/8).
3. Generating two tests in a row produces visibly different question selections.
4. The timer counts down from 60:00 and stops at "Time's up!" without auto-submitting.
5. The sidebar question grid correctly reflects answered / marked / unanswered states as the user navigates.
6. Submitting computes a total score equal to the sum of marks for correctly answered questions, with a per-part breakdown that adds up.
7. The results screen shows worked solutions for every question, with proper LaTeX math rendering.
8. `python verify_bank.py` prints a clean ✓ summary (no failures).
9. The README contains a copy-pasteable install + run section that a non-developer parent could follow.

---

## Build Order (Suggested)

1. Stand up the project skeleton, `requirements.txt`, and a "Hello, world" Streamlit app
2. Build `question_bank.json` with the full 80+ questions — this is the longest step; do it carefully
3. Write `verify_bank.py` and run it; fix anything it catches
4. Build `test_builder.py` and `grader.py` with simple unit-style print tests in `__main__` blocks
5. Wire up the Streamlit UI — landing screen, then test screen, then results screen
6. Add timer, sidebar grid, and edge-case handling
7. Polish: fonts, spacing, math rendering checks
8. Write the README

When you're done, do a full end-to-end run yourself: generate a test, answer some questions correctly and some incorrectly, submit, and verify the score and solutions display correctly. Report back with the test score you got and one screenshot or transcript snippet showing it worked.
