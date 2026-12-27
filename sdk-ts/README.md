# HMG for TypeScript

[Source](src/index.ts) · [Runnable example](../examples/quickstart.ts) · [HTTP contract](../openapi/hmg-server.yaml) · [npm](https://www.npmjs.com/package/@hmg_ai/sdk-ts)

Use `HMGClient` from a runtime with built-in `fetch`. The source version in [package.json](package.json) and the package published to npm can differ.

## Install one version

For a registry build use `npm install @hmg_ai/sdk-ts` and check the installed version with `npm ls @hmg_ai/sdk-ts`. To exercise this checkout directly, follow the [source example](../examples/README.md#typescript).

## Read a decision

Supply the authorized HTTP endpoint and tenant ID at runtime. Substitute your workspace, repository and branch for the demo values. The request types below follow this checkout.

```typescript
import { HMGClient, codingAgentScope } from "@hmg_ai/sdk-ts";

export async function recallExport(baseUrl: string, tenant: string) {
  const client = new HMGClient({ baseUrl });
  const scope = codingAgentScope(tenant, "demo", "reports", "feature/export");
  const result = await client.recall({
    query: "How should we export reports?",
    context: { scope },
  });
  if (result.error) throw new Error(result.error);
  return result.atoms.map(({ id, text }) => ({ id, text }));
}
```

## Choose a method

| Intent | TypeScript client |
| --- | --- |
| Save and retrieve | `memorize` · `bulkMemorize` · `recall` · `recallView` |
| Update and inspect | `correct` · `govern` · `history` |
| Inspect the store | `stats` · `graphExport` |

Pass one object to `correct` with `target_atom`, `action` and `reason`. For a replacement, include `new_content` and the appropriate `context`. [See the complete correction](../examples/quickstart.ts). For handoffs, use the [MCP walkthrough](../examples/continuity.md).

[Apache-2.0](../LICENSE)
