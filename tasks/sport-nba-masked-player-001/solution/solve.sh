#!/usr/bin/env bash
set -euo pipefail

workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"

cat <<'EOF' > "$workspace/answer.json"
{
  "player1": "Luka Dončić",
  "player2": "Victor Wembanyama",
  "player3": "Tyrese Maxey"
}
EOF
