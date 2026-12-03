
import asyncio
import hashlib

import streamlit as st
from pypdf import PdfReader

from lawchange.integration import LawChangeService


st.set_page_config(
    page_title="LawChange Analyst",
    page_icon="⚖️",
    layout="wide",
)

st.title("⚖️ LawChange Analyst MCP")
st.caption(
    "Legal document version comparison and research support — "
    "not legal advice."
)


# Run the existing asynchronous service methods.
def run(coro):
    return asyncio.run(coro)


@st.cache_resource
def get_service():
    return LawChangeService()


service = get_service()


def extract_content(uploaded_file):
    """Extract text from an uploaded TXT or PDF file."""
    if uploaded_file is None:
        return ""

    filename = uploaded_file.name.lower()

    if filename.endswith(".pdf"):
        reader = PdfReader(uploaded_file)
        return "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        ).strip()

    return uploaded_file.getvalue().decode(
        "utf-8", errors="replace"
    ).strip()


def show_error(exc):
    """Display an error without hiding its details."""
    st.error(f"{type(exc).__name__}: {exc}")


tab_add, tab_list, tab_compare = st.tabs(
    ["Add version", "Search / list", "Compare / analyze"]
)


# ============================================================
# TAB 1: ADD A DOCUMENT VERSION
# ============================================================

with tab_add:
    st.subheader("Store a new document version")

    st.info(
        "Use the same document key for versions of the same law. "
        "Provide the actual legal text by pasting it or uploading "
        "a TXT/PDF file. Entering a URL alone does not fetch its text."
    )

    with st.form("add_version_form"):
        title = st.text_input(
            "Document title",
            placeholder="Digital Records Act",
        )

        key = st.text_input(
            "Document key",
            placeholder="digital-records-act",
            help=(
                "Use the same key for every version you want "
                "to compare."
            ),
        )

        source_url = st.text_input(
            "Source URL or source description",
            placeholder="https://example.com/law",
        )

        source_type = st.selectbox(
            "Source type",
            [
                "official_url",
                "uploaded_pdf",
                "uploaded_text",
                "pasted_text",
                "sample",
            ],
        )

        jurisdiction = st.text_input(
            "Jurisdiction",
            value="India",
        )

        uploaded = st.file_uploader(
            "Upload a PDF or TXT file (optional)",
            type=["pdf", "txt"],
        )

        pasted = st.text_area(
            "Or paste the actual legal text",
            height=220,
            placeholder=(
                "Paste the complete text of this version here..."
            ),
        )

        save_clicked = st.form_submit_button(
            "Save new version",
            type="primary",
        )

    if save_clicked:
        try:
            # Pasted text takes priority when both inputs are provided.
            if pasted.strip():
                content = pasted.strip()
            else:
                content = extract_content(uploaded)

            if not title.strip():
                st.error("Enter a document title.")

            elif not key.strip():
                st.error(
                    "Enter a document key. Use the same key "
                    "for versions of the same document."
                )

            elif not source_url.strip():
                st.error(
                    "Enter a source URL or source description."
                )

            elif not content:
                st.error(
                    "No document text was provided. Paste text "
                    "or upload a PDF/TXT file."
                )

            else:
                content_hash = hashlib.sha256(
                    content.encode("utf-8")
                ).hexdigest()

                st.write("**Content validation**")
                st.write(f"Characters: {len(content)}")
                st.code(content_hash, language=None)

                result = run(
                    service.add_document_version(
                        title.strip(),
                        content,
                        source_url.strip(),
                        source_type,
                        key.strip(),
                        jurisdiction.strip() or "India",
                    )
                )

                st.success("Version stored successfully.")
                st.write("**Saved version details**")
                st.json(result)

        except Exception as exc:
            show_error(exc)


# ============================================================
# TAB 2: SEARCH AND LIST VERSIONS
# ============================================================

with tab_list:
    st.subheader("Search saved versions")

    keyword = st.text_input(
        "Search title or document text",
        key="search_keyword",
    )

    col_search, col_list = st.columns(2)

    if col_search.button("Search", key="search_button"):
        try:
            if not keyword.strip():
                st.warning("Enter a keyword to search.")
            else:
                results = run(
                    service.search_documents(keyword.strip())
                )

                if results:
                    st.json(results)
                else:
                    st.info("No matching versions found.")

        except Exception as exc:
            show_error(exc)

    if col_list.button(
        "List latest versions",
        key="list_versions_button",
    ):
        try:
            results = run(service.list_documents(100))

            if results:
                st.json(results)
            else:
                st.info("No saved versions found.")

        except Exception as exc:
            show_error(exc)


# ============================================================
# TAB 3: COMPARE AND ANALYZE
# ============================================================

with tab_compare:
    st.subheader("Compare two stored versions")

    st.caption(
        "Enter the numeric IDs shown in the saved-version results."
    )

    col_old, col_new = st.columns(2)

    with col_old:
        old_id = st.number_input(
            "Old version ID",
            min_value=1,
            value=1,
            step=1,
            key="old_version_id",
        )

    with col_new:
        new_id = st.number_input(
            "New version ID",
            min_value=2,
            value=2,
            step=1,
            key="new_version_id",
        )

    compare_col, analyze_col = st.columns(2)

    if compare_col.button(
        "Compare text",
        type="primary",
        key="compare_button",
    ):
        try:
            if int(old_id) == int(new_id):
                st.error(
                    "Choose two different version IDs."
                )
            else:
                result = run(
                    service.compare_versions(
                        int(old_id),
                        int(new_id),
                    )
                )

                st.write("**Comparison result**")
                st.json(result)

                if result.get("changed"):
                    st.success(
                        "Text differences were found."
                    )
                else:
                    st.warning(
                        "No text differences were found. "
                        "Check that both versions contain "
                        "the intended text."
                    )

                if not result.get("same_document", True):
                    st.warning(
                        "These versions have different document "
                        "keys. Check that you selected the intended "
                        "versions."
                    )

        except Exception as exc:
            show_error(exc)

    if analyze_col.button(
        "Analyze legal impact",
        key="analyze_button",
    ):
        try:
            result = run(
                service.analyze_changes(
                    int(old_id),
                    int(new_id),
                )
            )

            st.write("**Analysis result**")
            st.json(result)

        except Exception as exc:
            show_error(exc)


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "SHA-256 hashes identify stored text; they do not establish "
    "the authenticity, authority, or legal status of a document."
)

st.caption(
    "This application supports legal research and text comparison. "
    "It does not provide legal advice."
)
