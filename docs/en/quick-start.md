---
sidebar_position: 2
---

# Quick start

## Install HMG

For a new installation, download the script for your platform from the [v1.7.8 release](https://github.com/HMG-AI/HMG-public/releases/tag/v1.7.8) into an empty directory. Read it before running it from that directory. If you use a private or custom build, compare versions and back up your store and configuration first. A public installer could overwrite local changes.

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

For a manual CLI download, choose the archive for your operating system and CPU. Check its SHA-256 against `SHA256SUMS.txt` from the same release. That file covers the CLI archives. Verify installer scripts separately.

## Check the installation

The installer detects your platform, configures `PATH`, prepares the runtime and starts the background service. On Windows, wait for any deferred switch to finish. Open a fresh terminal in your test project.

```bash
hmg version
hmg doctor
hmg daemon status
git branch --show-current
```

`hmg doctor` checks the core, store and integrations. On a new installation it may list agents you have yet to connect. If runtime setup is incomplete, preview the changes with `hmg setup --dry-run`. Run `hmg setup` only if a repair is needed, then repeat the checks. See [Install failure](troubleshooting.md#install-failure).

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
- `hmg update` starts an update to the public release. To specify an installer source, use `hmg update --installer-url <URL>` with a verified official URL.
- To uninstall, remove the HMG program files and their entry in `PATH`. A separately stored memory database remains on disk.

---

Next → [Daily usage guide](daily-usage.md)
