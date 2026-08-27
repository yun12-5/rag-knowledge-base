"""入库（Ingest）：把 chunk 向量化后写入 Chroma 向量库。

幂等：Chroma 按 collection 去重（基于 chunk id），重复运行不会产生重复数据。
"""
from __future__ import annotations

import json
import logging
import sys
import time

from src.config import DATA_CHUNKS, EMBEDDING_DIM, STORAGE_DIR
from src.embedder import get_embedder

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger(__name__)

COLLECTION_NAME = "rag_kb"


def get_collection(embedder, create: bool = True):
    import chromadb

    client = chromadb.PersistentClient(path=str(STORAGE_DIR))
    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
        embedding_function=embedder if False else None,
    )


def main() -> None:
    chunks_path = DATA_CHUNKS / "chunks.json"
    if not chunks_path.exists():
        logger.error("缺少 chunks.json，请先运行 preprocess.py + chunker.py")
        sys.exit(1)

    chunks = json.loads(chunks_path.read_text(encoding="utf-8"))
    if not chunks:
        logger.error("chunks.json 为空")
        sys.exit(1)

    embedder = get_embedder()

    # Chroma 自带的 embedding 依赖配置，这里手动算向量传入，避免它自动加载模型
    logger.info("向量化 %d 个 chunk ...", len(chunks))
    t0 = time.time()
    ids = [c["id"] for c in chunks]
    texts = [c["text"] for c in chunks]
    # 去重：已入库的 id 不重复写
    import chromadb

    client = chromadb.PersistentClient(path=str(STORAGE_DIR))
    collection = client.get_or_create_collection(name=COLLECTION_NAME)
    existing = set(collection.get(ids=ids)["ids"])
    fresh = [(i, c) for i, c in enumerate(chunks) if c["id"] not in existing]

    if fresh:
        fresh_ids = [c["id"] for _, c in fresh]
        fresh_texts = [c["text"] for _, c in fresh]
        metadatas = [{"source": c["source"], "chunk_index": c["chunk_index"]} for _, c in fresh]
        embeds = embedder.embed_texts(fresh_texts)
        collection.add(
            ids=fresh_ids, documents=fresh_texts, metadatas=metadatas, embeddings=embeds
        )
        logger.info("新增入库 %d 个 chunk（跳过 %d 个已存在）", len(fresh), len(existing))
    else:
        logger.info("全部 chunk 已入库，无需重复写入")

    logger.info("入库完成，耗时 %.1fs，库内共 %d 条", time.time() - t0, collection.count())


if __name__ == "__main__":
    main()
