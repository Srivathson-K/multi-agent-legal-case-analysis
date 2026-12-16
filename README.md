# Multi-Agent AI Framework for Intelligent Legal Case Analysis

A local prototype focused on two components:

- **Module C — Intelligent Legal RAG:** upload PDF/DOCX case materials, chunk and embed the text, store it in ChromaDB, retrieve relevant passages, and answer questions using a local Ollama model.
- **Module D — Legal Research Agent:** search a curated set of public legal sources, retrieve relevant pages, and synthesize a sourced research brief using Ollama.

## Requirements

- Python 3.10+
- [Ollama](https://ollama.com/) installed and running
- A model pulled locally, for example: `ollama pull llama3.1:8b`

## Run locally

```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
streamlit run app.py
```

Set `OLLAMA_MODEL` in `.env` to a model available on your machine.

## Prototype workflow

1. Open **Document RAG**, upload one or more PDF/DOCX documents, and index them.
2. Ask a question about the indexed documents. Answers are grounded in retrieved excerpts.
3. Open **Legal Research**, enter a research question, and choose the source domains to search.
4. Review the returned source URLs and synthesized research brief.

## Important limitations

This is an educational prototype, not a legal advice system. Web retrieval is best-effort and depends on public-site availability and robots/access restrictions. The model can make mistakes; verify every legal proposition, citation, statute version, and judgment against the original authoritative source. It does not guarantee exhaustive legal research or verified case-law citations.
