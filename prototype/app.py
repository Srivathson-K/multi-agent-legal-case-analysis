"""Streamlit interface for the Module C + D working prototype."""
import html
import streamlit as st

from legal_assistant.rag import LegalRAG
from legal_assistant.research import LEGAL_DOMAINS, conduct_research

st.set_page_config(page_title="LexIntel | Legal Case Intelligence", page_icon="⚖️", layout="wide")

@st.cache_resource
def get_rag():
    return LegalRAG()

rag = get_rag()

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');
:root { --navy:#101c2c; --navy2:#1b3048; --gold:#c6a15b; --gold2:#e2c98f; --paper:#f6f3ec; --ink:#1d2938; --muted:#687486; --line:#e4ded2; }
.stApp { background:radial-gradient(circle at 88% 0%,rgba(198,161,91,.10),transparent 26rem),linear-gradient(180deg,#faf8f2,#f1eee6); color:var(--ink); font-family:'DM Sans',sans-serif; }
[data-testid="stHeader"] { background:rgba(250,248,242,.92); }
[data-testid="stSidebar"] { background:linear-gradient(180deg,#101c2c,#1b3048); border-right:1px solid rgba(198,161,91,.3); }
[data-testid="stSidebar"] * { color:#f4f0e7 !important; }
[data-testid="stSidebar"] [data-testid="stMetricValue"] { color:var(--gold2) !important; }
.block-container { max-width:1440px; padding-top:2rem; padding-bottom:3rem; }
h1,h2,h3 { color:var(--navy) !important; font-family:'Playfair Display',Georgia,serif !important; }
p,label,.stMarkdown { color:var(--ink); }
.hero { position:relative; overflow:hidden; padding:2.25rem 2.5rem; border-radius:20px; background:linear-gradient(118deg,#101c2c,#1b3048 72%,#263b51); border:1px solid rgba(198,161,91,.45); box-shadow:0 18px 42px rgba(16,28,44,.16); margin:.4rem 0 1.25rem; }
.hero:after { content:"§"; position:absolute; right:4%; top:-52px; font:260px Georgia,serif; color:rgba(226,201,143,.08); pointer-events:none; }
.hero-kicker { color:var(--gold2); text-transform:uppercase; letter-spacing:.19em; font-size:.72rem; font-weight:700; margin-bottom:.8rem; }
.hero-title { color:#fffaf0 !important; font:700 clamp(2rem,4vw,3.2rem)/1.12 'Playfair Display',Georgia,serif; margin:0 0 .7rem; }
.hero-subtitle { color:#d4dce5 !important; font-size:1rem; max-width:760px; }
.hero-rule { width:76px; height:3px; background:var(--gold); margin:1.25rem 0 0; }
.section-label { color:#98743a; text-transform:uppercase; letter-spacing:.14em; font-size:.72rem; font-weight:700; margin:.2rem 0 .35rem; }
.panel-note { background:#fffdf8; border:1px solid var(--line); border-left:4px solid var(--gold); padding:.9rem 1.1rem; border-radius:9px; color:#4b596b; margin:.5rem 0 1.2rem; }
div[data-testid="stMetric"] { background:#fffdf8; border:1px solid var(--line); border-radius:13px; padding:.85rem 1rem; box-shadow:0 5px 16px rgba(16,28,44,.04); }
div[data-testid="stMetricLabel"] { color:var(--muted) !important; }
div[data-testid="stMetricValue"] { color:var(--navy) !important; }
.stTabs [data-baseweb="tab-list"] { gap:.5rem; border-bottom:1px solid var(--line); }
.stTabs [data-baseweb="tab"] {
    background:#e8e1d4 !important;
    border:1px solid #c9bdab !important;
    border-bottom:none !important;
    border-radius:10px 10px 0 0;
    padding:.7rem 1.1rem;
    color:#26364a !important;
    font-weight:700 !important;
}
.stTabs [data-baseweb="tab"] p,
.stTabs [data-baseweb="tab"] div,
.stTabs [data-baseweb="tab"] span { color:#26364a !important; }
.stTabs [data-baseweb="tab"][aria-selected="true"] {
    background:#17304b !important;
    color:#ffffff !important;
    border-color:#c6a15b !important;
    box-shadow:inset 0 3px 0 #c6a15b;
}
.stTabs [data-baseweb="tab"][aria-selected="true"] p,
.stTabs [data-baseweb="tab"][aria-selected="true"] div,
.stTabs [data-baseweb="tab"][aria-selected="true"] span {
    color:#ffffff !important;
}
/* All Streamlit action buttons: readable at rest, not only on hover. */
.stButton > button,
.stButton > button[kind],
.stButton > button:disabled,
.stButton > button[disabled] {
    background: #17304b !important;
    background-color: #17304b !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    border: 1px solid #17304b !important;
    border-radius: 9px !important;
    font-weight: 700 !important;
    opacity: 1 !important;
    filter: none !important;
    box-shadow: none !important;
}
.stButton > button p,
.stButton > button span,
.stButton > button div {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    opacity: 1 !important;
}
.stButton > button:hover:not(:disabled) {
    background: #b38b45 !important;
    background-color: #b38b45 !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    border-color: #b38b45 !important;
}
.stButton > button:disabled,
.stButton > button[disabled] {
    cursor: not-allowed !important;
    opacity: .78 !important;
}
/* High-contrast success notices for indexing and document removal. */
.success-note {
    display: block;
    width: 100%;
    box-sizing: border-box;
    padding: .9rem 1.05rem;
    margin: .55rem 0;
    border: 1px solid #9bc9a8;
    border-left: 5px solid #27834b;
    border-radius: 10px;
    background: #e8f5eb;
    color: #174b2b !important;
    font-weight: 600;
    line-height: 1.55;
}
.success-note strong, .success-note span {
    color: #174b2b !important;
}
[data-testid="stFileUploader"] section { background:#fffdf8; border:1px dashed #c8b994; border-radius:12px; }
/* File uploader: force contrast on Streamlit's native Browse/Upload control. */
div[data-testid="stFileUploader"] button,
div[data-testid="stFileUploader"] button[kind],
div[data-testid="stFileUploader"] button[data-testid],
div[data-testid="stFileUploaderDropzone"] button,
div[data-testid="stFileUploaderDropzone"] button[kind],
div[data-testid="stFileUploaderDropzone"] button[data-testid] {
    background: #17304b !important;
    background-color: #17304b !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    border: 1px solid #17304b !important;
    opacity: 1 !important;
    filter: none !important;
}
div[data-testid="stFileUploader"] button span,
div[data-testid="stFileUploader"] button p,
div[data-testid="stFileUploader"] button svg,
div[data-testid="stFileUploaderDropzone"] button span,
div[data-testid="stFileUploaderDropzone"] button p,
div[data-testid="stFileUploaderDropzone"] button svg {
    color: #ffffff !important;
    fill: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    opacity: 1 !important;
}
div[data-testid="stFileUploader"] button:hover,
div[data-testid="stFileUploaderDropzone"] button:hover {
    background: #244766 !important;
    background-color: #244766 !important;
    border-color: #c6a15b !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
}
[data-testid="stTextArea"] textarea { background:#fffdf8; border:1px solid #d9d1c3; border-radius:9px; color:var(--ink); }
[data-testid="stExpander"] { background:#fffdf8; border:1px solid var(--line); border-radius:10px; }
hr { border-color:var(--line); }
.footer { text-align:center; color:#7b8490; font-size:.78rem; padding:1.5rem 0 .4rem; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <div class="hero-kicker">Legal technology · AI-assisted analysis</div>
  <div class="hero-title">Legal Case Intelligence</div>
  <div class="hero-subtitle">A multi-agent workspace for examining legal documents and researching legal questions through evidence-led AI workflows.</div>
  <div class="hero-rule"></div>
</div>
""", unsafe_allow_html=True)

st.markdown(
    '<div class="panel-note"><strong>Research-use notice:</strong> This educational prototype is not legal advice. '
    'Verify every proposition, citation, statute version and judgment against the original authoritative source.</div>',
    unsafe_allow_html=True,
)

tab_rag, tab_research = st.tabs(["⚖️  DOCUMENT ANALYSIS  ·  MODULE C", "⌕  LEGAL RESEARCH  ·  MODULE D"])

with tab_rag:
    st.markdown('<div class="section-label">Module C · Document intelligence</div>', unsafe_allow_html=True)
    st.header("Build a searchable legal knowledge base")
    st.caption("Upload judgments, statutes or agreements, index their contents, then ask questions grounded in the uploaded material.")
    uploads = st.file_uploader("Select legal documents (PDF or DOCX)", type=["pdf", "docx"], accept_multiple_files=True, key="legal_uploads")

    col_action, col_metric = st.columns([1, 2])
    with col_action:
        if st.button("Index documents", type="primary", disabled=not uploads, use_container_width=True):
            progress = st.progress(0)
            total = 0
            for i, file in enumerate(uploads):
                try:
                    count = rag.ingest(file.name, file.getvalue())
                    total += count
                    st.markdown(
                        f'<div class="success-note">{html.escape(file.name)}: indexed {count:,} text chunks.</div>',
                        unsafe_allow_html=True,
                    )
                except Exception as exc:
                    st.error(f"{file.name}: {exc}")
                progress.progress((i + 1) / len(uploads))
            st.markdown(
                f'<div class="success-note">Indexing complete. Added {total:,} chunks.</div>',
                unsafe_allow_html=True,
            )
    with col_metric:
        st.metric("Knowledge base · stored passages", f"{rag.count():,}")

    with st.expander("Manage indexed documents · remove a paper"):
        stored_sources = rag.list_sources()
        if not stored_sources:
            st.caption("No documents are currently indexed.")
        else:
            selected_source = st.selectbox(
                "Choose an indexed document to remove",
                stored_sources,
                key="delete_rag_source",
            )
            st.warning(
                "This permanently removes every indexed passage for the selected filename "
                "from the local ChromaDB collection. It does not delete the original PDF/DOCX "
                "from your computer."
            )
            confirm_delete = st.checkbox(
                "I understand that this removes the selected document from the RAG knowledge base.",
                key="confirm_delete_rag_source",
            )
            if st.button(
                "Remove selected document",
                type="secondary",
                disabled=not confirm_delete,
                key="remove_rag_source",
            ):
                removed = rag.delete_source(selected_source)
                st.markdown(
                    f'<div class="success-note">Removed {removed:,} indexed passages for {html.escape(selected_source)}.</div>',
                    unsafe_allow_html=True,
                )
                st.rerun()

    st.divider()
    st.markdown('<div class="section-label">Ask the record</div>', unsafe_allow_html=True)
    st.subheader("Question the uploaded documents")
    question = st.text_area("Your legal question", placeholder="Example: What issue did the Court consider, what rule did it establish, and which passages support that conclusion?", key="rag_question", height=115)
    top_k = st.slider("Evidence passages to retrieve", 1, 10, 5)
    if st.button("Analyse documents", type="primary"):
        if not question.strip():
            st.warning("Enter a question first.")
        else:
            with st.spinner("Searching the legal knowledge base and consulting the local language model..."):
                try:
                    answer, matches = rag.answer(question.strip(), top_k=top_k)
                    st.markdown("### Analysis")
                    st.write(answer)
                    if matches:
                        with st.expander(f"Review retrieved evidence · {len(matches)} passages"):
                            for item in matches:
                                st.markdown(f"**{item['source']} — passage {item['chunk']}** (distance: {item['distance']:.3f})")
                                st.write(item["text"])
                except Exception as exc:
                    st.error(str(exc))

with tab_research:
    st.markdown('<div class="section-label">Module D · External legal research</div>', unsafe_allow_html=True)
    st.header("Research across public legal sources")
    st.caption("Discover relevant pages, extract accessible legal material and synthesize a research brief with source links.")
    research_query = st.text_area("Research question", placeholder="Example: How have Indian courts interpreted the scope of Article 21? Identify relevant judgments and principles.", key="research_question", height=115)
    selected_domains = st.multiselect(
        "Limit research to these source domains",
        LEGAL_DOMAINS,
        default=["indiankanoon.org", "sci.gov.in", "indiacode.nic.in", "legislative.gov.in"],
    )
    max_results = st.slider("Maximum pages to retrieve", 2, 10, 6)
    if st.button("Conduct legal research", type="primary"):
        if not research_query.strip():
            st.warning("Enter a research question first.")
        elif not selected_domains:
            st.warning("Select at least one source domain.")
        else:
            with st.spinner("Discovering sources, extracting page content and preparing the research brief..."):
                try:
                    result = conduct_research(research_query.strip(), selected_domains, max_results=max_results)
                    st.markdown("### Research brief")
                    st.write(result["answer"])
                    st.markdown("### Sources reviewed")
                    for i, source in enumerate(result["sources"], 1):
                        st.markdown(f"**[{i}] [{source['title']}]({source['url']})**")
                        if source.get("snippet"):
                            st.caption(source["snippet"])
                        if source.get("error"):
                            st.warning(f"Could not retrieve page: {source['error']}")
                        elif source.get("text"):
                            with st.expander("Review extracted page text"):
                                st.write(source["text"][:5000])
                except Exception as exc:
                    st.error(str(exc))

with st.sidebar:
    st.markdown("## ⚖️ LexIntel")
    st.caption("LEGAL CASE INTELLIGENCE")
    st.divider()
    st.markdown("### Workspace status")
    st.markdown("**Module C · Document RAG**")
    st.caption("PDF/DOCX ingestion · embeddings · ChromaDB retrieval")
    st.markdown("**Module D · Legal Research**")
    st.caption("Curated sources · page extraction · LLM synthesis")
    st.divider()
    st.markdown("### Local AI engine")
    st.markdown("llama3.1:8b · Ollama")
    st.caption("The local Ollama service must be running.")
    st.divider()
    st.caption("Prototype build · Educational and research use")

st.markdown('<div class="footer">LEXINTEL · Evidence-led legal research · Always verify against authoritative sources</div>', unsafe_allow_html=True)
