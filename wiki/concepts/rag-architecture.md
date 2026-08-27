# RAG 架构笔记

## 核心流程图

```
原始文档 → 预处理 → 切分(chunk) → 向量化(embedding) → 存入向量库
                                                          ↓
用户提问 ──→ 检索 top-k ──→ 重排(rerank) ──→ 拼 Prompt ──→ LLM 生成回答
```

## 关键设计决策

1. **切分（Chunking）**：固定字符 + 语义断句，overlap 保持上下文。chunk 太小检索碎片化，太大引入噪声。
2. **向量化**：选择中文专用模型 bge-small-zh，语义相似度排序。
3. **重排**：向量检索是粗筛，重排模型精排，RAG 质量的关键提升点。
4. **Prompt 设计**：system 提示"只依据资料回答"，避免模型编造。

## 本项目的模块对应

| 架构环节 | 代码模块 |
|---------|---------|
| 预处理 | `src/preprocess.py` |
| 切分 | `src/chunker.py` |
| 向量化 | `src/embedder.py` |
| 入库 | `src/ingest.py` |
| 检索 | `src/retriever.py` |
| 重排 | `src/reranker.py` |
| 生成 | `src/llm_interface.py` |
| 主流程 | `src/pipeline.py` |
