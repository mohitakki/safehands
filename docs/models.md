# Run a task with a vision model

[Set up screen capture](setup.md) and [review permissions](permissions.md) first. The provider receives screenshots, the task and action history. Keep secrets off screen. The repository-description example has been verified with DeepSeek Flash on Linux.

## Starting from Terminal

Begin a browser task with `Open the browser, ...` to request a browser launch before the first screenshot or model call. The normal task policy runs first. With the default profile, confirm the `open-app` request in Terminal with `y`. This launch counts as one step.

On Linux, SafeHands starts a dedicated Chrome or Chromium window. Keep that window in front. The model receives fresh window images. A focus or geometry change stops input. Other desktop tasks still use the configured display feed.

On macOS, SafeHands opens Safari using the operating system. Keep Safari on the main display and in front. Subsequent approvals in this browser session appear in a macOS dialog. If Safari loses focus, the agent stops before sending further browser input. Use a plain URL in the task, without Markdown link syntax.

## DeepSeek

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

In Bash use `read -rs -p 'DeepSeek key: ' DEEPSEEK_API_KEY`. Dictate the quoted task using OS dictation if desired. There is no always-listening microphone service. The [DeepSeek vision API](https://api-docs.deepseek.com/guides/vision/) accepts inline images.

## Other providers

For another compatible vision endpoint set `SAFEHANDS_API_BASE` (for example `http://127.0.0.1:8000/v1`), `SAFEHANDS_MODEL`, and optionally `SAFEHANDS_API_KEY`. The helper appends `/chat/completions`. Only the DeepSeek host receives DEEPSEEK_API_KEY. Use HTTPS off loopback. Other APIs must return a single JSON object in message content.

## Run limits

Limits default to 30 steps and 300 seconds. Set `SAFEHANDS_STEPS` (1–100) and `SAFEHANDS_SECONDS` (1–1800). Consecutive identical proposals stop before the second input, even if the reason changes. A shared lock spaces desktop operations by at least 300 ms.
