#!/usr/bin/env python3
import argparse
from itertools import permutations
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


LIMITS = (384, 384, 120)
SPACING = (1, 1, 2.5)
RADIUS = 5


def near(point, center):
    return sum(((x - y) * scale) ** 2
               for x, y, scale in zip(point, center, SPACING)) <= RADIUS ** 2


def correct(pred, gt):
    if type(pred) is not dict or pred.keys() != gt.keys():
        return False
    for key, centers in gt.items():
        points = pred[key]
        if type(points) is not list or len(points) != len(centers):
            return False
        for p in points:
            if type(p) is not list or len(p) != len(LIMITS):
                return False
            if any(type(x) is not int or not 0 <= x < n for x, n in zip(p, LIMITS)):
                return False
        if len(set(map(tuple, points))) != len(points):
            return False
        if not any(all(near(p, c) for p, c in zip(order, centers))
                   for order in permutations(points)):
            return False
    return True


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
