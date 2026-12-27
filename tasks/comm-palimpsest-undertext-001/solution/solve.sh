#!/usr/bin/env bash
# Oracle: writes the published readings of the requested lines.
set -euo pipefail
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
cat > "$workspace/answer.json" <<'EOF'
{"L1": "δέξαντο ὑμεῖς δὲ οὐδέν πω παρ’ ἐκείνων εἰληφό", "L2": "τες βέβαιον τὴν δύναμιν ἐκεῖσε Φιλίππου πλησίον", "L4": "ὤιχετο οὐδὲν ὧν ἠβούλετο διαπραξάμενος ἡμεῖς δὲ"}
EOF
