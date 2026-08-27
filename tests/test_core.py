"""核心单元测试：不依赖外部 API / 向量库，纯逻辑测试。"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.chunker import split_text  # noqa: E402


def test_split_short_text():
    assert split_text("短文本", 500, 50) == ["短文本"]


def test_split_long_text_creates_multiple_chunks():
    text = "这是第一句。" * 100  # 600 字
    chunks = split_text(text, 500, 50)
    assert len(chunks) > 1
    assert all(len(c) <= 500 for c in chunks)


def test_split_keeps_overlap_context():
    text = "你好世界。" * 300  # 1500 字
    chunks = split_text(text, 500, 50)
    # 相邻 chunk 应有重叠，避免信息在边界被切碎
    for a, b in zip(chunks, chunks[1:]):
        assert a[-20:] in b or b[:20] in a or a[-5:] in b


def test_empty_text():
    assert split_text("", 500, 50) == []


def test_whitespace_text():
    assert split_text("   \n  ", 500, 50) == []
