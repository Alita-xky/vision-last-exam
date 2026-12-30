# Locate faint gravitational counterimages in seven Hubble bands

Each triplet in views.jpg shows the anchor and the two counterparts in sources.json order. Cyan ticks bracket the reference. For display, invert the supplied intensity mapping, subtract Gaussian smooths at sigma 1 and 11 pixels, and combine the infrared, visible and blue groups. The model is approximate and has some overlapping historical constraints with the source catalog. It does not assign identities in the verifier.

For T03, compare the lower end of the bright short doublet and the nearby string of smaller knots. The lower isolated pair 20.3a and 20.3c belongs to the same galaxy but is a different feature from 20.1. For T05, a fit at [1013,1436] reduces the triplet's source-plane RMS residual to about 0.64 pixels compared with 9.33 at the catalog positions, but the optical color and the F435W suppression of the real image at [1082,1462] agree better with 11a. T12 has several nearby peaks. The first trial picked [919,323], the second hedged between two candidates at [914,306], 8.25 pixels from 28a.

For a local visibility check, average the decoded F606W and F814W images, smooth at sigma 1.6, and subtract a 15 by 15 median filter of that result. Within 5.5 pixels of each rounded target the brightest peak is at most one pixel away on either axis. This is a check at known positions, not a blind search. The tolerance accommodates elongated knots and foreground blending. Earlier trials on a different, brighter selection recovered all 24 positions twice with and twice without specified distance factors.

## Reconstruction

Use the [Frontier Fields archive](https://archive.stsci.edu/missions/hlsp/frontier/macs0416/). Place the seven v1.0 cluster mosaics from images/hst/v1.0/ and the two axis deflection maps from models/cats/v4.1/ in one directory. The precise filenames appear in reproduce.py. Download [Table A.1 as TSV](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/A+A/674/A79) as tablea1.tsv in that directory. Row order in the images follows increasing FITS array index. The image crop starts at zero-based column 1400 and row 1500. Anchors retain two decimal places and scored coordinates four. For the range check use a flat cosmology with H0=70, Om0=0.3, lens redshift 0.396 and each spectroscopic redshift in sources.json. The ratios D_ls/D_s range from 0.755 to 0.785.

Run `python3 authoring/reproduce.py /path/to/inputs` from the task directory. Tested with NumPy 2.5.4, SciPy 1.18.1, Pillow 13.0.0 and Astropy 8.0.3. The script checks the source positions and compares the reconstructed images with every released pixel.

## Independent trials

GPT-6.3 Astra High in independent Codex sessions with Python enabled. Only instructions, assets and local tools were permitted. Web search was disabled by instruction (web_search = 0), without system-level network isolation. IDs were shuffled for release and saved answers remapped before rescoring. Run 1 matched 22/24 positions, 10/12 complete targets (reward 0). T05 and T12 each lost one counterpart to another light source, 73.79 and 25.95 pixels away. Run 2 matched 24/24, 12/12 targets (reward 1), using midpoint estimates for T02 and T12. Both results are reported because the main difficulty is disambiguating structure in an imperfect physical model.

Distances in pixels, by reference order after maximizing the number of valid one-to-one matches. A large residual on an unmatched pair records a substitution. Rounding is for display only. The columns correspond to the saved JSON answers.

| ID | deep | deep2 |
|---|---|---|
| T01 | 0.66, 0.40 | 0.66, 0.40 |
| T02 | 0.43, 0.53 | 0.43, 7.47 |
| T03 | 0.59, 0.68 | 1.46, 0.68 |
| T04 | 0.44, 0.38 | 0.44, 0.38 |
| T05 | 0.29, 73.79 | 0.29, 0.44 |
| T06 | 0.06, 0.29 | 0.06, 0.29 |
| T07 | 0.50, 0.07 | 1.44, 0.07 |
| T08 | 0.27, 0.29 | 0.27, 0.29 |
| T09 | 0.35, 0.52 | 0.35, 0.52 |
| T10 | 0.44, 2.35 | 0.44, 0.89 |
| T11 | 0.53, 0.60 | 0.53, 0.60 |
| T12 | 25.95, 0.65 | 8.25, 0.65 |

## Leakage controls

Neither the prompt nor file headers supply the target positions. An empty workspace and invalid answers score zero. Even one uniformly guessed point has less than a one percent chance of matching any target in its group. Only environment/assets is copied into the solver workspace.
