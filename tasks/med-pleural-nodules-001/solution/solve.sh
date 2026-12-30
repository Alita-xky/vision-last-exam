#!/usr/bin/env bash
set -euo pipefail
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
cat > "$workspace/answer.json" <<'EOF'
{"A": [[279, 214, 71], [222, 286, 76], [255, 198, 85], [227, 176, 102]], "B": [[333, 200, 25], [337, 240, 26], [278, 291, 52], [147, 199, 108]], "C": [[302, 133, 59], [249, 310, 41], [276, 303, 68]], "D": [[159, 121, 46], [90, 170, 77], [108, 203, 55]]}
EOF
