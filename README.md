<p align="center">
  <a href="https://hmg2ai.com/">
    <img src="docs/assets/hmg-banner.png" alt="HMG · Holographic Memory Graph" width="100%" />
  </a>
</p>

<p align="center">
  <a href="README.zh-CN.md">简体中文</a> · <a href="https://hmg2ai.com/">Website</a> · <a href="https://hmg2ai.com/playground">Playground</a> · <a href="#quick-start">Install CLI</a> · <a href="https://docs.hmg2ai.com/">Docs</a> · <a href="docs/README.md">Languages</a>
</p>

<p align="center">
  <strong>Download HMG CLI v1.8.2-rc.3 · Latest release candidate · Fresh installs only</strong><br />
  <a href="https://github.com/HMG-AI/HMG-public/releases/download/v1.8.2-rc.3/hmg-1.8.2-rc.3-x86_64-pc-windows-msvc.zip"><strong>Windows x86_64</strong> (ZIP)</a> · <a href="https://github.com/HMG-AI/HMG-public/releases/download/v1.8.2-rc.3/hmg-1.8.2-rc.3-x86_64-unknown-linux-gnu.tar.gz"><strong>Linux x86_64</strong> (tar.gz)</a> · <a href="https://github.com/HMG-AI/HMG-public/releases/download/v1.8.2-rc.3/hmg-1.8.2-rc.3-aarch64-apple-darwin.tar.gz"><strong>macOS ARM64</strong> (tar.gz)</a>
</p>

<p align="center">
  <a href="#quick-start"><strong>Install CLI</strong></a> · Use a new directory and an empty database. No upgrades or migrations. <a href="https://github.com/HMG-AI/HMG-public/releases/tag/v1.8.2-rc.3">Release notes and SHA-256</a>
</p>

# Pick up where the last coding session ended

HMG (Holographic Memory Graph) keeps project decisions, corrections and unfinished work together by Git branch. When you switch sessions or coding agents, the next agent can check what changed, why it changed and what still needs testing.

[Quick start](#quick-start) · [Connect an agent](#connect-an-agent) · [Python](sdk-python/) · [TypeScript](sdk-ts/) · [MCP](mcp/)

## Quick start

**[Windows x86_64](#windows) · [Linux x86_64 and macOS ARM64](#linux-and-macos) · [Full installation guide](docs/en/quick-start.md#install-hmg)**

Copy and run the entire first block for your platform. The installer verifies SHA-256, creates `HMG-1.8.2-rc.3` in your home directory and initializes an empty store. It leaves your `PATH` and configuration unchanged. This candidate supports fresh installs only and has no production release signature.

### Windows

On Windows x86_64, open 64-bit PowerShell. You don't need administrator privileges.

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

Check the installed version.

```powershell
& "$env:USERPROFILE\HMG-1.8.2-rc.3\hmg.ps1" version
```

### Linux and macOS

On Linux x86_64 or an Apple silicon Mac, open a terminal and run this as a regular user without `sudo`.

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

Check the installed version.

```bash
"$HOME/HMG-1.8.2-rc.3/hmg" version
```

### Connect an agent

Look for `hmg 1.8.2-rc.3-community (build b351b136)`. In a test project, preview the Codex setup for your platform. This step leaves your configuration unchanged.

**Windows PowerShell**

```powershell
& "$env:USERPROFILE\HMG-1.8.2-rc.3\hmg.ps1" init --agent codex --dry-run
```

**Linux and macOS**

```sh
"$HOME/HMG-1.8.2-rc.3/hmg" init --agent codex --dry-run
```

Review the proposed changes and follow the [integration guide](docs/en/integration.md) to connect your agent.

## Follow one decision across sessions

Yesterday, your team switched a report exporter from CSV to JSON Lines. Today, a new agent opens the branch. **Does the UTF-8 requirement still apply? Has anyone tested multiline fields?** [Try the two-session handoff](examples/continuity.md) to see how the agent can check both.

![In the report exporter, CSV changes to JSON Lines. UTF-8 stays in force. The next session still needs to test multiline fields.](docs/assets/continuity.svg)

| When | What the agent needs | HMG operation |
| --- | --- | --- |
| The team picks a format | Save “CSV, encoded as UTF-8” and keep its record ID. | `memory_memorize` |
| The importer changes | Replace that record with “JSON Lines, encoded as UTF-8”. Record why. | `memory_correct` |
| Work pauses | Leave the multiline-field test explicitly pending. | `memory_handoff` |
| A new session starts | Check the branch, read the brief and verify the decision and its history before editing. | `memory_agent_brief` · `memory_recall` · `memory_history` |

[Walk through both sessions with the actual tool inputs →](examples/continuity.md)

A handoff records what the sender reported. Verify the checkout and test results before marking work complete. Hosts differ in which tools and lifecycle hooks they enable. Check the [integration guide](docs/en/integration.md) for your agent.

## Build an integration

| Goal | Start here |
| --- | --- |
| Connect an MCP host | [Community tools](mcp/) · [JSON schemas](mcp/schemas/tools.json) · [Adapter examples](examples/agent-adapter/) |
| Call the HTTP interface | [Python client](sdk-python/) · [TypeScript client](sdk-ts/) · [Examples](examples/) · [OpenAPI](openapi/hmg-server.yaml) |
| Implement compatible types | [Specification](spec/) · [Rust protocol](protocol/) · [Conformance tests](certification/) |
| Explore an adapter | [Pi](pi-agent/) · [Hermes](adapters/templates/hermes/) · [OpenClaw](adapters/templates/openclaw/) · [VS Code](adapters/templates/vscode/) |
| Inspect distribution details | [Public manifest](public-manifest.json) · [Release history](https://github.com/HMG-AI/HMG-public/releases) · [Provenance](release-provenance/) |

The [Community MCP schema](mcp/schemas/tools.json) describes eight tools. The set advertised by a particular host can vary. SDK packages and CLI releases also have separate versions. Use the matching package documentation when integrating.

## Documentation and support

[All languages](docs/) · [Daily usage](docs/en/daily-usage.md) · [CLI reference](docs/en/cli-reference.md) · [FAQ](docs/en/faq.md) · [Website](https://hmg2ai.com/)

[Report an issue](https://github.com/HMG-AI/HMG-public/issues/new/choose) with a minimal reproduction and redacted output. Follow the [security policy](SECURITY.md) for vulnerabilities. See [Contributing](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md) before submitting changes.

## License

The public protocol, SDKs, specifications, documentation and certification materials use [Apache-2.0](LICENSE). The [Community license](LICENSE-COMMUNITY) covers the distributed Community binary. HMG's memory engine is proprietary.

Copyright © HOLOGRAPH LABS INC.
