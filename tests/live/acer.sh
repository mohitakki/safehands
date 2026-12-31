#!/bin/sh
# Explicit opt-in only. Runs real input on the 4480x1440 desktop.
set -eu
cd "$(dirname "$0")/../.."
test "${LIVE_ACER:-}" = 1 || exit 2
export SAFEHANDS_TEST_EVENTS="$(mktemp)"
python3 tests/live/target.py >"$SAFEHANDS_TEST_EVENTS" &
pid=$!
trap 'kill "$pid" || true; rm -f "$SAFEHANDS_TEST_EVENTS"' EXIT
sleep 5
kill -0 "$pid"
python3 tests/mcp.py
sleep 4
grep -v '^(' "$SAFEHANDS_TEST_EVENTS"
