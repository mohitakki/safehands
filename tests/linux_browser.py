"""Exercise the Linux window contract without a desktop or provider credentials."""

import importlib.util
import os
import subprocess
import tempfile
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("host", "safehands-input.py")
host = importlib.util.module_from_spec(spec)
with (
    tempfile.TemporaryDirectory() as home,
    patch.dict(os.environ, HOME=home, SAFEHANDS_LAYOUT="4480,1440,0,210"),
):
    spec.loader.exec_module(host)
    host.ROOT.mkdir()
    host.start_session()
    window = dict(xid="0x20", pid=42, x=2, y=210, width=1918, height=1079)
    with patch.object(
        host,
        "xinfo",
        return_value="Screen 0: current 4480 x 1440, maximum 8192 x 8192\nHDMI-1 connected 1920x1080+0+210",
    ):
        assert host.monitor() == (0, 210, 1920, 1080)
    with patch.object(
        host,
        "xinfo",
        side_effect=[
            'WM_CLASS(STRING) = "chrome", "SafeHandsBrowser"\n_NET_WM_PID(CARDINAL) = 42',
            "  Absolute upper-left X: 2\n  Absolute upper-left Y: 210\n  Width: 1918\n  Height: 1079\n  Map State: IsViewable",
        ],
    ):
        assert host.window_info("0x20") == window

    # A previously active window and one on the LG must both be ignored.
    with (
        patch.object(host, "active_window", side_effect=["0x1", "0x10", "0x20"]),
        patch.object(host, "window_info", side_effect=[dict(window, x=1920), window]),
        patch.object(host.time, "sleep"),
    ):
        host.bind_chrome({"0x1"}, (0, 210, 1920, 1080))
    assert host.linux_window == window

    jpeg = bytes.fromhex("ffd8 ffc0 0011 08 0437 077e 00 ffd9")
    with (
        patch.object(host, "active_window", return_value="0x20"),
        patch.object(host, "window_info", return_value=window),
        patch.object(
            subprocess,
            "check_output",
            side_effect=[jpeg, jpeg + b"updated" + b"\xff\xd9"],
        ) as snapshots,
    ):
        assert host.capture() == jpeg
        assert host.capture() != jpeg
        assert snapshots.call_count == 2
        assert "xid=0x20" in snapshots.call_args.args[0]
    for active, info in [
        ("0x10", window),
        ("0x20", dict(window, x=5)),
        ("0x20", dict(window, pid=99)),
    ]:
        with (
            patch.object(host, "active_window", return_value=active),
            patch.object(host, "window_info", return_value=info),
            patch.object(os, "open", side_effect=AssertionError("unexpected uinput")),
        ):
            try:
                host.linux("key", ["ENTER"])
            except RuntimeError:
                pass
            else:
                raise AssertionError("input accepted on wrong window")
    host.linux_window = None
    host.FRAME = Path(home) / "screen.jpg"
    host.FRAME.write_bytes(jpeg)
    marker = host.session / "after-input"
    marker.write_text(str(host.FRAME.stat().st_mtime_ns))
    with patch.object(host.time, "sleep"):
        try:
            host.linux_frame()
        except RuntimeError as exc:
            assert "no fresh frame" in str(exc)
        else:
            raise AssertionError("accepted a frame from before input")
    os.utime(
        host.FRAME, ns=(int(marker.read_text()), int(marker.read_text()) + 1000000)
    )
    assert host.linux_frame() == jpeg
    assert host.settle_seconds(
        dict(action="key", text="ENTER"), True
    ) == host.settle_seconds(dict(action="key", text="enter"), True)
    print(
        "PASS dedicated browser binding, focus loss, geometry, fresh snapshots and navigation timing"
    )

assert host.model_action({"action": "key", "key": "Return"}) == {
    "action": "key",
    "text": "enter",
}
assert host.model_action({"action": "key", "text": "ENTER"}) == {
    "action": "key",
    "text": "enter",
}
assert host.model_action({"action": "key", "key": "Return", "text": "ctrl+l"}) is None
assert host.model_action({"action": "type", "text": "Return"}) == {
    "action": "type",
    "text": "Return",
}
assert host.model_action({"action": "click", "x": False, "y": 0}) is None
assert host.model_action({"action": "pay", "amount": 100})["action"] == "pay"
print("PASS model field validation and unambiguous key aliases")

