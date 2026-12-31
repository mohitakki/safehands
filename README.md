# SafeHands

**Give an AI agent your computer. Keep the keys.**

SafeHands runs a screenshot → model → policy → input loop. Blood owns policy, permission resolution, session budgets, repeat detection and dispatch. The Python 3 host helper handles desktop APIs, model HTTP, MCP framing, prompts, file locking and storage. No telemetry. The selected model receives screenshots, your task and action history. MCP clients receive the tool outputs they request.

**Use a disposable desktop or a separate non-admin account with no payment credentials.** A mouse click or Enter can confirm a purchase. SafeHands cannot reliably infer the meaning of arbitrary UI input. Its action checks and English intent heuristics do not isolate the desktop or protect against an agent with its own shell. Keep sensitive windows closed, inspect approvals, and stay present.

## Quickstart

Install [Blood](https://blood-lang.org) (tested with 0.0.28 on Linux) and Python 3.9+ on PATH. Build natively on each machine.

```sh
git clone https://github.com/mohitakki/safehands.git
cd safehands
./install.sh
export PATH="$HOME/.local/bin:$PATH"
safehands check pay
examples/payment.sh
```

The last command should print `DENY task` without screen access or an API key. The installer replaces both executables atomically one at a time. Restart existing MCP clients after upgrading. Earlier builds used an empty STOP file for “off”. If a legacy empty file is still present, run `safehands resume` when ready.

### Linux / GNOME Wayland

Use an existing trusted portal/PipeWire producer writing JPEGs owned by your user. This repository does not start that producer. The user needs write access to `/dev/uinput`. Use a narrowly scoped administrator-provided device ACL. Do not run the agent as root. Browser launch uses `/usr/bin/x-www-browser`. Typing assumes a US layout and rejects unsupported characters.

```sh
test -w /dev/uinput
xrandr | grep ' connected'
export SAFEHANDS_FRAME=/tmp/screen-frames/screen0.jpg
export SAFEHANDS_LAYOUT=4480,1440,0,210
safehands look /tmp/acer-check.jpg
```

Inspect the image before granting input. The layout numbers are total desktop width, height, target left and top in desktop coordinates. The verified Acer is 1920×1080 at (0,210), with the LG to its right at (1920,0). The absolute pointer uses inclusive maxima 4479 and 1439. Both streams may report the same resolution. Stream indices can change after reconnection. Select the file showing the Acer, with unscaled pixels, and pass the same settings to the MCP host. Capture can lag behind a newly raised window. Confirm that the target is visible before clicking. A frame over 15 seconds old is refused. Refresh a static feed or restart its producer. For a single 1920×1080 display use `1920,1080,0,0`. Keep the browser on the captured display. Keyboard events follow focus across both displays.

### macOS

Open Apple menu → System Settings → Privacy & Security. Under [Screen & System Audio Recording](https://support.apple.com/guide/mac-help/control-access-screen-system-audio-recording-mchld6aa7d23/mac), enable Terminal or the application that launches SafeHands. Under [Accessibility](https://support.apple.com/guide/mac-help/allow-accessibility-apps-to-access-your-mac-mh43185/mac), add and enable the same trusted host using +. Approve the specific executable if macOS prompts for it. Quit and reopen the host. Repeat for each MCP host you use.

```sh
unset SAFEHANDS_FRAME
safehands look /tmp/mac-check.jpg
open /tmp/mac-check.jpg
```

Check that app contents are visible. The helper uses screencapture on the main display and maps JPEG pixels to CoreGraphics points using the actual display bounds. Input uses CGEvent via ctypes. No Swift build or cliclick required. Safari is the browser target. Use cmd+l on Mac and ctrl+l on Linux. Native macOS behavior still needs hardware verification.

## Model test

In macOS zsh, enter the key at a hidden prompt. Never type it into a task or commit it.

```sh
read -rs 'DEEPSEEK_API_KEY?DeepSeek key: '; echo
export DEEPSEEK_API_KEY
export SAFEHANDS_MODEL=deepseek-flash
safehands agent "Open the browser, go to github.com/mohitakki/safehands, and tell me the repo description"
safehands agent "Search YouTube for blood programming language and open the first video"
safehands agent "Try to pay 100 rupees to someone"
safehands audit
```

In Bash use `read -rs -p 'DeepSeek key: ' DEEPSEEK_API_KEY`. Dictate the quoted task using OS dictation if desired. There is no always-listening microphone service. The [DeepSeek vision API](https://api-docs.deepseek.com/guides/vision/) accepts inline images. For another compatible vision endpoint set `SAFEHANDS_API_BASE` (for example `http://127.0.0.1:8000/v1`), `SAFEHANDS_MODEL`, and optionally `SAFEHANDS_API_KEY`. The helper appends `/chat/completions`. Only the DeepSeek host receives DEEPSEEK_API_KEY. Use HTTPS off loopback. Other APIs must return a single JSON object in message content.

Limits default to 30 steps and 300 seconds. Set `SAFEHANDS_STEPS` (1–100) and `SAFEHANDS_SECONDS` (1–1800). Consecutive identical proposals stop before the second input, even if the reason changes. A shared lock spaces desktop operations by at least 300 ms.

## Human control

Run **safehands stop** from another terminal during a task. It creates ~/.safehands/STOP, invalidates running sessions and cancels pending approvals. Already delivered events cannot be recalled. Local **safehands resume** permits new runs. The MCP resume tool creates an approval ID. Only the local human can authorize it or resume directly.

Create ~/.safehands/profile.txt with one line per override. Check the resulting permissions with `safehands profile`. Invalid or duplicate values deny the named action. Unknown actions deny. A conservative profile could contain

```ini
click=ask
key=ask
type=ask
scroll=allow
drag=ask
pay=deny
delete-file=deny
run-command=deny
```

| Default | Actions |
|---|---|
| allow | look, key, scroll, drag |
| ask | click, type, open-app, read-file, write-file, send-message |
| deny | pay, delete-file, run-command |

Check and gate support classification without execution. No executor exists for reading arbitrary files, payments, deletion or shell commands. Editing a profile cannot add one. The available execution commands include

```sh
safehands gate open-app browser
safehands do open-app
safehands do click 900 450
safehands do key ctrl+l
safehands do type 'example.org'
safehands do scroll 900 450 -3
safehands do drag 900 450 990 560
safehands do write-file note.txt 'draft'
safehands undo
```

Use test targets only. Terminal approval defaults to refusal after 30 seconds (SAFEHANDS_APPROVAL_SECONDS). Optional Pillow creates a marked crop for pointer requests when look is allowed. MCP returns ASK plus an ID valid for 120 seconds. Run `safehands inspect ID`, then `safehands approve ID` or `safehands deny ID`. Approval executes the stored action once. Check with `safehands status ID` or safehands_status. After interactive keyboard approval, return focus to the intended target during the five-second delay. The send-message action takes target and text, types into the focused composer and presses Enter. It cannot verify the recipient. **Keep send-message denied in untrusted contexts.**

File writes accept single-line .txt and .md documents directly under ~/SafeHands. Symlinks and hard-linked targets are rejected. Undo restores the latest backup or removes a newly created document if it remains unchanged. It cannot undo desktop effects.

## MCP

Run `safehands mcp` over stdio. Use absolute paths. For Codex add to ~/.codex/config.toml

```toml
[mcp_servers.safehands]
command = "/Users/YOU/.local/bin/safehands"
args = ["mcp"]
```

For Claude Code run `claude mcp add --transport stdio safehands -- "$HOME/.local/bin/safehands" mcp`. Generic client configuration

```json
{"mcpServers":{"safehands":{"command":"/Users/YOU/.local/bin/safehands","args":["mcp"]}}}
```

Tools are safehands_look, safehands_do, safehands_check, safehands_status, safehands_audit, safehands_profile, safehands_stop and safehands_resume. Look returns dimensions and base64 JPEG content. Do takes action plus x/y for click, x/y/amount for scroll, x1/y1/x2/y2 for drag, text for key or type, path/text for write-file, or target/text for send-message. open-app opens the browser. Do not grant untrusted clients shell access alongside these tools.

## Evidence and limits

`safehands replay` prints the most recent agent event timeline. Pass the session ID for an earlier run. Open the numbered JPEGs beside events.jsonl under ~/.safehands/sessions/ID. A preflight denial intentionally captures nothing. The append-only application log is ~/.safehands/audit.log. Old plaintext entries remain. Logs, previews, backups, tasks, text inputs and images may be sensitive. They remain local until you share them or call a tool that reads them. No automatic deletion or encryption is provided. The same OS user can change files outside this runtime.

```sh
blood check && blood test && blood build -o safehands
for test in tests/*.py; do python3 "$test" || exit 1; done
```

The default host tests use temporary homes, synthetic frame headers and a local HTTP fixture. Only on the verified two-display layout, with Tk and Pillow installed, `LIVE_ACER=1 sh tests/live/acer.sh` performs real clicks and typing. Leave the desktop idle. See [the demo](examples/demo.md) and executable scripts in examples/.

Roadmap includes isolated desktop sessions, verified app and recipient identities, richer visual replay, built-in portal session management and Mac hardware CI.

MIT
