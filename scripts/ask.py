"""命令行问答 CLI：对知识库提问。

用法：
    python scripts/ask.py "什么是 RAG？"
    python scripts/ask.py --interactive    # 交互模式
    python scripts/ask.py -k 5 "你的问题"   # 自定义 top_k
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.pipeline import RAGPipeline  # noqa: E402


def ask_once(pipe: RAGPipeline, query: str) -> None:
    result = pipe.run(query)
    print("\n━━━ 回答 ━━━")
    print(result.answer)
    print("\n━━━ 引用来源 ━━━")
    for i, c in enumerate(result.contexts, 1):
        print(f"{i}. {c.source}#{c.chunk_index}  (score={c.score:.3f})")
        print(f"   {c.text[:60]}...")


def interactive(pipe: RAGPipeline) -> None:
    print("知识库问答（输入 exit 退出）\n" + "─" * 40)
    while True:
        try:
            q = input("\n你: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n再见！")
            break
        if not q:
            continue
        if q.lower() in ("exit", "quit", "q"):
            break
        ask_once(pipe, q)


def main() -> None:
    parser = argparse.ArgumentParser(description="知识库 RAG 问答")
    parser.add_argument("question", nargs="?", help="要问的问题")
    parser.add_argument("-k", "--top-k", type=int, default=None, help="检索候选数")
    parser.add_argument("-i", "--interactive", action="store_true", help="交互模式")
    args = parser.parse_args()

    pipe = RAGPipeline(top_k=args.top_k) if args.top_k else RAGPipeline()

    if args.interactive:
        interactive(pipe)
    elif args.question:
        ask_once(pipe, args.question)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
