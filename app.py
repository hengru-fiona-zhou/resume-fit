"""Streamlit interface for ResumeFit."""

import os
import re
from collections import defaultdict, deque
from hashlib import sha256
from pathlib import Path

import streamlit as st
from anthropic import AuthenticationError

from resumefit.ai import rewrite_bullets
from resumefit.analyzer import analyze_match
from resumefit.exporter import apply_docx_rewrites, apply_rewrites, build_tailored_docx
from resumefit.local_settings import forget_api_key, load_api_key, save_api_key
from resumefit.parser import extract_text, read_docx_paragraphs, resume_bullet_text
from resumefit.ui import inject_ios_theme, render_hero
from resumefit.word_review import render_word_review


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


upload = (uploaded_file.name, uploaded_file.getvalue()) if uploaded_file is not None else None
inputs = (upload, pasted_resume.strip() if upload is None else "", job_description)
original_docx = upload[1] if upload and Path(upload[0]).suffix.lower() == ".docx" else None


def reset_draft(resume_text, included) -> None:
    source = st.session_state["source_paragraphs"]
    if source is not None:
        st.session_state["draft_paragraphs"] = apply_docx_rewrites(source, included)
        st.session_state["word_review_version"] = st.session_state.get("word_review_version", 0) + 1
        st.session_state.pop("word_page_preview", None)
    else:
        st.session_state["draft_text"] = apply_rewrites(resume_text, included)
    st.session_state.pop("prepared_export", None)


if st.button("Analyze match", type="primary"):
    try:
        source = read_docx_paragraphs(original_docx) if original_docx is not None else None
        if source is not None:
            resume_text = "\n".join(source)
        else:
            resume_text = extract_text(*upload) if upload else pasted_resume.strip()
        resume_text = resume_text.replace("\r\n", "\n").replace("\r", "\n")
        result = analyze_match(resume_text, job_description)
        st.session_state["resume_text"] = resume_text
        st.session_state["source_paragraphs"] = source
        st.session_state["analysis_inputs"] = inputs
        st.session_state["analysis"] = result
        st.session_state["analysis_revision"] = st.session_state.get("analysis_revision", 0) + 1
        st.session_state.pop("rewrites", None)
        st.session_state.pop("draft_text", None)
        st.session_state.pop("draft_paragraphs", None)
        st.session_state.pop("word_page_preview", None)
        st.session_state.pop("prepared_export", None)
    except Exception as exc:
        st.error(str(exc))

result = st.session_state.get("analysis")
if result is not None and inputs != st.session_state["analysis_inputs"]:
    st.info("Click Analyze match to use the current resume and job description.")
    st.stop()

if result is not None:
    resume_text = st.session_state["resume_text"]
    analysis_revision = st.session_state["analysis_revision"]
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
            selected_bullets = {}
            line_locations = defaultdict(deque)
            for line_index, line in enumerate(resume_text.split("\n")):
                line_locations[resume_bullet_text(line)].append(line_index)
            duplicate_bullets = {bullet for bullet, positions in line_locations.items() if len(positions) > 1}
            for index, (bullet, skills) in enumerate(result.relevant_bullets):
                line_index = line_locations[bullet].popleft()
                label = "{}  ·  {}".format(bullet, ", ".join(skills))
                if bullet in duplicate_bullets:
                    label += f"  ·  CV line {line_index + 1}"
                if st.checkbox(label, value=index < 3, key=f"bullet_{analysis_revision}_{line_index}"):
                    selected_bullets[line_index] = bullet

            has_draft = "rewrites" in st.session_state
            rewrite_label = "Generate new draft with Claude" if has_draft else "Rewrite selected bullets with Claude"
            if st.button(
                rewrite_label,
                disabled=not (api_key.strip() and selected_bullets),
                help="A new draft replaces the current draft and its edits." if has_draft else None,
            ):
                try:
                    with st.spinner("Rewriting and checking for unsupported claims..."):
                        rewrites = rewrite_bullets(
                            api_key=api_key,
                            resume_text=resume_text,
                            job_description=job_description,
                            bullets=list(dict.fromkeys(selected_bullets.values())),
                        )
                    by_source = {item["source"]: item for item in rewrites if item["rewrite"].strip()}
                    located = {index: by_source[bullet] for index, bullet in selected_bullets.items() if bullet in by_source}
                    if not located:
                        st.warning("Claude did not return a rewrite for the selected bullets. Try again.")
                    else:
                        included = {index: item["rewrite"] for index, item in located.items() if not item["warnings"]}
                        st.session_state["rewrites"] = located
                        st.session_state["rewrite_revision"] = st.session_state.get("rewrite_revision", 0) + 1
                        st.session_state["included_rewrites"] = included
                        reset_draft(resume_text, included)
                        if len(located) < len(selected_bullets):
                            st.info("Some selected bullets had no rewrite and were kept as written.")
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
    revision = st.session_state["rewrite_revision"]
    applied = st.session_state["included_rewrites"]
    flagged = sum(bool(item["warnings"]) for item in rewrites.values())
    comparison = "Compare rewrites with the originals"
    if flagged:
        comparison += f" ({flagged} flagged)"
    with st.expander(comparison):
        st.caption(
            "Suggestions with warnings start unchecked. "
            "Rebuilding replaces any manual edits with the selected suggestions."
        )
        included = {}
        for line_index, item in sorted(rewrites.items()):
            before, after = st.columns(2)
            with before:
                st.markdown("**Original**")
                st.text(item["source"])
            with after:
                st.markdown("**Suggested rewrite**")
                st.text(item["rewrite"])
            if item.get("reason"):
                st.caption(item["reason"])
            for warning in item["warnings"]:
                st.warning(warning)
            if st.checkbox("Use this rewrite", value=line_index in applied, key=f"include_{revision}_{line_index}"):
                included[line_index] = item["rewrite"]
        rebuild = st.button("Rebuild CV from selected rewrites", disabled=included == applied)

    with st.container(key="rf-draft"):
        st.subheader("Review and edit your tailored CV")
        if rebuild:
            st.session_state["included_rewrites"] = included
            reset_draft(resume_text, included)

        document = None
        download_area = st
        if original_docx is not None:
            document, download_area = render_word_review(original_docx)
        else:
            editor_key = f"cv_editor_{revision}"
            if rebuild or editor_key not in st.session_state:
                st.session_state[editor_key] = st.session_state["draft_text"]
            draft = st.text_area("Full CV", height=440, key=editor_key)
            st.session_state["draft_text"] = draft

            if st.button("Prepare Word download", type="primary", disabled=not draft.strip()):
                try:
                    word_file, _ = build_tailored_docx(draft)
                    st.session_state["prepared_export"] = (draft, word_file)
                except Exception as exc:
                    st.session_state.pop("prepared_export", None)
                    st.error(f"Couldn't prepare the Word file: {exc}")

            prepared = st.session_state.get("prepared_export")
            if prepared and prepared[0] == draft:
                document = prepared[1]
            elif prepared:
                st.caption("Prepare the Word download again to include your latest edits.")

        if document is not None:
            stem = Path(upload[0]).stem if upload else "resume"
            role = re.sub(r"[^\w-]+", "-", job_title).strip("-")[:60]
            filename = f"{stem}_{role}_tailored.docx" if role else f"{stem}_tailored.docx"
            download_area.download_button(
                "Download tailored CV (.docx)",
                data=document,
                file_name=filename,
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                on_click="ignore",
            )

