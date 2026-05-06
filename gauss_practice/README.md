# Gauss Practice

A fully offline practice app for the University of Waterloo **Gauss Math Contest** (Grade 7).

Generate a fresh 25-question mock test, work through it with a 60-minute timer, then see your score with full worked solutions.

---

## Quick Start (copy-paste these commands)

### Step 1 — Install Python 3.10 or later

Download from https://www.python.org/downloads/ and install it.
During installation, check **"Add Python to PATH"**.

To verify, open a terminal (Command Prompt or PowerShell) and type:

```
python --version
```

You should see something like `Python 3.11.x`.

### Step 2 — Install dependencies

Open a terminal in this folder (`gauss_practice`) and run:

```
pip install -r requirements.txt
```

This installs Streamlit (the only dependency). It takes about a minute the first time.

### Step 3 — Launch the app

```
python -m streamlit run app.py
```

Your browser will open automatically at `http://localhost:8501`.
If it doesn't, open that address manually.

### Step 4 — Start practising!

Click **"Start New Test"** to generate a 25-question mock test.

---

## How the app works

| Feature | Detail |
|---|---|
| Questions | 25 per test: 10 from Part A (5 marks), 10 from Part B (6 marks), 5 from Part C (8 marks) |
| Total marks | 150 |
| Timer | 60 minutes — displays a warning when under 5 minutes. Does NOT auto-submit. |
| Navigation | Use Previous/Next buttons or click any number in the sidebar grid |
| Mark for review | Yellow squares in the grid — come back to them before submitting |
| Submit | Click "Submit Test" in the sidebar. If you have unanswered questions, you'll be warned |
| Results | See your score, per-part breakdown, and full worked solutions for every question |

---

## Adding your own questions

Open `question_bank.json` in any text editor. Each question looks like this:

```json
{
  "id": "A031",
  "part": "A",
  "topic": "arithmetic",
  "question": "What is $3 + 4 \\times 2$?",
  "choices": ["14", "11", "10", "7", "5"],
  "correct": "B",
  "solution": "BEDMAS: $4 \\times 2 = 8$, then $3 + 8 = 11$.",
  "marks": 5
}
```

- `part`: `"A"`, `"B"`, or `"C"`
- `marks`: must be `5` for A, `6` for B, `8` for C
- `correct`: the letter of the correct choice (`"A"` through `"E"`)
- Use `$...$` for inline LaTeX math (e.g., `$\\frac{3}{4}$` renders as a fraction)
- After editing, run `python verify_bank.py` to check everything is correct

---

## Running the question bank checker

```
python verify_bank.py
```

A green "PASS" means all questions are correctly formatted. Any "FAIL" lines describe exactly what to fix.

---

## Troubleshooting

**"streamlit is not recognized"** — use `python -m streamlit run app.py` instead (common on Windows).

**Math symbols not rendering** — make sure you're viewing the app in a modern browser (Chrome, Firefox, Edge).

**Browser doesn't open automatically** — navigate to `http://localhost:8501` manually.

**App shows an error about the question bank** — run `python verify_bank.py` to diagnose.
