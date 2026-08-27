"""文本向量化（Embedding）：统一封装不同后端，返回固定维度向量。

后端：
  - local : BAAI/bge-small-zh-v1.5（默认，免费离线，中文效果好）
  - openai: text-embedding-3-small（需 OPENAI_API_KEY）
"""
from __future__ import annotations

import logging
from typing import Protocol

from src.config import EMBEDDING_BACKEND, EMBEDDING_MODEL

logger = logging.getLogger(__name__)


class Embedder(Protocol):
    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        ...


class LocalEmbedder:
    """基于 sentence-transformers 的本地中文 embedding。"""

    def __init__(self, model_name: str = EMBEDDING_MODEL):
        self.model_name = model_name
        self._model = None

    def _load(self):
        if self._model is None:
            import os

            from sentence_transformers import SentenceTransformer
            logger.info("加载本地 embedding 模型: %s", self.model_name)
            # 离线优先：避免每次加载都尝试连接 huggingface 校验导致卡住
            os.environ.setdefault("HF_HUB_OFFLINE", "1")
            os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
            self._model = SentenceTransformer(self.model_name, local_files_only=True)

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        self._load()
        if not texts:
            return []
        vecs = self._model.encode(texts, normalize_embeddings=True)
        return [v.tolist() for v in vecs]


class OpenAIEmbedder:
    """OpenAI text-embedding 系列（也兼容其它 OpenAI 兼容端点）。"""

    def __init__(self, model_name: str = "text-embedding-3-small"):
        self.model_name = model_name

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        from openai import OpenAI

        from config import OPENAI_API_KEY
        client = OpenAI(api_key=OPENAI_API_KEY)
        # 分批避免超限
        out: list[list[float]] = []
        for i in range(0, len(texts), 128):
            resp = client.embeddings.create(model=self.model_name, input=texts[i:i + 128])
            out.extend(d.embedding for d in resp.data)
        return out


def get_embedder() -> Embedder:
    if EMBEDDING_BACKEND == "openai":
        return OpenAIEmbedder(EMBEDDING_MODEL)
    return LocalEmbedder(EMBEDDING_MODEL)
