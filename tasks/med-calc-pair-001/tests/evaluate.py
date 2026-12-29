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


def inside(point, box):
    if type(point) is not list or len(point) != 2:
        return False
    if any(type(i) is not int or not 0 <= i < 1792 for i in point):
        return False
    left, top, right, bottom = box
    return left <= point[0] <= right and top <= point[1] <= bottom


def correct(pred, gt):
    if type(pred) is not dict or set(pred) != {"pairs", "points"}:
        return False
    points = pred["points"]
    return (pred["pairs"] == gt["pairs"]
            and type(points) is dict and points.keys() == gt["boxes"].keys()
            and all(inside(p, gt["boxes"][k]) for k, p in points.items()))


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
