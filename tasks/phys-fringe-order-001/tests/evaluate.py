#!/usr/bin/env python3
import argparse
import json
from pathlib import Path


def no_duplicate_keys(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(f"duplicate key {k!r}")
        out[k] = v
    return out


def reject_constant(name):
    raise ValueError(f"non-finite number {name}")


def correct(pred, gt):
    if type(pred) is not dict or set(pred) != {"height_nm"}:
        return False
    grid = pred["height_nm"]
    return (type(grid) is list and len(grid) == 12 and
            all(type(row) is list and len(row) == 16 and
                all(type(h) is int for h in row) for row in grid) and grid == gt["height_nm"])

def main():
    parser = argparse.ArgumentParser()
    for field in ("gt", "pred", "reward", "report"):
        parser.add_argument("--" + field, type=Path, required=True)
    args = parser.parse_args()
    gt = json.loads(args.gt.read_text(encoding="utf-8"))
    try:
        pred = json.loads(args.pred.read_text(encoding="utf-8"),
                          object_pairs_hook=no_duplicate_keys, parse_constant=reject_constant)
        reward = int(correct(pred, gt))
    except (OSError, ValueError, RecursionError):
        reward = 0
    args.reward.parent.mkdir(parents=True, exist_ok=True)
    args.reward.write_text(str(reward) + "\n")
    args.report.write_text(json.dumps({"reward": reward, "passed": bool(reward)}) + "\n")


if __name__ == "__main__":
    main()
