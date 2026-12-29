<p align="center">
  <a href="https://hmg2ai.com/">
    <img src="docs/assets/hmg-banner.png" alt="HMG · Holographic Memory Graph" width="100%" />
  </a>
</p>

<p align="center">
  <a href="README.md">English</a> · <a href="https://hmg2ai.com/">官网</a> · <a href="https://hmg2ai.com/playground">在线体验</a> · <a href="#快速上手">一键安装</a> · <a href="https://docs.hmg2ai.com/">开发文档</a> · <a href="docs/README.md">多语言文档</a>
</p>

<p align="center">
  <strong>HMG CLI v1.8.2-rc.3 最新候选版下载 · 仅支持全新安装</strong><br />
  <a href="https://github.com/HMG-AI/HMG-public/releases/download/v1.8.2-rc.3/hmg-1.8.2-rc.3-x86_64-pc-windows-msvc.zip"><strong>Windows x86_64</strong> (ZIP)</a> · <a href="https://github.com/HMG-AI/HMG-public/releases/download/v1.8.2-rc.3/hmg-1.8.2-rc.3-x86_64-unknown-linux-gnu.tar.gz"><strong>Linux x86_64</strong> (tar.gz)</a> · <a href="https://github.com/HMG-AI/HMG-public/releases/download/v1.8.2-rc.3/hmg-1.8.2-rc.3-aarch64-apple-darwin.tar.gz"><strong>macOS ARM64</strong> (tar.gz)</a>
</p>

<p align="center">
  <a href="#快速上手"><strong>一键安装</strong></a> · 请使用新目录和空数据库，不支持覆盖升级或迁移旧库。 <a href="https://github.com/HMG-AI/HMG-public/releases/tag/v1.8.2-rc.3">发行说明与 SHA-256</a>
</p>

# 会话结束，工作接着走

HMG（Holographic Memory Graph）按项目和 Git 分支保存决定、纠正记录与待办。换一个会话或编程助手，仍能查到上次改了什么、为什么改，还有哪些测试没跑。

[快速上手](#快速上手) · [接入 Agent](#接入-agent) · [Python](sdk-python/) · [TypeScript](sdk-ts/) · [MCP](mcp/)

## 快速上手

**[Windows x86_64](#windows) · [Linux x86_64 和 macOS ARM64](#linux-和-macos) · [完整安装指南](docs/zh-CN/quick-start.md#安装-hmg)**

选择你的平台，复制并运行第一段完整命令。安装器会校验 SHA-256，在用户主目录下新建 `HMG-1.8.2-rc.3` 并初始化空库，保留现有 `PATH` 和配置。此候选版未提供正式发行签名，仅支持全新安装。

### Windows

在 Windows x86_64 上打开 64 位 PowerShell，无需管理员权限。

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $f = Join-Path ([IO.Path]::GetTempPath()) ("hmg-" + [guid]::NewGuid() + ".ps1")
    try {
        Invoke-WebRequest -UseBasicParsing -Uri 'https://raw.githubusercontent.com/HMG-AI/HMG-public/5b5757a5a1ada2861f82cfc9188e4f9bb327982a/scripts/install.ps1' -OutFile $f
        if ((Get-FileHash -LiteralPath $f -Algorithm SHA256).Hash -ne '8e565c1524dcba04dc5c129f422ce496272eac0941ae9278a70b75fe552fa864') { throw 'SHA-256 mismatch' }
        & $f
    } finally {
        if (Test-Path -LiteralPath $f) { Remove-Item -LiteralPath $f }
    }
}
```

安装完成后，核对版本。

```powershell
& "$env:USERPROFILE\HMG-1.8.2-rc.3\hmg.ps1" version
```

### Linux 和 macOS

在 Linux x86_64 或搭载 Apple 芯片的 Mac 上打开终端，以普通用户运行。请勿使用 `sudo`。

```bash
(
  set -eu
  f=$(mktemp)
  trap 'rm -f "$f"' EXIT
  curl -qfsSL --proto '=https' -o "$f" https://raw.githubusercontent.com/HMG-AI/HMG-public/5b5757a5a1ada2861f82cfc9188e4f9bb327982a/scripts/install.sh
  if command -v sha256sum >/dev/null; then sum=$(sha256sum <"$f"); else sum=$(shasum -a 256 <"$f"); fi
  [ "${sum%% *}" = d6717f7111a4c2b6deeb6bd88f517461d400a1ab4a781dc8637f00d921724c22 ] || exit 1
  sh "$f"
)
```

安装完成后，核对版本。

```bash
"$HOME/HMG-1.8.2-rc.3/hmg" version
```

### 接入 Agent

版本输出应为 `hmg 1.8.2-rc.3-community (build b351b136)`。在练习项目中运行对应命令，预览 Codex 配置变更。此步骤不会写入配置。

**Windows PowerShell**

```powershell
& "$env:USERPROFILE\HMG-1.8.2-rc.3\hmg.ps1" init --agent codex --dry-run
```

**Linux 和 macOS**

```sh
"$HOME/HMG-1.8.2-rc.3/hmg" init --agent codex --dry-run
```

确认预览结果后，按照[接入指南](docs/zh-CN/integration.md)完成配置。

## 一次决定变更，两个开发会话

昨天，团队把报表导出格式从 CSV 改成了 JSON Lines。今天，另一个编程助手接手这个分支。**还要用 UTF-8 吗？含换行符的字段测过了吗？** 通过[两次会话的交接演练](examples/continuity.zh-CN.md)，看看它怎样核对这两件事。

![报表格式从 CSV 改为 JSON Lines，UTF-8 编码约束保留。下一会话仍需验证含换行符的字段。](docs/assets/continuity.svg)

| 时机 | 要交代清楚的事 | 对应工具 |
| --- | --- | --- |
| 确定方案 | 记下“报表用 CSV，编码为 UTF-8”，保留记录 ID。 | `memory_memorize` |
| 导入端更改要求 | 通过原 ID 更新为“报表用 JSON Lines，编码为 UTF-8”，写明原因。 | `memory_correct` |
| 结束这一会话 | 明确记录尚未验证含换行符的字段。 | `memory_handoff` |
| 下一会话开始 | 核对分支，读取摘要和变更依据，再检查工作区。 | `memory_agent_brief` · `memory_recall` · `memory_history` |

[按真实工具参数走一遍完整交接 →](examples/continuity.zh-CN.md)

交接记录保留的是上次会话的陈述。判断工作是否完成，还要核对实际文件和测试结果。自动触发的环节取决于宿主和接入配置，详见[集成指南](docs/zh-CN/integration.md)。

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
