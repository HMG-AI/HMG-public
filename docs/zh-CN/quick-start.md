---
sidebar_position: 2
---

# 快速上手

## 安装 HMG

首次安装时，从[官方发布页 v1.7.8](https://github.com/HMG-AI/HMG-public/releases/tag/v1.7.8)选择与你的系统匹配的脚本，下载到空目录。先阅读脚本，确认后再从该目录执行。若已有私有构建或定制版，先核对版本、备份记忆库与配置。公开安装器可能覆盖本地修改。

### macOS / Linux

```bash
HMG_RELEASE_BASE_URL=https://github.com/HMG-AI/HMG-public/releases/download/v1.7.8 sh ./install.sh v1.7.8
```

### Windows PowerShell

```powershell
powershell.exe -NoProfile -Command {
    $env:HMG_RELEASE_BASE_URL = 'https://github.com/HMG-AI/HMG-public/releases/download/v1.7.8'
    .\install.ps1
}
```

手动下载 CLI 压缩包时，按操作系统和处理器架构选择文件，用同一版本的 `SHA256SUMS.txt` 核对压缩包的 SHA-256。该文件列出的是 CLI 压缩包的摘要，安装脚本需要单独核验。

## 验证安装

官方安装器会检测平台、配置 `PATH`、准备运行环境并启动后台服务。Windows 若提示延后切换，请等待切换完成。然后在测试项目中打开新终端。

```bash
hmg version
hmg doctor
hmg daemon status
git branch --show-current
```

`hmg doctor` 检查核心组件、记忆库和集成。首次安装时，尚未接入的 Agent 可能会出现在提示中。如果运行环境未配置完整，先用 `hmg setup --dry-run` 预览，仅在需要修复时执行 `hmg setup`，然后重复上述检查。参见[安装失败](troubleshooting.md#install-failure)。

## 接入 Agent

在项目目录中以 Codex 为例，先预览配置变更。

```bash
hmg init --agent codex --dry-run
```

确认目标和改动后，执行 `hmg init --agent codex` 并重新打开 Codex。自动执行哪些步骤取决于宿主和配置。其他 Agent 的接入方式见[集成](integration.md)。

## 写入、召回和修正决定

请使用独立的测试项目和测试库。下面的命令会写入真实记录。先保存导出格式与编码，记下返回的记录 ID，再检查是否能查到 CSV。

```bash
hmg memorize "报表以 CSV 格式导出，编码为 UTF-8。" --source quick-start
hmg recall "报表的导出格式和编码是什么？"
```

现在导入端要求每行一个 JSON 对象。把 `ATOM_ID` 替换为刚才的记录 ID，用 `replace` 写出完整的新决定，保留编码约束。

```bash
hmg correct ATOM_ID --action replace --reason "导入端按行读取 JSON 对象" --new-content "报表以 JSON Lines 格式导出，编码为 UTF-8。"
```

在同一项目、同一 Git 分支、同一测试库中开启新会话，再次查询。

```bash
hmg recall "报表的导出格式和编码是什么？"
```

确认当前格式为 JSON Lines，编码仍为 UTF-8。若结果为空或仍以 CSV 为准，先检查记忆库、分支和纠正结果，再继续开发。

## 账号与维护

- 基础记忆功能无需登录。`hmg login` 会联网验证账号及套餐。
- `hmg update` 会启动公开版本的更新流程。需要指定安装源时，可用 `hmg update --installer-url <URL>`，仅使用已核实的官方地址。
- 卸载时，移除 HMG 程序及其 `PATH` 条目。独立存放的记忆库会保留。

---

下一章 → [日常使用指南](daily-usage.md)
