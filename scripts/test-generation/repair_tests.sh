#!/usr/bin/env bash
# Ask the agent to fix generated tests from the failed run's output.
# Usage: repair_tests.sh <failed attempt>
# Requires: AGENTS_DIR, PROJECT_DIR, PROJECT_SHA, WORK_DIR,
#           COPILOT_BIN, COPILOT_GITHUB_TOKEN.
set -euo pipefail

ATTEMPT="$1"
SCRIPTS="$AGENTS_DIR/scripts"

# Keep the end of the log, where compilers and runners report failures.
tail -c 60000 "$WORK_DIR/test-output-$ATTEMPT.log" > "$WORK_DIR/failure-$ATTEMPT.log"

python3 "$SCRIPTS/prepare_prompt.py" \
  --agent test-generator \
  --skill test-generation \
  --task-file "$AGENTS_DIR/prompts/test-repair.md" \
  --context "$WORK_DIR/declaration.json" \
  --context "$WORK_DIR/changes.json" \
  --context "$WORK_DIR/failure-$ATTEMPT.log" \
  --output "$WORK_DIR/repair-prompt-$ATTEMPT.md"

cd "$PROJECT_DIR"

PATH="$COPILOT_BIN:$PATH" copilot \
  -p "$(cat "$WORK_DIR/repair-prompt-$ATTEMPT.md")" \
  --allow-tool='read, write' \
  --deny-tool='shell' \
  --deny-tool='url' \
  --disable-mcp-server github-mcp-server \
  --no-ask-user \
  | tee "$WORK_DIR/repair-report-$ATTEMPT.txt"

# The declaration from the first run stays authoritative.
rm -rf "$PROJECT_DIR/.ai-agents"

python3 "$SCRIPTS/validate_changes.py" \
  --project-dir "$PROJECT_DIR" \
  --baseline "$PROJECT_SHA" \
  --tests-only

rm -f "$WORK_DIR/changes.json"
python3 "$SCRIPTS/collect_changes.py" \
  --project-dir "$PROJECT_DIR" \
  --baseline "$PROJECT_SHA" \
  --output "$WORK_DIR/changes.json"

bash "$SCRIPTS/test-generation/workspace.sh" snapshot

echo "REPAIR_ATTEMPTS=$ATTEMPT" >> "$GITHUB_ENV"
