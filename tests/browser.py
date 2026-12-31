"""Exercise the real Blood runner with simulated Safari, dialogs and model replies."""

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

task = (
    "Open the browser, go to [github.com/mohitakki/safehands]"
    "(http://github.com/mohitakki/safehands), and tell me the repo description"
)

# Only the private test copy substitutes OS and network calls. No runtime test flags.
fixture = """
if __name__ == "__main__":
    from unittest.mock import patch
    sys.platform = "darwin"
    def front(*args, **kwargs):
        assert args[0][:3] == ["/usr/bin/osascript","-l","JavaScript"]
        return "com.apple.Terminal" if (ROOT/"lost").exists() else "com.apple.Safari"
    def launch():
        with patch.object(subprocess, "Popen") as child:
            child.return_value.poll.return_value = 0
            original_browser()
            assert child.call_args.args[0] == ["/usr/bin/open", "-a", "Safari"]
        audit("launched")
    original_browser = browser
    browser = launch
    original_focus = safari_focused
    def safari_focused():
        with patch.object(subprocess, "check_output", side_effect=front):
            return original_focus()
    original_approval = browser_approval
    def browser_approval(action,seconds):
        with patch.object(subprocess, "Popen") as child:
            dialog = child.return_value.__enter__.return_value
            dialog.poll.return_value = dialog.returncode = 0
            dialog.stdout.read.return_value = "Allow"
            assert original_approval(action, seconds)
        return True
    def think(task,history,raw):
        assert history[0]["result"] == "DONE open-app"
        if (ROOT/"network-error").exists():
            raise RuntimeError("interrupted observation")
        if len(history)==1:
            if (ROOT/"lose-focus").exists():
                (ROOT/"lost").touch()
            return dict(action="key",text="cmd+l")
        return dict(action="done",summary="browser ready")
    def mac(name,args):
        assert name=="key" and args==["cmd+l"]
        audit("sent")
    # Fail immediately on focus loss in the fixture.
    original_check = check_browser_focus
    def check_browser_focus(wait=False):
        original_check(wait=False)
"""

with tempfile.TemporaryDirectory() as home:
    folder = Path(home)
    binary = folder / "safehands"
    shutil.copy2("./safehands", binary)
    source = Path("safehands-input.py").read_text()
    entry = 'if __name__ == "__main__":'
    assert source.count(entry) == 1
    (folder / "safehands-input.py").write_text(
        source.replace(entry, fixture + "\n" + entry)
    )
    root = folder / ".safehands"
    root.mkdir()
    frame = folder / "frame.jpg"
    frame.write_bytes(bytes.fromhex("ffd8 ffc0 0011 08 0438 0780 00 ffd9"))
    env = dict(os.environ, HOME=home, SAFEHANDS_FRAME=str(frame), SAFEHANDS_STEPS="4")

    def run(answer, request=task):
        return subprocess.run(
            [str(binary), "agent", request],
            input=answer,
            env=env,
            text=True,
            capture_output=True,
            timeout=15,
        )

    assert "REFUSED" in run("n\n").stdout
    profile = root / "profile.txt"
    profile.write_text("open-app=deny\n")
    assert "DENY open-app" in run("y\n").stdout
    profile.write_text("key=ask\n")
    assert "DENY task" in run("y\n", "Open the browser and pay 100 rupees").stdout
    assert not list(root.glob("sessions/*/*.jpg"))
    success = run("y\n")
    assert "browser ready" in success.stdout, success
    (root / "lose-focus").touch()
    failed = run("y\n")
    assert failed.returncode and "Safari is not in front" in failed.stderr, failed
    events = [
        json.loads(line)["event"]
        for line in (root / "audit.log").read_text().splitlines()
    ]
    assert events.count("launched") == 2 and events.count("sent") == 1
    assert events.index("launched") < events.index("screen") < events.index("sent")
    print("PASS browser startup, denial, simulated Safari approval and focus loss")

    (root / "lose-focus").unlink()
    (root / "lost").unlink()
    (root / "network-error").touch()
    interrupted = run("y\n")
    assert interrupted.returncode and "interrupted observation" in interrupted.stderr
    sid = interrupted.stdout.split()[1]
    (root / "network-error").unlink()

    def resume():
        return subprocess.run(
            [str(binary), "continue", sid],
            env=env,
            text=True,
            capture_output=True,
            timeout=12,
        )

    resumed = resume()
    assert resumed.returncode == 0 and "browser ready" in resumed.stdout, resumed
    assert resume().returncode != 0
    log = root / "sessions" / sid / "events.jsonl"
    events = [json.loads(line)["event"] for line in log.read_text().splitlines()]
    assert (
        events.count("launched") == 1
        and events.count("continued") == 1
        and events.count("sent") == 1
    )
    assert len(list(log.parent.glob("*.jpg"))) == 3
    print("PASS interrupted session re-observes without reopening or duplicating input")
