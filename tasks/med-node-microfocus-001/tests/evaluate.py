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


def inside_or_near(point, polygon):
    # Use integer thousandths of a pixel, matching the stored annotation.
    x, y = (v * 1000 for v in point)
    radius_sq = 16000 ** 2
    ax, ay = (round(v * 1000) for v in polygon[-1])
    inside = False
    for vertex in polygon:
        bx, by = (round(v * 1000) for v in vertex)
        dx, dy = bx - ax, by - ay
        vx, vy = x - ax, y - ay
        squared = dx*dx + dy*dy
        cross = dx*vy - dy*vx
        dot = vx*dx + vy*dy
        if vx*vx + vy*vy <= radius_sq:
            return True
        if squared and 0 < dot < squared and cross*cross <= radius_sq*squared:
            return True
        if (ay > y) != (by > y) and (cross > 0) == (dy > 0):
            inside = not inside
        ax, ay = bx, by
    return inside


def match(points, regions):
    if type(points) is not list or len(points) != len(regions):
        return False
    for point in points:
        if type(point) is not list or len(point) != 2:
            return False
        if any(type(i) is not int or not 0 <= i <= 2047 for i in point):
            return False
    if len(set(map(tuple, points))) != len(points):
        return False
    return any(all(inside_or_near(p, r["polygon"]) for p, r in zip(order, regions))
               for order in permutations(points))


def correct(pred, gt):
    return (type(pred) is dict and set(pred) == set(gt)
            and all(match(points, gt[k]["regions"]) for k, points in pred.items()))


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
