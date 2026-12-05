# dsh-github

基于 [DeepSeek Harness (DSH)](https://github.com/deepseek-ai) 的 GitHub 集成工作区，包含 GitHub MCP 插件与 GitHub CLI 工作流 Skill 的本地配置。

## 简介

本仓库用于集中管理 DSH 侧的 GitHub 能力：

- **GitHub MCP 插件**：通过 npm 源安装 `dsh-github-mcp`，把 GitHub 官方 MCP server 接入 DSH，以 `mcp__github__*` 形式暴露仓库、Issue、PR 等工具。
- **GitHub CLI 工作流 Skill**：位于 `.dsh/skills/github-cli-workflow`，提供本地 shell 下执行 GitHub 操作的规范与前置检查脚本。

## 目录结构

```text
.
├─ .dsh/
│  └─ skills/
│     └─ github-cli-workflow/   # GitHub CLI 工作流 Skill（submodule）
├─ README.md
└─ .gitignore
```

## 插件安装

插件以 **npm 源**安装（不是 GitHub 源）：

```powershell
plugin_manager install_bundle dsh-github-mcp
```

当前 profile 中生效的版本为 `dsh-github-mcp@0.4.0`。

### 配置

在 DSH 界面进入 **设置 → GitHub MCP**：

| 配置项 | 说明 |
| --- | --- |
| Token | GitHub PAT，写入 DSH 凭据中心后自动重连，无需重启 |
| Toolsets | 启用的工具集，如 `repos`、`issues` |
| Read-only | 只读模式下仅允许查询类操作 |
| serverName | 工具命名空间前缀，默认 `github` |

非密钥配置保存后即时生效；只有更换运行环境或调整插件包版本时才需要重启 DSH。

### 状态自检

```text
github_token_status
```

该工具纯本地运行：返回 Token 是否已配置、来源（文件 / 环境变量）、是否可写，以及当前 MCP 连接状态；**不会解析、返回或记录 Token 明文**。

## Skill 使用

`github-cli-workflow` Skill 覆盖以下流程：

- GitHub CLI 一次性设备登录
- keyring / credential-store 保存凭据
- `git credential` 配置与 clone / commit / push
- Pull Request、Release、workflow scope
- 远端重命名与安全的 Token 处理规范

本地前置检查脚本：

```powershell
pwsh -File .dsh/skills/github-cli-workflow/scripts/gh-preflight.ps1
```

## 安全约定

- Token 只存放在 DSH 凭据中心（`~/.dsh/.credentials.yaml`），**不写入仓库、提交信息、README 或命令行**。
- 不把 `.env`、Cookie、证书等敏感文件提交到 Git。
- 不在聊天或日志中回显 Token 明文。
- 优先使用 `git` / `gh` 完成操作，不使用浏览器自动化。

## License

MIT
