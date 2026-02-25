"""
Streamlit UI layout for Chidinma AI Assistant.
"""

import uuid
import streamlit as st

from src.core.article_fetcher import ArticleFetcher
from src.core.pdf_processor import PDFProcessor
from src.core.summarizer import Summarizer
from src.utils.llm_client import LLMProvider
from src.utils.logger import AppLogger


# ── Session state helpers ──────────────────────────────────────────────────────

def _init_session():
    defaults = {
        "session_id": str(uuid.uuid4()),
        "history": [],          # list of {"source": str, "summary": str}
        "provider": LLMProvider.OPENAI,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def _get_logger() -> AppLogger:
    if "logger" not in st.session_state:
        st.session_state["logger"] = AppLogger(st.session_state["session_id"])
    return st.session_state["logger"]


def _get_summarizer() -> Summarizer:
    provider = st.session_state["provider"]
    key = f"summarizer_{provider}"
    if key not in st.session_state:
        st.session_state[key] = Summarizer(provider=provider, logger=_get_logger())
    return st.session_state[key]


# ── Sidebar ────────────────────────────────────────────────────────────────────

def _render_sidebar():
    with st.sidebar:
        st.image(
            "https://api.dicebear.com/7.x/avataaars/svg?seed=Chidinma&backgroundColor=b6e3f4",
            width=120,
        )
        st.markdown("## ✨ Chidinma AI")
        st.caption("Your personal article summariser — made with 💜 by Chidinma")

        st.divider()
        st.markdown("### ⚙️ Settings")

        provider_choice = st.radio(
            "AI Model",
            options=[LLMProvider.OPENAI, LLMProvider.OLLAMA],
            format_func=lambda p: "OpenAI GPT-4o-mini" if p == LLMProvider.OPENAI else "Ollama (Local)",
            index=0,
        )

        if provider_choice != st.session_state["provider"]:
            st.session_state["provider"] = provider_choice
            # Remove old summarizer so it's re-created with new provider
            for k in list(st.session_state.keys()):
                if k.startswith("summarizer_"):
                    del st.session_state[k]
            st.rerun()

        st.divider()
        st.markdown("### 📖 How to use")
        st.markdown(
            """
1. **URL tab** — paste any article link  
2. **PDF tab** — upload a PDF document  
3. Hit **Summarise** and let Chidinma do her thing ✨  
            """
        )

        st.divider()
        session_display = st.session_state["session_id"][:8]
        st.caption(f"Session: `{session_display}…`")


# ── URL tab ────────────────────────────────────────────────────────────────────

def _render_url_tab():
    st.markdown("### 🔗 Summarise from URL")
    st.markdown("Paste a link to any article and Chidinma will summarise it for you.")

    url = st.text_input(
        "Article URL",
        placeholder="https://example.com/some-article",
        label_visibility="collapsed",
    )

    col1, col2 = st.columns([1, 5])
    with col1:
        clicked = st.button("✨ Summarise", key="url_btn", type="primary")

    if clicked:
        if not url or not url.strip():
            st.warning("👆 Please paste a URL first!")
            return

        fetcher = ArticleFetcher()
        logger = _get_logger()

        # Validate URL
        valid, err = fetcher.validate_url(url)
        if not valid:
            st.error(f"🔴 {err}")
            logger.warning("invalid_url", url=url, reason=err)
            return

        logger.info("url_fetch_started", url=url)

        with st.spinner("📡 Fetching article…"):
            success, content = fetcher.fetch(url)

        if not success:
            st.error(f"🔴 {content}")
            logger.error("url_fetch_failed", content, url=url)
            return

        st.success(f"✅ Article fetched! ({len(content):,} characters)")
        logger.info("url_fetch_success", url=url, content_length=len(content))

        summarizer = _get_summarizer()

        st.markdown("---")
        st.markdown("### 📝 Summary")
        summary_box = st.empty()
        full_summary = ""

        with st.spinner("🤔 Chidinma is thinking…"):
            for chunk in summarizer.summarize_stream(content, source_label="article"):
                if chunk.startswith("ERROR:"):
                    st.error(f"🔴 {chunk[6:]}")
                    logger.error("summarization_stream_error", chunk[6:])
                    return
                full_summary += chunk
                summary_box.markdown(full_summary + "▌")

        summary_box.markdown(full_summary)

        st.session_state["history"].insert(
            0, {"source": url, "type": "URL", "summary": full_summary}
        )


# ── PDF tab ────────────────────────────────────────────────────────────────────

def _render_pdf_tab():
    st.markdown("### 📄 Summarise a PDF")
    st.markdown("Upload a PDF document and Chidinma will extract and summarise it.")

    pdf_file = st.file_uploader(
        "Choose a PDF file",
        type=["pdf"],
        label_visibility="collapsed",
        help="Max ~60,000 characters of text will be processed (first 100 pages).",
    )

    if pdf_file is None:
        st.info("👆 Upload a PDF to get started!")
        return

    logger = _get_logger()
    processor = PDFProcessor()

    col1, col2 = st.columns([1, 5])
    with col1:
        clicked = st.button("✨ Summarise", key="pdf_btn", type="primary")

    if not clicked:
        return

    logger.info("pdf_upload_started", filename=pdf_file.name, size_bytes=pdf_file.size)

    with st.spinner("📖 Reading PDF…"):
        success, content = processor.extract_text(pdf_file)

    if not success:
        st.error(f"🔴 {content}")
        logger.error("pdf_extraction_failed", content, filename=pdf_file.name)
        return

    st.success(f"✅ PDF read! ({len(content):,} characters extracted)")
    logger.info("pdf_extraction_success", filename=pdf_file.name, content_length=len(content))

    summarizer = _get_summarizer()

    st.markdown("---")
    st.markdown("### 📝 Summary")
    summary_box = st.empty()
    full_summary = ""

    with st.spinner("🤔 Chidinma is reading your document…"):
        for chunk in summarizer.summarize_stream(content, source_label="PDF document"):
            if chunk.startswith("ERROR:"):
                st.error(f"🔴 {chunk[6:]}")
                logger.error("summarization_stream_error", chunk[6:])
                return
            full_summary += chunk
            summary_box.markdown(full_summary + "▌")

    summary_box.markdown(full_summary)

    st.session_state["history"].insert(
        0, {"source": pdf_file.name, "type": "PDF", "summary": full_summary}
    )


# ── History tab ────────────────────────────────────────────────────────────────

def _render_history_tab():
    st.markdown("### 🗂 Summary History")

    if not st.session_state["history"]:
        st.info("No summaries yet this session. Go summarise something!")
        return

    if st.button("🗑 Clear History"):
        st.session_state["history"] = []
        st.rerun()

    for i, item in enumerate(st.session_state["history"]):
        icon = "🔗" if item["type"] == "URL" else "📄"
        with st.expander(f"{icon} {item['source']}", expanded=(i == 0)):
            st.markdown(item["summary"])


# ── Main layout ────────────────────────────────────────────────────────────────

def render_app():
    _init_session()
    _render_sidebar()

    st.title("✨ Chidinma AI Assistant")
    st.markdown(
        "_Hey there! I'm **Chidinma** — drop me an article URL or a PDF and I'll give you "
        "the highlights in seconds. Let's get into it!_ 🚀"
    )
    st.divider()

    tab_url, tab_pdf, tab_history = st.tabs(["🔗 Article URL", "📄 PDF Upload", "🗂 History"])

    with tab_url:
        _render_url_tab()

    with tab_pdf:
        _render_pdf_tab()

    with tab_history:
        _render_history_tab()
