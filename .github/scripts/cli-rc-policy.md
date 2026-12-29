# CLI preview review policy

This exception covers only `v1.8.2-rc.3` for Linux x86_64, Windows x86_64
and macOS ARM64. It allows a fresh installation in a new, isolated directory.
There is no migration, repair or in-place update path. Do not point this
preview at an existing store or copy data from a previous installation.
No tag, release, Latest transition or change to the stable publisher's
17-asset policy is authorized by this check.

## Evidence contract

1. Use only the three unchanged archives from source
   `b351b136be4cf7f11f2d0c6a95f70e663f83e2d9`. The original packaging run
   had mixed results. Check the exact successful jobs individually. Require
   a separate successful private verification on the reviewed protected
   revision. It must check local Windows and Linux receipts and run the
   macOS test natively. For each target check installed binary identity,
   write using MCP, reject reinstallation and read the same memory in
   another session. The public check relies on the signer's attestation
   of the private verification run. The original CI and packaging runs
   are ineligible.
2. The ten payloads are the three archives, a sorted three-line
   `SHA256SUMS.txt`, `version.json`, `install.sh`, `install.ps1`,
   `hmg-install-native.ps1.txt` and the Windows x86_64 descriptor and
   manifest. Verify the bytes of every file before using either entry
   point. Never invoke the Windows helper directly. The installer requires
   a previously nonexistent destination outside existing installations.
3. Sign the canonical `cli-assets.json` index of those ten files with
   Ed25519. Store its raw 64-byte signature as `cli-assets.json.sig`.
   Use the same pinned verification key as the stable verifier. Never
   load a key from the staging directory.
4. In an isolated Linux job with Python 3 and OpenSSL 3, run
   `python3 -B .github/scripts/cli_rc_contract.py SEALED_DIRECTORY VERIFICATION_RUN_URL`.
   The resulting review record covers all 12 assets. Canonical JSON uses
   sorted keys, ASCII escaping, compact separators and one trailing LF.
   The aggregate hashes sorted lines of lowercase SHA-256, two spaces,
   filename and LF.
5. A separate promotion PR on `release/hmg-public/v1.8.2-rc.3` may add
   only `release-provenance/v1.8.2-rc.3.json`. Sign the RC-specific
   message in `verify_promotion` over the candidate tree and the canonical
   record. Include exactly eight HMG trailers and the author's separate
   DCO sign-off. Keep private logs, archives and signing keys out of Git.

## Approval boundary

A change to these controls uses a normal PR and the existing mandatory quality
and path reviews. The centrally pinned stable promotion policy remains in
force. Formal RC promotion needs independent policy approval and central
compatibility before it can proceed. This change grants no exception.

The review-only workflow expects a protected main commit from a single merged,
independently approved promotion PR. The repository owner dispatches it
after those checks. Only a fresh run is eligible. Check the exact commit,
source, receipt and all 12 digests in its summary. The owner must then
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
