# Hermes Agent × HMG Integration

Example adapter showing how to connect [Hermes](https://github.com/example/hermes) to HMG's memory service.

## Quick Setup

### 1. Install HMG

Use the [fresh CLI install instructions](../../../docs/en/quick-start.md#install-hmg) for your platform. Verify the isolated launcher before configuring Hermes.

### 2. Configure Hermes

In a test profile, use the server entry from [hermes-mcp.json](hermes-mcp.json) as a template. On Linux or macOS set `command` to the absolute path of `HMG-1.8.2-rc.3/hmg-server` under your home directory and leave `args` empty. On Windows use `powershell.exe` with `-NoProfile`, `-File` and the absolute path of `HMG-1.8.2-rc.3\hmg-server.ps1`. The launcher selects the new database. Do not supply an existing store path.

### 3. Add System Prompt

Append `hmg-hermes-prompt.md` to your Hermes system prompt, or place it in Hermes's prompts directory.

### 4. Verify

```bash
"$HOME/HMG-1.8.2-rc.3/hmg" doctor
```

## Files

| File | Purpose |
|------|---------|
| [`hermes-mcp.json`](hermes-mcp.json) | MCP server config for Hermes |
| [`hmg-hermes-prompt.md`](hmg-hermes-prompt.md) | System prompt fragment for HMG memory usage |
| [`example-session.md`](example-session.md) | Example Hermes session using HMG |

## How It Works

Hermes discovers HMG's MCP tools at startup. When Hermes encounters a task that benefits from memory:

1. **Session start** → calls `memory_agent_brief` to recall prior context
2. **Before edits** → calls `memory_recall` to check related decisions
3. **New decisions** → calls `memory_memorize` to persist
4. **Stale info** → calls `memory_correct` to update
5. **Session end** → calls `memory_handoff` for the next session

No changes to HMG's binary are needed — this is purely configuration.

## Extending for Other Agents

Use this as a template for any MCP-capable agent:

1. Copy `hermes-mcp.json` and adapt the `mcpServers` key name
2. Copy `hmg-hermes-prompt.md` and customize for your agent's prompt format
3. Submit a PR to `examples/agent-adapter/your-agent/`
