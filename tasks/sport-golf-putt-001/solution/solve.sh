#!/usr/bin/env bash
set -euo pipefail

# Fixed oracle for verifier checks. Labels come from the full recordings.
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
printf '%s\n' '{"outcomes":["miss","in","in","miss","in"]}' > "$workspace/answer.json"
