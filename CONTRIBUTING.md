# 贡献指南

感谢你参与本项目！请遵循以下规范：

## 开发流程

1. 从 `main` 分支创建功能分支：`git checkout -b feature/xxx`
2. 完成代码后先本地跑通测试：`python -m pytest tests/ -v`
3. 提交并推送到远端，发起 Pull Request（附上改动说明）
4. 至少 1 人 Review 通过后合并

## 代码规范

- Python 3.10+，遵循 PEP8
- 新功能必须配套单元测试（`tests/`）
- 模块职责单一，配置统一放 `src/config.py`
- 注释使用中文，说明"为什么"而非"是什么"

## 提交信息格式

```
feat: 新增 xxx 功能
fix: 修复 xxx 问题
docs: 更新文档
refactor: 重构代码
test: 新增测试
```
