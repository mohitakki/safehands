![SafeHands — Give an AI agent your computer. Keep the keys.](docs/assets/safehands.svg)

<p align="center">
  <a href="#quickstart">Quickstart</a> ·
  <a href="docs/mcp.md">MCP setup</a> ·
  <a href="docs/permissions.md">Permissions</a> ·
  <a href="examples/demo.md">60-second demo</a> ·
  <a href="CONTRIBUTING.md">Contributing</a>
</p>

**SafeHands** lets an AI agent see your desktop, click, type, and scroll under a policy you control. Run a task from the terminal or connect an existing agent over MCP. Review pending actions, stop a run from another terminal, and inspect the audit log afterward.

## Try the policy first

These commands use the default profile. They exercise the approval gate without opening a browser, capturing the screen, or contacting a model.

```console
$ safehands check look
allow
$ safehands gate open-app browser
Agent requests {"action":"open-app","target":"browser"} Allow? [y/N]
REFUSED
$ safehands gate pay '100 rupees'
DENY pay
```

Press Enter to refuse the browser request. `gate` previews the decision. `do` executes an approved action.

## Quickstart

Install [Blood](https://blood-lang.org) (tested with 0.0.28) and Python 3.9 or later. Build on the machine you plan to control.

```sh
git clone https://github.com/mohitakki/safehands.git
cd safehands
./install.sh
export PATH="$HOME/.local/bin:$PATH"
safehands profile
```

The installer writes `safehands` and `safehands-input` to `~/.local/bin`. The policy demo above needs no API key or desktop permissions.

| Desktop | Setup | Verification |
| --- | --- | --- |
| [Linux on GNOME Wayland](docs/setup.md#linux--gnome-wayland) | Bound Firefox with PipeWire or dedicated Chrome with XWayland, plus `/dev/uinput` | Live DeepSeek browser test on two displays |
| [macOS](docs/setup.md#macos) | Screen Recording and Accessibility permissions | Native input still needs hardware testing |

> [!WARNING]
> Start with a separate test account and keep sensitive windows closed. An allowed click or Enter can confirm a purchase. SafeHands checks requested actions and cannot reliably infer the effect of every UI interaction. [Read the security boundaries](SECURITY.md) before granting input.

## Run an agent

**From the terminal** — [Connect a vision model](docs/models.md) and give the agent a task. The provider receives screenshots, the task, and action history.

```sh
safehands agent "Open the browser, go to github.com/mohitakki/safehands, and tell me the repo description"
```

**From an MCP client** — [Configure Codex, Claude Code, or another client](docs/mcp.md) to launch `safehands mcp` over stdio. The client supplies the model.

| Decision | What happens | Defaults |
| --- | --- | --- |
| **Allow** | Execute without prompting | Look, key, scroll, drag |
| **Ask** | Wait for a human. Refuse on timeout. | Click, type, open app, read or write a file, send a message |
| **Deny** | Refuse without offering an override | Pay, delete a file, run a command |

Set overrides in `~/.safehands/profile.txt`. [The permissions guide](docs/permissions.md) covers supported actions, approval IDs, backups, and undo. Some actions, including payments, have no executor.

If observation fails between actions, [continue the session](docs/models.md#continue-an-interrupted-task) with `safehands continue SESSION_ID`. An explicit stop remains final.

## Stop and review

Run **`safehands stop`** in a second terminal to interrupt an active task. Resuming allows new tasks. It cannot restart the stopped run or reverse input already delivered.

```sh
safehands stop
safehands replay    # Latest session timeline and screenshot references
safehands audit     # Decisions across sessions
safehands resume    # Allow new requests when ready
```

## Project status

Blood handles policy, step limits, repeat detection, and dispatch. The Python helper handles operating system APIs, model requests, MCP transport, and storage. On Linux, `deepseek-flash` read this repository’s description in Chrome and played a YouTube search result in an existing Firefox tab. The local test suite uses fixtures and requires no API key.

Next priorities include desktop isolation, recipient verification, built-in Wayland capture, and macOS hardware tests. See the [changelog](CHANGELOG.md) or [run the test suite](CONTRIBUTING.md).

[MIT license](LICENSE) · [Report a vulnerability privately](https://github.com/mohitakki/safehands/security/advisories/new)
