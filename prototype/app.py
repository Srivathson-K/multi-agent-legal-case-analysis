"""Streamlit interface for the Module C + D working prototype."""
import streamlit as st

from legal_assistant.rag import LegalRAG
from legal_assistant.research import LEGAL_DOMAINS, conduct_research

st.set_page_config(page_title="Legal Case Intelligence", page_icon="⚖️", layout="wide")

@st.cache_resource
def get_rag():
    return LegalRAG()

rag = get_rag()

st.title("⚖️ Multi-Agent AI Framework for Intelligent Legal Case Analysis")
st.caption("Working prototype — Module C: Legal RAG | Module D: Legal Research Agent")
st.info(
    "Educational prototype only. Verify every legal statement, statute version and "
    "judgment against the original authoritative source. This is not legal advice."
)

tab_rag, tab_research = st.tabs(["📄 Module C — Document RAG", "🌐 Module D — Legal Research"])

with tab_rag:
    st.subheader("Upload and index legal documents")
    uploads = st.file_uploader(
        "Choose PDF or DOCX files",
        type=["pdf", "docx"],
        accept_multiple_files=True,
        key="legal_uploads",
    )
    if st.button("Index uploaded documents", disabled=not uploads):
        progress = st.progress(0)
        total = 0
        for i, file in enumerate(uploads):
            try:
                count = rag.ingest(file.name, file.getvalue())
                total += count
                st.success(f"{file.name}: indexed {count} text chunks.")
            except Exception as exc:
                st.error(f"{file.name}: {exc}")
            progress.progress((i + 1) / len(uploads))
        st.success(f"Indexing finished. Added {total} chunks.")
    st.metric("Chunks currently stored", rag.count())
    st.divider()
    st.subheader("Ask questions about uploaded documents")
    question = st.text_area(
        "Enter a question",
        placeholder="Summarise the parties' obligations and identify the relevant clause...",
        key="rag_question",
    )
    top_k = st.slider("Number of relevant passages", 1, 10, 5)
    if st.button("Analyse uploaded documents", type="primary"):
        if not question.strip():
            st.warning("Enter a question first.")
        else:
            with st.spinner("Retrieving passages and asking the local LLM..."):
                try:
                    answer, matches = rag.answer(question.strip(), top_k=top_k)
                    st.markdown("### Answer")
                    st.write(answer)
                    if matches:
                        with st.expander("View retrieved evidence"):
                            for item in matches:
                                st.markdown(
                                    f"**{item['source']} — chunk {item['chunk']}** "
                                    f"(distance: {item['distance']:.3f})"
                                )
                                st.write(item["text"])
                except Exception as exc:
                    st.error(str(exc))

with tab_research:
    st.subheader("Research a legal question using public sources")
    research_query = st.text_area(
        "Legal research question",
        placeholder="What principles have Indian courts discussed for determining ...?",
        key="research_question",
    )
    selected_domains = st.multiselect(
        "Search only these source domains",
        LEGAL_DOMAINS,
        default=["indiankanoon.org", "sci.gov.in", "indiacode.nic.in", "legislative.gov.in"],
    )
    max_results = st.slider("Maximum pages to retrieve", 2, 10, 6)
    if st.button("Run legal research", type="primary"):
        if not research_query.strip():
            st.warning("Enter a research question first.")
        elif not selected_domains:
            st.warning("Select at least one source domain.")
        else:
            with st.spinner("Discovering sources, retrieving pages and synthesizing findings..."):
                try:
                    result = conduct_research(
                        research_query.strip(), selected_domains, max_results=max_results
                    )
                    st.markdown("### Research brief")
                    st.write(result["answer"])
                    st.markdown("### Retrieved sources")
                    for i, source in enumerate(result["sources"], 1):
                        st.markdown(f"**[{i}] [{source['title']}]({source['url']})**")
                        if source.get("snippet"):
                            st.caption(source["snippet"])
                        if source.get("error"):
                            st.warning(f"Could not retrieve page: {source['error']}")
                        elif source.get("text"):
                            with st.expander("View extracted page text"):
                                st.write(source["text"][:5000])
                except Exception as exc:
                    st.error(str(exc))

st.sidebar.header("Prototype status")
st.sidebar.write("Module C: PDF/DOCX ingestion, embeddings, ChromaDB retrieval.")
st.sidebar.write("Module D: curated-domain search, page extraction, LLM synthesis.")
st.sidebar.caption("First run downloads the embedding model. Ollama must be running locally.")
