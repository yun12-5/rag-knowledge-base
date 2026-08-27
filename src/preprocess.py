"""数据预处理：把 data/raw 下的原始文档清洗成干净文本。

支持 .txt / .md。对 PDF/Word 这类二进制文档，先手动另存为 txt，
或安装 pypdf / python-docx 后自行扩展 SUPPORTED_READERS。

输出：data/chunks/raw_texts.json（纯文本片段列表）
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from src.config import DATA_CHUNKS, DATA_RAW

SUPPORTED_EXTENSIONS = {".txt", ".md"}

# 常见噪声行：空行、纯符号行、URL、重复标题线
_SYMBOL_ONLY = re.compile(r"^[\s\-—=*_#>|]+$")
_URL = re.compile(r"^https?://\S+$")
_NUM_ONLY = re.compile(r"^\s*\d+[\s.]*$")


def read_text_file(path: Path) -> str:
    """读取文本文件，自动处理常见编码。"""
    for enc in ("utf-8", "utf-8-sig", "gb18030", "latin-1"):
        try:
            return path.read_text(encoding=enc)
        except UnicodeDecodeError:
            continue
    raise ValueError(f"无法解码文件: {path}")


def clean_text(text: str) -> str:
    """清洗规则：去掉符号行、URL、页码；空行保留一个作为段落分隔，压缩多余空行。"""
    lines: list[str] = []
    for line in text.splitlines():
        s = line.strip()
        if not s:
            lines.append("")  # 空行占位，最后统一压缩
            continue
        if _SYMBOL_ONLY.match(s) or _URL.match(s) or _NUM_ONLY.match(s):
            continue
        lines.append(s)
    cleaned = "\n".join(lines)
    # 压缩 2 个以上连续空行为 1 个
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def main() -> None:
    if not DATA_RAW.exists():
        print(f"数据目录不存在: {DATA_RAW}")
        sys.exit(1)

    docs: list[dict] = []
    for path in sorted(DATA_RAW.iterdir()):
        if not path.is_file() or path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue
        raw = read_text_file(path)
        cleaned = clean_text(raw)
        if len(cleaned) < 20:  # 太短的文档跳过
            print(f"  [跳过] {path.name} (清洗后过短)")
            continue
        docs.append({"source": path.name, "text": cleaned})
        print(f"  [ok]   {path.name}  -> {len(cleaned)} 字")

    if not docs:
        print("没有找到可处理的文档。请把 .txt/.md 文档放进 data/raw/。")
        sys.exit(1)

    DATA_CHUNKS.mkdir(parents=True, exist_ok=True)
    out = DATA_CHUNKS / "raw_texts.json"
    out.write_text(json.dumps(docs, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n预处理完成：{len(docs)} 个文档 -> {out}")


if __name__ == "__main__":
    main()
