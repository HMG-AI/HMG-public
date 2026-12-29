---
sidebar_position: 2
---

# クイックスタート

## HMG のインストール

初めてインストールする場合は、[公式リリース v1.7.8](https://github.com/HMG-AI/HMG-public/releases/tag/v1.7.8)から環境に合ったスクリプトを空のディレクトリにダウンロードします。内容を確認してから、そのディレクトリで実行してください。社内ビルドや独自の変更を加えたバージョンをお使いの場合は、公開版で変更が上書きされるおそれがあります。事前にバージョンを比較し、ストアと設定をバックアップしてください。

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

CLI を手動でダウンロードする場合は、OS と CPU に合ったアーカイブを選びます。同じリリースの `SHA256SUMS.txt` でアーカイブの SHA-256 を照合してください。このファイルの対象は CLI アーカイブです。インストールスクリプトは別途確認してください。

## インストールの確認

公式インストーラーはプラットフォームを検出し、`PATH` の設定、実行環境の準備、バックグラウンドサービスの起動を行います。Windows で切り替えが保留された場合は、完了するまで待ちます。その後、テストプロジェクトで新しいターミナルを開きます。

```bash
hmg version
hmg doctor
hmg daemon status
git branch --show-current
```

`hmg doctor` はコア、ストア、連携状況を確認します。初回は未接続のエージェントが表示されることがあります。実行環境の準備が不完全な場合は `hmg setup --dry-run` で変更内容を確認してください。修復が必要な場合に限り `hmg setup` を実行し、上記の確認を繰り返します。[インストール失敗](troubleshooting.md#install-failure)も参照してください。

## エージェントの接続

Codex の場合は、プロジェクトのディレクトリで設定の変更内容を確認します。

```bash
hmg init --agent codex --dry-run
```

対象と変更内容に問題がなければ `hmg init --agent codex` を実行し、Codex を開き直します。自動化される手順はホストと設定によって異なります。その他のエージェントについては[連携方法](integration.md)を参照してください。

## 決定の保存、検索、修正

専用のテストプロジェクトとストアを使ってください。以下のコマンドで記録が保存されます。レポートの出力形式と文字コードを保存し、返された記録の ID を控えます。検索で CSV が見つかることを確認します。

```bash
hmg memorize "レポートは UTF-8 の CSV 形式で出力する。" --source quick-start
hmg recall "レポートの出力形式と文字コードは何ですか？"
```

取り込み側の仕様が変わり、1 行に 1 つの JSON オブジェクトが必要になりました。`ATOM_ID` を控えておいた ID に置き換えます。変更しない文字コードも含めて新しい決定を記録してください。

```bash
hmg correct ATOM_ID --action replace --reason "取り込み側が 1 行ごとに 1 つの JSON オブジェクトを読み取るため" --new-content "レポートは UTF-8 の JSON Lines 形式で出力する。"
```

同じプロジェクト、Git ブランチ、テスト用ストアで新しいセッションを開き、もう一度検索します。

```bash
hmg recall "レポートの出力形式と文字コードは何ですか？"
```

現在の形式が JSON Lines で、文字コードは UTF-8 のままであることを確認します。結果が空の場合や CSV が引き続き現行形式とされている場合は、先にストア、ブランチ、修正結果を確認してください。

## アカウントとメンテナンス

- 基本の記憶機能はログインせずに使えます。`hmg login` はアカウントとプランをオンラインで確認します。
- `hmg update` は公開版への更新を開始します。インストール元を指定する場合は、公式の URL を確認のうえ `hmg update --installer-url <URL>` を使用してください。
- アンインストールするには HMG のプログラムファイルと `PATH` の該当項目を削除します。別の場所に保存したストアは残ります。

---

次の章 → [日常利用ガイド](daily-usage.md)
