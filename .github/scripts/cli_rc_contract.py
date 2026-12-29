"""Read-only CLI preview policy. No release credentials or upload operations."""

import base64
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

REPOSITORY = "HMG-AI/HMG-public"
SOURCE = "b351b136be4cf7f11f2d0c6a95f70e663f83e2d9"
VERSION = "1.8.2-rc.3"
TAG = "v" + VERSION
KEY_ID = "ed25519-spki-sha256-10a79fee35f78fbe9542c7a9b639e564dd6c99c7068c7fb3b230084dca670fe2"
KEY = Path(__file__).resolve().parents[1] / "provenance-keys" / (KEY_ID + ".pem")
PACKAGES = {
    "aarch64-apple-darwin": "72e64d2b6074e1c4cfec389b474d0fb1e073894648b88071c64d448c8c585ce9",
    "x86_64-pc-windows-msvc": "9da37d3a69a4991d01b1694e865afc1500b13ac08c1a99bd5b5afac1618b8ecc",
    "x86_64-unknown-linux-gnu": "415c6ce78cd06ff95518b36c2582980fcf137de2e1dec1f9ab82232f923d45c0",
}
WINDOWS = sorted(t for t in PACKAGES if t.endswith("windows-msvc"))
INDEX = "cli-assets.json"
SIG = INDEX + ".sig"
PINNED = {
    "hmg-install-native.ps1.txt": "f91fc0f1c96b658c440ca94920bcc7793a77c58cff58fad4eb8ecbd0a217d1db",
    "hmg-x86_64-pc-windows-msvc.install.json": "a673293231d309165d9171637a99883f17a16092fd51a0cae752283d7aec9cac",
    "hmg-x86_64-pc-windows-msvc.manifest.json": "c42338c669e87b26a0563b5a081f2d66bfc5dce02abb04c6f062c96c5d70dad8",
    "install.ps1": "885bddf810c5bc2c398f7d96ff288dcfb9d3211e4349cc9b53b2be8521927dd7",
    "install.sh": "1f7ddec74c739a5b92041ada78725a5006a7e4aadb13ba614792b2aa8650a202"
}
META = {"version.json", "SHA256SUMS.txt", *PINNED}


def version_bytes():
    return canonical(dict(schema="hmg-cli-rc-version/v1", channel="rc", tag=TAG, version=VERSION,
                          install_mode="fresh-only", source_sha=SOURCE, targets=sorted(PACKAGES),
                          sha256sums_url=f"https://github.com/{REPOSITORY}/releases/download/{TAG}/SHA256SUMS.txt"))


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def parse(data):
    def unique(pairs):
        require(len(dict(pairs)) == len(pairs), "duplicate JSON field")
        return dict(pairs)

    return json.loads(data.decode("utf-8"), object_pairs_hook=unique)


def archive(target):
    suffix = ".zip" if target in WINDOWS else ".tar.gz"
    return f"hmg-{VERSION}-{target}{suffix}"


def package_hashes():
    return {archive(t): h for t, h in PACKAGES.items()}


def checksums(assets):
    return "".join(f"{assets[k]}  {k}\n" for k in sorted(assets)).encode()


def identity(run):
    require(isinstance(run, str) and re.fullmatch(
        r"https://github\.com/HMG-AI/HMG/actions/runs/[1-9][0-9]*", run), "verification run")
    # A source CI run or a mixed-result build is never a reuse verification.
    require(run.rsplit("/", 1)[1] not in {"52255768031", "52268375618", "52286920197"}, "wrong run type")
    return dict(verification_profile="cli-fresh-v1", install_mode="fresh-only", channel="rc", tag=TAG, version=VERSION, source_sha=SOURCE,
                repository=REPOSITORY, prerelease=True, make_latest=False,
                verification_run=run, key_id=KEY_ID)


def index_bytes(run, payload):
    return canonical(dict(identity(run), schema="hmg-cli-rc-assets/v1", assets=payload))


def record(run, assets):
    return dict(identity(run), schema="hmg-cli-rc-review/v1", assets=assets,
                asset_set_sha256=sha(checksums(assets)))


def verify_record(proof):
    assets = proof["assets"]
    run = proof["verification_run"]
    require(set(assets) == set(package_hashes()) | META | {INDEX, SIG}, "expected 12 fresh-install assets")
    require(all(isinstance(h, str) and re.fullmatch("[0-9a-f]{64}", h)
                for h in assets.values()), "asset digest")
    require(len(set(assets.values())) == len(assets), "repeated asset bytes")
    require(all(assets[k] == h for k, h in package_hashes().items()), "unexpected package")
    require(assets["SHA256SUMS.txt"] == sha(checksums(package_hashes())), "three checksums")
    require(all(assets[k] == value for k, value in PINNED.items()), "fresh installer input")
    require(assets["version.json"] == sha(version_bytes()), "preview version")
    payload = {k: h for k, h in assets.items() if k not in {INDEX, SIG}}
    require(assets[INDEX] == sha(index_bytes(run, payload)), "index digest")
    require(canonical(proof) == canonical(record(run, assets)), "preview policy or asset set")
    return proof["asset_set_sha256"]


