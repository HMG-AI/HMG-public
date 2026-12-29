"""Offline v1.9.0 CLI release validator for protected assembly and publication."""

import argparse
import hashlib
import io
import json
import re
import stat
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path


VERSION = "1.9.0"
TAG = "v" + VERSION
TARGETS = ("aarch64-apple-darwin", "aarch64-pc-windows-msvc", "x86_64-apple-darwin",
           "x86_64-pc-windows-msvc", "x86_64-unknown-linux-gnu")
WINDOWS = {t for t in TARGETS if t.endswith("windows-msvc")}
COMPONENTS = {"cli": "hmg", "server": "hmg-server", "hook-worker": "hmg-hook-worker"}
INDEX = "version.json"
SIGNATURE = "version.json.sig"
SCHEMA = "hmg-release-manifest/v1"
FINGERPRINT = "10a79fee35f78fbe9542c7a9b639e564dd6c99c7068c7fb3b230084dca670fe2"
# Private checkout: scripts/. Public publisher control checkout: .github/scripts/.
ROOT = Path(__file__).resolve().parents[1]
KEY_DIR = ROOT if ROOT.name == ".github" else ROOT / ".github"
KEY = KEY_DIR / "provenance-keys" / f"ed25519-spki-sha256-{FINGERPRINT}.pem"
PREVIEW_SOURCE = "b351b136be4cf7f11f2d0c6a95f70e663f83e2d9"
PREVIEW_ARCHIVES = {
    "72e64d2b6074e1c4cfec389b474d0fb1e073894648b88071c64d448c8c585ce9",
    "6d2decce7d07a9a65e1a2337655b6b09bbf86b71ce1c5c001d56f30e7c559721",
    "47e6da7decac86fca8bcb303084857aa68243389775c5c822732795eb7b9b800",
    "9da37d3a69a4991d01b1694e865afc1500b13ac08c1a99bd5b5afac1618b8ecc",
    "415c6ce78cd06ff95518b36c2582980fcf137de2e1dec1f9ab82232f923d45c0",
}


def archive(target):
    return f"hmg-{VERSION}-{target}" + (".zip" if target in WINDOWS else ".tar.gz")


PACKAGES = {archive(t) for t in TARGETS}
PAYLOAD = (PACKAGES | {"SHA256SUMS.txt", "install.sh", "install.ps1"}
           | {f"hmg-{t}.manifest.json" for t in TARGETS}
           | {f"hmg-{t}.install.json" for t in WINDOWS})
ASSETS = PAYLOAD | {INDEX, SIGNATURE}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical(obj):
    return (json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                       allow_nan=False) + "\n").encode("ascii")


def checksums(hashes):
    return "".join(f"{hashes[k]}  {k}\n" for k in sorted(hashes)).encode("ascii")


def parse(raw):
    def unique(pairs):
        result = dict(pairs)
        require(len(result) == len(pairs), "duplicate JSON field")
        return result

    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique)


def manifest_digest(bundle):
    """Native v1 digest: fixed field order, big-endian lengths, UTF-8 values."""
    digest = hashlib.sha256()

    def add(key, value):
        for data, width in ((key.encode(), 4), (value.encode(), 8)):
            digest.update(len(data).to_bytes(width, "big"))
            digest.update(data)

    add("domain", SCHEMA)
    for name in ("version", "source_sha", "target", "asset_sha256",
                 "build_identity", "protocol_version"):
        add("candidate." + name, bundle["candidate"][name])
    add("bundle.tool_manifest_sha256", bundle["tool_manifest_sha256"])
    for kind, stem in COMPONENTS.items():
        member = bundle["members"][kind]
        for name in ("component", "path", "version", "source_sha", "target",
                     "build_identity", "protocol_version", "sha256"):
            add(f"member.{stem}.{name}", stem if name == "component" else member[name])
    return digest.hexdigest()


def binary_hashes(data, target):
    """Hash exactly three root binaries without extracting or executing them."""
    windows = target in WINDOWS
    expected = {s + (".exe" if windows else "") for s in COMPONENTS.values()}
    hashes = {}

    def record(name, size, stream):
        require(name in expected and name not in hashes, "archive member name")
        require(0 < size <= 256 << 20, "archive member size")
        digest = hashlib.sha256()
        count = 0
        with stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                count += len(chunk)
                require(count <= size, "member overflow")
                digest.update(chunk)
        require(count == size, "truncated member")
        hashes[name] = digest.hexdigest()

    if windows:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            for info in z.infolist():
                mode = stat.S_IFMT(info.external_attr >> 16)
                require(mode in (0, stat.S_IFREG) and info.orig_filename == info.filename
                        and not info.is_dir(), "ZIP member type")
                record(info.filename, info.file_size, z.open(info))
    else:
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
            for info in tar:
                require(info.isreg() and not info.issparse() and info.mode & 0o111,
                        "TAR member type or mode")
                record(info.name, info.size, tar.extractfile(info))
    require(set(hashes) == expected and len(set(hashes.values())) == 3, "binary triplet")
    return hashes


