"""检索器：根据用户问题在向量库中找出最相关的 chunk。"""
from __future__ import annotations

import logging
from dataclasses import dataclass

from src.config import SCORE_THRESHOLD, STORAGE_DIR, TOP_K
from src.embedder import get_embedder

logger = logging.getLogger(__name__)

COLLECTION_NAME = "rag_kb"


@dataclass
class RetrievedChunk:
    text: str
    source: str
    chunk_index: int
    score: float

    def __str__(self) -> str:
        return f"[{self.source}#{self.chunk_index}] (score={self.score:.3f})\n{self.text}"


class Retriever:
    def __init__(self, top_k: int = TOP_K):
        self.top_k = top_k
        self._embedder = get_embedder()
        self._collection = None

    def _get_collection(self):
        if self._collection is None:
            import chromadb

            client = chromadb.PersistentClient(path=str(STORAGE_DIR))
            self._collection = client.get_collection(COLLECTION_NAME)
        return self._collection

    def retrieve(self, query: str, top_k: int | None = None) -> list[RetrievedChunk]:
        k = top_k or self.top_k
        col = self._get_collection()
        query_embedding = self._embedder.embed_texts([query])[0]

        res = col.query(query_embeddings=[query_embedding], n_results=k)
        if not res["ids"][0]:
            return []

        chunks: list[RetrievedChunk] = []
        for i, cid in enumerate(res["ids"][0]):
            meta = res["metadatas"][0][i] or {}
            score = 1.0 - res["distances"][0][i] if res.get("distances") else 0.0
            chunks.append(RetrievedChunk(
                text=res["documents"][0][i],
                source=meta.get("source", cid),
                chunk_index=int(meta.get("chunk_index", 0)),
                score=score,
            ))
        # 过滤低分结果
        return [c for c in chunks if c.score >= SCORE_THRESHOLD]
