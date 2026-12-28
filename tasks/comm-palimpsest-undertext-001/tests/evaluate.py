#!/usr/bin/env python3
"""Deterministic verifier for comm-palimpsest-undertext-001.

Reward 1 iff answer.json is a JSON object whose keys are exactly the queried line labels and
every value is a string whose normalized form is within `max_edits_per_line` letter edits
(Levenshtein distance, stated in instruction.md) of the reference reading of that line.
Normalization: Unicode NFD, drop all combining marks (accents, breathings, iota subscript),
lowercase, final sigma -> sigma, keep only the 24 Greek letters (alpha..omega).
Duplicate keys, extra or missing keys, non-string values, NaN/Infinity and invalid JSON give 0.
"""
import argparse
import json
import unicodedata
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


def normalize(s: str) -> str:
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = s.lower().replace("\u03c2", "\u03c3")
    return "".join(c for c in s if "\u03b1" <= c <= "\u03c9" and c != "\u03c2")


def edit_distance(a: str, b: str) -> int:
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gt", required=True, type=Path)
    ap.add_argument("--pred", required=True, type=Path)
    ap.add_argument("--reward", required=True, type=Path)
    ap.add_argument("--report", required=True, type=Path)
    args = ap.parse_args()

    gt_data = json.loads(args.gt.read_text(encoding="utf-8"))
    gt = {k: v["normalized"] for k, v in gt_data["lines"].items()}
    max_edits = int(gt_data["max_edits_per_line"])
    report = {"task": "vle/comm-palimpsest-undertext-001", "valid_format": False, "per_line": {},
              "num_correct": 0, "num_lines": len(gt), "error": None}

    pred = None
    if not args.pred.exists():
        report["error"] = f"prediction file not found: {args.pred}"
    else:
        try:
            pred = json.loads(args.pred.read_text(encoding="utf-8"),
                              object_pairs_hook=no_duplicate_keys, parse_constant=reject_constant)
        except Exception as e:  # noqa: BLE001
            report["error"] = f"invalid JSON: {e}"

    if pred is not None:
        if not isinstance(pred, dict):
            report["error"] = "answer must be a JSON object"
        elif set(pred) != set(gt):
            report["error"] = f"keys must be exactly {sorted(gt)} (got {sorted(map(str, pred))})"
        elif any(not isinstance(v, str) for v in pred.values()):
            report["error"] = "every value must be a string"
        else:
            report["valid_format"] = True
            for k, ref in gt.items():
                got = normalize(pred[k])
                # a length gap above the limit already fails; do not run the DP on huge inputs
                gap = abs(len(got) - len(ref))
                dist = edit_distance(got, ref) if gap <= 200 else gap
                ok = dist <= max_edits
                report["per_line"][k] = {"normalized_pred": got, "correct": ok,
                                         "len_pred": len(got), "len_ref": len(ref),
                                         "edit_distance": dist, "max_edits": max_edits}
                report["num_correct"] += int(ok)

    report["continuous_score"] = report["num_correct"] / max(1, len(gt))
    report["passed"] = bool(report["valid_format"] and report["num_correct"] == len(gt))
    report["reward"] = 1 if report["passed"] else 0
    args.reward.parent.mkdir(parents=True, exist_ok=True)
    args.reward.write_text(f"{report['reward']}\n", encoding="utf-8")
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"reward": report["reward"], "num_correct": report["num_correct"],
                      "error": report["error"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