def verify_signature(data, signature):
    require(len(signature) == 64, "Ed25519 signature length")
    public = subprocess.check_output(
        ["openssl", "pkey", "-pubin", "-in", str(KEY), "-outform", "DER"])
    require(KEY_ID == "ed25519-spki-sha256-" + sha(public), "untrusted verification key")
    with tempfile.TemporaryDirectory() as folder:
        message, sig = Path(folder) / "message", Path(folder) / "sig"
        message.write_bytes(data)
        sig.write_bytes(signature)
        subprocess.run(["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", str(KEY),
                        "-rawin", "-in", str(message), "-sigfile", str(sig)],
                       stdout=subprocess.DEVNULL, check=True)


def verify_promotion(proof, tree, trailers):
    digest = verify_record(proof)
    require(re.fullmatch(r"sha1:[a-f0-9]{40}", tree), "public promotion tree")
    fields = {
        "Source-Repository": "HMG-AI/HMG", "Source-Tag": TAG, "Source-SHA": SOURCE,
        "Workflow-Run": proof["verification_run"], "Asset-Set-SHA256": digest,
        "Candidate-Tree": tree, "Provenance-Key-ID": KEY_ID,
    }
    signature = "Provenance-Signature-Ed25519"
    require(len(trailers) == 8 and set(trailers) == {
        f"HMG-{k}: {v}" for k, v in fields.items()
    } | {s for s in trailers if s.startswith("HMG-" + signature + ": ")}, "promotion fields")
    encoded, = [s.split(": ", 1)[1] for s in trailers if s.startswith("HMG-" + signature + ": ")]
    raw = base64.b64decode(encoded, validate=True)
    require(base64.b64encode(raw).decode() == encoded, "signature encoding")
    statement = ("HMG-PUBLIC-CLI-RC-PROVENANCE-V1\n"
                 f"target-repository={REPOSITORY}\ntarget-branch=main\n"
                 f"candidate-tree={tree}\nrecord-sha256={sha(canonical(proof))}\n")
    verify_signature(statement.encode(), raw)
    return digest


def verify_windows(metadata, target):
    descriptor = f"hmg-{target}.install.json"
    manifest = f"hmg-{target}.manifest.json"
    expected = dict(schema="hmg.windows-install-release/v1", version=VERSION,
                    source_sha=SOURCE, target=target, archive_name=archive(target),
                    manifest_name=manifest, manifest_file_sha256=sha(metadata[manifest]))
    require(parse(metadata[descriptor]) == expected, "Windows descriptor")
    content = parse(metadata[manifest])
    require(content["schema"] == "hmg-release-manifest/v1" and
            re.fullmatch("[0-9a-f]{64}", content["manifest_sha256"]), "Windows manifest")
    require(set(content) == {"schema", "bundle", "manifest_sha256"}
            and set(content["bundle"]) == {"candidate", "members", "tool_manifest_sha256"}
            and re.fullmatch("[0-9a-f]{64}", content["bundle"]["tool_manifest_sha256"]),
            "Windows manifest shape")
    candidate = content["bundle"]["candidate"]
    shared = dict(target=target, source_sha=SOURCE, version=VERSION,
                  build_identity=f"hmg/{VERSION}/{SOURCE}/{target}/release",
                  protocol_version=candidate["protocol_version"])
    require(isinstance(shared["protocol_version"], str) and shared["protocol_version"]
            and candidate == dict(shared, asset_sha256=PACKAGES[target]), "Windows identity")
    members = content["bundle"]["members"]
    names = {"cli": "hmg.exe", "server": "hmg-server.exe", "hook-worker": "hmg-hook-worker.exe"}
    require(set(members) == set(names), "Windows triplet")
    for kind, name in names.items():
        obj = members[kind]
        require(obj == dict(shared, component=kind, path=name, sha256=obj["sha256"]) and
                re.fullmatch("[0-9a-f]{64}", obj["sha256"]), "Windows member identity")
    return {v["path"]: v["sha256"] for v in members.values()}


def verify_folder(folder, run):
    """Check a sealed staging snapshot. The native installer gate remains mandatory."""
    paths = {p.name: p for p in folder.iterdir()}
    require(set(paths) == set(package_hashes()) | META | {INDEX, SIG}, "asset names")
    require(all(not p.is_symlink() and p.is_file() and 0 < p.stat().st_size <=
                (64 << 20 if name in package_hashes() else 1 << 20)
                for name, p in paths.items()), "unexpected file")
    metadata = {k: p.read_bytes() for k, p in paths.items() if k not in package_hashes()}
    hashes = {k: sha(data) for k, data in metadata.items()}
    hashes.update({k: sha(paths[k].read_bytes()) for k in package_hashes()})
    proof = record(run, hashes)
    verify_record(proof)
    verify_signature(metadata[INDEX], metadata[SIG])
    require(metadata["version.json"] == version_bytes(), "preview version")
    for target in WINDOWS:
        expected = verify_windows(metadata, target)
        with zipfile.ZipFile(paths[archive(target)]) as files:
            require(sorted(files.namelist()) == sorted(expected), "Windows archive layout")
            for name, digest in expected.items():
                require(sha(files.read(name)) == digest, "Windows member hash")
    return proof


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: cli_rc_contract.py SEALED_DIRECTORY VERIFICATION_RUN_URL")
    sys.stdout.buffer.write(canonical(verify_folder(Path(sys.argv[1]), sys.argv[2])))
