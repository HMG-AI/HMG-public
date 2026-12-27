# HMG over MCP

[Back to HMG](../README.md) · [Tool schemas](schemas/tools.json) · [Two-session walkthrough](../examples/continuity.md) · [中文演练](../examples/continuity.zh-CN.md)

The Model Context Protocol (MCP) lets a host expose HMG operations to an agent. This page follows the eight Community tools in [tools.json](schemas/tools.json). Check the client's advertised tools before relying on any one of them. Some integrations deliver the opening brief through a session hook.

## Connect a host

[Install the CLI](../README.md#quick-start), check `hmg doctor`, then preview the changes in your project. For example, run `hmg init --agent codex --dry-run`. To apply that integration, run `hmg init --agent codex` and restart the host.

## Tool selection

| Tool | Required arguments | Use it to |
| --- | --- | --- |
| `memory_agent_brief` | None | Open a session with a compact view of relevant work. |
| `memory_recall` | `query` | Look up a specific decision or constraint. |
| `memory_memorize` | `content` | Record a durable fact and keep the returned IDs. |
| `memory_correct` | `target_atom`, `action`, `reason` | Update one decision. Include `new_content` for `replace`. |
| `memory_history` | `atom_id` | Inspect changes to a record. |
| `memory_govern` | `target_atom`, `action`, `reason` | Apply a permitted lifecycle action to a specific record. |
| `memory_handoff` | `summary` | Record progress, checks, uncertainties and remaining work. |
| `memory_stats` | None | Inspect aggregate counts and snapshot information. |

## Keep context explicit

The schema permits `context` on memorize, recall, correct, govern, handoff and agent brief. Keep the tenant, workspace, repository and branch separate. If a host supplies verified context, use that scope. A caller cannot obtain access by supplying a different string.

- For a correction, confirm the exact record ID. A replacement should include every constraint that still applies.
- For a handoff, distinguish completed actions from plans. Inspect the acknowledgment before reporting success.
- For a fresh session, compare the active branch and working files with the brief. If they disagree, investigate first.

The [walkthrough](../examples/continuity.md) contains JSON arguments for two sessions. For HTTP clients, use the [SDK examples](../examples/) and their own request types.

[Apache-2.0](../LICENSE)
