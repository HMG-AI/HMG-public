"""Offline tests. Signing material lives only in the temporary fixture."""

import base64
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import cli_rc_contract as rc
import cli_rc_review as review

RUN = "https://github.com/HMG-AI/HMG/actions/runs/123"
TREE = "sha1:" + "2" * 40


def fixture():
    assets = rc.package_hashes()
    assets.update(rc.PINNED)
    assets["version.json"] = rc.sha(rc.version_bytes())
    assets["SHA256SUMS.txt"] = rc.sha(rc.checksums(rc.package_hashes()))
    assets[rc.INDEX] = rc.sha(rc.index_bytes(RUN, assets))
    assets[rc.SIG] = "3" * 64
    return rc.record(RUN, assets)


class Contract(unittest.TestCase):
    def test_frozen_set(self):
        p = fixture()
        self.assertEqual(len(p["assets"]), 12)
        self.assertEqual(len(rc.PACKAGES), 3)
        self.assertNotIn("aarch64-unknown-linux-gnu", rc.PACKAGES)
        self.assertEqual(rc.verify_record(p), p["asset_set_sha256"])
        self.assertEqual(len(rc.checksums(rc.package_hashes()).splitlines()), 3)

    def test_fresh_only(self):
        p = fixture()
        self.assertEqual(set(rc.PACKAGES), {"x86_64-unknown-linux-gnu",
                         "x86_64-pc-windows-msvc", "aarch64-apple-darwin"})
        self.assertEqual(p["verification_profile"], "cli-fresh-v1")
        self.assertEqual(p["install_mode"], "fresh-only")
        self.assertEqual(rc.parse(rc.version_bytes())["install_mode"], "fresh-only")
        for key, change in (("install_mode", "upgrade"), ("verification_profile", "cli-reuse-v1")):
            with self.assertRaises(ValueError):
                rc.verify_record(dict(p, **{key: change}))

    def test_reindexed_metadata_is_still_pinned(self):
        for name in rc.META:
            with self.subTest(name=name), self.assertRaises(ValueError):
                assets = fixture()["assets"]
                del assets[rc.INDEX], assets[rc.SIG]
                assets[name] = rc.sha(b"unapproved")
                assets[rc.INDEX] = rc.sha(rc.index_bytes(RUN, assets))
                assets[rc.SIG] = "3" * 64
                rc.verify_record(rc.record(RUN, assets))

    def test_no_missing_member(self):
        for name in fixture()["assets"]:
            with self.subTest(name=name), self.assertRaises(ValueError):
                p = fixture()
                del p["assets"][name]
                rc.verify_record(p)

    def test_no_extras(self):
        for name in ("hmg-1.8.2-rc.3-aarch64-unknown-linux-gnu.tar.gz", "other.zip", "extra.dmg"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                p = fixture()
                p["assets"][name] = "4" * 64
                rc.verify_record(p)

    def test_rewritten_archive_even_after_reindexing(self):
        for name in rc.package_hashes():
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "package"):
                assets = fixture()["assets"]
                del assets[rc.INDEX], assets[rc.SIG]
                assets[name] = "8" * 64
                assets[rc.INDEX] = rc.sha(rc.index_bytes(RUN, assets))
                assets[rc.SIG] = "3" * 64
                rc.verify_record(rc.record(RUN, assets))

    def test_channel_boundary(self):
        for key, value in dict(channel="stable", tag="v1.8.2", source_sha="9" * 40,
                               prerelease=False, make_latest=True, version="1.8.2",
                               repository="other/repo", key_id="other", extra="x",
                               verification_run=RUN + "/attempts/1").items():
            with self.subTest(key=key), self.assertRaises(ValueError):
                rc.verify_record(dict(fixture(), **{key: value}))
        with self.assertRaises(ValueError):
            rc.verify_record(dict(fixture(), prerelease=1))

    def test_excluded_run_types(self):
        for run_id in ("52255768031", "52268375618", "52286920197"):
            with self.assertRaises(ValueError):
                rc.identity(RUN.rsplit("/", 1)[0] + "/" + run_id)

    def test_duplicate_field(self):
        with self.assertRaises(ValueError):
            rc.parse(b'{"tag":"one", "tag":"two"}')

    def test_unchanged_stable_gate_and_no_publish_job(self):
        root = Path(__file__).resolve().parents[1]
        text = (root / "workflows/review-cli-rc.yml").read_text()
        self.assertNotIn(": write", text)
        self.assertNotIn("secrets.", text)
        self.assertIn("needs: prepare", text)
        self.assertIn("environment: " + review.ENVIRONMENT, text)
        self.assertNotIn("continue-on-error", text)
        self.assertIn("cli_rc_review.py owner", text)


