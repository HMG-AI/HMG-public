---
sidebar_position: 2
---

# 快速上手

## 安装 HMG

[HMG CLI v1.8.2-rc.3](https://github.com/HMG-AI/HMG-public/releases/tag/v1.8.2-rc.3) · Linux x86_64 · macOS ARM64 · Windows x86_64

最新 CLI 候选版仅支持在新目录中使用空库全新安装。此版本未提供正式发行签名，不支持升级或迁移。

### macOS / Linux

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

### Windows PowerShell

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

## 验证安装

确认版本为 `1.8.2-rc.3`。下文用 `hmg` 代指以下隔离启动器，执行时请替换为对应平台的启动命令。

**macOS / Linux**

```bash
"$HOME/HMG-1.8.2-rc.3/hmg" version
```

**Windows PowerShell**

```powershell
& "$env:USERPROFILE\HMG-1.8.2-rc.3\hmg.ps1" version
```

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
- 如需回退，停止使用这个启动器即可。数据库保存在安装目录内，请勿删除该目录。

---

下一章 → [日常使用指南](daily-usage.md)
