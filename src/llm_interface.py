"""LLM 接口层：统一封装 DeepSeek / OpenAI 兼容 API。

切换后端只需改 .env 里的 LLM_BACKEND。
Prompt 集中在这里，方便后续做 Prompt Engineering 实验。
"""
from __future__ import annotations

import logging
from typing import Protocol

from src.config import (
    DEEPSEEK_API_KEY,
    LLM_BACKEND,
    LLM_MODEL,
    LLM_TEMPERATURE,
    OPENAI_API_KEY,
)

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """你是知识库问答助手。请严格根据【参考资料】回答用户问题。
要求：
1. 只依据参考资料作答，不要编造参考资料中没有的信息。
2. 如果参考资料不足以回答，明确说"资料中没有相关信息"。
3. 回答使用简体中文，条理清晰，必要时分点。
"""


def build_prompt(query: str, context: str, sources: list[str]) -> str:
    """把检索到的上下文和问题拼成一个完整的 user prompt。"""
    source_block = "\n".join(f"- {s}" for s in sources)
    return f"""[参考资料]
{context}

[来源]
{source_block}

[用户问题]
{query}

请基于参考资料回答上面的问题。"""


class LLMClient(Protocol):
    def chat(self, messages: list[dict]) -> str:
        ...


class DeepSeekClient:
    def __init__(self, model: str = LLM_MODEL, temperature: float = LLM_TEMPERATURE):
        self.model = model
        self.temperature = temperature

    def chat(self, messages: list[dict]) -> str:
        if not DEEPSEEK_API_KEY:
            raise RuntimeError("缺少 DEEPSEEK_API_KEY，请在 .env 中配置")
        from openai import OpenAI  # DeepSeek 使用 OpenAI 兼容协议

        client = OpenAI(api_key=DEEPSEEK_API_KEY, base_url="https://api.deepseek.com")
        resp = client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=self.temperature,
        )
        return resp.choices[0].message.content or ""


class OpenAICompatibleClient:
    """OpenAI 或任何 OpenAI 兼容端点（OpenRouter 等）。"""

    def __init__(self, model: str = LLM_MODEL, temperature: float = LLM_TEMPERATURE, base_url: str | None = None):
        self.model = model
        self.temperature = temperature
        self.base_url = base_url

    def chat(self, messages: list[dict]) -> str:
        if not OPENAI_API_KEY:
            raise RuntimeError("缺少 OPENAI_API_KEY，请在 .env 中配置")
        from openai import OpenAI

        client = OpenAI(api_key=OPENAI_API_KEY, base_url=self.base_url)
        resp = client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=self.temperature,
        )
        return resp.choices[0].message.content or ""


def get_llm() -> LLMClient:
    if LLM_BACKEND == "deepseek":
        return DeepSeekClient()
    return OpenAICompatibleClient()
