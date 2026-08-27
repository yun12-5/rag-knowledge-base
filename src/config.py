"""全局配置：所有可调参数集中在这里，方便实验调参。

修改本文件后重新执行 ingest / ask 即可生效。
"""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

# 项目根目录
ROOT_DIR = Path(__file__).resolve().parent.parent
# 读取 .env 中的密钥（LLM API key 等）
load_dotenv(ROOT_DIR / ".env")

# ---------------------------------------------------------------------------
# Hugging Face 网络配置（国内环境自动用镜像，避免模型下载失败/卡死）
# ---------------------------------------------------------------------------
HF_ENDPOINT = os.getenv("HF_ENDPOINT", "https://hf-mirror.com")
if not os.getenv("HF_HUB_OFFLINE"):
    os.environ["HF_ENDPOINT"] = HF_ENDPOINT
# 模型已下载到本地后，强制离线加载避免联网校验卡住
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")

# ---------------------------------------------------------------------------
# 路径
# ---------------------------------------------------------------------------
DATA_RAW = ROOT_DIR / "data" / "raw"          # 原始文档（.txt / .md）
DATA_CHUNKS = ROOT_DIR / "data" / "chunks"    # 切分后的 chunk（JSON 缓存）
STORAGE_DIR = ROOT_DIR / "storage" / "chroma"  # 向量库持久化目录
OUTPUT_DIR = ROOT_DIR / "output"               # 评估报告等输出

# ---------------------------------------------------------------------------
# 切分（chunking）
# ---------------------------------------------------------------------------
CHUNK_SIZE = 500          # 每个 chunk 的最大字符数
CHUNK_OVERLAP = 50        # 相邻 chunk 重叠字符数，保持上下文连贯

# ---------------------------------------------------------------------------
# Embedding（向量化）
# ---------------------------------------------------------------------------
# 可选项：
#   "local"   -> 本地 BAAI/bge-small-zh-v1.5（免费、离线、中文效果好，约 100MB 模型）
#   "openai"  -> text-embedding-3-small（效果最好，需 OPENAI_API_KEY）
#   "ollama"  -> 需本地装 Ollama 并拉取 nomic-embed-text
# 默认用本地模型，零成本跑通。
EMBEDDING_BACKEND = os.getenv("EMBEDDING_BACKEND", "local")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "BAAI/bge-small-zh-v1.5")
# 向量维度（bge-small-zh 是 512 维；openai text-embedding-3-small 是 1536 维）
EMBEDDING_DIM = int(os.getenv("EMBEDDING_DIM", "512"))

# ---------------------------------------------------------------------------
# LLM
# ---------------------------------------------------------------------------
# 可选项： "deepseek" / "openai"（OpenAI 兼容，可指向 OpenRouter 等代理）
LLM_BACKEND = os.getenv("LLM_BACKEND", "deepseek")
LLM_MODEL = os.getenv("LLM_MODEL", "deepseek-chat")
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.2"))
# 各自的 API Key 从 .env 读取
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# ---------------------------------------------------------------------------
# 检索（retrieval）
# ---------------------------------------------------------------------------
TOP_K = 5                  # 检索返回的候选 chunk 数量
RERANK_TOP_K = 3           # 重排后真正进入 prompt 的 chunk 数量
USE_RERANK = True          # 是否启用重排（RAG 质量核心，强烈建议开启）
SCORE_THRESHOLD = 0.2      # 低于此相似度的 chunk 直接丢弃（避免答非所问）

# ---------------------------------------------------------------------------
# 其他
# ---------------------------------------------------------------------------
RAGAS_QA_COUNT = 20        # Ragas 评估用的测试问题数量
