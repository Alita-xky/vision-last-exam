"""Secondary image-texture diagnostic for ambiguous alternatives, not a grader."""
from pathlib import Path
import json

import numpy as np
from PIL import Image

root = Path(__file__).resolve().parent.parent
freq = np.fft.fftfreq(128)
radius = np.hypot(freq[:, None], freq[None, :])
window = np.outer(np.hanning(128), np.hanning(128))


def spectrum(path):
    pixels = np.array(Image.open(path))
    tiles = pixels.reshape(14, 128, 14, 128).transpose(0, 2, 1, 3).reshape(-1, 128, 128)
    tiles = tiles.astype("f")
    tiles = tiles[np.quantile(tiles, .05, axis=(1, 2)) > 30]
    centered = tiles - tiles.mean((1, 2), keepdims=True)
    fft = np.abs(np.fft.fft2(centered * window))
    bands = np.log([np.median(fft[:, (radius >= t) & (radius < t+.025)])
                    for t in np.arange(.025, .5, .025)])
    return bands - bands.mean()


vectors = {p.stem: spectrum(p) for p in (root / "environment/assets/images").glob("*.jpg")}
truth = json.loads((root / "tests/gt.json").read_text())["pairs"]
hits = 0
for c, m in truth.items():
    distances = {k: np.linalg.norm(vectors[c] - v)
                 for k, v in vectors.items() if k.startswith("M")}
    hits += min(distances, key=distances.get) == m
    print(c, m, round(float(distances[m]), 3), "nearest", min(distances, key=distances.get))
    if c in {"C08", "C17", "C19"}:
        for other in ("M05", "M06", "M07", "M16", "M19"):
            print("   ", other, round(float(distances[other]), 3))
print("Nearest M for known shared C queries", hits, "/", len(truth))
