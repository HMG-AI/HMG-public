# Protected public release publisher

`publish-promoted-release.yml` is the historical governed workflow for turning a
merged public-export promotion into a final `v*.*.*` release. Ordinary `main`
commits without HMG promotion trailers are read-only no-ops. The live tag
ruleset prevents updates and deletion after creation; it does not independently
enforce an exclusive creator. An unexpected pre-existing or misdirected final
tag therefore makes the quality gate or publisher fail closed.

The publisher requires exactly these signed trailers:

- `HMG-Source-Repository`
- `HMG-Source-Tag`
- `HMG-Source-SHA`
- `HMG-Workflow-Run`
- `HMG-Asset-Set-SHA256`
- `HMG-Candidate-Tree`
- `HMG-Provenance-Key-ID`
- `HMG-Provenance-Signature-Ed25519`

Any partial, duplicate, or unknown `HMG-*` trailer set fails closed.

The protected-main commit tree and all 17 release assets are verified against
the Ed25519 statement before any repository write. Staging assets are read by
captured asset ID from the deterministic
`hmg-public-staging-${SOURCE_TAG}-${SOURCE_SHA}` draft/prerelease. The final tag
is created once as a lightweight tag at the merged promotion commit and is
never moved or deleted. A separate final draft is byte-for-byte rechecked,
published as latest, and required to report `immutable: true` before staging
cleanup is attempted.

The exact tag `v1.9.0` uses the five-platform CLI contract below. All other
stable tags retain the existing six CLI archives, six desktop installers,
`SHA256SUMS.txt`, `HMG-Desktop-SHA256SUMS.txt`, both installer scripts, and
`version.json`. Each checksum manifest must use canonical GNU `sha256sum`
format and cover exactly its corresponding six packages.

## Signed CLI assets for v1.9.0

The 15 payload files contain five CLI archives (Linux x86_64, macOS and
Windows on x86_64 and ARM64), five native release manifests, two Windows
install descriptors, both installer scripts and a five-line `SHA256SUMS.txt`
sorted by archive name. Each manifest binds three binary hashes, the exact
package digest, release version, target, source and build identity. The
validator recomputes the native manifest digest without running the binaries.
The private build must still verify the native executions and installer
lifecycle before it can sign the release.

Use the trusted checkout with Python 3 and OpenSSL 3. Supply the private source
SHA and its successful native workflow run URL from the same verified build.
Write the generated index **outside** the 15-file directory. Its canonical
ASCII JSON uses sorted fields, compact separators and one final LF. Sign those
exact bytes with the pinned Ed25519 release key in the protected signing job.
Add the unmodified `version.json` and its raw 64-byte `version.json.sig` to
produce the sealed 17-file snapshot.

```bash
python3 -IB .github/scripts/cli_stable.py names
python3 -IB .github/scripts/cli_stable.py index "$payload" "$sha" "$run_url" > "$work/version.json"
python3 -IB .github/scripts/cli_stable.py verify "$sealed" "$sha" "$run_url"
```

The publisher binds the signed index to the source and run in the eight
promotion trailers, then checks the aggregate digest of all 17 files. It
loads its verifier and public key from the reviewed publisher checkout.
The CLI preview policy remains review-only. The preview source and archive
digests are rejected by the stable CLI validator.

## Recovery

Interrupted uploads in GitHub's `starter` state are repaired only by deleting
the captured incomplete asset ID after a trusted local copy has passed the
signed aggregate digest, then uploading that exact copy without clobbering.
Already-uploaded conflicting bytes are never deleted or overwritten.

Manual reconciliation requires a full protected-main `promotion_sha`. An exact
already-published immutable release is a read-only success, which makes retries
safe after staging cleanup.

Local checks:

```bash
bash -n .github/scripts/*.sh
shellcheck .github/scripts/*.sh
actionlint .github/workflows/publish-promoted-release.yml
bash .github/scripts/test-classify-promoted-release.sh
bash .github/scripts/test-publisher-policy.sh
```

### Owner release approval

For v1.9.0 the dedicated workflow is manual. Its input must be the exact
protected main commit for the reviewed promotion. It checks the owner account,
the latest effective review on the original PR head and the signed tree after
rebase. An approval of an earlier commit cannot authorize the new tree.
The authenticated publisher rechecks all 17 draft files and their aggregate
before moving Latest. The historical automatic publisher can stay disabled.

If validation fails before publication, retain the draft and receipts for
investigation. Never replace an immutable tag. Correct a published release
with a new reviewed version.
