# Multi-Agent AI Framework for Intelligent Legal Case Analysis

This repository contains the working prototype for **Module C (Intelligent Legal RAG)** and **Module D (Legal Research Agent)**.

## Project layout

- `prototype/` — runnable Streamlit application and Python modules.
- `.gitignore` — excludes local virtual environments, environment secrets and generated ChromaDB data.

## Run the prototype on Windows

Open PowerShell in the repository root:

```powershell
cd prototype
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
ollama pull qwen3.5:2b
streamlit run app.py
```

Ollama must be installed and running locally. The example environment is configured for `qwen3.5:2b` with a 4096-token context. Change `OLLAMA_MODEL` and `OLLAMA_NUM_CTX` in `.env` if you use a different model or context size.

## Modules

### Module C — Intelligent Legal RAG
- PDF and DOCX text extraction
- Text chunking and Sentence Transformer embeddings
- Persistent ChromaDB storage
- Semantic retrieval and document-grounded question answering

### Module D — Legal Research Agent
- Search across selected public legal-source domains
- Retrieve and extract accessible web pages
- Generate a source-grounded research brief using the local Ollama model

## Important limitations

This is an educational prototype, not a legal advice system. Web retrieval is best-effort and depends on public-site availability and access restrictions. Verify every legal proposition, citation, statute version and judgment against the original authoritative source. The system does not guarantee exhaustive research or verified case-law citations.
