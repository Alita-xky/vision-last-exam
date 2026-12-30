"""Run with the folder containing annotations.csv and the four MHD/RAW pairs."""
import csv
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import affine_transform

here = Path(__file__).resolve().parent
root = here.parent
src = Path(sys.argv[1])
cases = json.loads((here / 'sources.json').read_text())
gt = json.loads((root / 'tests/gt.json').read_text())
rows = list(csv.DictReader((src / 'annotations.csv').open()))
step = np.array([1, 1, 2.5])
size = np.array([384, 384, 120])
for k, case in cases.items():
    uid = case['id']
    fields = dict(line.split(' = ') for line in (src / (uid + '.mhd')).read_text().splitlines()
                  if ' = ' in line)
    shape = np.fromstring(fields['DimSize'], sep=' ', dtype=int)
    spacing = np.fromstring(fields['ElementSpacing'], sep=' ')
    origin = np.fromstring(fields['Offset'], sep=' ')
    assert np.array_equal(np.fromstring(fields['TransformMatrix'], sep=' '), np.eye(3).ravel())
    assert fields['ElementType'] == 'MET_SHORT' and fields['BinaryDataByteOrderMSB'] == 'False'
    offset = ((shape - 1) * spacing - (size - 1) * step) / 2
    points = [r for r in rows if r['seriesuid'] == uid]
    xyz = np.array([[float(r['coord' + axis]) for axis in 'XYZ'] for r in points])
    centers = (xyz - origin - offset) / step
    assert np.allclose(centers, gt[k], atol=0.0000051, rtol=0)
    assert [float(r['diameter_mm']) for r in points] == case['diameters']
    raw = np.memmap(src / (uid + '.raw'), dtype='<i2', mode='r', shape=tuple(shape[::-1]))
    ct = affine_transform(raw, np.diag((step / spacing)[::-1]), (offset / spacing)[::-1],
                          output_shape=tuple(size[::-1]), order=1, cval=-1024)
    pixels = np.clip(np.rint((ct.astype(float) + 1100) / 6), 0, 255).astype('uint8')
    for j in range(6):
        block = pixels[j*20:(j+1)*20].reshape(4, 5, 384, 384)
        sheet = block.transpose(0, 2, 1, 3).reshape(1536, 1920)
        buf = io.BytesIO()
        Image.fromarray(sheet).save(buf, format='JPEG', quality=94, optimize=True)
        file = root / 'environment/assets/images' / f'{k}{j}.jpg'
        assert np.array_equal(Image.open(io.BytesIO(buf.getvalue())), Image.open(file)), file
    print(k, 'verified', len(points), 'centers and six sheets')
