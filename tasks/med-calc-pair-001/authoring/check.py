"""Exercise both shell entry points and every inclusive rectangle edge."""
import copy
import json
import os
from pathlib import Path
import runpy
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
correct = runpy.run_path(str(root / "tests/evaluate.py"))["correct"]
gt = json.loads((root / "tests/gt.json").read_text())
with tempfile.TemporaryDirectory() as d:
    env = dict(os.environ, VLE_WORKSPACE_DIR=d, VLE_LOG_DIR=d)
    for expected in (0, 1):
        if expected:
            subprocess.run(["bash", "solution/solve.sh"], cwd=root, env=env, check=True)
        subprocess.run(["bash", "tests/test.sh"], cwd=root, env=env, check=True)
        assert (Path(d) / "reward.txt").read_text().strip() == str(expected)
    oracle = json.loads((Path(d) / "answer.json").read_text())

for name, (x, y, u, v) in gt["boxes"].items():
    pred = copy.deepcopy(oracle)
    for point in ([x, y], [u, v], [x, v], [u, y]):
        pred["points"][name] = point
        assert correct(pred, gt)
    for point in ([x-1, y], [u+1, v], [x, y-1], [u, v+1], [float(x), y], [x, False]):
        pred["points"][name] = point
        assert not correct(pred, gt)
for a in gt["pairs"]:
    for b in gt["pairs"]:
        if a < b:
            pred = copy.deepcopy(oracle)
            pairs = pred["pairs"]
            pairs[a], pairs[b] = pairs[b], pairs[a]
            assert not correct(pred, gt)
print("All corner, exterior, type and pair-swap checks passed.")
