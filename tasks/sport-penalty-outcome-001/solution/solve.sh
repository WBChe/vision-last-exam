#!/usr/bin/env bash
# Recorded full-clip outcomes, for testing the verifier only.
set -euo pipefail
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
cat > "$workspace/answer.json" <<'EOF'
{
  "play1": "goal",
  "play2": "miss",
  "play3": "save",
  "play4": "goal",
  "play5": "goal"
}
EOF
