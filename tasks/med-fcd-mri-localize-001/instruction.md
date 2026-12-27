# Find the cortical dysplasia in four brain MRI examinations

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
