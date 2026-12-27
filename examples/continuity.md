# Can a new session pick up the right decision?

[简体中文](continuity.zh-CN.md) · [Installation](../docs/en/quick-start.md) · [Tool definitions](../mcp/schemas/tools.json)

A report importer used to accept CSV. The team now wants one JSON object per line. UTF-8 remains a requirement. The question for a fresh session is whether it can recover both requirements **without treating a pending test as finished**.

Use a disposable store and a test checkout. These are illustrative MCP tool arguments, not a transcript or shell commands. Check the tools your host actually advertises. Substitute the authorized tenant, workspace, repository and current Git branch throughout. When your integration supplies the scope, let it do so. A scope label never grants access.

## Session 1 · Change the decision

1. Call `memory_memorize`. Keep the ID of the newly created record. Stop if the write failed or the target is ambiguous.

```json
{
  "content": "Export reports as CSV using UTF-8.",
  "source": "quickstart",
  "context": { "tenant_id": "demo-tenant", "workspace": "demo", "repository": "reports", "branch": "feature/export" }
}
```

2. The user approves a change. Call `memory_correct` with that ID in place of `RECORD_ID`. Include the encoding in the replacement so the unchanged requirement survives.

```json
{
  "target_atom": "RECORD_ID",
  "action": "replace",
  "reason": "The importer now reads one JSON object per line.",
  "new_content": "Export reports as JSON Lines using UTF-8.",
  "context": { "tenant_id": "demo-tenant", "workspace": "demo", "repository": "reports", "branch": "feature/export" }
}
```

3. Check the correction result. If confirmed, call `memory_handoff`. Keep the receipt. If the call times out, check what was stored before making another write.

```json
{
  "summary": "Report export now requires JSON Lines and UTF-8. The importer expects one object per line. No code changes verified. Next, test a field containing a newline.",
  "context": { "tenant_id": "demo-tenant", "workspace": "demo", "repository": "reports", "branch": "feature/export" }
}
```

## Session 2 · Check before editing

Open a new session in the same checkout. Check `git branch --show-current` and the active store. Ask `memory_agent_brief` for the remaining work.

```json
{
  "query": "What should the report exporter produce and what still needs testing?",
  "context": { "tenant_id": "demo-tenant", "workspace": "demo", "repository": "reports", "branch": "feature/export" }
}
```

Use `memory_recall` to look up the decision, and `memory_history` with the original ID to inspect the correction if your host exposes it. Check the working tree separately.

| Check | Expected result |
| --- | --- |
| Current format | JSON Lines. CSV can appear in history. |
| Unchanged constraint | UTF-8. |
| Pending work | Verify that a newline inside a string does not split a logical record. |
| Branch control | In a separate branch with branch-only scope and sharing disabled, this task must not be treated as the active task. |

If evidence is missing, contradictory or from a different scope, pause and resolve it before editing. A useful next test writes two records, one containing a newline, and checks that two physical lines decode to the original objects.

[Run the write, correction and recall steps with an SDK](README.md) · [Back to HMG](../README.md)
