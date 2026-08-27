# 📐 项目计划 · 知识库 RAG 系统

> 2026 暑期 AI Agent 成长实践 · 项目 J（CS 赛道）
> 目标：构建一个完整的知识库 RAG 问答系统，支持可溯源问答、量化评估、Web 展示。

---

## 🎯 项目目标

1. **MVP**：文档入库 → 检索 → LLM 生成回答的完整闭环。
2. **质量**：通过 Rerank 重排 + Ragas 评估，量化证明 RAG 效果。
3. **交付**：CLI + API + Web UI 三端可用，配 CI/CD 与完整文档。

## 🧱 技术选型

| 组件 | 选择 | 理由 |
|------|------|------|
| 向量库 | Chroma | 轻量、本地持久化、免 Docker |
| 向量化 | bge-small-zh-v1.5 | 中文效果好、免费离线 |
| 重排 | bge-reranker-base | 提升检索精度（加分项） |
| LLM | DeepSeek（可切 OpenAI） | 低成本、API 兼容 |
| 后端 | FastAPI | 自动 /docs 文档 |
| 前端 | Streamlit | 快速构建问答 UI |
| 评估 | Ragas + 自建 benchmark | 专业指标 + 离线评测 |
| CI | GitHub Actions | push 自动测试 |

## 🗓️ 开发计划

### Phase 1：MVP（第 1 周）
- [x] 项目结构 + git init
- [x] 预处理 / 切分 / 向量化 / 入库
- [x] 检索 / 重排 / LLM 生成主流水线
- [x] CLI 问答可用

### Phase 2：应用层（第 2 周）
- [x] FastAPI REST API
- [x] Streamlit Web UI
- [ ] 单元测试（核心逻辑）

### Phase 3：评估与工程化（第 3 周）
- [ ] 离线 benchmark（hit rate / MRR）
- [ ] Ragas 专业评估
- [ ] GitHub Actions CI
- [ ] README / 文档完善

### Phase 4：打磨与答辩（第 4 周）
- [ ] 错误处理与边界 case
- [ ] 代码重构（/refactor）
- [ ] PPT + demo 视频 + 报告

## 📊 评估指标定义

| 指标 | 说明 | 目标 |
|------|------|------|
| Hit Rate | 检索结果是否命中标准答案来源 | ≥ 80% |
| MRR | 第一个命中的排名质量（1 为最优） | ≥ 0.7 |
| Faithfulness | 回答是否忠于检索资料 | ≥ 0.8 |
| Answer Relevancy | 回答与问题相关度 | ≥ 0.8 |
| 平均响应耗时 | 端到端回答耗时 | ≤ 5s |

## ⚠️ 风险与对策

| 风险 | 对策 |
|------|------|
| API Key 缺失跑不通 | embedding 用本地模型，检索可脱离 LLM 单独测试 |
| 中文 embedding 效果差 | 使用专门的 bge 中文模型 |
| chunk 切分不理想 | 支持调整 size/overlap，用 benchmark 验证 |
| 环境依赖冲突 | 建议用 venv / conda 隔离环境 |
