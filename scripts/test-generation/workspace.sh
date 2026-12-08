#!/usr/bin/env bash
# Snapshot and restore the validated test files.
# Usage: workspace.sh snapshot|restore
# Requires: PROJECT_DIR, PROJECT_SHA, WORK_DIR.
set -euo pipefail

case "${1:-}" in
  snapshot)
    # changes.json comes from collect_changes.py after validation.
    python3 -c 'import json,sys; print("\0".join(c["path"] for c in json.load(open(sys.argv[1]))["changes"]), end="")' \
      "$WORK_DIR/changes.json" > "$WORK_DIR/files.list"
    rm -rf "$WORK_DIR/snapshot"
    mkdir -p "$WORK_DIR/snapshot"
    cd "$PROJECT_DIR"
    if [ -s "$WORK_DIR/files.list" ]; then
      xargs -0 -a "$WORK_DIR/files.list" cp --parents -t "$WORK_DIR/snapshot" --
    fi
    ;;
  restore)
    # Back to the commit plus the validated files only.
    # No -x: ignored paths, including the environment baseline, are kept.
    cd "$PROJECT_DIR"
    git reset -q --hard "$PROJECT_SHA"
    git clean -q -fd
    cp -a "$WORK_DIR/snapshot/." "$PROJECT_DIR/"
    ;;
  *)
    echo "Usage: workspace.sh snapshot|restore" >&2
    exit 2
    ;;
esac
