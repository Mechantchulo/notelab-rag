from collections import defaultdict
from pathlib import Path

import streamlit as st

from helper import DOCS_DIR, extract_unit_code, has_openai_api_key
from personas import MAX_CUSTOM_PERSONA_LENGTH, PERSONAS
from pipeline import index_exists, ingest
from query_engine import stream_query, stream_study_pack

ICON_NOTEBOOK = "\U0001f4d3"
ICON_MOON = "\U0001f319"
ICON_SUN = "\u2600\ufe0f"
ICON_PDF = "\U0001f4c4"
ICON_GRAD = "\U0001f393"
ICON_CHILD = "\U0001f9d2"
ICON_MEMO = "\U0001f4dd"
ICON_MICROSCOPE = "\U0001f52c"
ICON_HANDSHAKE = "\U0001f91d"
ICON_DONKEY = "\U0001facf"
ICON_SPARKLE = "\u2728"
ICON_TARGET = "\U0001f3af"
ICON_CLIPBOARD = "\U0001f4cb"
ICON_COMPARE = "\U0001f504"
ICON_BRAIN = "\U0001f9e0"
ICON_PACK = "\U0001f4e6"
SEP = " \u00b7 "
CHECK = "\u2713"

THEMES = {
    "light": {
        "bg": "#f8f9fa",
        "card": "#ffffff",
        "text": "#202124",
        "muted": "#5f6368",
        "border": "#e0e0e0",
        "chip": "#e8f0fe",
        "chip_text": "#1967d2",
        "success_bg": "#e6f4ea",
        "success_text": "#137333",
        "warn_bg": "#fef7e0",
        "warn_text": "#b06000",
        "upload_bg": "#f1f3f4",
        "cite_bg": "#f8f9ff",
    },
    "dark": {
        "bg": "#1a1a1a",
        "card": "#2b2b2b",
        "text": "#e8eaed",
        "muted": "#9aa0a6",
        "border": "#3c4043",
        "chip": "#394457",
        "chip_text": "#8ab4f8",
        "success_bg": "#1e3a2f",
        "success_text": "#81c995",
        "warn_bg": "#3b2f1c",
        "warn_text": "#fdd663",
        "upload_bg": "#242424",
        "cite_bg": "#232836",
    },
}

VIBE_ICONS = {
    "default": ICON_GRAD,
    "eli5": ICON_CHILD,
    "exam": ICON_MEMO,
    "mock_exam": ICON_TARGET,
    "assignment": ICON_CLIPBOARD,
    "compare": ICON_COMPARE,
    "recall": ICON_BRAIN,
    "deep": ICON_MICROSCOPE,
    "buddy": ICON_HANDSHAKE,
    "donkey": ICON_DONKEY,
    "custom": ICON_SPARKLE,
}


def build_theme_css(theme_name: str) -> str:
    theme = THEMES[theme_name]
    return f"""
    <style>
        #MainMenu, footer, header {{ visibility: hidden; }}
        .block-container {{ padding-top: 1rem; max-width: 1240px; }}
        .stApp {{ background: {theme["bg"]}; color: {theme["text"]}; }}
        .notebook-title {{ font-size: 1.55rem; font-weight: 600; color: {theme["text"]}; margin: 0; }}
        .notebook-subtitle {{ color: {theme["muted"]}; font-size: 0.92rem; margin: 0.15rem 0 0 0; }}
        .panel-header {{
            font-size: 0.78rem; font-weight: 600; letter-spacing: 0.06em;
            text-transform: uppercase; color: {theme["muted"]}; margin-bottom: 0.75rem;
        }}
        .source-panel, .chat-panel {{
            background: {theme["card"]}; border: 1px solid {theme["border"]};
            border-radius: 14px; padding: 1rem;
        }}
        .chat-panel {{ padding: 1rem 1.1rem 0.25rem 1.1rem; min-height: 72vh; }}
        .upload-zone-label {{ color: {theme["muted"]}; font-size: 0.85rem; margin-bottom: 0.35rem; }}
        .pdf-name {{ color: {theme["text"]}; font-size: 0.88rem; font-weight: 500; }}
        .pdf-meta {{ color: {theme["muted"]}; font-size: 0.76rem; }}
        .source-chip {{
            display: inline-block; background: {theme["chip"]}; color: {theme["chip_text"]};
            border-radius: 999px; padding: 0.15rem 0.65rem; margin: 0.15rem 0.25rem 0 0; font-size: 0.78rem;
        }}
        .vibe-badge {{
            display: inline-block; background: {theme["upload_bg"]}; color: {theme["muted"]};
            border-radius: 999px; padding: 0.12rem 0.6rem; font-size: 0.74rem; margin-top: 0.35rem;
        }}
        .status-pill {{
            display: inline-block; background: {theme["success_bg"]}; color: {theme["success_text"]};
            border-radius: 999px; padding: 0.2rem 0.7rem; font-size: 0.78rem; font-weight: 500;
        }}
        .status-pill.pending {{ background: {theme["warn_bg"]}; color: {theme["warn_text"]}; }}
        .citation-excerpt {{
            background: {theme["cite_bg"]}; border-left: 3px solid {theme["chip_text"]};
            padding: 0.55rem 0.75rem; border-radius: 8px; font-size: 0.84rem;
            color: {theme["text"]}; margin-bottom: 0.5rem;
        }}
        div[data-testid="stChatInput"] {{ border-top: 1px solid {theme["border"]}; padding-top: 0.75rem; }}
        div[data-testid="stFileUploader"] section {{
            background: {theme["upload_bg"]}; border: 1px dashed {theme["border"]}; border-radius: 12px;
        }}
    </style>
    """


