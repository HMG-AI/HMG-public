"""Replace a decision in a disposable HMG store. Run with HTTP_URL TENANT_ID."""

import sys

from hmg import HMGClient, MemoryContext, ScopeRef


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
    # Only correct the record created by this run.
    if (
        saved.error
        or len(saved.added_atoms) != 1
        or not saved.added_atoms[0]
        or saved.effect not in (None, "applied")
        or saved.commit_outcome not in (None, "durable")
        or saved.reconciliation_required
    ):
        raise RuntimeError(saved.error or "Check the write receipt before continuing.")

    updated = client.correct(
        target_atom=saved.added_atoms[0],
        action="replace",
        reason="The importer now reads one JSON object per line.",
        new_content="Export reports as JSON Lines using UTF-8.",
        context=context,
    )
    if (
        not updated.success
        or updated.effect not in (None, "applied")
        or updated.commit_outcome not in (None, "durable")
        or updated.reconciliation_required
    ):
        raise RuntimeError(f"Check the correction receipt. {updated.message}")

    result = client.recall(query="How should we export reports?", context=context)
    if result.error:
        raise RuntimeError(result.error)
    if not result.atoms:
        raise RuntimeError("No records recalled. Check the scope and write receipts.")
    for atom in result.atoms:
        print(atom.id, atom.text or "(no text)")


if __name__ == "__main__":
    if len(sys.argv) != 3 or not all(sys.argv[1:]):
        raise SystemExit("Usage: python quickstart.py HTTP_URL TENANT_ID")
    main(sys.argv[1], sys.argv[2])
