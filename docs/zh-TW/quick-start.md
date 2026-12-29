---
sidebar_position: 2
---

# 快速上手

## 安裝 HMG

[HMG CLI v1.8.2-rc.3](https://github.com/HMG-AI/HMG-public/releases/tag/v1.8.2-rc.3) · Linux x86_64 · macOS ARM64 · Windows x86_64

最新 CLI 候選版僅支援在新目錄中使用空白資料庫全新安裝。此版本未提供正式發行簽章，不支援升級或移轉。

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

## 驗證安裝

確認版本為 `1.8.2-rc.3`。下文以 `hmg` 代表下方的獨立啟動器，執行時請換成適用於您平台的啟動指令。

**macOS / Linux**

```bash
"$HOME/HMG-1.8.2-rc.3/hmg" version
```

**Windows PowerShell**

```powershell
& "$env:USERPROFILE\HMG-1.8.2-rc.3\hmg.ps1" version
```

## 連接 Agent

以 Codex 為例，在專案目錄中先預覽設定變更。

```bash
hmg init --agent codex --dry-run
```

確認目標和變更後，執行 `hmg init --agent codex`，然後重新開啟 Codex。哪些步驟會自動執行，取決於宿主程式和設定。其他 Agent 的連接方式請參閱[整合](integration.md)。

## 寫入、查詢與修正決定

請使用獨立的測試專案和測試記憶庫。以下指令會寫入實際紀錄。先儲存匯出格式和編碼，記下傳回的紀錄 ID，再檢查是否能查到 CSV。

```bash
hmg memorize "報表以 CSV 格式匯出，編碼為 UTF-8。" --source quick-start
hmg recall "報表的匯出格式和編碼是什麼？"
```

現在匯入端要求每行一個 JSON 物件。將 `ATOM_ID` 換成剛才的紀錄 ID，使用 `replace` 寫入完整的新決定，保留編碼要求。

```bash
hmg correct ATOM_ID --action replace --reason "匯入端逐行讀取 JSON 物件" --new-content "報表以 JSON Lines 格式匯出，編碼為 UTF-8。"
```

在同一專案、相同 Git 分支和相同測試記憶庫中開啟新工作階段，再次查詢。

```bash
hmg recall "報表的匯出格式和編碼是什麼？"
```

確認目前格式為 JSON Lines，編碼仍是 UTF-8。如果查無結果或仍顯示 CSV 為現行格式，請先檢查記憶庫、分支與修正結果，再繼續開發。

## 帳號與維護

- 基本記憶功能不需登入。`hmg login` 會連線驗證帳號和方案。
- 若要回復原本的環境，停止使用這個啟動器即可。資料庫存放在安裝目錄內，請勿刪除該目錄。

---

下一章 → [日常使用指南](daily-usage.md)
