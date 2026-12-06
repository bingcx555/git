# Changelog

All notable changes to AgentLoom (灵织) are documented here.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-12-06

首个公开版本：可运行、可测试的 Agent 基础设施骨架。

### Added

- 项目骨架：Python ≥3.11、Pydantic v2、Typer，`uv` 管理依赖与 `uv.lock`，src 布局与 `agentloom` 命令入口，Apache-2.0 许可证。
- 核心模型：`Message` / `MessageRole`（不可变、拒空白）、`RunEvent` / `EventType`（不可变、JSON payload 校验）、`Plan` / `PlanStep`（依赖只能指向先前步骤、ID 唯一）、`RunTrace`（同源校验、JSON Lines 导出）。
- 核心协议：`Tool`、`Memory`、`Planner`、`Agent`、`Model`（`runtime_checkable` Protocol，core 不依赖任何厂商）。
- 确定性实现：`InMemoryMemory`、`SimplePlanner` / `SimpleAgent`、`EchoModel`（无网络、无密钥）。
- 注册表：`ToolRegistry` / `MemoryRegistry` / `PlannerRegistry` / `ModelRegistry`（按名注册、`register`/`register_factory`、重复名报错、缺失名列出可用项）。
- 本地运行器：`LocalRunner.run` / `run_plan`，结构化事件轨迹，失败事件后向上抛出异常。
- CLI：`agentloom --version`、`run`（`--trace`）、`plan`（JSON）、`components`、`echo`。
- 示例：`minimal_tool.py`、`minimal_agent.py`、`run_with_trace.py`、`minimal_model.py`。
- CI：GitHub Actions 多版本（3.11/3.12/3.13）运行 ruff、mypy、pytest 与 CLI 冒烟。

### Notes

- 本版本不包含：厂商模型适配器、FastAPI 运行器、MkDocs 文档站、多 Agent 编排、持久化记忆、RAG。
- `gh` 尚未在开发机 PATH 中安装；Release 通过 GitHub API/MCP 流程发布，日常推送走已配置的凭据助手。
