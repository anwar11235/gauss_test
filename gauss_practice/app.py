"""Gauss Practice — Streamlit app entry point."""

import json
import time
from datetime import datetime
from pathlib import Path

import streamlit as st

from grader import grade
from test_builder import build_test

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Gauss Practice",
    page_icon=":mortar_board:",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={},  # hides the hamburger menu items
)

HISTORY_PATH = Path(__file__).parent / "history.json"
EXAM_SECONDS = 60 * 60  # 60 minutes

PART_LABELS = {"A": "Part A", "B": "Part B", "C": "Part C"}
MARKS_LABEL = {"A": "5 marks", "B": "6 marks", "C": "8 marks"}

FRIENDLY_MESSAGES = [
    (150, "Perfect score! Amazing! 🎉"),
    (135, "Outstanding work! 🌟"),
    (120, "Excellent effort! 🏆"),
    (105, "Great job! Keep it up! 👍"),
    (90, "Good work! You're making progress! 😊"),
    (75, "Solid effort! More practice will help. 💪"),
    (0, "Keep practicing — you'll get there! 🌱"),
]

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
    /* Larger base font for readability */
    html, body, [class*="css"] { font-size: 17px; }

    /* Question text — rendered via st.markdown, sized by global font rule */
    .stMarkdown p { line-height: 1.6; }

    /* Part header badge */
    .part-badge {
        display: inline-block;
        padding: 0.2rem 0.7rem;
        border-radius: 12px;
        font-weight: 600;
        font-size: 0.9rem;
        background: #E8F4FD;
        color: #1565C0;
        margin-bottom: 0.5rem;
    }

    /* Timer */
    .timer-normal { font-size: 1.4rem; font-weight: 700; color: #333; }
    .timer-warning { font-size: 1.4rem; font-weight: 700; color: #D32F2F; }
    .timer-up { font-size: 1.2rem; font-weight: 700; color: #D32F2F; }

    /* Sidebar grid cells */
    .sq-answered   { background:#2E7D32; color:white; border-radius:6px; text-align:center; padding:4px 0; font-weight:600; cursor:pointer; }
    .sq-review     { background:#F9A825; color:white; border-radius:6px; text-align:center; padding:4px 0; font-weight:600; cursor:pointer; }
    .sq-unanswered { background:#EEEEEE; color:#555;  border-radius:6px; text-align:center; padding:4px 0; font-weight:600; cursor:pointer; }

    /* Score display */
    .score-big { font-size: 3rem; font-weight: 800; color: #1565C0; }
    .score-msg { font-size: 1.2rem; color: #555; margin-top: -0.5rem; margin-bottom: 1.5rem; }

    /* Hide streamlit branding */
    #MainMenu, footer { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)


# ── History helpers ───────────────────────────────────────────────────────────

def load_history() -> list:
    if HISTORY_PATH.exists():
        with open(HISTORY_PATH, encoding="utf-8") as f:
            return json.load(f)
    return []


def save_history(total: int, max_total: int, parts: dict):
    history = load_history()
    history.append(
        {
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "total": total,
            "max_total": max_total,
            "parts": parts,
        }
    )
    with open(HISTORY_PATH, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2)


# ── Session state bootstrap ───────────────────────────────────────────────────

def init_state():
    defaults = {
        "screen": "landing",        # landing | test | results
        "questions": [],
        "answers": {},              # {index: "A"/"B"/...}
        "marked": set(),            # set of question indices marked for review
        "current_q": 0,
        "start_time": None,
        "result": None,
        "review_wrong_only": False,
        "confirm_submit": False,
        "confirm_new_test": False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


init_state()


# ── Screen: Landing ───────────────────────────────────────────────────────────

def screen_landing():
    st.title("Gauss Practice")
    st.write("University of Waterloo Gauss Math Contest — Grade 7")
    st.write("---")

    history = load_history()

    col1, col2 = st.columns([1, 2])
    with col1:
        if st.session_state.confirm_new_test:
            st.warning("This will discard your current test. Continue?")
            c1, c2 = st.columns(2)
            with c1:
                if st.button("Yes, start new", type="primary"):
                    _start_new_test()
            with c2:
                if st.button("Cancel"):
                    st.session_state.confirm_new_test = False
                    st.rerun()
        else:
            if st.button("Start New Test", type="primary", use_container_width=True):
                _start_new_test()

    if history:
        st.write("")
        total_taken = len(history)
        last = history[-1]
        st.caption(
            f"Tests taken so far: **{total_taken}** — "
            f"Last score: **{last['total']}/{last['max_total']}** "
            f"({last['date']})"
        )


def _start_new_test():
    try:
        questions = build_test()
    except ValueError as exc:
        st.error(f"Could not generate test: {exc}")
        return
    st.session_state.questions = questions
    st.session_state.answers = {}
    st.session_state.marked = set()
    st.session_state.current_q = 0
    st.session_state.start_time = time.time()
    st.session_state.result = None
    st.session_state.confirm_submit = False
    st.session_state.confirm_new_test = False
    st.session_state.screen = "test"
    st.rerun()


# ── Screen: Test ─────────────────────────────────────────────────────────────

def screen_test():
    questions = st.session_state.questions
    n = len(questions)
    idx = st.session_state.current_q
    q = questions[idx]

    # ── Sidebar ──────────────────────────────────────────────────────────────
    with st.sidebar:
        st.markdown("### Question Navigator")
        _render_grid(n)
        st.write("")

        unanswered = n - len(st.session_state.answers)
        if st.session_state.confirm_submit:
            msg = (
                f"You have **{unanswered}** unanswered question(s). Submit anyway?"
                if unanswered > 0
                else "Submit your test?"
            )
            st.warning(msg)
            c1, c2 = st.columns(2)
            with c1:
                if st.button("Yes, submit", type="primary"):
                    _submit_test()
            with c2:
                if st.button("Cancel"):
                    st.session_state.confirm_submit = False
                    st.rerun()
        else:
            if st.button("Submit Test", type="primary", use_container_width=True):
                st.session_state.confirm_submit = True
                st.rerun()

        st.write("---")
        if st.button("New Test", use_container_width=True):
            st.session_state.confirm_new_test = True
            st.session_state.screen = "landing"
            st.rerun()

    # ── Timer ─────────────────────────────────────────────────────────────────
    elapsed = time.time() - st.session_state.start_time
    remaining = EXAM_SECONDS - elapsed

    header_cols = st.columns([3, 1])
    with header_cols[0]:
        st.markdown(
            f"**Question {idx + 1} of {n}** &nbsp;&nbsp;"
            f"<span class='part-badge'>{PART_LABELS[q['part']]} — {MARKS_LABEL[q['part']]}</span>",
            unsafe_allow_html=True,
        )
    with header_cols[1]:
        if remaining > 0:
            mins = int(remaining // 60)
            secs = int(remaining % 60)
            timer_class = "timer-warning" if remaining < 300 else "timer-normal"
            st.markdown(
                f"<div class='{timer_class}'>{mins:02d}:{secs:02d}</div>",
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                "<div class='timer-up'>Time's up! You may still submit.</div>",
                unsafe_allow_html=True,
            )

    st.write("---")

    # ── Question ──────────────────────────────────────────────────────────────
    # Must use plain st.markdown (no unsafe_allow_html) so KaTeX processes $...$
    st.markdown(q["question"])
    st.write("")

    # ── Choices ───────────────────────────────────────────────────────────────
    # Render choice text via st.markdown so LaTeX in choices renders too.
    # st.radio uses simple letter labels to avoid inconsistent label rendering.
    letters = ["A", "B", "C", "D", "E"]
    for li, choice in zip(letters, q["choices"]):
        st.markdown(f"**({li})** &nbsp; {choice}")

    st.write("")

    current_answer = st.session_state.answers.get(idx)
    current_index = letters.index(current_answer) if current_answer else None

    selected = st.radio(
        "Select your answer:",
        options=letters,
        index=current_index,
        format_func=lambda x: f"({x})",
        key=f"radio_{idx}",
        horizontal=True,
    )

    if selected is not None:
        st.session_state.answers[idx] = selected

    # ── Mark for review ───────────────────────────────────────────────────────
    marked = st.checkbox(
        "Mark for review",
        value=(idx in st.session_state.marked),
        key=f"mark_{idx}",
    )
    if marked:
        st.session_state.marked.add(idx)
    else:
        st.session_state.marked.discard(idx)

    # ── Navigation ────────────────────────────────────────────────────────────
    st.write("")
    nav_cols = st.columns([1, 4, 1])
    with nav_cols[0]:
        if idx > 0 and st.button("← Previous"):
            st.session_state.current_q -= 1
            st.rerun()
    with nav_cols[2]:
        if idx < n - 1 and st.button("Next →"):
            st.session_state.current_q += 1
            st.rerun()

    # Auto-refresh every 30 s to keep timer ticking (only while time remains)
    if remaining > 0:
        st.markdown(
            "<script>setTimeout(function(){window.location.reload()}, 30000);</script>",
            unsafe_allow_html=True,
        )


def _render_grid(n: int):
    """5×5 grid of question numbers with colour coding."""
    cols_per_row = 5
    for row in range(0, n, cols_per_row):
        cols = st.columns(cols_per_row)
        for col_i, qi in enumerate(range(row, min(row + cols_per_row, n))):
            with cols[col_i]:
                if qi in st.session_state.answers:
                    css_class = "sq-answered"
                elif qi in st.session_state.marked:
                    css_class = "sq-review"
                else:
                    css_class = "sq-unanswered"

                if st.button(
                    str(qi + 1),
                    key=f"grid_{qi}",
                    use_container_width=True,
                ):
                    st.session_state.current_q = qi
                    st.session_state.confirm_submit = False
                    st.rerun()


def _submit_test():
    questions = st.session_state.questions
    result = grade(questions, st.session_state.answers)
    st.session_state.result = result
    save_history(result["total"], result["max_total"], result["parts"])
    st.session_state.screen = "results"
    st.session_state.review_wrong_only = False
    st.rerun()


# ── Screen: Results ───────────────────────────────────────────────────────────

def screen_results():
    result = st.session_state.result
    questions = st.session_state.questions

    total = result["total"]
    max_total = result["max_total"]

    # Friendly message
    friendly = ""
    for threshold, msg in FRIENDLY_MESSAGES:
        if total >= threshold:
            friendly = msg
            break

    st.markdown(f"<div class='score-big'>{total} / {max_total}</div>", unsafe_allow_html=True)
    st.markdown(f"<div class='score-msg'>{friendly}</div>", unsafe_allow_html=True)

    # Per-part breakdown
    parts = result["parts"]
    part_data = {
        "Part": ["Part A", "Part B", "Part C"],
        "Score": [
            f"{parts['A']['earned']} / {parts['A']['max']}",
            f"{parts['B']['earned']} / {parts['B']['max']}",
            f"{parts['C']['earned']} / {parts['C']['max']}",
        ],
    }
    st.table(part_data)

    st.write("---")

    # Filter toggle
    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("Try Another Test", type="primary"):
            st.session_state.screen = "landing"
            st.session_state.confirm_new_test = False
            st.rerun()
    with col2:
        wrong_only = st.toggle(
            "Review Wrong Answers Only",
            value=st.session_state.review_wrong_only,
        )
        st.session_state.review_wrong_only = wrong_only

    st.write("---")
    st.markdown("### Question Review")

    pq = result["per_question"]
    if wrong_only:
        pq = [r for r in pq if not r["is_correct"]]

    for r in pq:
        qi = r["index"]
        q = questions[qi]
        mark_icon = "Correct" if r["is_correct"] else "Wrong"
        label = (
            f"Q{qi+1} | {PART_LABELS[r['part']]} | {r['marks']} marks | "
            f"{mark_icon} | "
            f"Your answer: {r['chosen'] or 'No answer'} | Correct: {r['correct']}"
        )
        with st.expander(label, expanded=False):
            st.markdown(q["question"])
            letters = ["A", "B", "C", "D", "E"]
            for li, choice in zip(letters, q["choices"]):
                prefix = ""
                if li == r["correct"] and li == r["chosen"]:
                    prefix = "**Correct — your answer:** "
                elif li == r["correct"]:
                    prefix = "**Correct answer:** "
                elif li == r["chosen"]:
                    prefix = "*Your answer:* "
                st.markdown(f"{prefix}({li}) {choice}")
            st.write("")
            st.markdown("**Worked Solution:**")
            st.markdown(q["solution"])


# ── Router ────────────────────────────────────────────────────────────────────

screen = st.session_state.screen
if screen == "landing":
    screen_landing()
elif screen == "test":
    screen_test()
elif screen == "results":
    screen_results()
