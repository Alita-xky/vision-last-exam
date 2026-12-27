# Step 1: build the FLAIR/T1 PNG stacks and lesion masks from OpenNeuro ds004199 (run fcd_register_t1.py afterwards).
# Expects the downloaded files in ../dl_fcd relative to this script; writes PNG stacks to argv[1] and masks next to dl_fcd.
import glob, json, os, sys, numpy as np, cv2
from scipy.ndimage import map_coordinates, distance_transform_edt, binary_fill_holes, label
sys.path.insert(0, os.path.dirname(__file__)); import nii
DL = os.path.join(os.path.dirname(__file__), '..', 'dl_fcd')
GT = os.path.join(os.path.dirname(__file__), '..')
WS = sys.argv[1] if len(sys.argv) > 1 else 'media'
ORDER = [('00100', 'P1'), ('00066', 'P2'), ('00107', 'P3'), ('00062', 'P4')]  # shuffled, not by id
def to8(v, lo, hi): return np.clip((v - lo) / (hi - lo) * 255.0, 0, 255).round().astype(np.uint8)
gt = {}
os.makedirs(WS, exist_ok=True)
tot = 0
for sid, pid in ORDER:
    fl = glob.glob(f'{DL}/sub-{sid}_*FLAIR.nii.gz'); fl = [f for f in fl if 'roi' not in f][0]
    t1 = glob.glob(f'{DL}/sub-{sid}_*T1w.nii.gz')[0]
    F, hf = nii.load(fl); R, _ = nii.load(fl.replace('FLAIR.nii.gz', 'FLAIR_roi.nii.gz')); T, ht = nii.load(t1)
    # resample T1 onto FLAIR grid through scanner coordinates
    A_f = np.vstack([hf['srow'], [0, 0, 0, 1]]); A_t = np.vstack([ht['srow'], [0, 0, 0, 1]])
    ii, jj, kk = np.meshgrid(*[np.arange(n) for n in F.shape], indexing='ij')
    w = A_f @ np.vstack([ii.ravel(), jj.ravel(), kk.ravel(), np.ones(ii.size)])
    pts = np.linalg.inv(A_t) @ w
    T2 = map_coordinates(T.astype(np.float32), pts[:3], order=1, cval=0).reshape(F.shape)
    # head mask from FLAIR -> uniform crop rule (independent of lesion)
    thr = 0.15 * np.percentile(F, 99)
    head = F > thr
    lab, n = label(head); sizes = np.bincount(lab.ravel()); sizes[0] = 0; head = lab == sizes.argmax()
    ks = np.where(head.any(axis=(0, 1)))[0]; top = ks.max()
    k0 = max(0, top - 139); k1 = top + 1
    sub = head[:, :, k0:k1]
    is_ = np.where(sub.any(axis=(1, 2)))[0]; js = np.where(sub.any(axis=(0, 2)))[0]
    i0, i1 = max(0, is_.min() - 3), min(F.shape[0], is_.max() + 4)
    j0, j1 = max(0, js.min() - 3), min(F.shape[1], js.max() + 4)
    Fc = F[i0:i1, j0:j1, k0:k1]; Tc = T2[i0:i1, j0:j1, k0:k1]; Rc = R[i0:i1, j0:j1, k0:k1] > 0
    assert Rc.sum() == (R > 0).sum(), (sid, 'lesion cut by crop')
    flo, fhi = 0, np.percentile(Fc, 99.8); tlo, thi = 0, np.percentile(Tc, 99.8)
    for mod, V, lo, hi in [('flair', Fc, flo, fhi), ('t1', Tc, tlo, thi)]:
        d = f'{WS}/{pid}/{mod}'; os.makedirs(d, exist_ok=True)
        for s in range(V.shape[2]):
            img = to8(V[:, :, s], lo, hi).T[::-1, :]   # rows: anterior->posterior, cols: patient left->right
            p = f'{d}/{s:03d}.png'; cv2.imwrite(p, img, [cv2.IMWRITE_PNG_COMPRESSION, 9]); tot += os.path.getsize(p)
    # ground truth in (slice, row, col) convention
    Rimg = np.stack([Rc[:, :, s].T[::-1, :] for s in range(Rc.shape[2])], 0)  # (slice,row,col)
    np.save(f'{GT}/gt_mask_{pid}.npy', Rimg)
    idx = np.argwhere(Rimg); c = idx.mean(0)
    gt[pid] = dict(source=f'sub-{sid}', n_slices=int(Rimg.shape[0]), rows=int(Rimg.shape[1]), cols=int(Rimg.shape[2]),
                   centroid=[round(float(x), 1) for x in c], lesion_voxels=int(len(idx)),
                   crop=dict(i=[int(i0), int(i1)], j=[int(j0), int(j1)], k=[int(k0), int(k1)]))
    print(pid, sid, Fc.shape, 'lesion', len(idx), 'centroid', np.round(c, 1))
json.dump(gt, open(f'{GT}/ground_truth.json', 'w'), indent=1)
print('total MB', tot / 2**20)
