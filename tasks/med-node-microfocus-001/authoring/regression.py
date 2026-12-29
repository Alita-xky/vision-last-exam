"""Local annotation geometry tests. Run in a checkout with NumPy and OpenCV."""
import json
from itertools import permutations
from pathlib import Path
import sys

import cv2
import numpy as np

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root/'tests'))
from evaluate import inside_or_near, match

data = json.loads((root/'tests/gt.json').read_text())
rng = np.random.default_rng(2792)
for key, row in data.items():
    points = []
    for region in row['regions']:
        vertices = np.float32(region['polygon'])
        mask = np.zeros((2048,2048), np.uint8)
        cv2.fillPoly(mask,[np.rint(vertices).astype('int32')],1)
        distances = cv2.distanceTransform(mask,cv2.DIST_L2,5)
        y, x = np.unravel_index(distances.argmax(),distances.shape)
        points.append([int(x), int(y)])
        for x, y in rng.integers(0,2048,(750,2)).tolist():
            ref = cv2.pointPolygonTest(vertices,(x,y),True)
            assert (ref >= -16) == inside_or_near((x,y),region['polygon'])
    for order in permutations(points):
        assert match(list(order),row['regions'])
    assert not match([points[0]]*len(points),row['regions'])
    print(key,points)

square = [[0,0],[100,0],[100,100],[0,100]]
assert inside_or_near((116,10),square)
assert not inside_or_near((117,10),square)
