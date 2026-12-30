# Localize small pulmonary nodules at vessels and pleural interfaces in four CT volumes

Each triplet in views.jpg shows the axial, coronal and sagittal planes through one reference, centered on its nearest voxel in the supplied JPEGs. The numbering follows tests/gt.json. Each view spans about 61 mm. Inspect a candidate on both sides of the indicated slice. A2 is a posterior pleural bump at z=76, B2 a broad-based projection beside a rib at z=26. C2 is the faint focus just inside the irregular posterior interface at z=41, close to a brighter vessel. The two unsuccessful searches both picked [143,254,55] instead. Across the two searches every target except C2 was recovered at least once.

The separate rulers.json control had only the same image sheets and prompt plus all pairwise center distances in each volume, sorted and rounded to whole millimeters. This let the solver check coherent sets of candidates and recover C2 within 2.1 mm. An additional coarse spatial-bin pilot recovered 13/14, missing B2, and a control with local oblique projection images recovered 14/14. These help check visibility, but the annotation consensus cannot be inferred with certainty from shape alone.

## Reconstruction

Use [LUNA16](https://luna16.grand-challenge.org/Data/), also mirrored at [avc0706/luna16](https://www.kaggle.com/datasets/avc0706/luna16). Place annotations.csv and the four uncompressed UID.mhd and UID.raw pairs listed in sources.json together in a directory. Keep the source CSV row order. The center-aligned resampling uses linear interpolation at 1 by 1 by 2.5 mm and preserves the native axis directions. Coordinates in tests/gt.json retain five decimals of voxel precision. JPEG encoding uses the Pillow grayscale defaults with quality 94 and optimization enabled.

Run `python3 authoring/reproduce.py /path/to/inputs` from the task directory. Tested with NumPy 2.5.4, SciPy 1.18.1, Pillow 13.0.0. The script checks the source positions and compares the reconstructed images with every released pixel.

## Independent trials

GPT-6.3 Astra High in independent Codex sessions with Python enabled. Only instructions, assets and local tools were permitted. Web search was disabled by instruction (web_search = 0), without system-level network isolation. IDs were shuffled for release and saved answers remapped before rescoring. Two runs each localized 12/14 lesions and completed 2/4 volumes (reward 0). A/B/C/D hits were 3/4, 4/4, 2/3, 3/3 and 4/4, 3/4, 2/3, 3/3. Both substituted a distant opacity for C2. A separate control given sorted pairwise center distances found 14/14. That extra information is absent from the benchmark. Reader agreement is an empirical reference, and other incidental opacities can look plausible.

Distances in millimeters, by reference order after maximizing the number of valid one-to-one matches. A large residual on an unmatched pair records a substitution. Rounding is for display only. The columns correspond to the saved JSON answers.

| ID | lung | lung2 | rulers |
|---|---|---|---|
| A | 0.87, 81.02, 0.73, 0.23 | 0.87, 0.63, 0.97, 0.23 | 0.87, 0.63, 0.73, 0.23 |
| B | 1.37, 0.73, 1.04, 0.70 | 1.37, 48.81, 1.29, 0.75 | 1.24, 0.49, 1.03, 0.70 |
| C | 0.39, 124.55, 0.89 | 0.39, 124.55, 0.89 | 0.39, 2.09, 0.89 |
| D | 1.22, 1.70, 0.28 | 0.91, 1.70, 0.28 | 1.27, 1.70, 0.28 |

## Leakage controls

Neither the prompt nor file headers supply the target positions. An empty workspace and invalid answers score zero. Even one uniformly guessed point has less than a one percent chance of matching any target in its group. Only environment/assets is copied into the solver workspace.
