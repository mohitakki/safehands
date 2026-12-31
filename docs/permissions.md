# Permissions and recovery

## Emergency stop

Run **safehands stop** from another terminal during a task. It creates ~/.safehands/STOP, invalidates running sessions and cancels pending approvals. Already delivered events cannot be recalled. Local **safehands resume** permits new runs. The MCP resume tool creates an approval ID. Only the local human can authorize it or resume directly.

## Permission profiles

Create `~/.safehands/profile.txt` with one line per override. Check the resulting permissions with `safehands profile`. Invalid or duplicate values deny the named action. Unknown actions deny. A conservative profile could contain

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

## CLI reference

`check` and `gate` support classification without execution. No executor exists for reading arbitrary files, payments, deletion or shell commands. Editing a profile cannot add one. The available execution commands include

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

## Approvals

Use test targets only. Terminal approval defaults to refusal after 30 seconds (SAFEHANDS_APPROVAL_SECONDS). Optional Pillow creates a marked crop for pointer requests when look is allowed.

MCP returns ASK plus an ID valid for 120 seconds. Run `safehands inspect ID`, then `safehands approve ID` or `safehands deny ID`. Approval executes the stored action once. Check with `safehands status ID` or safehands_status. After interactive keyboard approval, return focus to the intended target during the five-second delay. The send-message action takes target and text, types into the focused composer and presses Enter. It cannot verify the recipient. **Keep send-message denied in untrusted contexts.**

## Undo

File writes accept single-line .txt and .md documents directly under ~/SafeHands. Symlinks and hard-linked targets are rejected. Undo restores the latest backup or removes a newly created document if it remains unchanged. It cannot undo desktop effects.

## Replay and retention

`safehands replay` prints the most recent agent event timeline. Pass the session ID for an earlier run. Open the numbered JPEGs beside events.jsonl under ~/.safehands/sessions/ID. A preflight denial intentionally captures nothing. The append-only application log is ~/.safehands/audit.log. Old plaintext entries remain. Logs, previews, backups, tasks, text inputs and images may be sensitive. They remain local until you share them or call a tool that reads them. No automatic deletion or encryption is provided. The same OS user can change files outside this runtime.
