#!/usr/bin/env bash
# Oracle: writes the published readings of the requested lines.
set -euo pipefail
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
cat > "$workspace/answer.json" <<'EOF'
{"L2": "σαντας ψηφίσασθαι ἃ ἂν δοκῆι βέλτιστα εἶναι τῶι", "L3": "παιδί καί μοι λέγε τούτους τοὺς νόμους ΝΟΜΟΙ"}
EOF
