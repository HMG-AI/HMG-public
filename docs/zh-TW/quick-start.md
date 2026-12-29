---
sidebar_position: 2
---

# 快速上手

## 安裝 HMG

首次安裝時，請從[官方發行頁面 v1.7.8](https://github.com/HMG-AI/HMG-public/releases/tag/v1.7.8)下載適用於作業系統的指令碼，存到空白資料夾。先檢閱指令碼，再從該資料夾執行。若已使用內部建置或客製化版本，請先核對版本、備份記憶庫與設定。公開安裝程式可能會覆寫本機變更。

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

手動下載 CLI 壓縮檔時，請依作業系統和處理器架構選擇檔案，並使用同一版本的 `SHA256SUMS.txt` 核對壓縮檔的 SHA-256。該檔案列出的是 CLI 壓縮檔的雜湊值，安裝指令碼需另行驗證。

## 驗證安裝

官方安裝程式會偵測平台、設定 `PATH`、準備執行環境並啟動背景服務。Windows 若提示延後切換，請等到切換完成。接著在測試專案中開啟新的終端機。

```bash
hmg version
hmg doctor
hmg daemon status
git branch --show-current
```

`hmg doctor` 會檢查核心元件、記憶庫與整合狀態。首次安裝時，可能會提示某些 Agent 尚未連接。若執行環境設定不完整，請先用 `hmg setup --dry-run` 預覽，僅在需要修復時執行 `hmg setup`，再重複上述檢查。請參閱[安裝失敗](troubleshooting.md#install-failure)。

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
- `hmg update` 會啟動公開版本的更新流程。若需指定安裝來源，請使用 `hmg update --installer-url <URL>`，並確認網址來自官方。
- 解除安裝時，請移除 HMG 程式和對應的 `PATH` 項目。獨立存放的記憶庫會保留。

---

下一章 → [日常使用指南](daily-usage.md)
