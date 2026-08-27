"""Streamlit 前端：可视化问答界面（任务书 W6-D3）。

启动：
    streamlit run app/ui.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.pipeline import RAGPipeline  # noqa: E402

st.set_page_config(page_title="知识库 RAG 问答", page_icon="📚", layout="wide")
st.title("📚 知识库 RAG 问答")
st.caption("检索增强生成 · 来源可溯源 · 本地向量库")


@st.cache_resource
def get_pipe() -> RAGPipeline:
    return RAGPipeline()


@st.cache_resource
def get_stats() -> dict:
    import json

    from src.config import DATA_CHUNKS, STORAGE_DIR

    stats = {"chunks": 0, "docs": [], "vector_count": 0}
    chunks_path = DATA_CHUNKS / "chunks.json"
    if chunks_path.exists():
        chunks = json.loads(chunks_path.read_text(encoding="utf-8"))
        stats["chunks"] = len(chunks)
        stats["docs"] = sorted({c["source"] for c in chunks})
    try:
        import chromadb

        client = chromadb.PersistentClient(path=str(STORAGE_DIR))
        stats["vector_count"] = client.get_collection("rag_kb").count()
    except Exception:  # noqa: BLE001
        pass
    return stats


# ---- 侧边栏：知识库信息 ----
with st.sidebar:
    st.subheader("📊 知识库状态")
    stats = get_stats()
    st.metric("已切分片段", stats["chunks"])
    st.metric("向量库条目", stats["vector_count"])
    st.metric("文档数", len(stats["docs"]))
    with st.expander("文档列表"):
        for d in stats["docs"]:
            st.write(f"- {d}")

    st.divider()
    st.subheader("⚙️ 参数")
    top_k = st.slider("检索候选数 top_k", 1, 10, 5)
    rerank_top_k = st.slider("最终引用片段数", 1, 5, 3)

# ---- 主区域：对话 ----
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg["role"] == "assistant" and msg.get("sources"):
            with st.expander("查看引用来源"):
                for i, s in enumerate(msg["sources"], 1):
                    st.write(f"**{i}. {s['source']}#{s['chunk_index']}**  (score={s['score']:.3f})")
                    st.caption(s["text"])

if prompt := st.chat_input("输入你的问题..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    pipe = get_pipe()
    pipe.top_k = top_k
    pipe.rerank_top_k = rerank_top_k

    with st.spinner("检索资料并生成回答中..."):
        try:
            result = pipe.run(prompt)
            st.session_state.messages.append({
                "role": "assistant",
                "content": result.answer,
                "sources": [
                    {"source": c.source, "chunk_index": c.chunk_index, "score": c.score, "text": c.text}
                    for c in result.contexts
                ],
            })
            with st.chat_message("assistant"):
                st.markdown(result.answer)
                if result.contexts:
                    with st.expander("查看引用来源"):
                        for i, c in enumerate(result.contexts, 1):
                            st.write(f"**{i}. {c.source}#{c.chunk_index}**  (score={c.score:.3f})")
                            st.caption(c.text)
        except RuntimeError as exc:
            st.error(str(exc))
            st.info("请在项目根目录创建 .env 并配置 LLM API Key（参考 .env.example）")
