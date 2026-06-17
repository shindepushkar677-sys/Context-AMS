from __future__ import annotations

import hashlib
from typing import Iterable

import numpy as np

from app.core.config import EMBEDDING_MODEL, EMBEDDING_PROVIDER, OPENAI_API_KEY, OPENAI_EMBEDDING_MODEL


class EmbeddingService:
    def __init__(self) -> None:
        self.provider = EMBEDDING_PROVIDER
        self._sentence_model = None
        self._openai_client = None

        if self.provider == "openai" and OPENAI_API_KEY:
            from openai import OpenAI

            self._openai_client = OpenAI(api_key=OPENAI_API_KEY)
        else:
            try:
                from sentence_transformers import SentenceTransformer

                self._sentence_model = SentenceTransformer(EMBEDDING_MODEL)
            except Exception:
                self._sentence_model = None

    def embed(self, text: str) -> np.ndarray:
        text = text.strip()
        if not text:
            return np.zeros(384, dtype=np.float32)

        if self._openai_client is not None:
            response = self._openai_client.embeddings.create(
                model=OPENAI_EMBEDDING_MODEL,
                input=text,
            )
            return np.array(response.data[0].embedding, dtype=np.float32)

        if self._sentence_model is not None:
            vector = self._sentence_model.encode(text, normalize_embeddings=True)
            return np.array(vector, dtype=np.float32)

        # Deterministic fallback when external embedding providers are unavailable.
        return self._hash_embedding(text)

    def embed_many(self, texts: Iterable[str]) -> np.ndarray:
        vectors = [self.embed(text) for text in texts]
        if not vectors:
            return np.zeros((0, 384), dtype=np.float32)
        return np.vstack(vectors)

    @staticmethod
    def _hash_embedding(text: str, dim: int = 384) -> np.ndarray:
        digest = hashlib.sha256(text.encode("utf-8")).digest()
        seed = int.from_bytes(digest[:8], byteorder="big", signed=False)
        rng = np.random.default_rng(seed)
        vector = rng.standard_normal(dim).astype(np.float32)
        norm = np.linalg.norm(vector)
        return vector if norm == 0 else vector / norm