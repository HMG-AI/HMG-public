"""Replace a decision in a disposable HMG store. Run with HTTP_URL TENANT_ID."""

import sys
from dataclasses import asdict

from hmg import CorrectResponse, HMGClient, MemoryContext, MemorizeResponse, ScopeRef


def check_receipt(receipt: MemorizeResponse | CorrectResponse) -> None:
    if (
        receipt.effect not in (None, "applied")
        or receipt.commit_outcome not in (None, "durable")
        or receipt.reconciliation_required
    ):
        raise RuntimeError("Check the mutation receipt before continuing.")

    # Older servers omit durability. For immediate readback, require all reported stages.
    # The SDK can return the nested receipt as a dataclass or a dict.
    state = asdict(receipt)["durability"]
    if state is not None and (
        state.get("runtime_accepted") is not True
        or state.get("indexed") is not True
        or state.get("wal_committed") is not True
        or state.get("warm_store_committed") is not True
        or state.get("checkpointed") is not True
        or state.get("persisted_atom_count", 0) < 1
        or state.get("durability_error")
    ):
        raise RuntimeError("Incomplete durability receipt. Inspect the store before retrying.")


def main(url: str, tenant: str) -> None:
    client = HMGClient(base_url=url)
    context = MemoryContext(
        scope=ScopeRef.coding_agent(tenant, "demo", "reports", "feature/export")
    )

    saved = client.memorize(
        content="Export reports as CSV using UTF-8.",
        source="quickstart",
        context=context,
    )
    if saved.error:
        raise RuntimeError(saved.error)
    check_receipt(saved)
    # Only correct the record created by this run.
    if len(saved.added_atoms) != 1 or not saved.added_atoms[0].strip():
        raise RuntimeError("Expected one new record ID.")

    replacement = "Export reports as JSON Lines using UTF-8."
    updated = client.correct(
        target_atom=saved.added_atoms[0],
        action="replace",
        reason="The importer now reads one JSON object per line.",
        new_content=replacement,
        context=context,
    )
    if updated.success is not True:
        raise RuntimeError(f"Correction failed. {updated.message}")
    check_receipt(updated)
    new_id = updated.replacement_atom
    if not new_id or not new_id.strip() or new_id == saved.added_atoms[0]:
        raise RuntimeError("Expected a distinct replacement ID.")

    result = client.recall(query="How should we export reports?", context=context)
    if result.error:
        raise RuntimeError(result.error)
    for atom in result.atoms:
        if atom.id == new_id and atom.text == replacement:
            print(atom.id, atom.text)
            return
    raise RuntimeError("Could not verify the replacement in this scope.")


if __name__ == "__main__":
    if len(sys.argv) != 3 or not all(arg.strip() for arg in sys.argv[1:]):
        raise SystemExit("Usage: python quickstart.py HTTP_URL TENANT_ID")
    main(sys.argv[1], sys.argv[2])
