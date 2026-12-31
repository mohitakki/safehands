"""Set LIVE_ACER=1 only with the orange verification target already visible."""

import base64
import json
import os
import subprocess
import tempfile
import time
from pathlib import Path

with tempfile.TemporaryDirectory() as home:
    root = Path(home) / ".safehands"
    root.mkdir()
    live = os.getenv("LIVE_ACER") == "1"
    env = dict(os.environ, HOME=home)
    if live:
        (root / "profile.txt").write_text("click=allow\ntype=allow\n")
    else:
        frame = Path(home) / "frame.jpg"
        frame.write_bytes(bytes.fromhex("ffd8 ffc0 0011 08 0438 0780 00 ffd9"))
        env["SAFEHANDS_FRAME"] = str(frame)
    p = subprocess.Popen(
        ["./safehands", "mcp"],
        env=env,
        text=True,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
    )

    def exchange(i, method, **params):
        p.stdin.write(
            json.dumps(dict(jsonrpc="2.0", id=i, method=method, params=params)) + "\n"
        )
        p.stdin.flush()
        reply = json.loads(p.stdout.readline())
        assert reply["id"] == i, reply
        return reply

    def call(i, name, **kwargs):
        response = exchange(i, "tools/call", name="safehands_" + name, arguments=kwargs)
        result = response["result"]["content"]
        print(i, name, result[0]["text"].strip())
        return result

    print(1, exchange(1, "initialize", protocolVersion="2025-06-18")["result"])
    p.stdin.write('{"jsonrpc":"2.0","method":"notifications/initialized"}\n')
    print(2, [t["name"] for t in exchange(2, "tools/list")["result"]["tools"]])
    image = call(3, "look")
    assert image[1]["type"] == "image"
    if live:
        from io import BytesIO

        from PIL import Image

        im = Image.open(BytesIO(base64.b64decode(image[1]["data"])))
        assert im.size == (1920, 1080) and im.getpixel((900, 450))[1] in range(155, 175)
        assert "DONE" in call(4, "do", action="click", x=900, y=450)[0]["text"]
        time.sleep(0.4)
        assert "4 900 660" in Path("/tmp/shverify/events").read_text()
        assert "DONE" in call(5, "do", action="key", text="ctrl+l")[0]["text"]
        assert "DONE" in call(6, "do", action="type", text="SafeHands")[0]["text"]
    assert call(7, "check", action="pay")[0]["text"] == "deny"
    assert "decision" in call(8, "audit")[0]["text"]
    assert exchange("a,b", "bogus")["error"]["code"] == -32601
    assert (
        exchange(0, "tools/call", name="safehands_do", arguments={})["error"]["code"]
        == -32602
    )
    p.stdin.write("{\n")
    p.stdin.flush()
    assert json.loads(p.stdout.readline())["error"]["code"] == -32700
    assert exchange("ping", "ping")["result"] == {}
    call(9, "stop")
    assert "ASK" in call(10, "resume")[0]["text"] and (root / "STOP").exists()
    p.stdin.close()
    assert p.wait(timeout=3) == 0
