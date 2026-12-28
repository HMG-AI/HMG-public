#!/usr/bin/env bash
set -Eeuo pipefail
export LC_ALL=C

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
readonly script_dir
readonly classifier="${script_dir}/classify-promoted-release.sh"
fixture_root="$(mktemp -d)"
trap 'rm -rf "${fixture_root}"' EXIT

git init --bare --initial-branch=main "${fixture_root}/origin.git" >/dev/null
git clone --quiet "${fixture_root}/origin.git" "${fixture_root}/work" \
  2> "${fixture_root}/clone.log"
cd "${fixture_root}/work"
git config user.name 'HMG Publisher Fixture'
git config user.email 'publisher-fixture@example.com'

run_classifier() {
  local commit_sha="$1"
  local output_file="$2"
  local summary_file="$3"
  local event_name="${4:-push}"
  local requested_sha=''
  if [[ "${event_name}" == 'workflow_dispatch' ]]; then
    requested_sha="${commit_sha}"
  fi
  GITHUB_REPOSITORY='HMG-AI/HMG-public' \
  GITHUB_REF='refs/heads/main' \
  EVENT_NAME="${event_name}" \
  EVENT_SHA="${commit_sha}" \
  REQUESTED_PROMOTION_SHA="${requested_sha}" \
  RUNNER_TEMP="${fixture_root}/runner" \
  GITHUB_OUTPUT="${output_file}" \
  GITHUB_STEP_SUMMARY="${summary_file}" \
    bash "${classifier}"
}

mkdir -p "${fixture_root}/runner"
git commit --allow-empty --no-gpg-sign -m 'docs: ordinary protected-main update' \
  >/dev/null
git push --quiet origin HEAD:main
ordinary_sha="$(git rev-parse HEAD)"
run_classifier \
  "${ordinary_sha}" "${fixture_root}/ordinary.out" "${fixture_root}/ordinary.summary"
grep -Fxq 'publish=false' "${fixture_root}/ordinary.out"
grep -Fxq "promotion_commit=${ordinary_sha}" "${fixture_root}/ordinary.out"

git commit --allow-empty --no-gpg-sign \
  -m 'docs: fixture unknown HMG trailer' \
  -m 'HMG-Untrusted-Extension: must-fail-closed' \
  >/dev/null
git push --quiet origin HEAD:main
unknown_sha="$(git rev-parse HEAD)"
if run_classifier \
    "${unknown_sha}" "${fixture_root}/unknown.out" "${fixture_root}/unknown.summary" \
    2> "${fixture_root}/unknown.err"; then
  echo 'An unknown HMG trailer unexpectedly passed as an ordinary no-op.' >&2
  exit 1
fi

git commit --allow-empty --no-gpg-sign \
  -m 'chore(public): fixture complete promotion' \
  -m $'HMG-Source-Repository: HMG-AI/HMG\nHMG-Source-Tag: v9.8.7\nHMG-Source-SHA: 1111111111111111111111111111111111111111\nHMG-Workflow-Run: https://github.com/HMG-AI/HMG/actions/runs/123\nHMG-Asset-Set-SHA256: aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\nHMG-Candidate-Tree: sha1:2222222222222222222222222222222222222222\nHMG-Provenance-Key-ID: ed25519-spki-sha256-fixture\nHMG-Provenance-Signature-Ed25519: fixture' \
  >/dev/null
git push --quiet origin HEAD:main
complete_sha="$(git rev-parse HEAD)"
run_classifier \
  "${complete_sha}" "${fixture_root}/complete.out" "${fixture_root}/complete.summary"
grep -Fxq 'publish=true' "${fixture_root}/complete.out"
grep -Fxq "promotion_commit=${complete_sha}" "${fixture_root}/complete.out"
run_classifier \
  "${complete_sha}" "${fixture_root}/dispatch.out" "${fixture_root}/dispatch.summary" \
  workflow_dispatch
grep -Fxq 'publish=true' "${fixture_root}/dispatch.out"

