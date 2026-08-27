"""重排器（Reranker）：对检索出的候选 chunk 按「与问题的相关性」重新排序。

向量相似度只能粗筛，重排模型更精细，能显著提升答案质量。
本实现基于 FlagEmbedding 的 bge-reranker（中文效果好），
未安装时自动降级为按原分数排序，保证代码在任何环境都能跑。
"""
from __future__ import annotations

import logging

from src.config import RERANK_TOP_K, USE_RERANK
from src.retriever import RetrievedChunk

logger = logging.getLogger(__name__)

_RERANKER_MODEL = "BAAI/bge-reranker-base"


class Reranker:
    def __init__(self, use: bool = USE_RERANK):
        self.use = use
        self._model = None

    def _load(self):
        if self._model is None:
            from FlagEmbedding import FlagReranker

            logger.info("加载重排模型: %s", _RERANKER_MODEL)
            self._model = FlagReranker(_RERANKER_MODEL, use_fp16=False)

    def rerank(self, query: str, chunks: list[RetrievedChunk], top_k: int = RERANK_TOP_K) -> list[RetrievedChunk]:
        if not self.use or not chunks:
            return chunks[:top_k]

        try:
            self._load()
            pairs = [[query, c.text] for c in chunks]
            scores = self._model.compute_score(pairs)
            if isinstance(scores, float):
                scores = [scores] * len(chunks)
            ranked = sorted(zip(chunks, scores), key=lambda x: x[1], reverse=True)
            return [c for c, _ in ranked[:top_k]]
        except ImportError:
            logger.warning("未安装 FlagEmbedding，跳过重排（用原分数排序）")
            return sorted(chunks, key=lambda c: c.score, reverse=True)[:top_k]
        except Exception as exc:  # noqa: BLE001
            logger.warning("重排失败(%s)，回退到原排序", exc)
            return sorted(chunks, key=lambda c: c.score, reverse=True)[:top_k]
