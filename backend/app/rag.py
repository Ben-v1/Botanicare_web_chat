from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import faiss
import numpy as np
from pypdf import PdfReader

from backend.app.config import Settings
from backend.app.gemini_client import GeminiClient


@dataclass
class Chunk:
    text: str
    file_name: str
    page: int
    chunk_id: str


class RAGService:
    def __init__(self, settings: Settings, gemini: GeminiClient):
        self.settings = settings
        self.gemini = gemini
        self.index_file = settings.vector_dir / "index.faiss"
        self.meta_file = settings.vector_dir / "metadata.json"

    def has_index(self) -> bool:
        return self.index_file.exists() and self.meta_file.exists()

    def count_chunks(self) -> int:
        if not self.meta_file.exists():
            return 0
        try:
            return len(json.loads(self.meta_file.read_text(encoding="utf-8")))
        except Exception:
            return 0

    def list_knowledge_pdfs(self) -> list[Path]:
        return sorted(self.settings.knowledge_dir.glob("*.pdf"))

    def ingest_knowledge_dir(self) -> dict[str, Any]:
        return self.ingest_pdf_paths(self.list_knowledge_pdfs())

    def ingest_pdf_paths(self, pdf_paths: list[Path]) -> dict[str, Any]:
        pdf_paths = [path for path in pdf_paths if path.exists() and path.suffix.lower() == ".pdf"]
        if not pdf_paths:
            raise ValueError(f"Nenhum PDF encontrado em {self.settings.knowledge_dir}.")

        chunks: list[Chunk] = []
        total_pages = 0

        for pdf_path in pdf_paths:
            extracted = self._extract_pdf(pdf_path)
            total_pages += len(extracted)
            for page_number, page_text in extracted:
                for idx, chunk_text in enumerate(self._chunk_text(page_text)):
                    chunks.append(
                        Chunk(
                            text=chunk_text,
                            file_name=pdf_path.name,
                            page=page_number,
                            chunk_id=f"{pdf_path.name}:p{page_number}:c{idx}",
                        )
                    )

        if not chunks:
            raise ValueError("Os PDFs foram encontrados, mas nenhum texto extraível foi identificado.")

        embeddings = self.gemini.embed_texts([chunk.text for chunk in chunks])
        vectors = np.array(embeddings, dtype="float32")
        vectors = self._normalize(vectors)

        index = faiss.IndexFlatIP(vectors.shape[1])
        index.add(vectors)

        self.settings.vector_dir.mkdir(parents=True, exist_ok=True)
        faiss.write_index(index, str(self.index_file))

        metadata = [chunk.__dict__ for chunk in chunks]
        self.meta_file.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")

        return {
            "files": [path.name for path in pdf_paths],
            "pages": total_pages,
            "chunks": len(chunks),
        }

    def search(self, query: str, top_k: int | None = None) -> list[dict[str, Any]]:
        if not self.has_index():
            return []

        index = faiss.read_index(str(self.index_file))
        metadata = json.loads(self.meta_file.read_text(encoding="utf-8"))

        query_vector = np.array([self.gemini.embed_query(query)], dtype="float32")
        query_vector = self._normalize(query_vector)

        k = min(top_k or self.settings.top_k, len(metadata))
        scores, ids = index.search(query_vector, k)

        results = []
        for score, idx in zip(scores[0], ids[0]):
            if idx < 0:
                continue
            item = metadata[int(idx)]
            results.append(
                {
                    "text": item["text"],
                    "file_name": item["file_name"],
                    "page": item["page"],
                    "chunk_id": item["chunk_id"],
                    "score": float(score),
                    "snippet": self._snippet(item["text"]),
                }
            )
        return results

    def reset_index(self) -> None:
        if self.index_file.exists():
            self.index_file.unlink()
        if self.meta_file.exists():
            self.meta_file.unlink()

    def _extract_pdf(self, pdf_path: Path) -> list[tuple[int, str]]:
        reader = PdfReader(str(pdf_path))
        pages: list[tuple[int, str]] = []
        for index, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            text = re.sub(r"\s+", " ", text).strip()
            if text:
                pages.append((index, text))
        return pages

    def _chunk_text(self, text: str) -> list[str]:
        chunk_size = self.settings.chunk_size
        overlap = self.settings.chunk_overlap
        if len(text) <= chunk_size:
            return [text]

        chunks: list[str] = []
        start = 0
        while start < len(text):
            end = min(start + chunk_size, len(text))
            chunk = text[start:end].strip()

            # Tenta terminar o chunk em uma pontuação para melhorar a leitura.
            if end < len(text):
                punctuation = max(chunk.rfind("."), chunk.rfind("!"), chunk.rfind("?"), chunk.rfind(";"))
                if punctuation > chunk_size * 0.55:
                    chunk = chunk[: punctuation + 1]
                    end = start + punctuation + 1

            if chunk:
                chunks.append(chunk)
            start = max(end - overlap, end if overlap <= 0 else 0)
            if start >= len(text):
                break
        return chunks

    @staticmethod
    def _normalize(vectors: np.ndarray) -> np.ndarray:
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        norms[norms == 0] = 1
        return vectors / norms

    @staticmethod
    def _snippet(text: str, limit: int = 320) -> str:
        compact = " ".join(text.split())
        if len(compact) <= limit:
            return compact
        return compact[:limit].rsplit(" ", 1)[0] + "..."
