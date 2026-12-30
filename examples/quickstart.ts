/** Replace a decision in a disposable HMG store. Run with HTTP_URL TENANT_ID. */

import {
  HMGClient,
  codingAgentScope,
  type CorrectResponse,
  type MemorizeResponse,
} from "../sdk-ts/src/index";

declare const process: { argv: string[]; exitCode: number };

function checkReceipt(receipt: MemorizeResponse | CorrectResponse): void {
  if (
    (receipt.effect != null && receipt.effect !== "applied") ||
    (receipt.commit_outcome != null && receipt.commit_outcome !== "durable") ||
    receipt.reconciliation_required
  ) {
    throw new Error("Check the mutation receipt before continuing.");
  }

  // Older servers omit durability. For immediate readback, require all reported stages.
  const state = receipt.durability;
  if (state != null && (
    state.runtime_accepted !== true ||
    state.indexed !== true ||
    state.wal_committed !== true ||
    state.warm_store_committed !== true ||
    state.checkpointed !== true ||
    !(state.persisted_atom_count >= 1) ||
    state.durability_error
  )) {
    throw new Error("Incomplete durability receipt. Inspect the store before retrying.");
  }
}

async function main(url: string, tenant: string): Promise<void> {
  if (!url?.trim() || !tenant?.trim() || process.argv.length !== 4) {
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
  if (saved.error) throw new Error(saved.error);
  checkReceipt(saved);
  // Only correct the record created by this run.
  if (saved.added_atoms?.length !== 1 || !saved.added_atoms[0]?.trim()) {
    throw new Error("Expected one new record ID.");
  }

  const replacement = "Export reports as JSON Lines using UTF-8.";
  const updated = await client.correct({
    target_atom: saved.added_atoms[0],
    action: "replace",
    reason: "The importer now reads one JSON object per line.",
    new_content: replacement,
    context,
  });
  if (updated.success !== true) throw new Error(`Correction failed. ${updated.message}`);
  checkReceipt(updated);
  const newId = updated.replacement_atom;
  if (!newId?.trim() || newId === saved.added_atoms[0]) {
    throw new Error("Expected a distinct replacement ID.");
  }

  const result = await client.recall({ query: "How should we export reports?", context });
  if (result.error) throw new Error(result.error);
  const match = result.atoms.find((atom) => atom.id === newId && atom.text === replacement);
  if (!match) throw new Error("Could not verify the replacement in this scope.");
  console.log(match.id, match.text);
}

main(process.argv[2], process.argv[3]).catch((err) => {
  console.error(err);
  process.exitCode = 1;
});
