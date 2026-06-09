from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Iterable

from google import genai
from google.genai import types


class GeminiClientError(RuntimeError):
    pass


@dataclass
class GeminiClient:
    api_key: str
    model: str
    fallback_models: list[str]
    embedding_model: str
    max_retries: int = 1

    def __post_init__(self) -> None:
        if not self.api_key:
            raise GeminiClientError("GEMINI_API_KEY não configurada no arquivo .env.")
        self.client = genai.Client(api_key=self.api_key)

    def generate(self, prompt: str, system_instruction: str, temperature: float = 0.45) -> tuple[str, str]:
        models_to_try = [self.model, *[m for m in self.fallback_models if m != self.model]]
        last_error: Exception | None = None

        for model_name in models_to_try:
            for attempt in range(self.max_retries + 1):
                try:
                    response = self.client.models.generate_content(
                        model=model_name,
                        contents=prompt,
                        config=types.GenerateContentConfig(
                            system_instruction=system_instruction,
                            temperature=temperature,
                        ),
                    )
                    text = getattr(response, "text", None) or ""
                    if not text.strip():
                        raise GeminiClientError("A Gemini API retornou uma resposta vazia.")
                    return text.strip(), model_name
                except Exception as exc:  # SDK errors vary by version and transport.
                    last_error = exc
                    if attempt < self.max_retries:
                        time.sleep(0.8 * (attempt + 1))
                    else:
                        break

        raise GeminiClientError(f"Erro ao chamar Gemini API: {type(last_error).__name__}: {last_error}")

    def embed_texts(self, texts: Iterable[str]) -> list[list[float]]:
        text_list = [text for text in texts if text and text.strip()]
        if not text_list:
            return []

        embeddings: list[list[float]] = []
        batch_size = 16

        for start in range(0, len(text_list), batch_size):
            batch = text_list[start : start + batch_size]
            response = self.client.models.embed_content(
                model=self.embedding_model,
                contents=batch,
                config=types.EmbedContentConfig(task_type="RETRIEVAL_DOCUMENT"),
            )
            embeddings.extend(self._extract_embeddings(response))

        return embeddings

    def embed_query(self, text: str) -> list[float]:
        response = self.client.models.embed_content(
            model=self.embedding_model,
            contents=[text],
            config=types.EmbedContentConfig(task_type="RETRIEVAL_QUERY"),
        )
        embeddings = self._extract_embeddings(response)
        if not embeddings:
            raise GeminiClientError("Não foi possível gerar embedding da pergunta.")
        return embeddings[0]

    @staticmethod
    def _extract_embeddings(response) -> list[list[float]]:
        raw_embeddings = getattr(response, "embeddings", None)
        if raw_embeddings is None:
            raise GeminiClientError("Resposta de embeddings não contém campo 'embeddings'.")

        vectors: list[list[float]] = []
        for item in raw_embeddings:
            values = getattr(item, "values", None)
            if values is None and isinstance(item, dict):
                values = item.get("values")
            if values is None:
                raise GeminiClientError("Embedding sem valores numéricos.")
            vectors.append([float(v) for v in values])
        return vectors
