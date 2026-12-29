---
sidebar_position: 2
---

# クイックスタート

## HMG のインストール

[HMG CLI v1.8.2-rc.3](https://github.com/HMG-AI/HMG-public/releases/tag/v1.8.2-rc.3) · Linux x86_64 · macOS ARM64 · Windows x86_64

最新の CLI リリース候補は、新しいディレクトリに空のデータベースでインストールしてください。正式なリリース署名はありません。アップグレードやデータ移行には対応していません。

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

## インストールの確認

バージョンが `1.8.2-rc.3` であることを確認してください。以降の例では、`hmg` をお使いの環境に合った次の専用ランチャーに置き換えてください。

**macOS / Linux**

```bash
"$HOME/HMG-1.8.2-rc.3/hmg" version
```

**Windows PowerShell**

```powershell
& "$env:USERPROFILE\HMG-1.8.2-rc.3\hmg.ps1" version
```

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
- 元の環境に戻すには、このランチャーの使用を停止します。インストール先にはデータベースがあるため、ディレクトリを削除しないでください。

---

次の章 → [日常利用ガイド](daily-usage.md)
