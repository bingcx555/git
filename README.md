# 灵织 / AgentLoom

AgentLoom 是一个面向 Agent 构建、编排与工具连接的开源框架与工具链。它不是 Agent 客户端，
也不是某个具体 AI 应用，而是给开发者用来构建、组合、运行、观测和评测 Agent 的基础设施。

## 核心目标

1. 提供统一的 Agent 抽象：模型、工具、记忆、规划、执行循环。
2. 提供工具链：CLI、配置、插件、协议适配、运行器、可观测性。
3. 提供编排能力：单 Agent、多 Agent、工作流、依赖与并行。
4. 保持轻量、可组合、可扩展，不做大而全平台。
5. 每个阶段都必须可运行、可测试、可文档化。

## 当前状态（0.1.0 首版）

v0.1.0 交付可运行、可测试的核心骨架（协议、确定性实现、注册表、运行器、CLI、CI），
后续能力按 issue 小步扩展，变更记录见 [CHANGELOG.md](CHANGELOG.md)：

- `pyproject.toml`：Python ≥3.11、Pydantic v2、Typer，`uv` 管理依赖与锁文件；
- `agentloom.core.events`：结构化运行事件 `RunEvent` / `EventType`（不可变、JSON 可序列化）；
- `agentloom.core.messages`：对话消息 `Message` / `MessageRole`；
- `agentloom.core.protocols.Tool`：工具协议（`name` / `description` / `async invoke`）；
- `agentloom.core.protocols.Memory` + `agentloom.memory.InMemoryMemory`：短期记忆协议与内存实现；
- `agentloom.core.plans`：`Plan` / `PlanStep`（依赖必须是已出现的步骤，禁止重复 ID）；
- `agentloom.core.protocols.Planner` / `Agent` + `agentloom.agents.SimplePlanner` / `SimpleAgent`：最小确定性实现（无模型厂商依赖）；
- `agentloom.registry`：`ToolRegistry` / `MemoryRegistry` / `PlannerRegistry` / `ModelRegistry` 按名注册与查找（重复名报错、缺失名列出可用项）；
- `agentloom.core.protocols.Model` + `agentloom.models.EchoModel`：聊天补全协议与确定性回显适配器（无网络、无密钥，适合测试与示例）；
- `agentloom.core.traces` + `agentloom.runners.LocalRunner`：结构化运行轨迹（`RunTrace`，可导出 JSON Lines）与本地运行器（`run` / `run_plan`，失败事件后向上抛出）；
- `agentloom.cli`：Typer 命令行（`--version`、`run`、`plan`、`components`、`echo`、`web`）；
- `agentloom.web`：FastAPI 可选运行器 + 简洁高级单页图形控制台（Agent 运行 / 计划 / Echo 三模式，右侧事件轨迹）；
- `examples/minimal_tool.py`、`examples/minimal_agent.py`、`examples/run_with_trace.py`、`examples/minimal_model.py`、测试集。

暂不包含：厂商模型适配器、MkDocs 文档站。
这些按后续任务逐个落地；如需变更已有公共接口，先写 ADR。

## 快速开始

```powershell
uv sync
uv run agentloom --version
uv run agentloom run "ship the feature"
uv run agentloom run "ship the feature" --trace
uv run agentloom plan "ship the feature"
uv run agentloom components
uv run agentloom echo "hello loom"
uv sync --extra server
uv run agentloom web --host 127.0.0.1 --port 8000
uv run python examples/minimal_tool.py
uv run python examples/minimal_agent.py
uv run python examples/run_with_trace.py
uv run python examples/minimal_model.py
```

## 开发

```powershell
uv run ruff check .
uv run mypy
uv run pytest
```

提交信息使用 [Conventional Commits](https://www.conneventionalcommits.org/)，
每个PR保持小而聚焦。CI（`.github/workflows/ci.yml`）在 Python 3.11/3.12/3.13 上
运行 ruff + mypy + pytest，并做 CLI 冒烟。

## 架构原则

- 核心与适配器分离：`core` 不依赖具体模型厂商、具体工具和具体存储。
- 协议优先：清晰的 Tool / Agent / Memory / Planner / Runner / Event 接口。
- 插件化：模型、工具、记忆、运行器都通过注册表加载（规划中）。
- 可观测：每次运行产生结构化事件与轨迹（`RunEvent`）。
- 安全默认：高风险工具调用必须支持人工确认策略（规划中）。
- 不过度设计：MVP 只实现必要抽象，后续按 issue 扩展。

## 技术栈

Python 3.11+ · Pydantic v2 · asyncio · Typer · FastAPI（可选运行器）·
pytest + pytest-asyncio · ruff + mypy · uv · MkDocs Material · GitHub Actions

## License

Apache-2.0，见 [LICENSE](LICENSE)。