for spelling in ("press", "key_press", "KEYPRESS", "press_key", "hotkey"):
    assert host.model_action(dict(action=spelling, text="ENTER")) == dict(
        action="key", text="enter"
    )
assert host.model_action(dict(action="press", key="Return")) == dict(
    action="key", text="enter"
)
assert host.model_action(dict(action="press", text="x", key="a")) is None
with (
    patch.object(host.sys, "platform", "linux"),
    patch.dict(os.environ, SAFEHANDS_BROWSER="firefox"),
    patch.object(host, "firefox_pid", return_value=42),
    patch.object(host, "linux_window", None),
    patch.object(host, "session", None),
    patch.object(host, "attach_firefox") as attach,
    patch.object(subprocess, "Popen", side_effect=AssertionError("unexpected launch")),
):
    host.browser()
    attach.assert_called_once_with(42)
    with patch.object(host, "firefox_pid", return_value=None):
        try:
            host.browser()
        except RuntimeError as exc:
            assert "no running Firefox" in str(exc)
        else:
            raise AssertionError("Firefox request silently fell back")
print("PASS press aliases and Firefox-only mode with no launch")

with (
    patch.object(host.sys, "platform", "linux"),
    patch.dict(os.environ, SAFEHANDS_BROWSER="auto"),
    patch.object(host, "firefox_pid", return_value=None),
    patch.object(host, "active_window", return_value="0x20"),
    patch.object(host, "window_info", return_value=window),
    patch.object(host, "monitor", return_value=(0, 210, 1920, 1080)),
):
    assert host.browser_choice() == "reuse:0x20:42"
print("PASS detection of focused SafeHands Chrome in auto mode")

with (
    tempfile.TemporaryDirectory() as home,
    patch.dict(os.environ, HOME=home),
    patch.object(host, "linux_window", window),
):
    root = Path(home) / ".safehands"
    root.mkdir()
    policy = root / "profile.txt"
    policy.write_text("click=allow\n")
    task = (
        "Open YouTube, search for blood programming language and play the first video."
    )
    enter = dict(
        action="key",
        text="enter",
        why="The search box now contains the requested query, so submit it to view the results.",
    )
    click = dict(
        action="click",
        x=100,
        y=200,
        why="Submit the existing search query for blood programming language",
    )

    def decision(action, request=task):
        return host.decide(action["action"], host.policy_context(action, request))

    assert decision(enter) == decision(click) == "allow"
    assert decision(enter, "Visit YouTube") == "ask"
    assert decision(click, "Search for a comment and reply") == "ask"
    assert decision(dict(click, why="Submit the search form")) == "ask"
    assert decision(dict(click, why="Submit the query and send a message")) == "ask"
    assert decision(dict(click, why="Submit the search and pay now")) == "deny"
    policy.write_text("click=ask\nkey=deny\n")
    assert decision(click) == "ask"
    assert decision(enter) == "deny"
print("PASS search intent preserves primitive and sensitive action policies")

with (
    tempfile.TemporaryDirectory() as home,
    patch.dict(os.environ, HOME=home, SAFEHANDS_BROWSER="firefox"),
    patch.object(host.sys, "platform", "linux"),
    patch.object(host, "ROOT", Path(home)),
    patch.object(host, "LOG", Path(home) / "audit.log"),
    patch.object(host, "linux_window", None),
    patch.object(host, "firefox_pid", return_value=42),
    patch.object(host, "attach_firefox") as attach,
    patch.object(host, "perform", return_value="DENY look") as perform,
):
    ident = host.phase("_start", "Open the browser", "30", "5")
    try:
        host.phase("_task", ident)
    except SystemExit as exc:
        assert exc.code == 75
    attach.assert_called_once_with(42)
    (host.session / "window.json").write_text(host.dump(dict(kind="firefox", pid=42)))
    assert host.phase("_browser", ident) == "DENY look"
    perform.assert_called_once_with(dict(action="look"))
    assert host.linux_window["pid"] == 42
print("PASS explicit Firefox reuse starts with observation and preserves binding")
