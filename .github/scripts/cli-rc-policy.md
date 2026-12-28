# CLI preview review policy

This policy is specific to HMG-AI/HMG-public and the five packages in `v1.8.2-rc.3`.
It has no publishing step. The stable publisher still requires its existing
17 assets, approval rules and signing key. An RC must never reach its Latest
transition. The classifier is a router only.

## Evidence contract

1. An independent, successful private reuse verification must authenticate
   the original package provenance and all five native job receipts. The
   signer verifies the repository, protected workflow revision, successful
   conclusion, input commit, installer lifecycle reports and exact asset
   bytes before signing. The public verifier cannot query a private run.
   The signed verification run URL is a claim by that signer. Source CI
   and the original mixed-result package run cannot be reused for this role.
2. Stage the five unchanged archives plus a sorted five-line SHA256SUMS.txt,
   install.sh, install.ps1, version.json, and two Windows descriptor/manifest
   pairs. The two installers must pass separate native upgrade and rollback
   tests. Metadata checks do not establish installer behavior or internal
   manifest validity. A native parser must verify each Windows manifest.
3. `cli-assets.json` is the canonical asset index over those 13 files.
   Sign its exact bytes with Ed25519. Store the raw 64-byte detached
   signature as `cli-assets.json.sig`. The pinned public key is shared with
   the stable verifier. Never import a key from the staging folder.
4. In an isolated Linux verification job, use Python 3 and OpenSSL 3.
   Run `python3 -B .github/scripts/cli_rc_contract.py SEALED_DIRECTORY VERIFICATION_RUN_URL`.
   It reads an immutable local snapshot and emits a canonical 15-entry
   review record. All file digests are lowercase SHA-256. Canonical JSON
   uses sorted keys, ASCII escaping, compact separators and one trailing LF.
   The aggregate hashes sorted lines of digest, two spaces, filename and LF.
5. A future governed promotion may carry the review record at
   `release-provenance/v1.8.2-rc.3.json` as its only changed file. Sign the
   RC-specific message in `verify_promotion` over the public candidate tree
   and the canonical record. Keep exactly eight HMG trailers. The DCO sign-off
   is a separate trailer. No signing keys, private logs or archives go into
   the public Git tree.

## Approval boundary

A change to these controls uses a normal PR and the existing mandatory quality
and path reviews. The centrally pinned stable promotion policy remains in
force. Formal RC promotion needs independent policy approval and central
compatibility before it can proceed. This change grants no exception.

The review-only workflow expects a protected main commit from a single merged,
independently approved promotion PR. The repository owner dispatches it
after those checks. Only a fresh run is eligible. Check the exact commit,
source, receipt and all 15 digests in its summary. The owner must then
approve the dedicated main-only environment with the exact comment printed
in the summary. An empty comment, a different user, another candidate,
a changed main or an old run fails verification. The owner may dispatch and
confirm the same run. This does not substitute for independent PR review.

Successful review does not issue a release. Any future publisher must recheck
the same record and approval evidence, all final bytes, the immutable baseline
and tag availability. A later run cannot inherit this approval.

## Test and rollback

Run both existing policy scripts from an LF checkout on Linux.
`test-publisher-policy.sh` also runs the preview tests with ephemeral test
keys. No credentials, release artifacts or network access are needed.

To withdraw this policy, stop pending reviews and revert the control PR
through the same required checks. Only retire the dedicated environment
after confirming its identity and that no job depends on it. Preserve all
existing stable settings, tags, releases and evidence.
