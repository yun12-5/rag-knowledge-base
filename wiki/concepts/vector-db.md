# 向量数据库选型

## 对比

| 向量库 | 部署方式 | 适合场景 | 上手难度 |
|--------|---------|---------|---------|
| Chroma | 本地库 | 入门、原型、单机 | ⭐ 低 |
| Qdrant | 本地/Docker | 中小规模生产 | ⭐⭐ 中 |
| Milvus | Docker/K8s | 大规模 | ⭐⭐⭐ 高 |
| Pinecone | 云端 SaaS | 托管、快速上线 | ⭐ 低 |

## 本项目选择：Chroma

- 无需 Docker，`pip install chromadb` 即装即用
- 支持本地持久化（`PersistentClient`），数据落盘
- 余弦相似度（hnsw:space=cosine），语义检索足够
- 后续若数据量增大，可平滑迁移到 Qdrant

## 数据模型

```
Collection: rag_kb
  - id:       {source}#{chunk_index}   # 幂等去重键
  - document: chunk 文本
  - metadata: {source, chunk_index}     # 溯源
  - embedding: 512 维向量（bge-small-zh）
```
