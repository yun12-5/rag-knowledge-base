"""预处理逻辑测试。"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.preprocess import clean_text  # noqa: E402


def test_clean_removes_noise():
    text = "标题\n=====\n正文内容\n\n\n\nhttps://example.com\n数字\n1\n"
    cleaned = clean_text(text)
    assert "=====" not in cleaned
    assert "https://example.com" not in cleaned
    assert "1" not in cleaned.splitlines()  # 纯数字行被删


def test_clean_keeps_content():
    text = "第一段内容。\n\n第二段内容。"
    cleaned = clean_text(text)
    assert "第一段内容。" in cleaned
    assert "第二段内容。" in cleaned
    assert "\n\n" in cleaned  # 段落分隔保留


def test_clean_compresses_blank_lines():
    text = "A\n\n\n\n\nB"
    assert clean_text(text) == "A\n\nB"
