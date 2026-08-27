# Embedding 与重排

## Embedding（向量化）

文本 → 高维数值向量，语义相近的文本向量距离近。

- **中文推荐**：`BAAI/bge-small-zh-v1.5`（512 维，~100MB，免费离线）
- OpenAI：`text-embedding-3-small`（1536 维，效果好需 API）
- 注意：英文模型跑中文效果差，一定要选中文语料训练的模型

## Rerank（重排）

向量检索的问题：相似度是粗粒度近似，可能与真实相关性有偏差。

**重排方案**：先用向量检索召回 top-k（如 5 个），再用专门的交叉编码器模型（如 bge-reranker）对每个候选与问题做精细相关度打分，重新排序，取前 n 个。

## 效果提升点（按收益排序）

1. 选对 embedding 模型（中文场景）
2. 加 Rerank 重排
3. 调 chunk 大小 / overlap
4. 调 top-k / rerank_top_k
5. 优化 Prompt（限定"只依据资料回答"）

## 评估闭环

不能只凭感觉调参 —— 每次改动后跑 `python eval/benchmark.py` 看 hit rate / MRR，数据驱动调参。
