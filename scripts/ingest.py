"""一键入库：预处理 → 切分 → 向量化 → 写入向量库。

用法：
    python scripts/ingest.py
"""
from __future__ import annotations

import sys
from pathlib import Path

# 把项目根目录加入 sys.path，便于直接 import src 下的模块
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.chunker import build_chunks  # noqa: E402
from src.ingest import main as ingest_main  # noqa: E402
from src.preprocess import main as preprocess_main  # noqa: E402


def main() -> None:
    print("===== [1/3] 预处理 =====")
    preprocess_main()
    print("\n===== [2/3] 切分 =====")
    chunks = build_chunks()
    from src.config import DATA_CHUNKS
    import json
    out = DATA_CHUNKS / "chunks.json"
    out.write_text(json.dumps(chunks, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"切分完成：{len(chunks)} 个 chunk")
    print("\n===== [3/3] 向量化 + 入库 =====")
    ingest_main()


if __name__ == "__main__":
    main()
