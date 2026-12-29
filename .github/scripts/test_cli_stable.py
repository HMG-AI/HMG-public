"""Small offline v1.9.0 fixtures. No release keys or network access required."""

import io
import re
import json
import subprocess
import tarfile
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

import cli_stable as stable

PUBLIC_PIN = stable.FINGERPRINT
SOURCE = "1" * 40
RUN = "https://github.com/HMG-AI/HMG/actions/runs/123"
LINUX = "x86_64-unknown-linux-gnu"
WINDOWS = "aarch64-pc-windows-msvc"


def archive_bytes(target, parts, extra=None):
    buffer = io.BytesIO()
    entries = list(parts.items())
    if extra:
        entries.append(extra)
    if target in stable.WINDOWS:
        with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as z:
            for name, data in entries:
                z.writestr(name, data)
    else:
        with tarfile.open(fileobj=buffer, mode="w:gz") as tar:
            for name, data in entries:
                info = tarfile.TarInfo(name)
                info.size, info.mode = len(data), 0o755
                tar.addfile(info, io.BytesIO(data))
    return buffer.getvalue()


def fixture():
    files = {"install.sh": b"unix", "install.ps1": b"windows"}
    for target in stable.TARGETS:
        suffix = ".exe" if target in stable.WINDOWS else ""
        shared = dict(source_sha=SOURCE, version="1.9.0", target=target,
                      protocol_version="2025-06-18", build_identity=f"hmg/1.9.0/{SOURCE}/{target}/release")
        members, parts = {}, {}
        for component, name in stable.COMPONENTS.items():
            filename = name + suffix
            parts[filename] = (target + filename).encode()
            members[component] = dict(shared, component=component, path=filename,
                                      sha256=stable.sha(parts[filename]))
        archive = stable.archive(target)
        files[archive] = archive_bytes(target, parts)
        bundle = dict(candidate=dict(shared, asset_sha256=stable.sha(files[archive])),
                      members=members, tool_manifest_sha256="5" * 64)
        manifest = f"hmg-{target}.manifest.json"
        files[manifest] = json.dumps(dict(schema=stable.SCHEMA, bundle=bundle,
                                           manifest_sha256=stable.manifest_digest(bundle)),
                                     indent=2).encode()
        if target in stable.WINDOWS:
            files[f"hmg-{target}.install.json"] = stable.canonical(dict(
                schema="hmg.windows-install-release/v1", version="1.9.0", source_sha=SOURCE,
                target=target, archive_name=archive, manifest_name=manifest,
                manifest_file_sha256=stable.sha(files[manifest])))
    files["SHA256SUMS.txt"] = stable.checksums({k: stable.sha(files[k]) for k in stable.PACKAGES})
    return files


