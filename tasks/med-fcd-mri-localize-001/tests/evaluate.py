#!/usr/bin/env python3
"""Binary verifier for med-fcd-mri-localize-001.

answer.json: {"P1": [slice, row, col], ..., "P4": [...]} with 0-based integer voxel indices.
A point is correct if its Euclidean distance (1 mm isotropic voxels) to the nearest voxel of the
reference lesion mask is <= 5.0. Reward 1 iff all four points are correct. Malformed input -> reward 0.
"""
import argparse
import json
import math

KEYS = ["P1", "P2", "P3", "P4"]
TOL = 5.0


def no_duplicate_keys(pairs):
    out, seen = {}, set()
    for k, v in pairs:
        ks = k.strip() if isinstance(k, str) else k
        if ks in seen:
            raise ValueError(f"duplicate key: {k!r}")
        seen.add(ks)
        out[k] = v
    return out


def reject_constant(name):
    raise ValueError(f"non-finite number: {name}")


def write(reward_path, report_path, reward, report):
    with open(reward_path, "w") as f:
        f.write(f"{reward}\n")
    report["reward"] = reward
    with open(report_path, "w") as f:
        json.dump(report, f, indent=2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gt", required=True)
    ap.add_argument("--pred", required=True)
    ap.add_argument("--reward", required=True)
    ap.add_argument("--report", required=True)
    a = ap.parse_args()
    gt = json.load(open(a.gt, encoding="utf-8"))
    report = {"task": "vle/med-fcd-mri-localize-001", "tolerance_mm": TOL, "per_exam": {}}
    try:
        with open(a.pred, encoding="utf-8") as f:
            pred = json.load(f, object_pairs_hook=no_duplicate_keys, parse_constant=reject_constant)
        if not isinstance(pred, dict) or set(pred) != set(KEYS) or len(pred) != len(KEYS):
            raise ValueError("answer must be an object with exactly the keys P1, P2, P3, P4")
        ok = True
        for k in KEYS:
            v = pred[k]
            if not (isinstance(v, list) and len(v) == 3 and all(type(x) is int for x in v)):
                raise ValueError(f"{k}: value must be a list of three integers")
            shape = gt["exams"][k]["shape"]
            if not all(0 <= x < n for x, n in zip(v, shape)):
                raise ValueError(f"{k}: index out of bounds for shape {shape}")
            s, r, c = v
            d2 = min((s - a_) ** 2 + (r - b_) ** 2 + (c - c_) ** 2 for a_, b_, c_ in gt["exams"][k]["lesion_voxels"])
            d = math.sqrt(d2)
            good = d <= TOL
            report["per_exam"][k] = {"distance_mm": round(d, 3), "correct": good}
            ok = ok and good
        reward = 1 if ok else 0
    except Exception as e:  # malformed answer -> reward 0, still exit 0
        reward = 0
        report["error"] = str(e)
    write(a.reward, a.report, reward, report)


if __name__ == "__main__":
    main()
