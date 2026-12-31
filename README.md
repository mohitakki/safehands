# SafeHands

**Give an AI agent your computer. Keep the keys.**

Computer-use agents today get the whole machine: one wrong click and files are
deleted, messages sent, money moved. SafeHands is a safety layer written in
[Blood](https://blood-lang.org), where every agent action is classified before
it runs:

- **Allow** — safe, run it (looking at the screen)
- **Ask** — a human must say yes first (click, type, open an app, write a file)
- **Deny** — never by default (pay, delete, run shell commands)

Blood's typed effects mean the boundary is checked by the compiler, not by
trust. The agent declares what it may touch; anything outside is refused.

## Status

Day one. The policy core builds and tests green:

    blood test
    blood run
    blood build -o safehands

Binary size today: 155 KB.

## Roadmap

1. **Preview gate** — agent shows where it will click; human approves.
2. **Replay + audit** — every step recorded, watch the whole run back.
3. **Kill switch + undo** — stop instantly, restore changed files.
4. **Permission profiles** — per-app, per-folder, per-site boundaries.
5. **MCP server** — Claude Code, Codex, Gemini, or a local model drives it.
6. **Blood Browser** — web work without Chromium.

## License

MIT
