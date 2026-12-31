# Contributing to SafeHands

Please follow the [community guidelines](CODE_OF_CONDUCT.md) in issues and reviews.

For a policy bypass or data exposure, [report it privately](SECURITY.md). For other bugs, include the smallest reproduction you can run with dummy data.

## Build and test

Install Blood 0.0.28, Python 3.9+, and Make. Run this from the repository root.

```sh
make check
```

This checks and tests Blood, builds a local binary, then runs the Python integration tests with temporary home directories, synthetic frame headers, and a loopback HTTP fixture. It leaves your installed executable alone. A stop error during the in-flight cancellation test is expected. The command must exit successfully.

If Make is unavailable, run the commands below in a clean shell.

```sh
export PATH="$HOME/.blood/bin:$PATH"
unset LIVE_ACER SAFEHANDS_TEST_EVENTS
blood check && blood test && blood build -o safehands || exit 1
for test in tests/*.py; do python3 "$test" || exit 1; done
```

An [example Actions workflow](docs/check.yml.example) pins the compiler archive and checkout action. It is inactive until placed in `.github/workflows/check.yml` by a maintainer with workflow access.

## Where to change things

| Area | Files |
| --- | --- |
| Policy, permission resolution, loop budgets | `main.blood`, `package.blood` |
| Platform input, capture, MCP and model transport | `safehands-input.py` |
| Integration coverage | `tests/agent.py`, `tests/approval.py`, `tests/mcp.py`, `tests/safety.py` |
| Setup, reference and walkthroughs | `docs/`, `examples/` |

For Blood syntax and standard library signatures, run `blood guide`, `blood guide std`, or `blood guide list`.

## Optional live test

**This test moves the real pointer and types.** Only use it on the [documented Acer layout](docs/setup.md#linux--gnome-wayland) with Tk, Pillow, and the correct live feed. Close sensitive windows, keep the desktop idle, and run `LIVE_ACER=1 sh tests/live/acer.sh`. If the target check fails, verify the display and feed freshness before retrying.

## Pull requests

Describe the user-visible change and how you tested it. For a new action, specify its default policy, validate all inputs, and cover refusal and stop behavior. Separate simulated coverage from live desktop results. Update the relevant guide and omit private screenshots, tokens, and logs.
