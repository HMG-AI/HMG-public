"""Native smoke test for the public, fresh-only CLI. Downloads one original archive."""
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import tempfile
import queue
import threading
import uuid

HERE = Path(__file__).resolve().parent
WIN = os.name == "nt"
PS = ["powershell.exe", "-NoLogo", "-NoProfile", "-NonInteractive", "-File"] if WIN else []
TARGETS = {
    ("Darwin", "arm64"): "aarch64-apple-darwin",
    ("Linux", "x86_64"): "x86_64-unknown-linux-gnu",
    ("Windows", "amd64"): "x86_64-pc-windows-msvc",
}


def check(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(argv, env, cwd, refuse=False):
    proc = subprocess.run(argv, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=330)
    output = proc.stdout.decode("utf-8", errors="replace")
    check((proc.returncode != 0) == refuse, output[-1500:])
    return output


def session(cmd, env, cwd, method, args):
    # Use a different stdio server process for each session, with no agent or model.
    messages = [
        {"id": 1, "method": "initialize", "params": {
            "protocolVersion": "2024-11-05", "capabilities": {},
            "clientInfo": {"name": "install-check", "version": "1"}}},
        {"method": "notifications/initialized", "params": {}},
        {"id": 2, "method": "tools/call", "params": {"name": method, "arguments": args}},
    ]
    # Wait for each reply before closing stdin. EOF cancels in-flight requests.
    with subprocess.Popen(cmd, cwd=cwd, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL, encoding="utf-8") as proc:
        lines = queue.Queue()

        def reader():
            for line in proc.stdout:
                lines.put(line)
            lines.put(None)

        threading.Thread(target=reader, daemon=True).start()
        try:
            for message in messages:
                proc.stdin.write(json.dumps(dict(message, jsonrpc="2.0")) + "\n")
                proc.stdin.flush()
                if "id" not in message:
                    continue
                while True:
                    line = lines.get(timeout=60)
                    check(line, "Unexpected MCP EOF")
                    reply = json.loads(line)
                    if reply.get("id") == message["id"]:
                        break
                check("result" in reply and not reply["result"].get("isError"), str(reply)[:500])
            return json.dumps(reply["result"]["content"])
        finally:
            proc.stdin.close()
            check(proc.wait(timeout=30) == 0, "MCP server exit")


def verify(home):
    target = TARGETS[platform.system(), platform.machine().lower()]
    manifest = json.loads((HERE.parent / "public-manifest.json").read_bytes())
    release = manifest["download"]
    version = release["version"]
    spec = release["targets"][target]
    check(release["install_mode"] == "fresh-only" and release["tag"] == "v" + version, "channel")
    check(release["release_primary"] ==
          "https://github.com/HMG-AI/HMG-public/releases/download/v" + version, "source")
    sums = "".join(sorted(f"{s['sha256']}  {s['archive']}\n" for s in release["targets"].values()))
    check((HERE / "cli-SHA256SUMS.txt").read_text() == sums, "checksum list")
    installer = HERE / ("install.ps1" if WIN else "install.sh")
    check(spec["sha256"] in installer.read_text() and release["source_sha"] in installer.read_text(),
          "installer pins")
    install = PS + [installer] if WIN else ["sh", installer]
    root = home / ("HMG-" + version)
    cli = PS + [root / ("hmg.ps1" if WIN else "hmg")]
    server = PS + [root / ("hmg-server.ps1" if WIN else "hmg-server")]
    env = dict(os.environ, HOME=str(home), USERPROFILE=str(home))
    if WIN:
        env["PSMODULEPATH"] = str(Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/Modules")
    print("Native install", target, "archive", spec["sha256"], "installer", sha(installer), flush=True)
    check(not root.exists(), "need a fresh directory")
    run(install, env, home)
    check((root / "data/hmg/stores/default").is_dir(), "isolated store")
    expected = "hmg " + version + "-community (build " + release["source_sha"][:8] + ")"
    check(run(cli + ["version"], env, home).splitlines()[0] == expected, "CLI version")
    for name, digest in spec["members"].items():
        check(sha(root / "bin" / name) == digest, name)
    print(expected, "all three installed file hashes match", flush=True)
    marker = "install-check-" + uuid.uuid4().hex
    session(server, env, home, "memory_memorize",
            {"content": "The archive test marker is " + marker, "source": "install-check"})
    def snapshot():
        return {p: sha(p) for p in root.rglob("*") if p.is_file()}

    before = snapshot()
    check("already exists" in run(install, env, home, refuse=True), "repeat refused for wrong reason")
    check(before == snapshot(), "existing files changed")
    answer = session(server, env, home, "memory_recall", {"query": "archive test marker"})
    check(marker in answer, "new MCP process could not read the original record")

    old = home / "previous"
    old.mkdir()
    (old / "keyspaces").mkdir()
    sentinel = old / "keep"
    sentinel.write_bytes(b"unchanged")
    dest = old / "nested"
    dest_arg = ["-InstallRoot", dest] if WIN else [dest]
    run(install + dest_arg, env, home, refuse=True)
    check(not dest.exists() and sentinel.read_bytes() == b"unchanged", "old store touched")
    bad = home / "corrupt"
    bad.mkdir()
    (bad / spec["archive"]).write_bytes(b"truncated")
    dest = home / "rejected"
    args = ["-InstallRoot", dest, "-ArchiveDirectory", bad] if WIN else [dest, bad]
    check("SHA-256" in run(install + args, env, home, refuse=True) and not dest.exists(), "bad archive")
    print("PASS", target, "fresh install, MCP write/reopen, no overwrite, old store and bad archive refused")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="hmg test ") as folder:
        verify(Path(folder).resolve())
