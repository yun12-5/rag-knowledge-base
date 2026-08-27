"""Ragas 评估（任务书点名的专业 RAG 评估框架）。

指标：
  - faithfulness：回答是否忠于参考资料（幻觉检测）
  - answer_relevancy：回答与问题的相关度
  - context_precision / context_recall：检索上下文质量

用法：
    pip install ragas langchain-openai   # 需要，Ragas 底层走 OpenAI 兼容
    python eval/rag_eval.py
"""
from __future__ import annotations

import json
import logging
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

logging.basicConfig(level=logging.WARNING)

from src.config import DEEPSEEK_API_KEY, RAGAS_QA_COUNT  # noqa: E402


def load_testset(path: Path) -> list[dict]:
    if not path.exists():
        default = [
            {"question": "什么是 RAG？", "context": "RAG 是 Retrieval-Augmented Generation，即检索增强生成，由检索与生成两个环节组成。",
             "answer": "RAG 是检索增强生成，包含检索和生成两个环节。"},
        ]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(default, ensure_ascii=False, indent=2), encoding="utf-8")
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    if not DEEPSEEK_API_KEY:
        print("未配置 DEEPSEEK_API_KEY，无法运行 Ragas（评估 LLM 缺省）。")
        print("请在 .env 中配置后重试。")
        sys.exit(1)

    try:
        from datasets import Dataset
        from ragas import evaluate
        from ragas.metrics import answer_relevancy, context_precision, context_recall, faithfulness
    except ImportError as exc:
        print(f"缺少依赖: {exc}")
        print("请先安装: pip install ragas datasets langchain-openai")
        sys.exit(1)

    testset = load_testset(ROOT / "eval" / "ragas_testset.json")
    # 单条测试也能跑，样例数据量小
    ds = Dataset.from_list(testset)

    result = evaluate(
        dataset=ds,
        metrics=[faithfulness, answer_relevancy, context_precision, context_recall],
    )
    df = result.to_pandas()
    print("=== Ragas 评估结果 ===")
    print(df.to_string(index=False))
    out = ROOT / "output" / "ragas_report.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False, encoding="utf-8-sig")
    print(f"\n报告已保存: {out}")


if __name__ == "__main__":
    main()
