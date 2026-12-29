<p align="center">
  <a href="https://hmg2ai.com/">
    <img src="docs/assets/hmg-banner.png" alt="HMG · Holographic Memory Graph" width="100%" />
  </a>
</p>

<p align="center">
  <a href="README.zh-CN.md">简体中文</a> · <a href="https://hmg2ai.com/">Website</a> · <a href="https://hmg2ai.com/playground">Playground</a> · <a href="https://github.com/HMG-AI/HMG-public/releases/latest">Stable download</a> · <a href="https://docs.hmg2ai.com/">Docs</a> · <a href="docs/README.md">Languages</a>
</p>

<p align="center">
  <strong>Download HMG CLI v1.8.2-rc.3 · Pre-release · Fresh installs only</strong><br />
  <a href="https://github.com/HMG-AI/HMG-public/releases/download/v1.8.2-rc.3/hmg-1.8.2-rc.3-x86_64-pc-windows-msvc.zip"><strong>Windows x86_64</strong> (ZIP)</a> · <a href="https://github.com/HMG-AI/HMG-public/releases/download/v1.8.2-rc.3/hmg-1.8.2-rc.3-x86_64-unknown-linux-gnu.tar.gz"><strong>Linux x86_64</strong> (tar.gz)</a> · <a href="https://github.com/HMG-AI/HMG-public/releases/download/v1.8.2-rc.3/hmg-1.8.2-rc.3-aarch64-apple-darwin.tar.gz"><strong>macOS ARM64</strong> (tar.gz)</a>
</p>

<p align="center">
  Use a new directory and an empty database. No upgrades or migrations. <a href="https://github.com/HMG-AI/HMG-public/releases/tag/v1.8.2-rc.3">Release notes and SHA-256</a>
</p>

# Pick up where the last coding session ended

HMG (Holographic Memory Graph) keeps project decisions, corrections and unfinished work together by Git branch. When you switch sessions or coding agents, the next agent can check what changed, why it changed and what still needs testing.

Yesterday, your team switched a report exporter from CSV to JSON Lines. Today, a new agent opens the branch. **Does the UTF-8 requirement still apply? Has anyone tested multiline fields?** [Try the two-session handoff](examples/continuity.md) to see how the agent can check both.

[Quick start](#quick-start) · [Connect an agent](docs/en/integration.md) · [Python](sdk-python/) · [TypeScript](sdk-ts/) · [MCP](mcp/)

## Follow one decision across sessions

![In the report exporter, CSV changes to JSON Lines. UTF-8 stays in force. The next session still needs to test multiline fields.](docs/assets/continuity.svg)

| When | What the agent needs | HMG operation |
| --- | --- | --- |
| The team picks a format | Save “CSV, encoded as UTF-8” and keep its record ID. | `memory_memorize` |
| The importer changes | Replace that record with “JSON Lines, encoded as UTF-8”. Record why. | `memory_correct` |
| Work pauses | Leave the multiline-field test explicitly pending. | `memory_handoff` |
| A new session starts | Check the branch, read the brief and verify the decision and its history before editing. | `memory_agent_brief` · `memory_recall` · `memory_history` |

[Walk through both sessions with the actual tool inputs →](examples/continuity.md)

A handoff records what the sender reported. Verify the checkout and test results before marking work complete. Hosts differ in which tools and lifecycle hooks they enable. Check the [integration guide](docs/en/integration.md) for your agent.

## Quick start

Use a disposable project for the example. If you already run a custom build, compare versions and back up your store and configuration before using a public installer.

**1. Install the CLI.** Open the [latest stable release](https://github.com/HMG-AI/HMG-public/releases/latest). Choose the installer for your platform, inspect the downloaded script and run it from the download directory.

| Platform | Installer | Run after review |
| --- | --- | --- |
| macOS or Linux | [install.sh](https://github.com/HMG-AI/HMG-public/releases/latest/download/install.sh) | `sh ./install.sh` |
| Windows PowerShell | [install.ps1](https://github.com/HMG-AI/HMG-public/releases/latest/download/install.ps1) | `.\install.ps1` |

For a manual download of the stable CLI, match your OS and CPU to a CLI archive. Compare its SHA-256 with the entry in `SHA256SUMS.txt` from the **same release**. That file covers the CLI archives. See the [installation guide](docs/en/quick-start.md) for setup and recovery.

**2. Check the runtime.** After installation finishes, open a fresh terminal in your project.

```sh
hmg version
hmg doctor
hmg daemon status
git branch --show-current
```

**3. Preview the integration.** For Codex, inspect the planned changes before applying them.

```sh
hmg init --agent codex --dry-run
```

If the scope and configuration look right, run `hmg init --agent codex` and reopen your agent. For other clients, see [integrations](docs/en/integration.md). If the daemon is unavailable, start with [troubleshooting](docs/en/troubleshooting.md).

**4. Check continuity.** In a test store, [change one decision and open a fresh session](examples/continuity.md). Verify the format, the unchanged encoding and the pending test. An empty result or a different branch calls for a scope check.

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
