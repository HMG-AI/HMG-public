# HMG examples

[Install HMG](../README.md#quick-start) · [MCP tools](../mcp/) · [中文演练](continuity.zh-CN.md)

A report importer switches from CSV to JSON Lines. The UTF-8 requirement still applies. Follow the decision through a correction and a handoff, or start with a read-only query from an SDK.

| Goal | Example |
| --- | --- |
| Resume work in a second session | [MCP walkthrough](continuity.md) with the JSON inputs, a pending test and a branch check |
| Read the current decision over HTTP | [Python](../sdk-python/README.md#read-a-decision) · [TypeScript](../sdk-ts/README.md#read-a-decision) |
| Configure a host | [Adapter examples](agent-adapter/) |
| Inspect test data | [Synthetic memory records](synthetic-fixtures/sample-atoms.json) |

## Before testing

Use a disposable store for writes. Check the tenant, workspace, repository and branch. The client examples follow this checkout's SDK source. Registry releases can have different signatures. Supply the URL of your test instance explicitly.

## What to verify

Look for **JSON Lines using UTF-8** as the current requirement. CSV may still appear in history. The report exporter still needs a test for embedded newlines. Check the files and test output before declaring that work complete.

If the result is missing or ambiguous, check the active store, scope and correction history before writing again.

[Apache-2.0](../LICENSE)
