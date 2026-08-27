"""FastAPI 后端：把 RAG 暴露成 REST API，/docs 自动生成 API 文档（任务书 W7-D2）。

启动：
    uvicorn app.api:app --reload
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.pipeline import RAGPipeline  # noqa: E402

app = FastAPI(
    title="知识库 RAG API",
    description="检索增强生成（RAG）问答服务：从知识库检索相关资料，结合 LLM 生成回答。",
    version="1.0.0",
)

# 复用单例管道，避免每次请求重新加载模型
_pipe: RAGPipeline | None = None


def get_pipe() -> RAGPipeline:
    global _pipe
    if _pipe is None:
        _pipe = RAGPipeline()
    return _pipe


class AskRequest(BaseModel):
    question: str = Field(..., description="用户问题", min_length=1, max_length=2000)
    top_k: int | None = Field(None, ge=1, le=20, description="检索候选数（可选）")


class ContextItem(BaseModel):
    source: str
    chunk_index: int
    text: str
    score: float


class AskResponse(BaseModel):
    answer: str
    contexts: list[ContextItem]
    latency_ms: float


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/ask", response_model=AskResponse, summary="知识库问答")
def ask(req: AskRequest) -> AskResponse:
    t0 = time.time()
    try:
        pipe = get_pipe()
        result = pipe.run(req.question)
    except RuntimeError as exc:  # 缺 API key 等
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"处理失败: {exc}") from exc

    return AskResponse(
        answer=result.answer,
        contexts=[
            ContextItem(source=c.source, chunk_index=c.chunk_index, text=c.text, score=c.score)
            for c in result.contexts
        ],
        latency_ms=round((time.time() - t0) * 1000, 1),
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.api:app", host="0.0.0.0", port=8000, reload=True)
