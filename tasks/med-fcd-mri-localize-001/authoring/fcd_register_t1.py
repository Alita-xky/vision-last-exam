#!/usr/bin/env python3
"""Rigidly register each subject's T1 to its FLAIR (normalized mutual information) and rewrite the T1 PNG stacks.

usage: python3 -I fcd_register_t1.py DL_DIR GT_JSON MEDIA_DIR
  DL_DIR    OpenNeuro ds004199 files (sub-*_FLAIR.nii.gz, sub-*_T1w.nii.gz)
  GT_JSON   ground_truth.json written by build_fcd.py (subject ids and crop boxes)
  MEDIA_DIR P1..P4 folders; P*/t1/NNN.png are overwritten, FLAIR and masks are untouched.

The scanner affines (sform) give the initial alignment, as in build_fcd.py. A coarse translation search plus
Powell optimisation of 6 rigid parameters on 2 mm volumes then maximises NMI over the head. The final
transform is applied once, with trilinear interpolation, to the original T1.
"""
import glob, json, os, sys
import numpy as np
import cv2
from scipy import ndimage as ndi, optimize
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nii  # noqa: E402  (NIfTI reader shipped next to this script)

DL, GTJ, MEDIA = sys.argv[1], sys.argv[2], sys.argv[3]


def rot(rx, ry, rz):
    a, b, c = np.deg2rad([rx, ry, rz])
    Rx = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
    Ry = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]])
    Rz = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]])
    return Rz @ Ry @ Rx


def nmi(a, b, mask, bins=48):
    h, _, _ = np.histogram2d(a[mask], b[mask], bins=bins)
    p = h / h.sum(); px = p.sum(1); py = p.sum(0)
    def H(q):
        q = q[q > 0]; return -(q * np.log(q)).sum()
    return (H(px) + H(py)) / H(p.ravel())


def warp(vol, params, center, order=1):
    R = rot(*params[:3]); t = np.asarray(params[3:])
    return ndi.affine_transform(vol, R, offset=center - R @ center + t, order=order, cval=0.0)


def main():
    meta = json.load(open(GTJ))
    report = {}
    for pid, info in meta.items():
        sid = info["source"].split("-")[1]
        fl = [f for f in glob.glob(f"{DL}/sub-{sid}_*FLAIR.nii.gz") if "roi" not in f][0]
        t1 = glob.glob(f"{DL}/sub-{sid}_*T1w.nii.gz")[0]
        F, hf = nii.load(fl); T, ht = nii.load(t1)
        A_f = np.vstack([hf["srow"], [0, 0, 0, 1]]); A_t = np.vstack([ht["srow"], [0, 0, 0, 1]])
        M = np.linalg.inv(A_t) @ A_f
        ii, jj, kk = np.meshgrid(*[np.arange(n) for n in F.shape], indexing="ij")
        pts = M @ np.vstack([ii.ravel(), jj.ravel(), kk.ravel(), np.ones(ii.size)])
        T2 = ndi.map_coordinates(T.astype(np.float32), pts[:3], order=1, cval=0).reshape(F.shape)
        # 2 mm volumes for the search
        Fs = ndi.zoom(F.astype(np.float32), 0.5, order=1); Ts = ndi.zoom(T2, 0.5, order=1)
        mask = Fs > 0.15 * np.percentile(Fs, 99)
        c = (np.array(Fs.shape) - 1) / 2.0
        cost = lambda p: -nmi(Fs, warp(Ts, p, c), mask)
        base = -cost(np.zeros(6))
        best = (cost(np.zeros(6)), np.zeros(6))
        for tx in (-6, 0, 6):
            for ty in (-6, 0, 6):
                for tz in (-6, 0, 6):
                    p = np.array([0, 0, 0, tx, ty, tz], float); v = cost(p)
                    if v < best[0]:
                        best = (v, p)
        res = optimize.minimize(cost, best[1], method="Powell",
                                options={"xtol": 0.05, "ftol": 1e-5, "maxfev": 3000})
        p2 = res.x.copy()
        p_full = np.concatenate([p2[:3], p2[3:] * 2.0])  # translations back to 1 mm voxels
        cf = (np.array(F.shape) - 1) / 2.0
        T3 = warp(T2, p_full, cf)
        fin = -cost(p2)
        report[pid] = {"subject": info["source"], "nmi_sform": round(float(base), 4), "nmi_registered": round(float(fin), 4),
                       "rot_deg": [round(float(x), 2) for x in p_full[:3]], "trans_mm": [round(float(x), 2) for x in p_full[3:]]}
        print(pid, report[pid], flush=True)
        i0, i1 = info["crop"]["i"]; j0, j1 = info["crop"]["j"]; k0, k1 = info["crop"]["k"]
        Tc = T3[i0:i1, j0:j1, k0:k1]
        hi = np.percentile(Tc, 99.8)
        d = os.path.join(MEDIA, pid, "t1")
        for s in range(Tc.shape[2]):
            img = np.clip(Tc[:, :, s] / hi * 255.0, 0, 255).round().astype(np.uint8).T[::-1, :]
            cv2.imwrite(os.path.join(d, f"{s:03d}.png"), img, [cv2.IMWRITE_PNG_COMPRESSION, 9])
    json.dump(report, open(os.path.join(MEDIA, "..", "t1_registration.json") if False else "t1_registration.json", "w"), indent=1)


if __name__ == "__main__":
    main()
