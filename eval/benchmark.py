"""离线 benchmark：用一组标准测试问题评估 RAG 系统的检索质量。

指标（任务书 W6-D2 要求）：
  - hit rate：前 K 个检索结果里是否命中「标准答案所在 chunk」
  - MRR：第一个命中的排名倒数（越大越好）
  - 平均检索/回答耗时：用 time 记录
测试问题放在 eval/questions.json：{"question": ..., "expected_source": ...}
结果输出到 output/benchmark.md，方便答辩引用。
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.config import OUTPUT_DIR  # noqa: E402
from src.pipeline import RAGPipeline  # noqa: E402


def load_questions(path: Path) -> list[dict]:
    if not path.exists():
        # 生成默认测试集（从样例知识库内容构造）
        default = [
            {"question": "什么是 RAG？", "expected_source": "rag-intro.md"},
            {"question": "RAG 的三个核心组件是什么？", "expected_source": "rag-intro.md"},
            {"question": "检索和生成分别指什么？", "expected_source": "rag-intro.md"},
            {"question": "什么是 Agent？", "expected_source": "agent.md"},
            {"question": "Claude Code 有哪些核心能力？", "expected_source": "claude-code.md"},
        ]
        path.write_text(json.dumps(default, ensure_ascii=False, indent=2), encoding="utf-8")
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def evaluate(top_k: int = 5) -> dict:
    questions = load_questions(ROOT / "eval" / "questions.json")
    pipe = RAGPipeline(top_k=top_k)

    hits = 0
    rr_sum = 0.0
    retrieve_times: list[float] = []
    answer_times: list[float] = []
    rows: list[dict] = []

    for i, q in enumerate(questions, 1):
        t0 = time.time()
        contexts = pipe.retrieve_contexts(q["question"])
        retrieve_times.append(time.time() - t0)

        t1 = time.time()
        answer = pipe.run(q["question"]).answer
        answer_times.append(time.time() - t1)

        matched = [c.source for c in contexts if c.source == q["expected_source"]]
        hit = bool(matched)
        hits += int(hit)
        rr = 0.0
        for rank, c in enumerate(contexts, 1):
            if c.source == q["expected_source"]:
                rr = 1.0 / rank
                break
        rr_sum += rr
        rows.append({
            "n": i, "question": q["question"][:40], "expected": q["expected_source"],
            "hit": hit, "rr": round(rr, 3),
            "sources": [f"{c.source}#{c.chunk_index}" for c in contexts],
            "answer_preview": answer[:50],
        })

    n = len(questions)
    result = {
        "questions": n,
        "hit_rate": round(hits / n, 3),
        "mrr": round(rr_sum / n, 3),
        "avg_retrieve_s": round(sum(retrieve_times) / n, 3),
        "avg_answer_s": round(sum(answer_times) / n, 3),
        "rows": rows,
    }
    return result


def write_report(result: dict) -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUTPUT_DIR / "benchmark.md"
    lines = [
        "# RAG 系统 Benchmark 报告",
        "",
        f"- 测试问题数：**{result['questions']}**",
        f"- **Hit Rate：{result['hit_rate']:.1%}**（检索结果命中标准答案比例）",
        f"- **MRR：{result['mrr']:.3f}**（排名质量，1 为最优）",
        f"- 平均检索耗时：{result['avg_retrieve_s']:.2f}s",
        f"- 平均生成耗时：{result['avg_answer_s']:.2f}s",
        "",
        "## 逐题结果",
        "",
        "| # | 问题 | 命中 | RR | 检索到的来源 | 回答预览 |",
        "|---|------|------|-----|-------------|---------|",
    ]
    for r in result["rows"]:
        lines.append(
            f"| {r['n']} | {r['question']} | {'✅' if r['hit'] else '❌'} | {r['rr']} "
            f"| {', '.join(r['sources'][:3])} | {r['answer_preview']} |"
        )
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    result = evaluate()
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, ensure_ascii=False, indent=2))
    report = write_report(result)
    print(f"\n报告已写入: {report}")