class Contract(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.folder = self.root / "payload"
        self.folder.mkdir()
        self.files = fixture()
        for name, data in self.files.items():
            (self.folder / name).write_bytes(data)

    def test_frozen_shape(self):
        self.assertEqual(len(stable.ASSETS), 17)
        self.assertEqual(len(stable.PACKAGES), 5)
        self.assertEqual(len(stable.WINDOWS), 2)
        self.assertNotIn("aarch64-unknown-linux-gnu", stable.TARGETS)
        self.assertFalse(any("Desktop" in name for name in stable.ASSETS))
        data = stable.index_bytes(self.folder, SOURCE, RUN)
        self.assertEqual(data, subprocess.check_output(
            ["python3", "-IB", stable.__file__, "index", str(self.folder), SOURCE, RUN]))
        self.assertEqual(json.loads(data), dict(
            schema="hmg-cli-stable/v1", manifest_version=1, version="1.9.0", tag="v1.9.0",
            source_sha=SOURCE, source_run=RUN, channel="stable", update_command="hmg update",
            sha256sums_url="https://github.com/HMG-AI/HMG-public/releases/download/v1.9.0/SHA256SUMS.txt",
            assets={k: stable.sha(v) for k, v in self.files.items()}))

    def test_native_digest_vector(self):
        # Independently fixed v1 digest from the native release manifest contract.
        source = "0123456789abcdef0123456789abcdef01234567"
        shared = dict(version="1.7.8", source_sha=source, target=LINUX,
                      build_identity=f"hmg/1.7.8/{source[:16]}/{LINUX}/release",
                      protocol_version="2025-06-18")
        members = {k: dict(shared, component=k, path=name, sha256=digit * 64)
                   for (k, name), digit in zip(stable.COMPONENTS.items(), "bcd")}
        bundle = dict(candidate=dict(shared, asset_sha256="a" * 64), members=members,
                      tool_manifest_sha256="e" * 64)
        self.assertEqual(stable.manifest_digest(bundle),
                         "a2b8b75eec831e4f10452bea8c2ddc125ac18aadd526636fd0c5f80335f84f21")

    def test_wrong_source_or_run(self):
        for source, run in [(stable.PREVIEW_SOURCE, RUN), ("abcd", RUN), ("2" * 40, RUN),
                            (SOURCE, RUN.replace("HMG-AI", "other")), (SOURCE, RUN + "/retry")]:
            with self.subTest(source=source, run=run), self.assertRaises(ValueError):
                stable.index_bytes(self.folder, source, run)
        with patch.object(stable, "PREVIEW_ARCHIVES", {stable.sha(self.files[stable.archive(LINUX)])}):
            with self.assertRaisesRegex(ValueError, "preview archive"):
                stable.index_bytes(self.folder, SOURCE, RUN)

    def test_exact_directory(self):
        for name in self.files:
            with self.subTest(missing=name), self.assertRaises(ValueError):
                (self.folder / name).unlink()
                stable.index_bytes(self.folder, SOURCE, RUN)
            (self.folder / name).write_bytes(self.files[name])
        (self.folder / "unexpected").write_bytes(b"extra")
        with self.assertRaises(ValueError):
            stable.index_bytes(self.folder, SOURCE, RUN)

    def test_manifest_and_descriptor(self):
        name = f"hmg-{LINUX}.manifest.json"
        doc = json.loads(self.files[name])
        for field in ("path", "component", "target", "sha256", "source_sha", "build_identity"):
            altered = json.loads(self.files[name])
            altered["bundle"]["members"]["cli"][field] = "wrong"
            altered["manifest_sha256"] = stable.manifest_digest(altered["bundle"])
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "member identity"):
                stable.checked_index(dict(self.files, **{name: stable.canonical(altered)}), SOURCE, RUN)
        for altered in (dict(doc, manifest_sha256="0" * 64), dict(doc, extra=True)):
            with self.assertRaisesRegex(ValueError, "native manifest"):
                stable.checked_index(dict(self.files, **{name: stable.canonical(altered)}), SOURCE, RUN)
        with self.assertRaisesRegex(ValueError, "duplicate JSON"):
            stable.parse(b'{"x":1,"x":2}')
        descriptor = f"hmg-{WINDOWS}.install.json"
        self.files[descriptor] = self.files[descriptor].replace(b"1.9.0", b"1.8.2")
        with self.assertRaisesRegex(ValueError, "Windows descriptor"):
            stable.checked_index(self.files, SOURCE, RUN)

    def test_repacked_binary(self):
        for target in (LINUX, WINDOWS):
            suffix = ".exe" if target in stable.WINDOWS else ""
            parts = {name + suffix: name.encode() for name in stable.COMPONENTS.values()}
            with self.subTest(target=target), self.assertRaisesRegex(ValueError, "member name"):
                stable.binary_hashes(archive_bytes(target, parts, ("other", b"junk")), target)
            package = stable.archive(target)
            files = dict(self.files)
            files[package] = archive_bytes(target, parts)
            hashes = {k: stable.sha(v) for k, v in files.items()}
            with self.assertRaisesRegex(ValueError, "candidate identity"):
                stable.verify_target(files, hashes, target, SOURCE)
            hashes[package] = stable.sha(self.files[package])
            with self.assertRaisesRegex(ValueError, "member identity"):
                stable.verify_target(files, hashes, target, SOURCE)
        self.files["SHA256SUMS.txt"] += b"\n"
        with self.assertRaisesRegex(ValueError, "package checksums"):
            stable.checked_index(self.files, SOURCE, RUN)

    def check_publisher(self, public, fingerprint, digest):
        # Exercise the Bash routing and signed aggregate in a separate data
        # checkout. Replace only the trust root in a temporary control copy.
        scripts = Path(stable.__file__).parent
        publisher = (scripts / "publish-promoted-release.sh").read_text()
        control = self.root / "publisher-control" / ".github" / "scripts"
        control.mkdir(parents=True)
        checker = control / "cli_stable.py"
        checker.write_text(Path(stable.__file__).read_text().replace(PUBLIC_PIN, fingerprint))
        key = control.parent / "provenance-keys" / f"ed25519-spki-sha256-{fingerprint}.pem"
        key.parent.mkdir()
        key.write_bytes(public.read_bytes())
        candidate = self.root / "candidate"
        candidate.mkdir()
        functions = "\n".join(re.findall(
            r"^(?:write_expected_assets|verify_local_asset_set)\(\) \{\n.*?^\}$",
            publisher, re.M | re.S))
        command = """set -Eeuo pipefail
export LC_ALL=C
cli_stable="$1"
workflow_run="$2"
expected_asset_count=17
""" + functions + """
write_expected_assets 1.9.0 expected
verify_local_asset_set ../payload expected "$3" v1.9.0 "$4" aggregate
"""
        args = ["bash", "-c", command, "fixture", str(checker), RUN, digest, SOURCE]
        subprocess.run(args, cwd=candidate, check=True)
        self.assertEqual((candidate / "expected").read_text().splitlines(), sorted(stable.ASSETS))
        self.assertEqual(stable.sha((candidate / "aggregate").read_bytes()), digest)
        for pos, wrong in ((5, RUN + "7"), (6, "0" * 64), (7, "2" * 40)):
            bad = args.copy()
            bad[pos] = wrong
            result = subprocess.run(bad, cwd=candidate, capture_output=True)
            self.assertNotEqual(result.returncode, 0)

    def test_offline_signature_and_aggregate(self):
        private = self.root / "ephemeral"
        public = self.root / "public.pem"
        subprocess.run(["openssl", "genpkey", "-algorithm", "ED25519", "-out", str(private)], check=True)
        subprocess.run(["openssl", "pkey", "-in", str(private), "-pubout", "-out", str(public)], check=True)
        der = subprocess.check_output(["openssl", "pkey", "-pubin", "-in", str(public), "-outform", "DER"])
        index = self.folder / stable.INDEX
        sig = self.folder / stable.SIGNATURE
        index.write_bytes(stable.index_bytes(self.folder, SOURCE, RUN))
        subprocess.run(["openssl", "pkeyutl", "-sign", "-rawin", "-inkey", str(private),
                        "-in", str(index), "-out", str(sig)], check=True)
        with patch.object(stable, "KEY", public):
            with self.assertRaisesRegex(ValueError, "untrusted public key"):
                stable.verify_folder(self.folder, SOURCE, RUN)
            with patch.object(stable, "FINGERPRINT", stable.sha(der)):
                digest = stable.verify_folder(self.folder, SOURCE, RUN)
                self.check_publisher(public, stable.sha(der), digest)
                self.assertEqual(digest, stable.sha(stable.checksums(
                    {p.name: stable.sha(p.read_bytes()) for p in self.folder.iterdir()})))
                with self.assertRaisesRegex(ValueError, "signed stable index"):
                    stable.verify_folder(self.folder, SOURCE, RUN + "4")
                (self.folder / "install.sh").write_bytes(b"changed")
                with self.assertRaisesRegex(ValueError, "signed stable index"):
                    stable.verify_folder(self.folder, SOURCE, RUN)
                sig.write_bytes(bytes(64))
                with self.assertRaises(subprocess.CalledProcessError):
                    stable.verify_folder(self.folder, SOURCE, RUN)
                sig.write_bytes(b"")
                with self.assertRaises(ValueError):
                    stable.verify_folder(self.folder, SOURCE, RUN)


if __name__ == "__main__":
    unittest.main()
