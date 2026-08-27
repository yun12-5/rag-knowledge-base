"""RAG 主流水线：检索 → 重排 → 拼 Prompt → LLM 生成回答。

这是系统的核心入口，CLI / API / UI 都调用它。
"""
from __future__ import annotations

import logging
from dataclasses import dataclass

from src.config import RERANK_TOP_K, TOP_K
from src.llm_interface import SYSTEM_PROMPT, build_prompt, get_llm
from src.reranker import Reranker
from src.retriever import Retriever, RetrievedChunk

logger = logging.getLogger(__name__)


@dataclass
class RAGResult:
    answer: str
    contexts: list[RetrievedChunk]
    # 元信息：用于评估和 debug
    top_k: int
    rerank_top_k: int
    used_rerank: bool


class RAGPipeline:
    def __init__(self, top_k: int = TOP_K, rerank_top_k: int = RERANK_TOP_K):
        self.retriever = Retriever(top_k=top_k)
        self.reranker = Reranker(use=True)
        self.llm = get_llm()
        self.top_k = top_k
        self.rerank_top_k = rerank_top_k

    def retrieve_contexts(self, query: str) -> list[RetrievedChunk]:
        """检索 + 重排，返回最终进入 prompt 的 chunk。"""
        candidates = self.retriever.retrieve(query)
        final = self.reranker.rerank(query, candidates, top_k=self.rerank_top_k)
        return final

    def run(self, query: str) -> RAGResult:
        contexts = self.retrieve_contexts(query)
        if not contexts:
            return RAGResult(
                answer="没有检索到相关资料，请换个问题或补充知识库。",
                contexts=[],
                top_k=self.top_k,
                rerank_top_k=self.rerank_top_k,
                used_rerank=True,
            )

        context = "\n\n".join(f"[片段{i + 1}]\n{c.text}" for i, c in enumerate(contexts))
        sources = [f"{c.source}#{c.chunk_index}" for c in contexts]
        user_prompt = build_prompt(query, context, sources)
        answer = self.llm.chat([
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ])
        return RAGResult(
            answer=answer,
            contexts=contexts,
            top_k=self.top_k,
            rerank_top_k=self.rerank_top_k,
            used_rerank=True,
        )


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    import sys

    q = sys.argv[1] if len(sys.argv) > 1 else "什么是 RAG？"
    pipe = RAGPipeline()
    result = pipe.run(q)
    print("=== 回答 ===")
    print(result.answer)
    print("\n=== 引用的片段 ===")
    for c in result.contexts:
        print(c)
        print()
