#!/usr/bin/env bash
# Run the declared test command once, without credentials.
# Usage: run_tests.sh <attempt>
# Requires: AGENTS_DIR, PROJECT_DIR, PROJECT_SHA, WORK_DIR,
#           TEST_COMMAND, TEST_DIR, REPORTS.
# Writes passed=true|false to GITHUB_OUTPUT and always exits 0.
set -uo pipefail

ATTEMPT="$1"
LOG="$WORK_DIR/test-output-$ATTEMPT.log"
SCRIPTS="$AGENTS_DIR/scripts/test-generation"

echo "Attempt $ATTEMPT: $TEST_COMMAND"

(
  cd "$PROJECT_DIR/$TEST_DIR" || exit 1
  # Generated code runs without tokens or workflow command files.
  exec env \
    -u COPILOT_GITHUB_TOKEN -u INPUT_COPILOT_TOKEN -u GH_TOKEN -u GITHUB_TOKEN \
    -u GITHUB_ENV -u GITHUB_OUTPUT -u GITHUB_PATH -u GITHUB_STATE -u GITHUB_STEP_SUMMARY \
    -u ACTIONS_RUNTIME_TOKEN -u ACTIONS_ID_TOKEN_REQUEST_TOKEN -u ACTIONS_ID_TOKEN_REQUEST_URL \
    bash -c "$TEST_COMMAND"
) 2>&1 | tee "$LOG"
STATUS=${PIPESTATUS[0]}

cp "$LOG" "$WORK_DIR/test-output.log"

if [ "$STATUS" -eq 0 ]; then
  if [ -n "$REPORTS" ] && [ -d "$PROJECT_DIR/$REPORTS" ]; then
    rm -f "$WORK_DIR/test-results.json"
    python3 "$AGENTS_DIR/scripts/collect_test_results.py" \
      --reports "$PROJECT_DIR/$REPORTS" \
      --output "$WORK_DIR/test-results.json" || true
  fi
  echo "passed=true" >> "$GITHUB_OUTPUT"
  echo "Test suite passed on attempt $ATTEMPT."
else
  echo "passed=false" >> "$GITHUB_OUTPUT"
  echo "Test suite failed on attempt $ATTEMPT with status $STATUS."
fi

# Drop build outputs and anything the test run changed.
bash "$SCRIPTS/workspace.sh" restore
exit 0
