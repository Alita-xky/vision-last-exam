#!/usr/bin/env python3
"""Per-case evidence that the supplied PNG stacks show each lesion.

usage: python3 -I case_evidence.py ASSETS_DIR GT_JSON OUT_DIR
Uses only the released PNGs plus the reference mask (for the outline). For every exam it writes one figure:
rows = axial / coronal / sagittal plane through the lesion; columns = FLAIR, FLAIR + outline, T1, T1 + outline,
all cropped to 70 mm around the lesion. It also writes case_evidence.json with, inside the mask and in the
left-right mirrored mask: mean FLAIR, mean T1 and mean T1 gradient (a sharp grey-white border gives a high gradient).
"""
import glob, json, os, sys
import cv2
import numpy as np
from scipy import ndimage as ndi

A, G, O = sys.argv[1:4]
os.makedirs(O, exist_ok=True)
gt = json.load(open(G))["exams"]
Z, H = 6, 35


def vol(p, m):
    return np.stack([cv2.imread(f, 0) for f in sorted(glob.glob(f"{A}/{p}/{m}/*.png"))]).astype(np.float32)


out = {}
for p, e in gt.items():
    F, T = vol(p, "flair"), vol(p, "t1")
    idx = np.array(e["lesion_voxels"]); M = np.zeros(F.shape, bool); M[tuple(idx.T)] = True
    c = np.round(idx.mean(0)).astype(int)
    # mid-sagittal column: the column that maximises left-right correlation of a smoothed FLAIR
    f = ndi.gaussian_filter(F, 2)[20:, ::2]; best = None
    for m2 in range(130, 191):                      # 2 * mid column
        a = np.arange(max(0, m2 - 159), min(159, m2) + 1); r = np.corrcoef(f[:, :, a].ravel(), f[:, :, m2 - a].ravel())[0, 1]
        if best is None or r > best[0]: best = (r, m2)
    mir = idx.copy(); mir[:, 2] = np.clip(best[1] - mir[:, 2], 0, F.shape[2] - 1)
    gr = ndi.gaussian_gradient_magnitude(T, 1.0)
    val = lambda V, ix: round(float(V[tuple(ix.T)].mean()), 1)
    out[p] = {"lesion_centroid": c.tolist(), "voxels": len(idx), "mid_column": best[1] / 2,
              "flair_lesion_vs_mirror": [val(F, idx), val(F, mir)], "t1_lesion_vs_mirror": [val(T, idx), val(T, mir)],
              "t1_gradient_lesion_vs_mirror": [val(gr, idx), val(gr, mir)]}
    rows = []
    for ax in range(3):
        k = int(np.bincount(idx[:, ax]).argmax()); o = [c[i] for i in range(3) if i != ax]; cells = []
        for V in (F, T):
            im = V.take(k, ax); m = M.take(k, ax).astype(np.uint8)
            pad = lambda x: np.pad(x, H)[o[0]:o[0] + 2 * H, o[1]:o[1] + 2 * H]
            im, m = pad(im), pad(m)
            if ax: im, m = im[::-1], m[::-1].copy()
            lo, hi = np.percentile(im[im > 20], [2, 99]); im = np.clip((im - lo) / (hi - lo) * 255, 0, 255).astype(np.uint8)
            a = cv2.cvtColor(cv2.resize(im, None, fx=Z, fy=Z, interpolation=cv2.INTER_CUBIC), cv2.COLOR_GRAY2BGR); b = a.copy()
            cs, _ = cv2.findContours(cv2.resize(m, None, fx=Z, fy=Z, interpolation=cv2.INTER_NEAREST), 0, 2); cv2.drawContours(b, cs, -1, (0, 0, 255), 1)
            cells += [a, b]
        rows.append(np.hstack(cells))
    cv2.imwrite(f"{O}/{p}.png", np.vstack(rows))
json.dump(out, open(f"{O}/case_evidence.json", "w"), indent=1); print(json.dumps(out, indent=0))
