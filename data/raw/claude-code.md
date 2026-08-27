# Claude Code 入门

## 什么是 Claude Code

Claude Code 是 Anthropic 官方推出的命令行 AI 编程工具，它可以直接在终端里读取、编辑项目文件，运行测试，并通过自然语言指令帮助开发者完成软件工程任务。

## 安装与启动

Claude Code 需要 Node.js 18+ 环境，通过 npm 全局安装：

```bash
npm install -g @anthropic-ai/claude-code
```

安装后在项目目录运行 `claude` 即可启动交互式会话。通过 `claude --version` 可以检查版本号。

## 常用命令

Claude Code 提供了一系列斜杠命令（Slash Command）：

- `/init`：初始化项目，生成 CLAUDE.md 项目说明文件
- `/plan`：进入规划模式，先设计实现方案再执行
- `/write` / `/edit`：创建和修改文件
- `/test` / `/fix` / `/debug`：运行测试、修复问题、调试
- `/review`：代码审查
- `/refactor` / `/simplify`：重构与简化代码
- `/compact`：压缩对话上下文，节省 token

## 如何用 Claude Code 开发 RAG 项目

在 RAG 项目开发中，Claude Code 可以：

1. 用 `/plan` 先设计 RAG 流水线的架构，明确每个模块的职责。
2. 用 `/write` 快速生成切分、向量化、检索等模块的代码骨架。
3. 用 `/test` 运行单元测试，用 `/fix` 自动修复失败用例。
4. 用 `/review` 做代码审查，用 `/refactor` 提升代码质量。

## 与 DeepSeek 结合

Claude Code 通过 CC Switch 工具可以在多个模型后端之间切换。配置 DeepSeek 的 API Key 后，可以把 LLM 后端从 Claude 切换到 DeepSeek，从而降低使用成本，同时保留 Claude Code 的完整 Agent 工作流。
