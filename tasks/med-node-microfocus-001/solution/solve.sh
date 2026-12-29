#!/usr/bin/env bash
set -euo pipefail
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
cat > "$workspace/answer.json" <<'EOF'
{"F1": [[822, 718], [788, 1287]], "F2": [[1672, 204], [394, 1178]], "F3": [[1113, 709], [1117, 1026], [1424, 1738]], "F4": [[1117, 1448], [957, 733]], "F5": [[1514, 741], [1440, 1067]], "F6": [[431, 1474], [1647, 82]]}
EOF