class Trust(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.key = root / "fixture"
        self.pub = root / "public"
        subprocess.run(["openssl", "genpkey", "-algorithm", "ED25519", "-out", self.key], check=True)
        subprocess.run(["openssl", "pkey", "-in", self.key, "-pubout", "-out", self.pub], check=True)
        der = subprocess.check_output(["openssl", "pkey", "-pubin", "-in", self.pub, "-outform", "DER"])
        self.key_id = "ed25519-spki-sha256-" + rc.sha(der)

    def sign(self, data):
        msg = self.key.parent / "input"
        msg.write_bytes(data)
        return subprocess.check_output(["openssl", "pkeyutl", "-sign", "-rawin",
                                        "-inkey", self.key, "-in", msg])

    def test_test_key_rejected_by_production_pin(self):
        with patch.object(rc, "KEY", self.pub), self.assertRaises(ValueError):
            rc.verify_signature(b"abc", self.sign(b"abc"))

    def test_signatures_and_scope(self):
        with patch.multiple(rc, KEY=self.pub, KEY_ID=self.key_id):
            proof = fixture()
            data = rc.index_bytes(RUN, {k: h for k, h in proof["assets"].items()
                                       if k not in {rc.INDEX, rc.SIG}})
            sig = self.sign(data)
            rc.verify_signature(data, sig)
            with self.assertRaises(subprocess.CalledProcessError):
                rc.verify_signature(data + b"x", sig)
            p = rc.record(RUN, dict(proof["assets"], **{rc.SIG: rc.sha(sig)}))
            msg = (f"HMG-PUBLIC-CLI-RC-PROVENANCE-V1\ntarget-repository=HMG-AI/HMG-public\n"
                   f"target-branch=main\ncandidate-tree={TREE}\n"
                   f"record-sha256={rc.sha(rc.canonical(p))}\n").encode()
            signed = base64.b64encode(self.sign(msg)).decode()
            trailers = ["HMG-Source-Repository: HMG-AI/HMG", f"HMG-Source-Tag: {rc.TAG}",
                        f"HMG-Source-SHA: {rc.SOURCE}", f"HMG-Workflow-Run: {RUN}",
                        "HMG-Asset-Set-SHA256: " + p["asset_set_sha256"], "HMG-Candidate-Tree: " + TREE,
                        "HMG-Provenance-Key-ID: " + self.key_id, "HMG-Provenance-Signature-Ed25519: " + signed]
            self.assertEqual(rc.verify_promotion(p, TREE, trailers), p["asset_set_sha256"])
            for bad in (trailers[:-1], trailers + [trailers[0]], trailers[1:] + [trailers[1]]):
                with self.assertRaises(ValueError):
                    rc.verify_promotion(p, TREE, bad)
            tree = "sha1:" + "3" * 40
            trailers[5] = "HMG-Candidate-Tree: " + tree
            with self.assertRaises(subprocess.CalledProcessError):
                rc.verify_promotion(p, tree, trailers)


class Reviews(unittest.TestCase):
    def setUp(self):
        repo = {"full_name": rc.REPOSITORY}
        self.pr = dict(merged_at="now", merge_commit_sha="a", user={"id": 1},
                       base=dict(repo=repo, ref="main"),
                       head=dict(repo=repo, ref="release/hmg-public/" + rc.TAG, sha="b"))
        self.vote = dict(user=dict(id=2, type="User"), state="APPROVED",
                         author_association="MEMBER", commit_id="b")
        self.owner = dict(state="approved", comment="approve token",
                          user=dict(id=review.OWNER, type="User"),
                          environments=[dict(id=review.ENV_ID, name=review.ENVIRONMENT)])

    def test_independent_pr(self):
        review.check_pr([self.pr], [self.vote], "a")
        for votes in ([], [dict(self.vote, user={"id": 1, "type": "User"})],
                      [dict(self.vote, user={"id": 2, "type": "Bot"})],
                      [dict(self.vote, author_association="NONE")], [dict(self.vote, commit_id="old")],
                      [self.vote, dict(self.vote, state="DISMISSED")],
                      [self.vote, dict(self.vote, state="CHANGES_REQUESTED")]):
            with self.subTest(votes=votes), self.assertRaises(ValueError):
                review.check_pr([self.pr], votes, "a")

    def test_explicit_final_review(self):
        review.check_owner([self.owner], "token")
        for votes in ([], [self.owner] * 2, [dict(self.owner, comment="approve old")],
                      [dict(self.owner, user=dict(id=2, type="User"))],
                      [dict(self.owner, state="rejected")], [dict(self.owner, environments=[])],
                      [dict(self.owner, environments=[dict(id=3, name=review.ENVIRONMENT)])]):
            with self.subTest(votes=votes), self.assertRaises(ValueError):
                review.check_owner(votes, "token")


if __name__ == "__main__":
    unittest.main()
