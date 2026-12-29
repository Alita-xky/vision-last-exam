"""Recompute trial diagnostics. These counts do not affect binary grading."""
import json
from pathlib import Path
import runpy

here = Path(__file__).resolve().parent
tests = here.parent / "tests"
judge = runpy.run_path(str(tests / "evaluate.py"))
gt = json.loads((tests / "gt.json").read_text())
covered = set()
for tag in ("a", "b"):
    answer = json.loads((here / ("trial_" + tag + ".json")).read_text(),
                        object_pairs_hook=judge["no_duplicate_keys"],
                        parse_constant=judge["reject_constant"])
    pairs = {c for c, m in gt["pairs"].items() if answer["pairs"].get(c) == m}
    hits = {k for k, rect in gt["boxes"].items()
            if judge["inside"](answer["points"].get(k), rect)}
    complete = {c for c in pairs if c in hits and gt["pairs"][c] in hits}
    covered.update(complete)
    print(tag, "reward", int(judge["correct"](answer, gt)), "matches", len(pairs),
          "points", len(hits), "complete pairs", len(complete))
    print("Missed matches", sorted(set(gt["pairs"]) - pairs))
    print("Missed points", sorted(set(gt["boxes"]) - hits))
print("Complete in at least one run", len(covered), "/", len(gt["pairs"]))
