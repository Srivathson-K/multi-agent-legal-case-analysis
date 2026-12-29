"""Module C: document ingestion, embedding, storage and retrieval."""
import os
import re
import uuid
from pathlib import Path

import chromadb
import fitz
from docx import Document
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

load_dotenv()

CHROMA_PATH = os.getenv("CHROMA_PATH", "./data/chroma")
EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"
)
COLLECTION_NAME = "legal_case_documents"


def extract_text(filename: str, content: bytes) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix == ".pdf":
        pages = []
        with fitz.open(stream=content, filetype="pdf") as pdf:
            for page in pdf:
                pages.append(page.get_text("text"))
        text = "\n".join(pages)
    elif suffix == ".docx":
        import io
        doc = Document(io.BytesIO(content))
        text = "\n".join(p.text for p in doc.paragraphs)
        for table in doc.tables:
            for row in table.rows:
                text += "\n" + " | ".join(cell.text for cell in row.cells)
    else:
        raise ValueError("Only PDF and DOCX files are supported.")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    if not text.strip():
        raise ValueError(
            "No selectable text was found. Scanned PDFs need OCR before indexing."
        )
    return text.strip()


def chunk_text(text: str, chunk_size: int = 900, overlap: int = 150) -> list[str]:
    """Split text into overlapping character windows, preferring word boundaries."""
    if chunk_size <= overlap:
        raise ValueError("chunk_size must be greater than overlap")
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        if end < len(text):
            boundary = text.rfind(" ", start + chunk_size // 2, end)
            if boundary > start:
                end = boundary
        part = text[start:end].strip()
        if part:
            chunks.append(part)
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
    return chunks


class LegalRAG:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=CHROMA_PATH)
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )
        self._model = None

    @property
    def model(self):
        if self._model is None:
            self._model = SentenceTransformer(EMBEDDING_MODEL)
        return self._model

    def ingest(self, filename: str, content: bytes) -> int:
        text = extract_text(filename, content)
        chunks = chunk_text(text)
        embeddings = self.model.encode(chunks, normalize_embeddings=True).tolist()
        document_id = str(uuid.uuid4())
        ids = [f"{document_id}-{i}" for i in range(len(chunks))]
        self.collection.add(
            ids=ids,
            documents=chunks,
            embeddings=embeddings,
            metadatas=[
                {"source": filename, "document_id": document_id, "chunk": i}
                for i in range(len(chunks))
            ],
        )
        return len(chunks)

    def list_sources(self) -> list[str]:
        """Return distinct uploaded filenames currently stored in the collection."""
        records = self.collection.get(include=["metadatas"])
        return sorted({
            metadata.get("source", "Unknown")
            for metadata in (records.get("metadatas") or [])
            if metadata
        })

    def delete_source(self, filename: str) -> int:
        """Delete all indexed chunks associated with an uploaded filename."""
        records = self.collection.get(
            where={"source": filename},
            include=["metadatas"],
        )
        ids = records.get("ids") or []
        if ids:
            self.collection.delete(ids=ids)
        return len(ids)

    def retrieve(self, question: str, top_k: int = 5) -> list[dict]:
        if self.collection.count() == 0:
            return []
        query_embedding = self.model.encode(
            [question], normalize_embeddings=True
        ).tolist()
        result = self.collection.query(
            query_embeddings=query_embedding,
            n_results=min(top_k, self.collection.count()),
            include=["documents", "metadatas", "distances"],
        )
        matches = []
        for doc, metadata, distance in zip(
            result["documents"][0],
            result["metadatas"][0],
            result["distances"][0],
        ):
            matches.append({
                "text": doc,
                "source": metadata.get("source", "Unknown"),
                "chunk": metadata.get("chunk", "?"),
                "distance": float(distance),
            })
        return matches

    def answer(self, question: str, top_k: int = 5) -> tuple[str, list[dict]]:
        from .llm import generate

        matches = self.retrieve(question, top_k=top_k)
        if not matches:
            return "No documents have been indexed yet. Upload a PDF or DOCX first.", []
        context = "\n\n".join(
            f"[Source: {m['source']}, chunk {m['chunk']}]\n{m['text']}"
            for m in matches
        )
        prompt = f"""You are analysing a legal case file. Answer the user's question using ONLY the supplied document excerpts.

CORE EVIDENCE RULES:
- Treat statements in pleadings, affidavits, emails, or exhibit descriptions as allegations or recorded contents, not judicial findings.
- Distinguish party allegations, what a document is described as showing, and what is independently verified. Never imply a copy or unverified item has been authenticated.
- Do not invent facts, missing documents, legal rules, calculations, or conclusions. If excerpts are insufficient, say what is missing.
- Cite each material factual point with [Source: filename, chunk number].
- If excerpts conflict or are incomplete, flag the limitation rather than silently resolving it.

NUMERICAL / MONEY RULES:
- Keep separate: amounts allegedly paid, amounts sought as refund, interest, damages, costs, contract price, and amounts claimed by the opposing party.
- Never add interest, damages, or costs to a payment amount unless the question explicitly asks for total monetary relief and the document provides enough information to calculate it.
- For arithmetic, show the source amounts and calculation. Do not infer a payment merely from a requested refund.
- If asked for total payment made or paid, report only amounts expressly stated as paid and add them once. Report separately claimed interest or damages separately.

EVIDENCE-GAP RULES:
- Identify only gaps supported by the excerpts. Distinguish an item not supplied from an item supplied only as a copy, and from an item whose authenticity is expressly unverified.
- Do not call an exhibit unclear or missing if the excerpts give its description and status. State the precise recorded limitation.
- Absence from retrieved excerpts is not proof that a document does not exist.

Answer concisely and structurally. Where useful, use headings such as Direct document content, Calculation, and Limitations. If a number is requested, state its category and currency clearly.

DOCUMENT EXCERPTS:
{context}

QUESTION:
{question}

Return a source-grounded answer and do not treat disputed allegations as established facts."""
        answer = generate(
            prompt,
            system="You are a careful legal-document analysis assistant. You are not a lawyer.",
        )
        return answer, matches

    def count(self) -> int:
        return self.collection.count()
