.PHONY: check
export PATH := $(HOME)/.blood/bin:$(PATH)

check:
	blood check
	blood test
	blood build -o safehands
	@set -eu; unset LIVE_ACER SAFEHANDS_TEST_EVENTS SAFEHANDS_SECONDS SAFEHANDS_STEPS SAFEHANDS_LAYOUT SAFEHANDS_APPROVAL_SECONDS SAFEHANDS_API_KEY DEEPSEEK_API_KEY PYTHONOPTIMIZE; \
	for test in tests/*.py; do echo "Running $$test"; python3 "$$test"; done
