"""文档切分：把长文档切成有重叠的 chunk，保证检索粒度合适。

策略：按固定字符数切分，优先在段落/句号处断句，保留 overlap 以维持上下文。
输出 chunk 带 source 和 chunk_index，方便溯源。
"""
from __future__ import annotations

import json
from typing import Any

from src.config import CHUNK_OVERLAP, CHUNK_SIZE, DATA_CHUNKS

_BREAK_CHARS = ("\n", "。", "！", "？", "；", ".")  # 优先断句的位置


def split_text(text: str, size: int, overlap: int) -> list[str]:
    """把一个文档切成多个 chunk。

    启发式：从尾部向前找最近的断句点，在断句点处切，保证 chunk 语义完整。
    """
    text = text.strip()
    if len(text) <= size:
        return [text] if text else []

    chunks: list[str] = []
    start = 0
    n = len(text)
    while start < n:
        end = min(start + size, n)
        if end < n:  # 还没到末尾，往回找断句点
            cut = _find_break(text, start, end)
            end = cut
        piece = text[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= n:
            break
        start = max(end - overlap, start + 1)  # 向后挪，保留 overlap
    return chunks


def _find_break(text: str, start: int, end: int) -> int:
    """在 (start, end) 内从 end 往前找最近的断句位置，找不到则回到 end。"""
    window = text[start:end]
    for ch in _BREAK_CHARS:
        idx = window.rfind(ch)
        if idx != -1:
            # 断在符号之后，避免把符号本身丢掉
            return start + idx + len(ch)
    return end


def build_chunks() -> list[dict[str, Any]]:
    """从预处理结果 raw_texts.json 生成带元信息的 chunk 列表。"""
    raw_path = DATA_CHUNKS / "raw_texts.json"
    if not raw_path.exists():
        raise FileNotFoundError(f"缺少预处理结果: {raw_path}，请先运行 preprocess.py")

    docs = json.loads(raw_path.read_text(encoding="utf-8"))
    chunks: list[dict[str, Any]] = []
    for doc in docs:
        pieces = split_text(doc["text"], CHUNK_SIZE, CHUNK_OVERLAP)
        for i, piece in enumerate(pieces):
            chunks.append({
                "id": f"{doc['source']}#{i}",
                "source": doc["source"],
                "chunk_index": i,
                "text": piece,
            })
    return chunks


if __name__ == "__main__":
    chunks = build_chunks()
    out = DATA_CHUNKS / "chunks.json"
    out.write_text(json.dumps(chunks, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"切分完成：{len(chunks)} 个 chunk -> {out}")
    for c in chunks[:3]:
        print(f"  [{c['source']}#{c['chunk_index']}] {c['text'][:40]}...")
