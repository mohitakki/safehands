# Changelog

## Unreleased

- Reuse a bound Firefox session or focused SafeHands Chrome window. Firefox-only mode refuses to launch a different browser.
- Normalize press and hotkey spellings before policy checks. Continue interrupted observations using the saved browser, action history and original budgets.

- Launch a dedicated Chrome or Chromium window on Linux, check focus and geometry, and capture fresh window images directly. General desktop sessions reject pre-action frames.
- Normalize unambiguous key aliases, allow a bounded wait for page loads, and retry a malformed model reply once.

- Explicit browser tasks now request a policy-checked launch before capturing the terminal. On macOS, browser sessions check Safari focus and use dialog approvals after launch.

- Added a local `make check` command and guides for desktop setup, models, MCP, permissions, and contributions.
- Added private security reporting and issue templates.

## [0.3.0](https://github.com/mohitakki/safehands/tree/d7fd57fa5327015ccb25c37443d6a6729866b22f) · 2026-12-31

- Added a bounded vision agent loop with session screenshots, replay, and repeated-action detection.
- Added expiring MCP approvals and a persistent stdio server with eight tools.
- Fixed key, scroll, drag, and absolute pointer input on the tested two-monitor Linux layout.
- Added macOS screen capture and CoreGraphics input. Native verification is pending.
- Added serialized input, limited document writes, backups, and undo.
