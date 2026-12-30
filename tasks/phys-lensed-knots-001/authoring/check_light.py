"""Compare the catalog identification and the earlier geometry distractor."""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, map_coordinates, median_filter

root = Path(__file__).resolve().parents[1]
images = root / "environment/assets/images"
bands = ["f435w", "f606w", "f814w", "f105w", "f125w", "f140w", "f160w"]


def read(name):
    return np.asarray(Image.open(images / (name + ".png")), dtype=float)


def lens_fit(points):
    a = np.array([map_coordinates((read(k) - 32768) / 500 / .06,
                                  points.T[::-1] / 4, order=1) for k in "xy"]).T
    a -= a.mean(axis=0)
    q = points - points.mean(axis=0)
    f = np.clip((a*q).sum() / (a*a).sum(), .745, .805)
    rms = np.sqrt(np.mean(np.sum((q - f*a)**2, axis=1)))
    print(f"f={f:.5f}  RMS={rms:.2f} source pixels")


catalog = json.loads((root / "tests/gt.json").read_text())["counterimages"]
points = np.array([[902.07, 1387.93], *catalog, [1013, 1436]])
lens_fit(points[:3])
lens_fit(points[[0, 1, 3]])
out = Image.new("RGB", (4*208, 3*226), "#121620")
draw = ImageDraw.Draw(out)
flux = .65 * np.sinh((np.stack([read(k) for k in bands]) - 65) / 29)
yy, xx = np.mgrid[-40:41, -40:41]
r = np.hypot(yy, xx)
for j, (label, (x, y)) in enumerate(zip(["11b (anchor)", "11a", "11c", "alternative"],
                                       np.rint(points).astype(int))):
    v = flux[:, y-40:y+41, x-40:x+41]
    sky = np.median(v[:, (r >= 6) & (r <= 9)], axis=1)
    for radius in (2, 3, 4):
        excess = v[:, r <= radius].mean(axis=1) - sky
        print(label, radius, excess.round(3), "435/814", round(excess[0]/excess[2], 3))
    for i, a in enumerate([v[0], v[2], v[3:].mean(0)]):
        smooth = gaussian_filter(a, 1.15)
        residual = smooth - median_filter(smooth, 15)
        tile = np.clip(92 + 45*np.arcsinh(residual/.15), 0, 255).astype("uint8")
        u, w = 208*j + 2, 226*i + 20
        out.paste(Image.fromarray(tile).resize((203, 203)), (u, w))
        draw.text((u+2, w-19), label + "  " + ["F435W", "F814W", "IR mean"][i],
                  fill="white", font_size=14)
        for side in (-1, 1):
            draw.line((u+101+side*14, w+101, u+101+side*23, w+101), "#19eeee", 2)
out.save(root / "authoring/views.jpg", quality=95)


# Compare the two missing images of the same emitter. The anchor is
# near a critical curve, so do not normalize the flux by its magnification.
def deflect(q):
    return np.stack([map_coordinates(m, q[:, ::-1].T / 4, order=1)
                     for m in deflection_maps], axis=-1)


deflection_maps = [(read(k) - 32768) / 500 / .06 for k in "xy"]
locations = points[1:]
jac = np.stack([(deflect(locations + delta) - deflect(locations - delta)) / 8
                for delta in 4 * np.eye(2)], axis=-1)
for factor in (.75580, .76945, .785):
    mu = 1 / np.abs(np.linalg.det(np.eye(2) - factor * jac))
    print("f", factor, "magnification relative to 11a (11c, alternative)", mu[1:] / mu[0])
