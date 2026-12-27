/** Replace a decision in a disposable HMG store. Run with HTTP_URL TENANT_ID. */

import { HMGClient, codingAgentScope } from "../sdk-ts/src/index";

declare const process: { argv: string[]; exitCode: number };

async function main(url: string, tenant: string): Promise<void> {
  if (!url || !tenant || process.argv.length !== 4) {
    throw new Error("Usage: node quickstart.js HTTP_URL TENANT_ID");
  }
  const client = new HMGClient({ baseUrl: url });
  const context = {
    scope: codingAgentScope(tenant, "demo", "reports", "feature/export"),
  };

  const saved = await client.memorize({
    content: "Export reports as CSV using UTF-8.",
    source: "quickstart",
    context,
  });
  // Only correct the record created by this run.
  if (
    saved.error ||
    saved.added_atoms?.length !== 1 ||
    !saved.added_atoms[0] ||
    (saved.effect != null && saved.effect !== "applied") ||
    (saved.commit_outcome != null && saved.commit_outcome !== "durable") ||
    saved.reconciliation_required
  ) {
    throw new Error(saved.error || "Check the write receipt before continuing.");
  }

  const updated = await client.correct({
    target_atom: saved.added_atoms[0],
    action: "replace",
    reason: "The importer now reads one JSON object per line.",
    new_content: "Export reports as JSON Lines using UTF-8.",
    context,
  });
  if (
    !updated.success ||
    (updated.effect != null && updated.effect !== "applied") ||
    (updated.commit_outcome != null && updated.commit_outcome !== "durable") ||
    updated.reconciliation_required
  ) {
    throw new Error(`Check the correction receipt. ${updated.message}`);
  }

  const result = await client.recall({ query: "How should we export reports?", context });
  if (result.error) throw new Error(result.error);
  if (!result.atoms?.length) {
    throw new Error("No records recalled. Check the scope and write receipts.");
  }
  for (const atom of result.atoms) {
    console.log(atom.id, atom.text || "(no text)");
  }
}

main(process.argv[2], process.argv[3]).catch((err) => {
  console.error(err);
  process.exitCode = 1;
});
