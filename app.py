"""Streamlit interface for ResumeFit."""

import os
from hashlib import sha256

import streamlit as st
from anthropic import AuthenticationError

from resumefit.ai import rewrite_bullets
from resumefit.analyzer import analyze_match
from resumefit.exporter import build_review_docx
from resumefit.local_settings import forget_api_key, load_api_key, save_api_key
from resumefit.parser import extract_text
from resumefit.ui import inject_ios_theme, render_hero


st.set_page_config(page_title="ResumeFit", page_icon="🍀", layout="wide")
inject_ios_theme()
render_hero()


def use_temporary_api_key() -> None:
    session_key = st.session_state.get("hosted_key_input", "").strip()
    if session_key:
        st.session_state["temporary_api_key"] = session_key
        st.session_state.pop("hosted_auth_failed", None)


configured_key = os.getenv("ANTHROPIC_API_KEY", "").strip()
if not configured_key:
    try:
        secret = st.secrets.get("ANTHROPIC_API_KEY", "")
    except FileNotFoundError:
        secret = ""
    if isinstance(secret, str):
        configured_key = secret.strip()

local_server = st.get_option("server.address") in {"localhost", "127.0.0.1", "::1"}
api_key = configured_key

if local_server:
    with st.sidebar:
        st.subheader("AI rewrite")
        if api_key:
            st.caption("Using the configured Anthropic API key.")
        else:
            try:
                api_key = load_api_key()
            except (OSError, UnicodeError):
                st.warning("Couldn't read the saved key. You can enter one below.")

            if api_key:
                st.caption("Using the Anthropic API key saved on this device.")
                if st.button("Forget saved key"):
                    try:
                        forget_api_key()
                    except OSError:
                        st.error("Couldn't remove the saved key. Check your local file permissions.")
                    else:
                        st.rerun()
            else:
                api_key = st.text_input(
                    "Anthropic API key",
                    type="password",
                    help="Used only when you click Rewrite selected bullets.",
                ).strip()
                if st.button("Save key on this device"):
                    if not api_key:
                        st.error("Enter an Anthropic API key first.")
                    else:
                        try:
                            save_api_key(api_key)
                        except OSError:
                            st.error("Couldn't save the key. You can still use it in this session.")
                        else:
                            st.rerun()
                st.caption("The key is saved as plain text in a file restricted to your account.")
        st.info("Keyword analysis works without an API key.")
else:
    # Compare fingerprints so a newly configured key can replace a rejected one.
    configured_fingerprint = sha256(configured_key.encode()).digest() if configured_key else None
    rejected_fingerprint = st.session_state.get("rejected_configured_key")
    temporary_key = st.session_state.get("temporary_api_key", "")
    api_key = temporary_key or (configured_key if configured_fingerprint != rejected_fingerprint else "")
    if not api_key:
        with st.sidebar:
            st.subheader("AI rewrite")
            if st.session_state.get("hosted_auth_failed"):
                st.warning("Claude rejected the API key. It may have expired or been revoked.")
            st.write("To save your key once, add `ANTHROPIC_API_KEY` in Streamlit’s app settings under **Secrets**.")
            with st.form("temporary_ai_key", clear_on_submit=True):
                st.text_input("Anthropic API key", type="password", key="hosted_key_input")
                if st.form_submit_button("Use for this session", on_click=use_temporary_api_key):
                    st.error("Enter an Anthropic API key first.")
            st.info("Keyword analysis works without an API key.")

left, right = st.columns(2)
with left:
    with st.container(key="rf-resume"):
        st.subheader("Add your resume")
        uploaded_file = st.file_uploader("Upload PDF, DOCX, or TXT", type=["pdf", "docx", "txt"])
        pasted_resume = st.text_area(
            "Or paste resume text",
            height=260,
            placeholder="Paste your resume here if you do not want to upload a file...",
        )

with right:
    with st.container(key="rf-role"):
        st.subheader("Paste the job description")
        job_title = st.text_input("Role label (optional)", placeholder="Quantitative Analyst")
        job_description = st.text_area(
            "Job description",
            height=288,
            placeholder="Paste the full job description here...",
        )


def current_resume_text() -> str:
    if uploaded_file is not None:
        return extract_text(uploaded_file.name, uploaded_file.getvalue())
    return pasted_resume.strip()


if st.button("Analyze match", type="primary"):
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
    with st.container(key="rf-report"):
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

    with st.container(key="rf-bullets"):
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
                except AuthenticationError:
                    if local_server:
                        st.error("Claude rejected the API key. Check or replace it in the sidebar.")
                    else:
                        if temporary_key:
                            st.session_state.pop("temporary_api_key", None)
                        else:
                            st.session_state["rejected_configured_key"] = configured_fingerprint
                        st.session_state["hosted_auth_failed"] = True
                        st.rerun()
                except Exception as exc:
                    st.error("Claude rewrite failed: {}".format(exc))
            if not api_key.strip():
                st.caption("Add an Anthropic API key in the sidebar to enable rewriting.")

rewrites = st.session_state.get("rewrites")
if rewrites:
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