st.set_page_config(
    page_title="Academic Notebook",
    page_icon=ICON_NOTEBOOK,
    layout="wide",
    initial_sidebar_state="collapsed",
)


def init_session_state():
    defaults = {
        "messages": [],
        "indexed": index_exists(),
        "theme": "light",
        "persona_key": "default",
        "custom_persona": "",
        "enabled_sources": set(),
        "study_packs": {},
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def list_source_pdfs() -> list[Path]:
    docs_path = Path(DOCS_DIR)
    if not docs_path.exists():
        return []
    return sorted(docs_path.rglob("*.pdf"))


def pdf_unit_code(pdf_path: Path) -> str:
    for part in reversed(pdf_path.parts):
        unit = extract_unit_code(part)
        if unit:
            return unit
    unit = extract_unit_code(pdf_path.name)
    return unit or "Other sources"


def group_pdfs_by_unit(pdfs: list[Path]) -> dict[str, list[Path]]:
    grouped: dict[str, list[Path]] = defaultdict(list)
    for pdf in pdfs:
        grouped[pdf_unit_code(pdf)].append(pdf)
    return dict(sorted(grouped.items(), key=lambda item: item[0]))


def format_file_size(path: Path) -> str:
    size_kb = path.stat().st_size / 1024
    if size_kb >= 1024:
        return f"{size_kb / 1024:.1f} MB"
    return f"{size_kb:.0f} KB"


def save_uploads(uploaded_files) -> int:
    docs_path = Path(DOCS_DIR)
    docs_path.mkdir(parents=True, exist_ok=True)
    saved = 0
    for uploaded in uploaded_files:
        (docs_path / uploaded.name).write_bytes(uploaded.getbuffer())
        saved += 1
    return saved


def sync_enabled_sources(pdfs: list[Path]) -> None:
    all_names = {pdf.name for pdf in pdfs}
    previous_all = st.session_state.get("_known_source_names")

    if previous_all is None:
        st.session_state.enabled_sources = all_names.copy()
    else:
        st.session_state.enabled_sources &= all_names
        new_files = all_names - previous_all
        st.session_state.enabled_sources |= new_files

    st.session_state._known_source_names = all_names


def get_enabled_filenames() -> list[str]:
    return sorted(st.session_state.enabled_sources)


def persona_label(persona_key: str) -> str:
    icon = VIBE_ICONS.get(persona_key, ICON_GRAD)
    for persona in PERSONAS:
        if persona.key == persona_key:
            return f"{icon} {persona.label}"
    return f"{icon} Default"


def render_theme_css():
    st.markdown(build_theme_css(st.session_state.theme), unsafe_allow_html=True)


def render_header():
    left, mid, right = st.columns([2.2, 2.2, 0.8])
    with left:
        st.markdown('<p class="notebook-title">Academic Notebook</p>', unsafe_allow_html=True)
        st.markdown(
            '<p class="notebook-subtitle">Your local lecture companion - grounded answers from your PDFs.</p>',
            unsafe_allow_html=True,
        )
    with mid:
        persona_options = {persona.key: persona for persona in PERSONAS}
        selected_key = st.selectbox(
            "Explanation vibe",
            options=list(persona_options.keys()),
            index=list(persona_options.keys()).index(st.session_state.persona_key),
            format_func=lambda key: persona_label(key),
            help="Semester-specific teaching modes for how answers are delivered.",
        )
        st.session_state.persona_key = selected_key
        st.caption(persona_options[selected_key].description)
        if selected_key == "custom":
            st.session_state.custom_persona = st.text_area(
                "Custom teaching style",
                value=st.session_state.custom_persona,
                max_chars=MAX_CUSTOM_PERSONA_LENGTH,
                placeholder="e.g. Explain using football analogies and keep it under 5 bullet points.",
                label_visibility="collapsed",
            )
    with right:
        theme_label = "Dark" if st.session_state.theme == "light" else "Light"
        theme_icon = ICON_MOON if st.session_state.theme == "light" else ICON_SUN
        if st.button(f"{theme_icon} {theme_label}", use_container_width=True):
            st.session_state.theme = "dark" if st.session_state.theme == "light" else "light"
            st.rerun()


def render_source_chips(sources: list[str]) -> None:
    if not sources:
        return
    chips = "".join(f'<span class="source-chip">{source}</span>' for source in sources)
    st.markdown(chips, unsafe_allow_html=True)


def render_vibe_badge(label: str) -> None:
    st.markdown(f'<span class="vibe-badge">Answered in {label} mode</span>', unsafe_allow_html=True)


def render_citations(citations: list[dict]) -> None:
    if not citations:
        return

    st.markdown("**Sources & page citations**")
    for citation in citations:
        label = f"{citation['filename']}{SEP}p. {citation['page']}"
        with st.expander(label):
            st.markdown(
                f'<div class="citation-excerpt">"{citation["excerpt"]}"</div>',
                unsafe_allow_html=True,
            )
            pdf_path = Path(citation["path"]) if citation.get("path") else None
            if pdf_path and pdf_path.exists():
                st.caption(f"Page {citation['page']} in source PDF")
                st.pdf(str(pdf_path), height=420)
            else:
                st.caption("PDF preview unavailable for this source.")


def render_pdf_list_with_toggles(pdfs: list[Path]) -> None:
    grouped = group_pdfs_by_unit(pdfs)
    select_col1, select_col2 = st.columns(2)
    with select_col1:
        if st.button("Select all", use_container_width=True):
            st.session_state.enabled_sources = {pdf.name for pdf in pdfs}
            st.rerun()
    with select_col2:
        if st.button("Clear all", use_container_width=True):
            st.session_state.enabled_sources = set()
            st.rerun()

    enabled_count = len(st.session_state.enabled_sources & {pdf.name for pdf in pdfs})
    st.caption(f"{enabled_count} of {len(pdfs)} sources active for chat")

    for unit_code, files in grouped.items():
        count_label = "source" if len(files) == 1 else "sources"
        with st.expander(
            f"{unit_code}{SEP}{len(files)} {count_label}",
            expanded=len(grouped) <= 3,
        ):
            for pdf in files:
                row1, row2 = st.columns([0.12, 0.88])
                with row1:
                    checked = st.checkbox(
                        "enabled",
                        value=pdf.name in st.session_state.enabled_sources,
                        key=f"toggle_{pdf.name}",
                        label_visibility="collapsed",
                    )
                    if checked:
                        st.session_state.enabled_sources.add(pdf.name)
                    else:
                        st.session_state.enabled_sources.discard(pdf.name)
                with row2:
                    st.markdown(f"**{ICON_PDF} {pdf.name}**")
                    st.caption(format_file_size(pdf))


def render_source_panel():
    pdfs = list_source_pdfs()
    sync_enabled_sources(pdfs)

    st.markdown('<div class="source-panel">', unsafe_allow_html=True)
    st.markdown(f'<p class="panel-header">Sources{SEP}{len(pdfs)}</p>', unsafe_allow_html=True)

    st.markdown('<p class="upload-zone-label">Add sources to your notebook</p>', unsafe_allow_html=True)
    uploaded = st.file_uploader(
        "Upload lecture PDFs",
        type="pdf",
        accept_multiple_files=True,
        label_visibility="collapsed",
    )

    if uploaded:
        st.caption(f"{len(uploaded)} file(s) ready to save")
        if st.button("Save uploads", use_container_width=True, type="primary"):
            count = save_uploads(uploaded)
            st.session_state.indexed = False
            st.success(f"Saved {count} file(s). Rebuild your notebook to index them.")
            st.rerun()

    st.divider()

    if pdfs:
        st.caption("Toggle which PDFs the AI can use when answering.")
        render_pdf_list_with_toggles(pdfs)
    else:
        st.info("No sources yet. Upload PDF lecture notes to get started.")

    st.divider()

    status = f"Indexed {CHECK}" if st.session_state.indexed else "Not indexed"
    status_class = "status-pill" if st.session_state.indexed else "status-pill pending"
    st.markdown(f'<span class="{status_class}">{status}</span>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        build = st.button(
            "Build index",
            use_container_width=True,
            disabled=not pdfs or st.session_state.indexed,
            type="primary",
        )
    with col2:
        rebuild = st.button("Rebuild", use_container_width=True, disabled=not pdfs)

    if build or rebuild:
        with st.spinner(f"Indexing {len(pdfs)} source(s)..."):
            ingest(reindex=rebuild)
        st.session_state.indexed = True
        st.success("Notebook ready.")
        st.rerun()

    if st.button("Clear chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)


def render_chat_tab():
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message.get("persona_label"):
                render_vibe_badge(message["persona_label"])
            if message.get("sources"):
                render_source_chips(message["sources"])
            if message.get("citations"):
                render_citations(message["citations"])

    if not st.session_state.indexed:
        st.chat_input("Build your notebook first...", disabled=True)
        return

    enabled = get_enabled_filenames()
    if not enabled:
        st.warning("No sources selected. Enable at least one PDF in the left panel.")
        st.chat_input("Enable sources to ask questions...", disabled=True)
        return

    if prompt := st.chat_input("Ask your notebooks..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            try:
                history = st.session_state.messages[:-1]
                token_stream, sources, citations, persona_label_text = stream_query(
                    prompt,
                    history,
                    persona_key=st.session_state.persona_key,
                    custom_persona=st.session_state.custom_persona,
                    enabled_filenames=enabled,
                )
                answer = st.write_stream(token_stream)
                render_vibe_badge(persona_label_text)
                render_source_chips(sources)
                render_citations(citations)
            except Exception as exc:
                st.error(f"Something went wrong: {exc}")
                return

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": answer,
                "sources": sources,
                "citations": citations,
                "persona_label": persona_label_text,
            }
        )


def render_study_pack_tab():
    pdfs = list_source_pdfs()
    units = sorted({pdf_unit_code(pdf) for pdf in pdfs})

    if not st.session_state.indexed:
        st.info("Build your notebook index before generating study packs.")
        return

    if not units:
        st.info("Add PDFs to generate study packs.")
        return

    st.markdown(f"### {ICON_PACK} Study pack generator")
    st.caption("Auto-build a revision pack: summary, glossary, practice questions, and checklist.")

    unit_code = st.selectbox("Choose a unit", options=units)
    generate = st.button(f"Generate pack for {unit_code}", type="primary")

    if generate:
        with st.spinner(f"Building study pack for {unit_code}..."):
            try:
                token_stream, sources = stream_study_pack(unit_code)
                pack_content = st.write_stream(token_stream)
                st.session_state.study_packs[unit_code] = {
                    "content": pack_content,
                    "sources": sources,
                }
            except Exception as exc:
                st.error(str(exc))
                return

    if unit_code in st.session_state.study_packs:
        pack = st.session_state.study_packs[unit_code]
        st.divider()
        st.markdown(pack["content"])
        if pack.get("sources"):
            render_source_chips(pack["sources"])
        st.download_button(
            "Download as Markdown",
            data=pack["content"],
            file_name=f"{unit_code.replace(' ', '_')}_study_pack.md",
            mime="text/markdown",
            use_container_width=True,
        )


def render_chat_panel():
    st.markdown('<div class="chat-panel">', unsafe_allow_html=True)
    chat_tab, pack_tab = st.tabs([f"Chat", f"{ICON_PACK} Study packs"])

    with chat_tab:
        render_chat_tab()
    with pack_tab:
        render_study_pack_tab()

    st.markdown("</div>", unsafe_allow_html=True)


def main():
    init_session_state()
    render_theme_css()

    if not has_openai_api_key():
        st.error("Add your `OPENAI_API_KEY` to a `.env` file in the project root.")
        st.stop()

    render_header()

    left, right = st.columns([1, 2.2], gap="large")
    with left:
        render_source_panel()
    with right:
        render_chat_panel()


if __name__ == "__main__":
    main()
