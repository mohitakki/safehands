#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PATH="$HOME/.blood/bin:$PATH"
python3 -I -c 'import sys; assert sys.version_info >= (3, 9)'
blood check
blood test
blood build -o safehands
bin="$HOME/.local/bin"
mkdir -p "$bin"
install -m 755 safehands-input.py "$bin/safehands-input.new"
install -m 755 safehands "$bin/safehands.new"
mv "$bin/safehands-input.new" "$bin/safehands-input"
mv "$bin/safehands.new" "$bin/safehands"
"$bin/safehands" profile