if GITHUB_REPOSITORY='HMG-AI/HMG-public' \
    GITHUB_REF='refs/heads/main' \
    EVENT_NAME='workflow_dispatch' \
    EVENT_SHA="${complete_sha}" \
    REQUESTED_PROMOTION_SHA='deadbeef' \
    RUNNER_TEMP="${fixture_root}/runner" \
    GITHUB_OUTPUT="${fixture_root}/short-dispatch.out" \
    GITHUB_STEP_SUMMARY="${fixture_root}/short-dispatch.summary" \
      bash "${classifier}" 2> "${fixture_root}/short-dispatch.err"; then
  echo 'A short workflow_dispatch promotion SHA unexpectedly passed.' >&2
  exit 1
fi

git commit --allow-empty --no-gpg-sign \
  -m 'chore(public): fixture partial promotion' \
  -m $'HMG-Source-Tag: v9.8.8\nHMG-Source-SHA: 3333333333333333333333333333333333333333' \
  >/dev/null
git push --quiet origin HEAD:main
partial_sha="$(git rev-parse HEAD)"
if run_classifier \
    "${partial_sha}" "${fixture_root}/partial.out" "${fixture_root}/partial.summary" \
    2> "${fixture_root}/partial.err"; then
  echo 'Partial promotion trailers unexpectedly passed classification.' >&2
  exit 1
fi

# These synthetic fields exercise routing only. They cannot prove a signature.
rc_tree="$(git rev-parse --show-object-format):$(git rev-parse 'HEAD^{tree}')"
rc_signature="$(printf 'A%.0s' {1..86})=="
rc_sha='b351b136be4cf7f11f2d0c6a95f70e663f83e2d9'
rc_trailers="HMG-Source-Repository: HMG-AI/HMG
HMG-Source-Tag: v1.8.2-rc.3
HMG-Source-SHA: ${rc_sha}
HMG-Workflow-Run: https://github.com/HMG-AI/HMG/actions/runs/123
HMG-Asset-Set-SHA256: aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
HMG-Candidate-Tree: ${rc_tree}
HMG-Provenance-Key-ID: ed25519-spki-sha256-10a79fee35f78fbe9542c7a9b639e564dd6c99c7068c7fb3b230084dca670fe2
HMG-Provenance-Signature-Ed25519: ${rc_signature}"

check_candidate() {
  local name="$1" fields="$2" commit event out
  git commit --allow-empty --no-gpg-sign -m "chore(public): fixture ${name}" -m "${fields}" >/dev/null
  git push --quiet origin HEAD:main
  commit="$(git rev-parse HEAD)"
  for event in push workflow_dispatch; do
    out="${fixture_root}/${name}-${event}"
    if [[ "${name}" == valid* ]]; then
      run_classifier "${commit}" "${out}" "${out}.summary" "${event}"
      printf '%s\n' 'publish=false' 'cli_rc=true' "promotion_commit=${commit}" | diff -u - "${out}"
    elif run_classifier "${commit}" "${out}" "${out}.summary" "${event}" 2>"${out}.err" ||
         [[ -s "${out}" ]]; then
      echo "Unexpected routing for ${name} on ${event}." >&2
      exit 1
    fi
  done
}

check_candidate valid "${rc_trailers}"
check_candidate valid-dco "${rc_trailers}"$'\nSigned-off-by: Fixture <fixture@example.com>'
check_candidate unknown-field "${rc_trailers}"$'\nHMG-Other: unexpected'
check_candidate other-tag "${rc_trailers/v1.8.2-rc.3/v1.8.2-rc.4}"
check_candidate stable-relabel "${rc_trailers/v1.8.2-rc.3/v1.8.2}"
check_candidate other-source "${rc_trailers/b351b136/11111111}"
check_candidate other-repo "${rc_trailers/HMG-AI/other}"
check_candidate other-workflow "${rc_trailers/github.com/example.org}"
check_candidate invalid-digest "${rc_trailers/aaaaaaaa/zzzzzzzz}"
check_candidate invalid-tree "${rc_trailers/"${rc_tree}"/sha1:0000000000000000000000000000000000000000}"
check_candidate invalid-key "${rc_trailers/10a79fee/00000000}"
check_candidate unsigned "${rc_trailers%HMG-Provenance-Signature-Ed25519:*}"
check_candidate blank-signature "${rc_trailers%"${rc_signature}"}"
check_candidate invalid-signature "${rc_trailers/==/XX}"
check_candidate duplicate "${rc_trailers}"$'\nHMG-Source-Tag: v1.8.2-rc.3'

echo 'classify-promoted-release fixtures passed'
