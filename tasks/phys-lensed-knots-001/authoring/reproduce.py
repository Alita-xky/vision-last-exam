"""Run with a directory containing the nine source FITS files and tablea1.tsv."""
import json
import sys
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from PIL import Image
from scipy.ndimage import map_coordinates

src = Path(sys.argv[1])
here = Path(__file__).resolve().parent
root = here.parent
images = root / 'environment/assets/images'
meta = json.loads((here / 'sources.json').read_text())
gt = json.loads((root / 'tests/gt.json').read_text())
anchors = {s[0]: list(map(float, s[1:])) for line in (root / 'instruction.md').read_text().splitlines()
           if (s := line.split()) and s[0] in gt}
rows = {}
for line in (src / 'tablea1.tsv').read_text().splitlines():
    fields = line.split()
    if len(fields) == 5 and fields[0][0].isdigit():
        rows[fields[0]] = list(map(float, fields[2:]))
for band in ['f435w', 'f606w', 'f814w', 'f105w', 'f125w', 'f140w', 'f160w']:
    camera = 'acs-60mas-selfcal' if band[1] != '1' else 'wfc3-60mas'
    f = src / f'hlsp_frontier_hst_{camera}_macs0416_{band}_v1.0_drz.fits'
    h = fits.getheader(f)
    w = WCS(h, naxis=2)
    for key, case in meta.items():
        ids = [case['anchor']] + case['others']
        assert all(i[:-1] == ids[0][:-1] and rows[i][2] == case['z'] for i in ids)
        pts = w.wcs_world2pix([rows[i][:2] for i in ids], 0) - [1400, 1500]
        assert np.allclose(pts[0], anchors[key], atol=0.00501, rtol=0)
        assert np.allclose(pts[1:], gt[key], atol=0.000051, rtol=0)
    a = fits.getdata(f)[1500:3500, 1400:3400]
    flux = (a * h['PHOTFLAM'] * h['PHOTPLAM']**2 * 1e14 / 2.998).astype('f')
    image = np.clip(np.rint(65 + 29*np.arcsinh(flux/.65)), 0, 255).astype('uint8')
    assert np.array_equal(image, Image.open(images / (band + '.png'))), band
    print(band, 'verified')
grid = np.mgrid[0:2000:4, 0:2000:4][::-1].reshape(2, -1).T
world = w.wcs_pix2world(grid + [1400, 1500], 0)
for axis in 'xy':
    f = src / f'hlsp_frontier_model_macs0416_cats_v4.1_{axis}-arcsec-deflect.fits'
    coords = WCS(fits.getheader(f)).wcs_world2pix(world, 0)
    values = map_coordinates(fits.getdata(f), coords[:, ::-1].T, order=1)
    encoded = np.rint(32768 + 500*values.reshape(500, 500)).astype('uint16')
    assert np.array_equal(encoded, Image.open(images / (axis + '.png')))
    print(axis, 'verified')
