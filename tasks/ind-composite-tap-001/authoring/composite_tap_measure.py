#!/usr/bin/env python3
"""Measure every coin tap in ind-composite-tap-001 (input.mp4).

For each tap: audio onset, coin contact point (lowest tip of the coin in the
frames around the tap), and acoustic features used to classify the tap.

Usage: python3 composite_tap_measure.py path/to/input.mp4 out_dir
Needs ffmpeg on PATH, numpy, scipy.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage, signal

W, H, FPS, SR = 520, 720, 30, 48000
LAG_FRAMES = 1.37  # audio onset (decoded sample index) lags the lowest-tip frame; measured below
SWEEPS = [(1.2333, 7.54), (8.764, 12.50), (13.692, 18.80), (20.0, 21.53)]


def decode(video, out):
    out.mkdir(parents=True, exist_ok=True)
    g, a = out / "gray.raw", out / "mono.f32"
    if not g.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-f", "rawvideo", "-pix_fmt", "gray", str(g)], check=True)
    if not a.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", str(a)], check=True)
    gray = np.fromfile(g, np.uint8).reshape(-1, H, W)
    audio = np.fromfile(a, np.float32).astype(np.float64)
    return gray, audio


def tip(gray, i, thr=105, x0=120, x1=420, y0=150, y1=440):
    """Lowest dark blob in the ROI; returns (x median of its bottom 4 rows, lowest row)."""
    m = gray[i, y0:y1, x0:x1] < thr
    lab, n = ndimage.label(m)
    best = None
    for k, sl in enumerate(ndimage.find_objects(lab), 1):
        ys, xs = np.where(lab == k)
        if len(ys) < 6:
            continue
        if best is None or ys.max() > best[0].max():
            best = (ys, xs)
    if best is None:
        return (np.nan, np.nan)
    ys, xs = best
    sel = ys >= ys.max() - 3
    return (x0 + float(np.median(xs[sel])), y0 + int(ys.max()))


def onsets(audio):
    hop = int(0.005 * SR)
    d = np.diff(audio, prepend=audio[0])
    n = len(d) // hop
    e = 20 * np.log10(np.sqrt((d[: n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)
    b, a = signal.butter(2, 300, "hp", fs=SR)
    hp = signal.filtfilt(b, a, audio)
    out = []
    for k, (t0, t1) in enumerate(SWEEPS, 1):
        i0, i1 = int(t0 / 0.005) + 2, int(t1 / 0.005) - 2
        pk, _ = signal.find_peaks(e[i0:i1], prominence=8, distance=int(0.09 / 0.005))
        for p in pk:
            c = int(((i0 + p) * 0.005 + 0.0025) * SR)
            seg = np.abs(hp[c - int(0.02 * SR): c + int(0.02 * SR)])
            pkk = c - int(0.02 * SR) + int(seg.argmax())
            w = np.abs(hp[pkk - int(0.01 * SR): pkk + 1])
            out.append((k, (pkk - int(0.01 * SR) + int(np.argmax(w > 0.2 * w.max()))) / SR))
    return out


def features(audio, o):
    i = int(o * SR)
    v = audio[i - int(0.005 * SR): i + int(0.035 * SR)]
    v = (v - v.mean()) * np.hanning(len(v))
    p = np.abs(np.fft.rfft(v)) ** 2
    f = np.fft.rfftfreq(len(v), 1 / SR)
    hf = 100 * p[f > 3000].sum() / p[f > 100].sum()
    v = audio[i - int(0.003 * SR): i + int(0.060 * SR)]
    v = (v - v.mean()) * np.hanning(len(v))
    p = np.abs(np.fft.rfft(v, 16384)) ** 2
    f = np.fft.rfftfreq(16384, 1 / SR)
    ratio = 10 * np.log10(p[(f > 680) & (f < 790)].sum() / p[(f > 810) & (f < 900)].sum())
    return hf, ratio


def log_spectrum(audio, o):
    i = int(o * SR)
    v = audio[i - int(0.003 * SR): i + int(0.060 * SR)]
    v = (v - v.mean()) * np.hanning(len(v))
    f = np.fft.rfftfreq(8192, 1 / SR)
    m = (f >= 450) & (f <= 1100)
    L = 10 * np.log10(np.abs(np.fft.rfft(v, 8192))[m] ** 2 + 1e-20)
    L = np.convolve(L, np.ones(3) / 3, "same")
    L -= L.mean()
    return L / np.linalg.norm(L)


def main():
    video, out = Path(sys.argv[1]), Path(sys.argv[2])
    gray, audio = decode(video, out)
    tips = np.array([tip(gray, i) if gray[i].mean() > 60 else (np.nan, np.nan) for i in range(len(gray))])
    taps = []
    for k, o in onsets(audio):
        hf, ratio = features(audio, o)
        fc = o * FPS - LAG_FRAMES
        c = int(round(fc))
        cand = [i for i in (c - 1, c, c + 1) if not np.isnan(tips[i, 1])]
        ym = max(tips[i, 1] for i in cand)
        f = min((i for i in cand if tips[i, 1] == ym), key=lambda i: abs(i - fc))
        taps.append(dict(sweep=k, onset_s=round(o, 4), contact_frame=f, x=int(np.floor(tips[f, 0] + 0.5)),
                         y=int(tips[f, 1]), hf3k_pct=round(hf, 2), r725_850_db=round(ratio, 1)))
    # Two-template spectral score, iterated from the band ratio; sweep 4 excluded from the templates.
    S = np.array([log_spectrum(audio, t["onset_s"]) for t in taps])
    sw = np.array([t["sweep"] for t in taps])
    r = np.array([t["r725_850_db"] for t in taps])
    lab = np.where(r >= 5, 1, np.where(r <= -1.5, 0, -1))
    lab[sw == 4] = -1
    for _ in range(5):
        sc = S @ S[lab == 1].mean(0) - S @ S[lab == 0].mean(0)
        lab = np.where(sc > 0.15, 1, np.where(sc < -0.15, 0, -1))
        lab[sw == 4] = -1
    for t, s in zip(taps, sc):
        t["score"] = round(float(s), 2)
        t["class"] = "solid" if (s >= 0.25 and t["hf3k_pct"] >= 0.5) else ("hollow" if (s <= -0.25 and t["hf3k_pct"] <= 0.35) else "unclear")
    # Lag check: onset frame minus the centre of the lowest-tip frames.
    lags = []
    for t in taps:
        f = t["onset_s"] * FPS
        rng = np.arange(int(round(f)) - 4, int(round(f)) + 3)
        ys = tips[rng, 1]
        if np.isnan(ys).any() or ys.argmax() in (0, len(rng) - 1):
            continue
        lags.append(f - rng[ys >= np.nanmax(ys) - 1].mean())
    (out / "taps.json").write_text(json.dumps(taps, indent=1))
    print(f"{len(taps)} taps; audio lag vs lowest tip: median {np.median(lags):.2f} frames (n={len(lags)})")
    for n, t in enumerate(taps, 1):
        print(n, t)


if __name__ == "__main__":
    main()
