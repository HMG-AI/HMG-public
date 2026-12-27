# HMG examples

[Install HMG](../README.md#quick-start) · [MCP tools](../mcp/) · [中文演练](continuity.zh-CN.md)

The report importer switches from CSV to JSON Lines. The UTF-8 requirement still applies. Pick the path that matches what you need to test.

| Path | What you can inspect |
| --- | --- |
| [Two sessions over MCP](continuity.md) | A correction, a handoff, the next brief and a branch control. |
| [Python](quickstart.py) · [TypeScript](quickstart.ts) | Write a decision, correct its ID and print recalled records using the source clients. |
| [Agent adapters](agent-adapter/) | A host configuration and a sample session. |
| [Synthetic fixtures](synthetic-fixtures/sample-atoms.json) | Example data for an integration test. |

## Before running an SDK example

**Both scripts write to a store.** Use a disposable HTTP instance with a tenant you are allowed to use. Replace `http://127.0.0.1:8080` and `demo-tenant` below with that instance's actual URL and tenant ID. The examples use workspace `demo`, repository `reports` and branch `feature/export`. Use a fresh store for each run.

Run from the repository root. Each example uses this checkout's SDK. Registry versions can differ.

### Python

Use Python 3.11 or newer in an activated virtual environment.

```sh
python -m pip install ./sdk-python
python examples/quickstart.py http://127.0.0.1:8080 demo-tenant
```

### TypeScript

Use Node.js with built-in `fetch` and a TypeScript compiler on your PATH. The compiler includes the client from `sdk-ts/src`.

```sh
tsc --target es2022 --module commonjs --strict --outDir dist examples/quickstart.ts
node dist/examples/quickstart.js http://127.0.0.1:8080 demo-tenant
```

## Read the result

Check which returned record states **JSON Lines using UTF-8**. The script prints records for inspection. A successful HTTP request alone cannot establish which decision is current. If the result is empty or ambiguous, check the store, scope, write receipt and correction history before making another write.

The scripts do not modify an exporter or run its tests. For the next session's pending test, continue to [the handoff walkthrough](continuity.md#session-2--check-before-editing).

[Apache-2.0](../LICENSE)
