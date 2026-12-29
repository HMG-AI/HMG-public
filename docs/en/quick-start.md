---
sidebar_position: 2
---

# Quick start

## Install HMG

[HMG CLI v1.8.2-rc.3](https://github.com/HMG-AI/HMG-public/releases/tag/v1.8.2-rc.3) · Linux x86_64 · macOS ARM64 · Windows x86_64

Install the latest CLI candidate in a new directory with an empty database. This build has no production release signature and does not support upgrades or migration.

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

## Check the installation

Check for `1.8.2-rc.3`. In the examples below, replace `hmg` with the isolated launcher for your platform.

**macOS / Linux**

```bash
"$HOME/HMG-1.8.2-rc.3/hmg" version
```

**Windows PowerShell**

```powershell
& "$env:USERPROFILE\HMG-1.8.2-rc.3\hmg.ps1" version
```

## Connect an agent

For Codex, preview the configuration changes from the project directory.

```bash
hmg init --agent codex --dry-run
```

Check the target and proposed changes. If they look right, run `hmg init --agent codex` and reopen Codex. Automation depends on the host and its configuration. For other agents, see [Integration](integration.md).

## Save, recall and correct a decision

Use a separate test project and store. These commands create a persistent record. Save the report format and encoding, keep the returned record ID and check that the query finds CSV.

```bash
hmg memorize "Export reports as CSV encoded in UTF-8." --source quick-start
hmg recall "What format and encoding do we use to export reports?"
```

The importer now requires one JSON object per line. Replace `ATOM_ID` with the ID you saved. Include the unchanged encoding in the replacement text.

```bash
hmg correct ATOM_ID --action replace --reason "The importer reads one JSON object per line" --new-content "Export reports as JSON Lines encoded in UTF-8."
```

Start a new session in the same project, Git branch and test store. Run the query again.

```bash
hmg recall "What format and encoding do we use to export reports?"
```

Check that the current format is JSON Lines and the encoding is still UTF-8. If the answer is missing or still calls for CSV, inspect the store, branch and correction result before proceeding.

## Account and maintenance

- Basic memory features work without signing in. `hmg login` verifies your account and plan online.
- To roll back, stop using this launcher. Keep the installation directory because it contains your database.

---

Next → [Daily usage guide](daily-usage.md)
