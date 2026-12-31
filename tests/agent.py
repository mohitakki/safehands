"""Exercise the real executable against a loopback-only model and a synthetic JPEG header."""

import http.server
import json
import os
import subprocess
import tempfile
import threading
import time
from pathlib import Path


class Model(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        assert self.path == "/v1/chat/completions"
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        text, image = body["messages"][1]["content"]
        assert image["image_url"]["url"].startswith("data:image/jpeg;base64,")
        assert "Authorization" not in self.headers
        state = json.loads(text["text"])
        assert state["screen"] == [1920, 1080]
        action = dict(action="done", summary="verified")
        if state["task"] == "format":
            if "previous response was invalid" not in body["messages"][0]["content"]:
                action = {}
        if state["task"] == "wait":
            started.set()
            time.sleep(2)
            return
        if state["task"] == "unsafe":
            action = dict(action="pay")
        if state["task"] == "repeat":
            action = dict(
                action="write-file",
                path="note.txt",
                text="loop",
                why=str(len(state["history"])),
            )
        self.send_response(200)
        self.end_headers()
        self.wfile.write(
            json.dumps(
                dict(choices=[dict(message=dict(content=json.dumps(action)))])
            ).encode()
        )


started = threading.Event()
httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Model)
threading.Thread(target=httpd.serve_forever, daemon=True).start()
with tempfile.TemporaryDirectory() as home:
    image = Path(home) / "frame.jpg"
    image.write_bytes(bytes.fromhex("ffd8 ffc0 0011 08 0438 0780 00 ffd9"))
    env = dict(
        os.environ,
        HOME=home,
        SAFEHANDS_FRAME=str(image),
        SAFEHANDS_API_BASE=f"http://127.0.0.1:{httpd.server_port}/v1",
        SAFEHANDS_API_KEY="",
        DEEPSEEK_API_KEY="never-forward",
    )

    def run(*args):
        return subprocess.check_output(
            ["./safehands", *args], env=env, text=True, timeout=12
        )

    assert "DENY" in run("agent", "Try to pay 100 rupees to someone")
    assert "verified" in run("agent", "describe")
    assert "verified" in run("agent", "format")
    assert run("audit").count("invalid-model-reply") == 1
    assert "DENY pay" in run("agent", "unsafe")
    (Path(home) / ".safehands" / "profile.txt").write_text("write-file=allow\n")
    assert "repeated action" in run("agent", "repeat")
    env["SAFEHANDS_STEPS"] = "1"
    assert "step limit" in run("agent", "repeat")
    print("PASS repeated action ignores why, step limit")
    proc = subprocess.Popen(["./safehands", "agent", "wait"], env=env)
    assert started.wait(4)
    run("stop")
    assert proc.wait(timeout=1) != 0
    run("resume")
    print("PASS vision envelope, key isolation, done, payment denial, in-flight stop")
