import sys
import numpy as np, cv2, glob, json, os
from scipy import ndimage as ndi
G = os.path.join(os.path.dirname(__file__), '..'); W = sys.argv[1] if len(sys.argv) > 1 else 'media'  # folder with the PNG stacks
gt = json.load(open(f'{G}/ground_truth.json'))
def dist_ok(pid, p, tol=5.0):
    m = np.load(f'{G}/gt_mask_{pid}.npy'); d = ndi.distance_transform_edt(~m)
    s, r, c = [int(round(x)) for x in p]
    return float(d[s, r, c])
for pid in ['P1', 'P2', 'P3', 'P4']:
    F = np.stack([cv2.imread(f, 0) for f in sorted(glob.glob(f'{W}/{pid}/flair/*.png'))], 0).astype(np.float32)
    head = ndi.binary_fill_holes(F > 30)
    brain = ndi.binary_erosion(head, iterations=12)
    sm = ndi.gaussian_filter(F, 1.5); bg = ndi.median_filter(F, size=11)
    score = np.where(brain, sm - bg, -1e9)
    # top 10 separated maxima
    mx = (score == ndi.maximum_filter(score, size=9)) & brain
    pts = np.argwhere(mx); vals = score[mx]; o = np.argsort(-vals)[:10]
    ds = [dist_ok(pid, pts[i]) for i in o]
    # L-R asymmetry
    mir = sm[:, :, ::-1]; asym = np.where(brain & brain[:, :, ::-1], sm - mir, -1e9)
    a = np.unravel_index(np.argmax(ndi.gaussian_filter(np.maximum(asym, -50), 2)), asym.shape)
    print(pid, 'top10 dists(mm):', [round(x, 1) for x in ds], 'asym-max dist:', round(dist_ok(pid, a), 1))
