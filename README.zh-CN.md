<p align="center">
  <a href="https://hmg2ai.com/">
    <img src="docs/assets/hmg-banner.png" alt="HMG · Holographic Memory Graph" width="100%" />
  </a>
</p>

<p align="center">
  <a href="README.md">English</a> · <a href="https://hmg2ai.com/">官网</a> · <a href="https://hmg2ai.com/playground">在线体验</a> · <a href="https://github.com/HMG-AI/HMG-public/releases/latest">稳定版下载</a> · <a href="https://docs.hmg2ai.com/">开发文档</a> · <a href="docs/README.md">多语言文档</a>
</p>

<p align="center">
  <strong>HMG CLI v1.8.2-rc.3 预发布版下载 · 仅支持全新安装</strong><br />
  <a href="https://github.com/HMG-AI/HMG-public/releases/download/v1.8.2-rc.3/hmg-1.8.2-rc.3-x86_64-pc-windows-msvc.zip"><strong>Windows x86_64</strong> (ZIP)</a> · <a href="https://github.com/HMG-AI/HMG-public/releases/download/v1.8.2-rc.3/hmg-1.8.2-rc.3-x86_64-unknown-linux-gnu.tar.gz"><strong>Linux x86_64</strong> (tar.gz)</a> · <a href="https://github.com/HMG-AI/HMG-public/releases/download/v1.8.2-rc.3/hmg-1.8.2-rc.3-aarch64-apple-darwin.tar.gz"><strong>macOS ARM64</strong> (tar.gz)</a>
</p>

<p align="center">
  请使用新目录和空数据库，不支持覆盖升级或迁移旧库。 <a href="https://github.com/HMG-AI/HMG-public/releases/tag/v1.8.2-rc.3">发行说明与 SHA-256</a>
</p>

# 会话结束，工作接着走

HMG（Holographic Memory Graph）按项目和 Git 分支保存决定、纠正记录与待办。换一个会话或编程助手，仍能查到上次改了什么、为什么改，还有哪些测试没跑。

昨天，团队把报表导出格式从 CSV 改成了 JSON Lines。今天，另一个编程助手接手这个分支。**还要用 UTF-8 吗？含换行符的字段测过了吗？** 通过[两次会话的交接演练](examples/continuity.zh-CN.md)，看看它怎样核对这两件事。

[快速上手](#快速上手) · [接入 Agent](docs/zh-CN/integration.md) · [Python](sdk-python/) · [TypeScript](sdk-ts/) · [MCP](mcp/)

## 一次决定变更，两个开发会话

![报表格式从 CSV 改为 JSON Lines，UTF-8 编码约束保留。下一会话仍需验证含换行符的字段。](docs/assets/continuity.svg)

| 时机 | 要交代清楚的事 | 对应工具 |
| --- | --- | --- |
| 确定方案 | 记下“报表用 CSV，编码为 UTF-8”，保留记录 ID。 | `memory_memorize` |
| 导入端更改要求 | 通过原 ID 更新为“报表用 JSON Lines，编码为 UTF-8”，写明原因。 | `memory_correct` |
| 结束这一会话 | 明确记录尚未验证含换行符的字段。 | `memory_handoff` |
| 下一会话开始 | 核对分支，读取摘要和变更依据，再检查工作区。 | `memory_agent_brief` · `memory_recall` · `memory_history` |

[按真实工具参数走一遍完整交接 →](examples/continuity.zh-CN.md)

交接记录保留的是上次会话的陈述。判断工作是否完成，还要核对实际文件和测试结果。自动触发的环节取决于宿主和接入配置，详见[集成指南](docs/zh-CN/integration.md)。

## 快速上手

建议在练习项目中完成首次演练。已经使用定制版本的用户，请先核对目标版本并备份记忆库与配置，避免公开安装器覆盖现有程序。

**1. 安装 CLI。** 从[最新稳定版](https://github.com/HMG-AI/HMG-public/releases/latest)下载适合本机的安装脚本，审阅后在下载目录执行。

| 系统 | 下载 | 执行 |
| --- | --- | --- |
| macOS 或 Linux | [install.sh](https://github.com/HMG-AI/HMG-public/releases/latest/download/install.sh) | `sh ./install.sh` |
| Windows PowerShell | [install.ps1](https://github.com/HMG-AI/HMG-public/releases/latest/download/install.ps1) | `.\install.ps1` |

如需手动下载稳定版，请按系统和处理器架构选择 CLI 压缩包，再用同一发行版的 `SHA256SUMS.txt` 核对压缩包摘要。安装脚本的摘要需另看发布资产。详见[安装指南](docs/zh-CN/quick-start.md)。

**2. 检查运行状态。** 安装完成后，另开终端进入项目目录。

```sh
hmg version
hmg doctor
hmg daemon status
git branch --show-current
```

**3. 预览接入。** 以 Codex 为例，先检查拟修改的配置和生效范围。

```sh
hmg init --agent codex --dry-run
```

确认后运行 `hmg init --agent codex`，然后重新打开宿主。其他客户端见[接入指南](docs/zh-CN/integration.md)。服务未就绪时先看[故障排查](docs/zh-CN/troubleshooting.md)。

**4. 验证接续。** 在测试库中[纠正一次决定并打开新会话](examples/continuity.zh-CN.md)。检查新格式、原编码和未完成事项。结果为空或分支不符时，先核查范围。

## 开发者入口

| 目标 | 资料 |
| --- | --- |
| 集成 MCP 宿主 | [社区版工具](mcp/) · [JSON 定义](mcp/schemas/tools.json) · [适配器示例](examples/agent-adapter/) |
| 调用 HTTP 接口 | [Python](sdk-python/) · [TypeScript](sdk-ts/) · [集成示例](examples/) · [OpenAPI](openapi/hmg-server.yaml) |
| 实现兼容接口 | [规范](spec/) · [Rust 协议](protocol/) · [一致性测试](certification/) |
| 查看适配方案 | [Pi](pi-agent/) · [Hermes](adapters/templates/hermes/) · [OpenClaw](adapters/templates/openclaw/) · [VS Code](adapters/templates/vscode/) |
| 核对发行信息 | [公开清单](public-manifest.json) · [发行记录](https://github.com/HMG-AI/HMG-public/releases) · [来源凭证](release-provenance/) |

[社区版 MCP 定义](mcp/schemas/tools.json)列出八项工具。实际可调用的工具以宿主公布的清单为准。SDK 包和 CLI 分别发布，请按已安装的包版本核对接口。

## 文档、反馈和许可

[多语言文档](docs/) · [日常使用](docs/zh-CN/daily-usage.md) · [命令行参考](docs/zh-CN/cli-reference.md) · [常见问题](docs/zh-CN/faq.md) · [官网](https://hmg2ai.com/)

[提交问题](https://github.com/HMG-AI/HMG-public/issues/new/choose)时请提供最小复现步骤和脱敏日志。安全问题请按[安全政策](SECURITY.md)处理。参与项目请先阅读[贡献指南](CONTRIBUTING.md)和[行为准则](CODE_OF_CONDUCT.md)。

公开协议、SDK、规范、文档与认证材料采用 [Apache-2.0](LICENSE)。社区版二进制程序适用[社区许可](LICENSE-COMMUNITY)。记忆引擎为专有实现。

Copyright © HOLOGRAPH LABS INC.
