# Security

## Report a vulnerability

[Open a private security report](https://github.com/mohitakki/safehands/security/advisories/new). Include the commit or version, operating system, expected policy decision, observed behavior, and the smallest reproduction using synthetic data.

Keep credentials, screenshots, session directories, and raw audit logs out of reports and public issues. If you accidentally share a key, revoke it at the provider.

## Before granting desktop access

- Use a separate non-admin account or disposable desktop. Close password managers, payment pages, and confidential documents.
- Review `safehands profile` and confirm the captured display matches the input target. Keyboard input follows focus, including across monitors.
- Keep a second terminal ready for `safehands stop`. The stop switch cannot retract input or data already sent.
- Inspect an approval with `safehands inspect ID`. Check the live target again before approving. Deny the request if the window, focus, or recipient changed.

## Trust boundaries

SafeHands applies its policy to requests that pass through the runtime. An agent with independent shell access, direct device access, or permission to modify the runtime can bypass those checks. The audit log is append-only through SafeHands, but the same OS user can edit it.

An application can give ordinary clicks and keystrokes sensitive effects. A page can also contain misleading instructions for the model. English intent checks cannot detect every sensitive operation. A denied payment action does not guarantee a click cannot authorize a transaction. The message target is a description, not a verified recipient.

## Data handling

In agent mode the selected endpoint receives screenshots, the task, and action history. Dedicated Chrome sessions capture the window. Firefox reuse sends the entire configured display and operates in the current signed-in tab. Firefox process detection and toolbar matching are visual safeguards, not a trusted focus API. A similar window or overlay can fool them. The dedicated Chrome profile retains browser state and does not isolate the OS account. MCP clients can request screenshots and the audit log. Local files in `~/.safehands/` can include typed text, approval previews, screenshots, backups, and model output. The runtime does not encrypt or automatically expire these files. Review them before sharing anything.
