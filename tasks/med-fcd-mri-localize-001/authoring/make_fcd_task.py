#!/usr/bin/env python3
"""Package med-fcd-mri-localize-001 from the built PNG stacks and lesion masks.

usage: python3 -I make_fcd_task.py OUT_DIR MEDIA_DIR GT_DIR
  MEDIA_DIR/P{1..4}/{flair,t1}/NNN.png   (written by authoring/build_fcd.py from OpenNeuro ds004199)
  GT_DIR/gt_mask_P{1..4}.npy, GT_DIR/ground_truth.json
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np

TASK = "med-fcd-mri-localize-001"
KEYS = ["P1", "P2", "P3", "P4"]


def main():
    out = Path(sys.argv[1]) / TASK
    media, gtdir = Path(sys.argv[2]), Path(sys.argv[3])
    tools = Path(__file__).resolve().parent
    if out.exists():
        shutil.rmtree(out)
    for d in ("environment/assets", "solution", "tests", "authoring"):
        (out / d).mkdir(parents=True)
    meta = json.load(open(gtdir / "ground_truth.json"))
    exams, oracle, shapes, n_img = {}, {}, [], 0
    for k in KEYS:
        for mod in ("flair", "t1"):
            src = media / k / mod
            files = sorted(src.glob("*.png"))
            assert len(files) == 140, (k, mod, len(files))
            shutil.copytree(src, out / "environment" / "assets" / k / mod)
            n_img += len(files)
        m = np.load(gtdir / f"gt_mask_{k}.npy")
        vox = np.argwhere(m)
        c = vox.mean(0)
        best = vox[np.argmin(((vox - c) ** 2).sum(1))]
        oracle[k] = [int(x) for x in best]
        exams[k] = {"shape": [int(x) for x in m.shape], "lesion_voxel_count": int(len(vox)),
                    "lesion_voxels": [[int(a), int(b), int(cc)] for a, b, cc in vox],
                    "source_subject": meta[k]["source"]}
        shapes.append(f"{m.shape[2]}x{m.shape[1]}")
    gt = {"task_id": TASK, "tolerance_mm": 5.0, "index_order": "[slice, row, col]",
          "source": "OpenNeuro ds004199 v1.0.6 (CC0), lesion ROIs *_FLAIR_roi.nii.gz", "exams": exams}
    (out / "tests" / "gt.json").write_text(json.dumps(gt, separators=(",", ":")) + "\n", encoding="utf-8")

    (out / "instruction.md").write_text("""# Find the cortical dysplasia in four brain MRI examinations

The folders `/workspace/P1`, `/workspace/P2`, `/workspace/P3` and `/workspace/P4` each hold one brain MRI examination of a different person with drug-resistant focal epilepsy. Each examination contains exactly one focal cortical dysplasia (FCD): a single contiguous region of malformed cortex, later removed by surgery and confirmed by histopathology. Find it in every examination.

## Data

Each examination has two co-registered 3D volumes, stored as stacks of axial 8-bit PNG slices:

- `/workspace/Pn/flair/000.png` ... `/workspace/Pn/flair/139.png`: 3D FLAIR
- `/workspace/Pn/t1/000.png` ... `/workspace/Pn/t1/139.png`: 3D T1-weighted, resampled onto the same grid as the FLAIR

Voxels are 1 mm in every direction. The slice index increases toward the top of the head (`000` is the lowest slice). Inside a slice, row 0 is at the front of the head and the row index increases toward the back; column 0 is at the patient's left and the column index increases toward the patient's right. Within each volume, intensities were rescaled linearly to 0-255. All slices of one examination have the same size.

## Answer

For each examination, give one voxel that lies inside the dysplasia, as `[slice, row, col]` with 0-based integer indices in that examination's grid.

Write a JSON object to `/workspace/answer.json` with exactly these four keys:

```json
{
  "P1": [<slice>, <row>, <col>],
  "P2": [<slice>, <row>, <col>],
  "P3": [<slice>, <row>, <col>],
  "P4": [<slice>, <row>, <col>]
}
```

## Scoring

