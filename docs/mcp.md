# Connect an MCP client

[Verify the desktop setup](setup.md) first. The client provides the model, so the MCP server needs no DeepSeek key. Run `command -v safehands` and substitute its absolute path in your configuration. Pass your Linux display settings to the server if they differ from the defaults.

## Codex

Add this entry to `~/.codex/config.toml`.

```toml
[mcp_servers.safehands]
command = "/Users/YOU/.local/bin/safehands"
args = ["mcp"]
```

## Claude Code

Run `claude mcp add --transport stdio safehands -- "$HOME/.local/bin/safehands" mcp`.

## Generic client

```json
{"mcpServers":{"safehands":{"command":"/Users/YOU/.local/bin/safehands","args":["mcp"]}}}
```

## Tools

| Tool | Purpose |
| --- | --- |
| `safehands_look` | Return display dimensions and a base64 JPEG. |
| `safehands_check` | Classify an action without executing it. |
| `safehands_do` | Request one desktop or file action. |
| `safehands_status` | Poll a pending approval by ID. |
| `safehands_profile` | Read effective permissions. |
| `safehands_audit` | Read the local audit log, which can contain sensitive data. |
| `safehands_stop` | Stop execution and invalidate pending requests. |
| `safehands_resume` | Request human approval to allow new runs. |

## Approval example

With the default profile, this request pauses before opening the browser.

```json
{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"safehands_do","arguments":{"action":"open-app"}}}
```

On `ASK <id>`, wait. The operator runs `safehands inspect ID` and then `safehands approve ID` or `safehands deny ID` locally. Approval executes the saved request once. Poll `safehands_status` with `{"id":"ID"}` instead of submitting the action again. Requests expire after 120 seconds.

| Action | Arguments besides `action` |
| --- | --- |
| `open-app` | None. Opens the browser. |
| `click` | `x`, `y` |
| `scroll` | `x`, `y`, `amount` (negative scrolls down) |
| `drag` | `x1`, `y1`, `x2`, `y2` |
| `key`, `type` | `text` |
| `write-file` | `path`, `text` |
| `send-message` | `target`, `text`. The focused composer receives the text. SafeHands cannot verify the recipient. |

Do not grant untrusted clients independent shell access. See [security boundaries](../SECURITY.md).
