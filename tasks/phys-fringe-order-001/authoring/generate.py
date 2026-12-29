"""Ideal two-beam detector, one draw of the commanded mirror settings."""
import json
from pathlib import Path

import numpy as np
from PIL import Image

root = Path(__file__).resolve().parents[1]
rng = np.random.default_rng(431708)
height = rng.integers(0, 10001, (12, 16)) * 10
(root / 'tests/gt.json').write_text(json.dumps({'height_nm': height.tolist()}) + '\n')
surface = np.pad(height.repeat(48, 0).repeat(48, 1), ((48, 0), (0, 0)))
y, x = np.indices(surface.shape)
path = 8*x + 2*surface
order = iter(rng.permutation(25))
for wavelength in (457, 532, 594, 633, 780):
    phase = rng.random()
    dc = 128 + 17*np.cos(x/83 + y/111) + rng.uniform(-8, 8, x.shape)
    amplitude = 62 + 10*np.sin(x/54 - y/70) + rng.uniform(-7, 7, x.shape)
    for step in range(5):
        signal = dc + amplitude*np.cos(2*np.pi*(path/wavelength + phase + step/5))
        raw = signal + rng.uniform(-1, 1, x.shape)
        assert raw.min() > 0 and raw.max() < 255
        Image.fromarray(np.rint(raw).astype('uint8')).save(
            root / f'environment/assets/images/frame_{next(order):02}.png')
