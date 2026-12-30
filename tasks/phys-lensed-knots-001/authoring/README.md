# One source, three images

The original [12-system version](https://github.com/vision-last-exam/vision-last-exam/tree/aefbe16a791ebe8d8b9722aa102087d36259bd03/tasks/phys-lensed-knots-001/authoring) produced 10/12 and 12/12 complete triplets. The pre-screen flagged the resulting 91.7% pooled accuracy. This revision retains the single case highlighted in that review (former T05, system 11). It was chosen after inspecting the earlier results because the geometric fit strongly favors a competing image. The old runs are historical context only.

## Why the two locations belong together

Search the source plane across the allowed distance factors, keeping one shared factor for all three images. Fit the two missing locations jointly with the anchor and check the light near each candidate after removing foreground emission. The earlier false match gives a smaller source-plane RMS than the catalog triplet (0.64 versus 9.33 pixels), but its F435W to F814W flux ratio separates it from all three catalog images at three aperture radii. The two recovered images have an F814W flux ratio of 2.15 against a predicted magnification ratio of 2.04, while the alternative gives 0.36 against 3.44. The 9-pixel tolerance is unchanged and the competing position is 73.79 pixels from 11c.

For a candidate triplet subtract the mean position from the three positions and the mean deflection from their deflections in pixels. Regress centered positions on centered deflections with a single scalar coefficient clipped to the permitted interval. Compare the two-component residuals in the source plane. A low residual alone can favor a different object because the mass model is approximate.

Run `python3 authoring/check_light.py` from the task directory to reproduce the following comparison from released pixels. The alternative comes from the original run A. The script holds 11a fixed and compares 11c with [1013,1436]. It uses bilinear map interpolation and measures mean flux per pixel in circular apertures, subtracting the median in a 6–9 pixel annulus. Ratios are local diagnostics affected by noise and blending. No color threshold is part of grading.

| Candidate | F435W / F814W at 2 px | 3 px | 4 px |
|---|---:|---:|---:|
| 11b, given | 0.432 | 0.322 | 0.226 |
| 11a | 0.379 | 0.489 | 0.664 |
| 11c | 0.511 | 0.514 | 0.639 |
| Alternative | 1.984 | 1.696 | 2.174 |

![Local optical and infrared comparison](views.jpg)

The ticks mark each aperture center. The top row shows F435W, the middle F814W and the bottom the mean of the four infrared bands. The display uses local median subtraction after smoothing. Measurements use the decoded, unsmoothed pixels. The competing blue source loses most of its signal in F814W. The bright neighbor of 11b makes a single aperture unreliable. The catalog establishes identity independently of this check. The lens model has some historical constraints in common with the catalog.

### A check that uses both missing images

For an unresolved emitter compare the F814W excesses at equal aperture size. The common intrinsic flux cancels in their ratio. At radius 3 the observed 11c/11a ratio is 0.900/0.418 = 2.15. The alternative/11a ratio is 0.151/0.418 = 0.36. Compare those with the relative magnifications obtained directly from the deflection maps. Use centered differences at ±4 pixels for the Jacobian J of deflection in pixel units, and take the absolute reciprocal determinant of I − fJ.

| Shared f | Predicted 11c/11a | Predicted alternative/11a |
|---|---:|---:|
| 0.75580 | 1.99 | 3.44 |
| 0.76945 | 2.04 | 3.64 |
| 0.78500 | 2.10 | 3.90 |

Thus the competing position is fainter than 11a where the model predicts a much brighter image. Using 11a as the reference avoids the anchor's strong foreground contamination and unstable magnification near a critical curve. This is a consistency check, subject to aperture losses, blending and mass-model error. It is not a precision flux constraint or a second scoring rule.

## Revised blind trials

Two fresh GPT-6.3 Astra High Codex sessions received the revised prompt and nine images with local Python tools. Web search and access to other files were prohibited by instruction (web_search = 0), without OS-level network isolation. Each run scored one triplet. Run A recovered 2/2 positions (reward 1), run B recovered 2/2 (reward 1).

| Saved answer | 11a error (px) | 11c error (px) | Hits | Reward |
|---|---:|---:|---:|---:|
| A | 0.29 | 0.44 | 2/2 | 1 |
| B | 0.29 | 0.44 | 2/2 | 1 |

Both runs independently returned the same integer coordinates. Both identified the lower-residual alternative as a different, bluer object. Run A noted its elongation. Run B also compared relative magnification and flux, motivating the reproducible cross-check above. The revised task was solved twice. These results support solvability, and they provide no evidence of a failure on the revised prompt.

Errors are shown after best one-to-one matching and rounded for display only. See trial-A.json and trial-B.json. Only environment/assets is copied into the runtime workspace. Two uniformly random positions have joint success probability below 1e-7, allowing either order.

## Comparison

[#533](https://github.com/vision-last-exam/vision-last-exam/pull/533) links supplied Sunburst Arc detections. [#534](https://github.com/vision-last-exam/vision-last-exam/pull/534) groups supplied detections in this cluster. [#565](https://github.com/vision-last-exam/vision-last-exam/pull/565) reconstructs a spiral and partial arcs in single-band MACS J1149. Here the candidate positions are absent. The inference combines a calibrated deflection field with seven-band photometry in MACS J0416.

## Reconstruction

Use the [Frontier Fields archive](https://archive.stsci.edu/missions/hlsp/frontier/macs0416/). Place the seven v1.0 cluster mosaics from images/hst/v1.0/ and the two axis deflection maps from models/cats/v4.1/ in one directory. The precise filenames appear in reproduce.py. Download [Table A.1 as TSV](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/A+A/674/A79) as tablea1.tsv in that directory. Row order in the images follows increasing FITS array index. The image crop starts at zero-based column 1400 and row 1500. Anchors retain two decimal places and scored coordinates four. For the range check use a flat cosmology with H0=70, Om0=0.3, lens redshift 0.396 and the spectroscopic redshift in sources.json. For z = 3.292 the ratio D_ls/D_s is about 0.768.

Run `python3 authoring/reproduce.py /path/to/inputs` from the task directory. Tested with NumPy 2.5.4, SciPy 1.18.1, Pillow 13.0.0 and Astropy 8.0.3. The script checks the source positions and compares the reconstructed images with every released pixel.