def verify_target(files, hashes, target, source):
    name = f"hmg-{target}.manifest.json"
    package = archive(target)
    if target in WINDOWS:
        descriptor = dict(schema="hmg.windows-install-release/v1", version=VERSION,
                          source_sha=source, target=target, archive_name=package,
                          manifest_name=name, manifest_file_sha256=hashes[name])
        require(parse(files[f"hmg-{target}.install.json"]) == descriptor, "Windows descriptor")
    manifest = parse(files[name])
    bundle = manifest["bundle"]
    protocol = bundle["candidate"]["protocol_version"]
    require(isinstance(protocol, str) and protocol.strip(), "protocol version")
    tool = bundle["tool_manifest_sha256"]
    require(isinstance(tool, str) and re.fullmatch("[0-9a-f]{64}", tool), "tool manifest digest")
    shared = dict(version=VERSION, source_sha=source, target=target, protocol_version=protocol,
                  build_identity=f"hmg/{VERSION}/{source}/{target}/release")
    candidate = dict(shared, asset_sha256=hashes[package])
    require(bundle["candidate"] == candidate, "candidate identity")
    members = {}
    binaries = binary_hashes(files[package], target)
    for kind, stem in COMPONENTS.items():
        path = stem + (".exe" if target in WINDOWS else "")
        members[kind] = dict(shared, component=kind, path=path, sha256=binaries[path])
    expected = dict(candidate=candidate, members=members, tool_manifest_sha256=tool)
    require(bundle == expected, "member identity")
    require(manifest == dict(schema=SCHEMA, bundle=expected, manifest_sha256=manifest_digest(expected)),
            "native manifest digest or shape")
    return protocol


def snapshot(folder, expected):
    folder = Path(folder)
    require(not folder.is_symlink() and {f.name for f in folder.iterdir()} == expected, "asset names")
    files = {}
    for name in sorted(expected):
        path = folder / name
        limit = (128 if name in PACKAGES else 1) << 20
        require(not path.is_symlink() and path.is_file() and 0 < path.stat().st_size <= limit,
                "asset type or size")
        files[name] = path.read_bytes()
    return files


def checked_index(files, source, run):
    require(re.fullmatch("[0-9a-f]{40}", source) and source not in (PREVIEW_SOURCE, "0" * 40),
            "stable source")
    require(re.fullmatch(r"https://github\.com/HMG-AI/HMG/actions/runs/[1-9][0-9]*", run),
            "private source run")
    hashes = {k: sha(files[k]) for k in PAYLOAD}
    require(len(set(hashes.values())) == len(hashes), "duplicate asset bytes")
    packages = {k: hashes[k] for k in PACKAGES}
    require(not PREVIEW_ARCHIVES.intersection(packages.values()), "preview archive")
    require(files["SHA256SUMS.txt"] == checksums(packages), "five package checksums")
    protocols = {verify_target(files, hashes, t, source) for t in TARGETS}
    require(len(protocols) == 1, "mixed protocol versions")
    return canonical(dict(schema="hmg-cli-stable/v1", manifest_version=1, channel="stable",
                          version=VERSION, tag=TAG, source_sha=source, source_run=run,
                          update_command="hmg update", assets=hashes,
                          sha256sums_url=f"https://github.com/HMG-AI/HMG-public/releases/download/{TAG}/SHA256SUMS.txt"))


def index_bytes(folder, source_sha, source_run):
    """Validate the 15 unsigned files and return the exact bytes to sign."""
    return checked_index(snapshot(folder, PAYLOAD), source_sha, source_run)


def verify_signature(message, signature):
    require(len(signature) == 64, "Ed25519 signature length")
    der = subprocess.check_output(["openssl", "pkey", "-pubin", "-in", str(KEY), "-outform", "DER"])
    require(sha(der) == FINGERPRINT, "untrusted public key")
    with tempfile.TemporaryDirectory() as tmp:
        key, data, sig = (Path(tmp) / n for n in ("key.der", "version.json", SIGNATURE))
        key.write_bytes(der)
        data.write_bytes(message)
        sig.write_bytes(signature)
        subprocess.run(["openssl", "pkeyutl", "-verify", "-pubin", "-keyform", "DER",
                        "-inkey", str(key), "-rawin", "-in", str(data), "-sigfile", str(sig)],
                       stdout=subprocess.DEVNULL, check=True)


def verify_folder(folder, source_sha, source_run):
    """Check signed index plus the 15 bound files and return the 17-file digest."""
    files = snapshot(folder, ASSETS)
    verify_signature(files[INDEX], files[SIGNATURE])
    require(files[INDEX] == checked_index(files, source_sha, source_run), "signed stable index")
    return sha(checksums({k: sha(v) for k, v in files.items()}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="operation", required=True)
    commands.add_parser("names")
    for operation in ("index", "verify"):
        command = commands.add_parser(operation)
        command.add_argument("folder")
        command.add_argument("source_sha")
        command.add_argument("source_run")
    args = parser.parse_args()
    if args.operation == "names":
        print(*sorted(ASSETS), sep="\n")
    elif args.operation == "index":
        sys.stdout.buffer.write(index_bytes(args.folder, args.source_sha, args.source_run))
    else:
        print(verify_folder(args.folder, args.source_sha, args.source_run))
