# 📚 知识库 RAG 系统

基于 **LangChain + Chroma + DeepSeek LLM** 的检索增强生成（RAG）问答系统。上传领域文档构建知识库，用户提问时系统先检索相关资料，再让大语言模型基于资料生成可溯源的回答。

> 2026 暑期 AI Agent 成长实践 · 项目 J（CS 赛道）· 单人完成

---

## ✨ 功能特性

- 🔍 **RAG 全链路**：预处理 → 切分 → 向量化 → 入库 → 检索 → 重排 → 生成
- 📄 **多格式文档**：支持 `.txt` / `.md`（可扩展 PDF / Word）
- 🈶 **中文友好**：本地 `bge-small-zh` 中文向量化，免费离线，效果优秀
- 📊 **可溯源回答**：每个回答附带引用的文档片段，可追溯来源
- 📈 **量化评估**：内置 Rerank 重排、Ragas 专业评估、离线 benchmark
- 🖥️ **三端使用**：命令行 CLI / FastAPI REST API / Streamlit Web UI
- 🔧 **可切换 LLM**：DeepSeek / OpenAI / OpenRouter 一键切换

---

## 🚀 快速开始

### 1. 安装依赖

```bash
# 建议使用 Python 3.11+
pip install -r requirements.txt
```

### 2. 配置 API Key

```bash
copy .env.example .env      # Windows
cp .env.example .env        # Linux/Mac
```

编辑 `.env`，填入你的 DeepSeek API Key（在 https://platform.deepseek.com/ 申请）：
```
DEEPSEEK_API_KEY=sk-xxxx
```

### 2.5 国内网络说明（可选）

首次运行时需下载中文 embedding 模型（约 100MB）。若下载失败或卡住，代码已自动配置 Hugging Face 镜像 `hf-mirror.com` 并启用离线加载，通常无需手动操作。如需自定义镜像，在 `.env` 中设置 `HF_ENDPOINT`。

### 3. 准备知识库

把你的文档（`.txt` / `.md`）放进 `data/raw/`，然后一键入库：

```bash
python scripts/ingest.py
```

> 项目自带 3 篇样例文档（RAG 入门 / AI Agent / Claude Code），可直接跑通。

### 4. 开始问答

**命令行模式：**
```bash
python scripts/ask.py "什么是 RAG？"
python scripts/ask.py --interactive      # 交互式对话
```

**Web UI 模式：**
```bash
streamlit run app/ui.py
```

**REST API 模式：**
```bash
uvicorn app.api:app --reload
# 打开 http://localhost:8000/docs 查看 API 文档
# POST /ask  {"question": "什么是 RAG？"}
```

---

## 📁 项目结构

```
rag-knowledge-base/
├── data/
│   ├── raw/            # 原始文档（放这里）
│   └── chunks/         # 预处理+切分后的中间文件
├── src/                # 核心代码
│   ├── config.py       # 全局配置（调参入口）
│   ├── preprocess.py   # 数据清洗
│   ├── chunker.py      # 文档切分
│   ├── embedder.py     # 向量化（bge-small-zh）
│   ├── ingest.py       # 写入向量库
│   ├── retriever.py    # 检索
│   ├── reranker.py     # 重排
│   ├── llm_interface.py# LLM 封装（DeepSeek/OpenAI）
│   └── pipeline.py     # 主流水线（核心入口）
├── app/
│   ├── api.py          # FastAPI 后端
│   └── ui.py           # Streamlit 前端
├── scripts/
│   ├── ingest.py       # 一键入库
│   └── ask.py          # CLI 问答
├── eval/
│   ├── benchmark.py    # 离线 benchmark
│   └── rag_eval.py     # Ragas 评估
├── tests/              # 单元测试
├── wiki/               # Obsidian 学习笔记
├── storage/            # 向量库持久化（自动生成）
└── .github/workflows/  # CI/CD
```

---

## ⚙️ 配置说明

所有参数集中在 `src/config.py`，常用调整：

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `CHUNK_SIZE` | 500 | 每个片段字符数（可调 300-800） |
| `CHUNK_OVERLAP` | 50 | 片段重叠，保持上下文连贯 |
| `TOP_K` | 5 | 检索候选数量 |
| `RERANK_TOP_K` | 3 | 最终引用片段数 |
| `EMBEDDING_BACKEND` | `local` | 本地 bge 模型 / `openai` |

切换 LLM：`.env` 中设置 `LLM_BACKEND=openai` 并填入 `OPENAI_API_KEY`。

---

## 📊 评估（RAG 质量可量化）

```bash
# 1. 离线 benchmark：hit rate / MRR / 耗时
python eval/benchmark.py

# 2. Ragas 专业评估：faithfulness / answer_relevancy / context_precision / context_recall
pip install ragas langchain-openai
python eval/rag_eval.py
```

评估报告输出到 `output/`，可直接用于项目答辩。

---

## 🧪 测试与 CI

```bash
python -m pytest tests/ -v
```

仓库已配置 GitHub Actions CI（`.github/workflows/ci.yml`），push 后自动运行测试与 lint。

---

## 🛣️ Roadmap

- [x] RAG 全链路 MVP
- [x] CLI / API / Web UI 三端
- [x] 重排（Rerank）与评估
- [ ] 扩展 PDF / Word 文档支持
- [ ] 混合检索（BM25 + 向量）
- [ ] 文档增量更新
- [ ] 多轮对话记忆

---

## 📄 License

[MIT](LICENSE)
