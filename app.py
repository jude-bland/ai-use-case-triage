"""Web app for the AI use case triage tool.

Run it with:  streamlit run app.py
"""

from html import escape
from pathlib import Path

import pandas as pd
import streamlit as st

from triage import Rating, UseCase, assess, design, register
from triage.batch import load_csv
from triage.questions import EXCEPTION_QUESTIONS, HIGH_RISK_DOMAINS, SECTIONS

DB_PATH = Path("register.db")
EXAMPLES = Path(__file__).parent / "examples" / "use_cases.csv"
COLOURS = {Rating.GREEN: design.GREEN, Rating.AMBER: design.ORANGE, Rating.RED: design.RED}

st.set_page_config(page_title="AI Use Case Triage", page_icon="🛡️", layout="wide")
st.markdown(design.CSS, unsafe_allow_html=True)


def rating_pill(rating: Rating) -> str:
    return design.tag(rating.name)


def yes_no(q) -> bool:
    """A question that wraps onto several lines, with a Yes tick box beside it."""
    text_col, tick_col = st.columns([12, 2], vertical_alignment="center")
    text_col.markdown(q.text, help=q.help or None)
    return tick_col.checkbox("Yes", key=q.key)


def result_card(result) -> None:
    colour = COLOURS[result.rating]
    st.markdown(
        f"""
        <div class="govuk-panel" style="--c:{colour}">
          <div class="caption">{escape(result.use_case.title)}</div>
          <div class="rating">{result.rating.label}</div>
          {design.summary_list([("EU AI Act", result.ai_act_tier), ("Decision", result.decision)])}
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("### Why this rating")
    if not result.findings:
        st.markdown(
            '<div class="govuk-inset">No rules were triggered. This looks like a minimal-risk use case.</div>',
            unsafe_allow_html=True,
        )
    for f in result.findings:
        with st.expander(f"{f.title} ({f.rating.label})", expanded=f.rating == Rating.RED):
            st.markdown(f"{rating_pill(f.rating)} &nbsp; {escape(f.source)}", unsafe_allow_html=True)
            st.write(f.reason)
            st.markdown("\n".join(f"- {o}" for o in f.obligations))
    st.markdown("### What happens next")
    st.markdown("\n".join(f"{i}. {s}" for i, s in enumerate(result.next_steps, 1)))


st.markdown(design.header("AI Use Case Triage"), unsafe_allow_html=True)
st.markdown(
    design.phase_banner("This is a screening aid for governance teams. It is not legal advice."),
    unsafe_allow_html=True,
)
st.title("Rate an AI use case")
st.markdown(
    "Find out whether a proposed AI use case is **Green**, **Amber** or **Red** under the "
    "EU AI Act, GDPR and internal policy, and what has to happen next."
)

assess_tab, register_tab = st.tabs(["Assess a use case", "Register"])

with assess_tab:
    left, right = st.columns([3, 2], gap="large")

    with left:
        st.header("About the use case")
        title = st.text_input("Title", placeholder="e.g. Customer support chatbot")
        c1, c2 = st.columns(2)
        team = c1.text_input("Team")
        submitter = c2.text_input("Submitted by")
        description = st.text_area("Short description", height=80)

        st.header("Which area does it work in?")
        domain = st.selectbox(
            "EU AI Act, Annex III",
            list(HIGH_RISK_DOMAINS),
            format_func=lambda k: HIGH_RISK_DOMAINS[k][0],
        )
        if HIGH_RISK_DOMAINS[domain][1]:
            st.caption(HIGH_RISK_DOMAINS[domain][1])

        answers = {}
        if domain != "none":
            st.markdown("#### High-risk area checks (EU AI Act, Article 6(3))")
            for q in EXCEPTION_QUESTIONS:
                answers[q.key] = yes_no(q)

        for heading, questions in SECTIONS:
            st.markdown(f"#### {heading}")
            for q in questions:
                answers[q.key] = yes_no(q)

        if st.button("Rate this use case", type="primary"):
            if not title.strip():
                st.error("Give the use case a title first.")
            else:
                st.session_state.result = assess(
                    UseCase(title.strip(), description, team, submitter, domain, answers)
                )
                st.session_state.saved = False

    with right:
        st.header("Result")
        result = st.session_state.get("result")
        if result is None:
            st.info("Tick **Yes** for every question that applies, then select **Rate this use case**.")
        else:
            result_card(result)
            if st.session_state.get("saved"):
                st.success("Saved to the register.")
            elif st.button("Save to register"):
                with register.connect(DB_PATH) as conn:
                    register.save(conn, result)
                st.session_state.saved = True
                st.rerun()

with register_tab:
    with register.connect(DB_PATH) as conn:
        rows = register.list_use_cases(conn)
        data = register.summary(conn)

    if not rows:
        st.info("The register is empty. Assess a use case, or load the ten examples to see how it works.")
        if st.button("Load example use cases"):
            with register.connect(DB_PATH) as conn:
                for uc in load_csv(EXAMPLES):
                    register.save(conn, assess(uc))
            st.rerun()
    else:
        counts = {r["rating"]: r["total"] for r in data["by_rating"]}
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Use cases", len(rows))
        m2.metric("Red", counts.get("RED", 0))
        m3.metric("Amber", counts.get("AMBER", 0))
        m4.metric("Green", counts.get("GREEN", 0))

        st.markdown("### By team")
        teams = pd.DataFrame([dict(r) for r in data["by_team"]]).set_index("team")
        st.bar_chart(
            teams[["red", "amber", "green"]],
            color=[COLOURS[Rating.RED], COLOURS[Rating.AMBER], COLOURS[Rating.GREEN]],
            horizontal=True,
        )

        st.markdown("### Most common triggers")
        st.dataframe(
            pd.DataFrame([dict(r) for r in data["top_findings"]]).rename(
                columns={"source": "Source", "title": "Trigger", "use_cases": "Use cases"}
            ),
            hide_index=True,
            width="stretch",
        )

        st.markdown("### All use cases")
        st.dataframe(
            pd.DataFrame([dict(r) for r in rows]).rename(
                columns={
                    "id": "#", "date": "Date", "title": "Use case", "team": "Team",
                    "rating": "Rating", "ai_act_tier": "EU AI Act tier",
                }
            ),
            hide_index=True,
            width="stretch",
        )
