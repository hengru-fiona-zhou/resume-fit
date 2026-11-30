"""Paginated document review and paragraph editing for Word uploads."""

import streamlit as st

from .exporter import build_docx_from_paragraphs
from .word_preview import render_word_pages


def render_word_review(original_docx: bytes):
    """Show the Word draft and return its bytes and the editor column for downloading."""
    source = st.session_state["source_paragraphs"]
    draft = st.session_state["draft_paragraphs"]
    version = st.session_state["word_review_version"]
    pages, editor = st.columns([7, 4])

    with editor:
        st.markdown("**Edit a paragraph**")
        labels = [" ".join(text.split()) for text in draft]
        default = next((i for i, text in enumerate(draft) if text != source[i]), 0)

        def label(index: int) -> str:
            text = labels[index] or "Blank paragraph"
            snippet = text[:70] + "…" if len(text) > 70 else text
            return f"{index + 1}. {snippet}"

        index = st.selectbox(
            "Paragraph",
            range(len(draft)),
            index=default,
            format_func=label,
            key=f"word_paragraph_{version}",
        )
        st.caption("Apply each edit to update the preview and Word download.")
        with st.form(f"word_edit_{version}_{index}", border=False):
            edited = st.text_area("Paragraph text", value=draft[index], height=190)
            if st.form_submit_button("Apply edit", type="primary") and edited != draft[index]:
                draft = draft[:index] + (edited,) + draft[index + 1:]
                st.session_state["draft_paragraphs"] = draft

    with pages:
        with st.container(key="rf-word-pages"):
            st.markdown("**Document preview**")
            preview = st.session_state.get("word_page_preview")
            if preview is None or preview[0] != draft:
                with st.spinner("Laying out the Word pages…"):
                    document = build_docx_from_paragraphs(original_docx, draft)
                    try:
                        images = render_word_pages(document)
                        preview = (draft, document, images, None)
                    except RuntimeError as exc:
                        preview = (draft, document, (), str(exc))
                    st.session_state["word_page_preview"] = preview

            _, document, images, error = preview
            if images:
                count = len(images)
                st.caption(f"{count} {'page' if count == 1 else 'pages'} · Word layout")
                with st.container(height=730, border=False, key="rf-word-scroll"):
                    for number, image in enumerate(images, 1):
                        st.caption(f"Page {number} of {count}")
                        st.image(image, width="stretch", output_format="PNG")
            else:
                st.info(error)
                if st.button("Refresh preview"):
                    st.session_state.pop("word_page_preview", None)
                    st.rerun()
    return document, editor
