"""Recover the acquisition order and certify all piston settings from PNGs."""
import json
from itertools import combinations, permutations
from pathlib import Path
import sys

import numpy as np
from PIL import Image


def series(rail, carrier):
    # For observations differing by >3, the noiseless sign must agree.
    # A half-bin slack covers all continuous phases when testing 2000 bins.
    count = 2000
    phase = 2*np.pi*np.arange(count)/count
    signs = np.sin(phase[:, None] + carrier)
    pairs = {}
    for i, j in combinations(range(len(rail)), 2):
        diff = rail[i] - rail[j]
        ok = ((signs[:, diff > 3] >= -np.pi/count).all(1) &
              (signs[:, diff < -3] <= np.pi/count).all(1))
        if ok.any():
            pairs[i, j] = ok
            pairs[j, i] = np.roll(ok, count//2)
    ids = sorted({i for i, j in pairs})
    assert len(ids) == 5
    orders = []
    for tail in permutations(ids[1:]):
        order = (ids[0], *tail)
        possible = np.ones(count, bool)
        for i, j in combinations(range(5), 2):
            # cos(A+i step)-cos(A+j step) has sign sin(A+(i+j) step/2)
            possible &= np.roll(pairs[order[i], order[j]], -(i+j)*(count//10))
        if possible.any():
            orders.append(order)
    assert len(orders) == 1
    return list(orders[0])


def solve(folder):
    data = np.stack([np.asarray(Image.open(p)) for p in sorted(folder.glob('*.png'))])
    rail = data[:, :48].mean(axis=1)
    wavelengths = np.array([457, 532, 594, 633, 780])
    observed, used = [], []
    for wavelength in wavelengths:
        carrier = 2*np.pi*8*np.arange(768)/wavelength
        ids = series(rail, carrier)
        used.extend(ids)
        weights = 0.4*np.exp(-2j*np.pi*np.arange(5)/5)
        field = np.einsum('t,tyx->yx', weights, data[ids])*np.exp(-1j*carrier)
        facet = field[48:].reshape(12, 48, 16, 48).mean(axis=(1, 3))
        observed.append(np.angle(facet / field[:48].mean()).ravel())
    assert sorted(used) == list(range(25))
    h = np.arange(0, 100001, 10)
    target = 4*np.pi*h[None, :]/wavelengths[:, None]
    score = 10 - 2*(np.exp(1j*np.array(observed).T) @ np.exp(-1j*target)).real
    bound = 5*(2*3/45)**2
    assert np.all((score <= bound).sum(axis=1) == 1)
    print('max best, min runner-up:', score.min(1).max(), np.partition(score, 1)[:, 1].min())
    return {'height_nm': h[score.argmin(1)].reshape(12, 16).tolist()}


if __name__ == '__main__':
    workspace = Path(sys.argv[1])
    (workspace/'answer.json').write_text(json.dumps(solve(workspace/'images'))+'\n')
