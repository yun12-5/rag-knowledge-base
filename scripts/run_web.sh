#!/usr/bin/env bash
# 一键启动完整服务（FastAPI + Streamlit）
# 用法: bash scripts/run_web.sh
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo "启动 FastAPI 后端: http://localhost:8000/docs"
uvicorn app.api:app --host 0.0.0.0 --port 8000 &

echo "启动 Streamlit 前端: http://localhost:8501"
streamlit run app/ui.py
