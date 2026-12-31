import json
import os
import subprocess
import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as home:
    frame = Path(home) / "frame.jpg"
    frame.write_bytes(bytes.fromhex("ffd8 ffc0 0011 08 0438 0780 00 ffd9"))
    env = dict(
        os.environ,
        HOME=home,
        SAFEHANDS_FRAME=str(frame),
        SAFEHANDS_APPROVAL_SECONDS="1",
    )
    root = Path(home) / ".safehands"
    root.mkdir()
    profile = root / "profile.txt"
    profile.write_text("look=ask\n")

    def run(*args, data=""):
        return subprocess.check_output(
            ["./safehands", *args], env=env, input=data, text=True, timeout=4
        )

    def request():
        data = json.dumps(
            dict(
                jsonrpc="2.0",
                id=1,
                method="tools/call",
                params=dict(name="safehands_look"),
            )
        )
        return json.loads(run("mcp", data=data))["result"]["content"][0][
            "text"
        ].split()[1]

    token = request()
    assert "look" in run("inspect", token)
    assert "ASK" in run("status", token)
    assert "DONE" in run("approve", token)
    assert "DONE" in run("approve", token)
    assert run("audit").count('"event":"resolved"') == 1
    assert "REFUSED" in run("deny", request())
    token = request()
    profile.write_text("look=deny\n")
    assert "DENY" in run("approve", token)
    assert "APPROVED" in run("gate", "open-app", "browser", data="y\n")
    p = subprocess.Popen(
        ["./safehands", "gate", "open-app", "browser"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
        env=env,
    )
    assert p.wait(timeout=3) == 0 and "REFUSED" in p.stdout.read()
    print(
        "PASS inspect, status, single use, deny, policy recheck, terminal yes and timeout"
    )
    assert "stdin is closed" in run("gate", "open-app", "browser")
    assert '"event":"approval-unavailable"' in run("audit")
