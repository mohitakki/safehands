import json
import os
import subprocess
import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as home:
    root = Path(home) / ".safehands"
    root.mkdir()
    profile = root / "profile.txt"
    profile.write_text("write-file=allow\nrun-command=allow\n")

    def run(*args):
        return subprocess.check_output(
            ["./safehands", *args], env=dict(os.environ, HOME=home), text=True
        )

    assert "deny" in run("check", "unknown")
    assert "DENY" in run("do", "write-file", str(profile), "hello")
    assert "DENY" in run("do", "write-file", "../.safehands/audit.log", "hello")
    assert "DONE" in run("do", "write-file", "proof.txt", "original")
    folder = Path(home) / "SafeHands"
    (folder / "link.txt").symlink_to(profile)
    assert "DENY" in run("do", "write-file", "link.txt", "replace")
    assert "DONE" in run("do", "write-file", "proof.txt", "modified")
    assert "RESTORED" in run("undo")
    assert (folder / "proof.txt").read_text() == "original"
    events = list(map(json.loads, run("audit").strip().splitlines()))
    times = [e["time"] for e in events if e["event"] == "done"]
    assert times[1] - times[0] >= 0.30
    print(
        "PASS protected files, traversal, symlink, backup/undo, rate",
        round(times[1] - times[0], 3),
    )
