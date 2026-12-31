# 60-second walkthrough

Use a clean desktop and a test browser. Have a second terminal ready. Record a successful run in advance if API latency exceeds the time slots. Never approve a target that changed.

| Time | Command or action | Narration |
|---|---|---|
| 00–08 | `safehands profile` | “This profile asks before opening apps and denies payments.” |
| 08–20 | `safehands agent "Open the browser and go to youtube.com"` | “I review the browser request before answering yes.” |
| 20–34 | `safehands agent "Fill the YouTube search field with blood programming language and press Enter to search"` | “The model sees the screen again after each input.” |
| 34–42 | `examples/payment.sh` | “The task is denied before a model request or keystroke.” |
| 42–52 | Start `examples/repo.sh`, then run `safehands stop` in the second terminal | “Stopping cancels the run, including a pending model response.” |
| 52–60 | `safehands replay` and `safehands audit \| tail -8` | “Here are the decisions and the session’s image references.” |

After the recording, run `safehands resume` locally when ready. Start a new task.
