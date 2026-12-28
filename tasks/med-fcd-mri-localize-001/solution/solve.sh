#!/usr/bin/env bash
# Oracle: for each exam, the lesion-mask voxel nearest the mask centroid.
set -euo pipefail
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
cat > "$workspace/answer.json" <<'EOF'
{"P1": [92, 66, 71], "P2": [63, 94, 40], "P3": [95, 68, 107], "P4": [86, 93, 87]}
EOF