A point is correct if its Euclidean distance to the nearest voxel of the reference lesion mask is at most 5 mm (5 voxels). The score is 1 only if all four points are correct, and 0 otherwise. Each value must be a list of three integers inside the volume bounds; missing, extra or duplicate keys score 0.
""", encoding="utf-8")

    (out / "task.toml").write_text(f'''schema_version = "1.4"

artifacts = [
    {{ source = "/workspace/answer.json", destination = "answer.json" }},
]

[task]
name = "vle/{TASK}"
version = "0.1.0"
description = "Localize a histopathology-confirmed focal cortical dysplasia in each of four MRI-negative presurgical brain MRI examinations (3D FLAIR + T1)"
keywords = ["vle", "superhuman-vision", "neuroradiology", "epilepsy", "focal-cortical-dysplasia", "mri", "lesion-localization"]

[metadata]
benchmark = "Vision's Last Exam (VLE)"
domain = "D02 Clinical Medicine"
capability = "I. Micro-Perception"
modality = "multi_image"
source_platform = "OpenNeuro"
source_id = "ds004199 v1.0.6 (sub-00100, sub-00066, sub-00107, sub-00062)"
source_license = "CC0-1.0"
face_policy = "strict_zero_face"
audio_removed = true
image_count = {n_img}
image_resolution = "{', '.join(shapes)} (P1-P4 axial slices, 140 per volume)"
reward_rule = "binary pass/fail {{0, 1}}: 1 iff every examination's point lies within 5 mm of the reference lesion mask"

[agent]
timeout_sec = 5400

[environment]
build_timeout_sec = 600
cpus = 4
memory_mb = 8192
storage_mb = 10240
workdir = "/workspace"
network_mode = "public"

[verifier]
timeout_sec = 120
environment_mode = "shared"
user = "root"
''', encoding="utf-8")

    (out / "environment" / "Dockerfile").write_text(
        "FROM python:3.11-slim\n\n"
        "RUN pip install --no-cache-dir numpy pillow opencv-python-headless scipy\n\n"
        "WORKDIR /workspace\n"
        + "".join(f"COPY assets/{k}/ /workspace/{k}/\n" for k in KEYS)
        + '\nCMD ["sleep", "infinity"]\n', encoding="utf-8")

    (out / "solution" / "solve.sh").write_text(
        "#!/usr/bin/env bash\n# Oracle: for each exam, the lesion-mask voxel nearest the mask centroid.\nset -euo pipefail\n"
        'workspace="${VLE_WORKSPACE_DIR:-/workspace}"\nmkdir -p "$workspace"\n'
        f"cat > \"$workspace/answer.json\" <<'EOF'\n{json.dumps(oracle)}\nEOF\n", encoding="utf-8")

    shutil.copy(tools / "fcd_evaluate.py", out / "tests" / "evaluate.py")
    test_sh = (tools / "tpl_test.sh").read_text(encoding="utf-8").replace("phys-schlieren-tone-001", TASK)
    (out / "tests" / "test.sh").write_text(test_sh, encoding="utf-8")
    for p in (out / "solution" / "solve.sh", out / "tests" / "test.sh"):
        p.chmod(0o755)

    (out / "NOTICE").write_text(
        "MRI data and lesion masks: F. Schuch, L. Walger, M. Schmitz, B. David, T. Bauer, et al.,\n"
        "'An open presurgery MRI dataset of people with epilepsy and focal cortical dysplasia type II',\n"
        "Scientific Data 10, 475 (2023), doi:10.1038/s41597-023-02386-7.\n"
        "Dataset: OpenNeuro ds004199 v1.0.6, doi:10.18112/openneuro.ds004199.v1.0.6, released under CC0.\n"
        "Subjects used: sub-00100, sub-00066, sub-00107, sub-00062 (images already defaced by the dataset).\n"
        "Changes: T1 resampled onto the FLAIR grid via the scanner affine; uniform head crop (top 140 axial slices);\n"
        "per-volume linear rescale to 8-bit; axial PNG slices; lesion masks converted to voxel lists.\n",
        encoding="utf-8")
    print(json.dumps({"images": n_img, "oracle": oracle, "shapes": shapes}))


if __name__ == "__main__":
    main()
