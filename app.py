"""Streamlit interface for ResumeFit."""

import os

import streamlit as st

from resumefit.ai import rewrite_bullets
from resumefit.analyzer import analyze_match
from resumefit.exporter import build_review_docx
from resumefit.parser import extract_text
from resumefit.ui import inject_ios_theme, render_hero, render_sidebar_brand, step_label


st.set_page_config(page_title="ResumeFit", page_icon="🎯", layout="wide")
inject_ios_theme()
render_hero()

with st.sidebar:
    render_sidebar_brand()
    st.subheader("AI rewrite")
    api_key = st.text_input(
        "Anthropic API key",
        value=os.getenv("ANTHROPIC_API_KEY", ""),
        type="password",
        help="Used only when you click Rewrite selected bullets.",
    )
    st.info("Keyword analysis works without an API key. Your key is not saved by this app.")

left, right = st.columns(2)
with left:
    with st.container(border=True):
        step_label(1, "Your experience")
        st.subheader("Add your resume")
        uploaded_file = st.file_uploader("Upload PDF, DOCX, or TXT", type=["pdf", "docx", "txt"])
        pasted_resume = st.text_area(
            "Or paste resume text",
            height=260,
            placeholder="Paste your resume here if you do not want to upload a file...",
        )

with right:
    with st.container(border=True):
        step_label(2, "Target role")
        st.subheader("Paste the job description")
        job_title = st.text_input("Role label (optional)", placeholder="Quantitative Analyst")
        job_description = st.text_area(
            "Job description",
            height=330,
            placeholder="Paste the full job description here...",
        )


def current_resume_text() -> str:
    if uploaded_file is not None:
        return extract_text(uploaded_file.name, uploaded_file.getvalue())
    return pasted_resume.strip()


if st.button("Analyze match", type="primary", use_container_width=True):
    try:
        resume_text = current_resume_text()
        result = analyze_match(resume_text, job_description)
        st.session_state["resume_text"] = resume_text
        st.session_state["job_description"] = job_description
        st.session_state["job_title"] = job_title
        st.session_state["analysis"] = result
        st.session_state.pop("rewrites", None)
    except Exception as exc:
        st.error(str(exc))

result = st.session_state.get("analysis")
if result is not None:
    st.divider()
    with st.container(border=True):
        step_label(3, "Fit overview")
        st.subheader("Match report")
        score_col, required_col, preferred_col = st.columns([1, 1, 1])
        score_col.metric("Explainable match", "{}%".format(result.score))
        required_col.metric(
            "Required skills matched",
            "{} / {}".format(result.required_units_matched, result.required_units_total),
        )
        preferred_col.metric(
            "Preferred skills matched",
            "{} / {}".format(len(result.matched_preferred), len(result.preferred_skills)),
        )
        st.caption(
            "This is ResumeFit's transparent keyword-coverage score, not a prediction from an employer's ATS. "
            "Simple alternatives such as 'Power BI or Tableau' count as one requirement."
        )

        matched_tab, missing_tab, suggestions_tab = st.tabs(
            ["Matched evidence", "Missing requirements", "Recommendations"]
        )
        with matched_tab:
            st.write("**Required:**", ", ".join(result.matched_required) or "None detected")
            st.write("**Preferred:**", ", ".join(result.matched_preferred) or "None detected")
        with missing_tab:
            st.write("**Required:**", ", ".join(result.missing_required) or "None detected")
            st.write("**Preferred:**", ", ".join(result.missing_preferred) or "None detected")
            st.warning("A missing keyword is not permission to add experience you do not have.")
        with suggestions_tab:
            for suggestion in result.suggestions:
                st.write("- " + suggestion)

    with st.container(border=True):
        step_label(4, "Truthful refinement")
        st.subheader("Select bullets to improve")
        if not result.relevant_bullets:
            st.info("No matching resume bullets were detected. Try pasting a text-based resume or expanding the skill taxonomy.")
        else:
            selected_bullets = []
            for index, (bullet, skills) in enumerate(result.relevant_bullets):
                label = "{}  ·  {}".format(bullet, ", ".join(skills))
                if st.checkbox(label, value=index < 3, key="bullet_{}".format(index)):
                    selected_bullets.append(bullet)

            if st.button("Rewrite selected bullets with Claude", disabled=not bool(api_key.strip())):
                try:
                    with st.spinner("Rewriting and checking for unsupported claims..."):
                        rewrites = rewrite_bullets(
                            api_key=api_key,
                            resume_text=st.session_state["resume_text"],
                            job_description=st.session_state["job_description"],
                            bullets=selected_bullets,
                        )
                    st.session_state["rewrites"] = rewrites
                except Exception as exc:
                    st.error("Claude rewrite failed: {}".format(exc))
            if not api_key.strip():
                st.caption("Add an Anthropic API key in the sidebar to enable rewriting.")

rewrites = st.session_state.get("rewrites")
if rewrites:
    st.divider()
    step_label(5, "Final review")
    st.subheader("Review every proposed change")
    for index, item in enumerate(rewrites, start=1):
        with st.expander("Suggestion {}".format(index), expanded=True):
            st.write("**Original**")
            st.write(item["source"])
            st.write("**Proposed rewrite**")
            st.write(item["rewrite"])
            if item.get("reason"):
                st.caption(str(item["reason"]))
            if item.get("warnings"):
                for warning in item["warnings"]:
                    st.warning(warning)
            else:
                st.success("No obvious new number or known skill was detected. You must still verify the wording.")

    docx_bytes = build_review_docx(st.session_state.get("job_title", ""), rewrites)
    st.download_button(
        "Download rewrite review (.docx)",
        data=docx_bytes,
        file_name="resumefit_rewrite_review.docx",
        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )

