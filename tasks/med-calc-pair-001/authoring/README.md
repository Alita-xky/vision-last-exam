# Partial correspondence of calcifications

## Source and selection

Use version 1 of [Awsaf's JPEG rendition](https://www.kaggle.com/datasets/awsaf49/cbis-ddsm-breast-cancer-image-dataset/versions/1) of [CBIS-DDSM](https://doi.org/10.7937/K9/TCIA.2016.7O02S9CY). See NOTICE for attribution and the CC BY 3.0 and CC BY-SA 3.0 terms. The 26 deidentified cases are from the calcification training table. We considered breasts with exactly one record per projection, abnormality ID 1, CLUSTERED distribution, consistent type and pathology and a full-sized mask per image. We inspected region details for visible deposits and selected distinct groups with different spacing, shape and tissue backgrounds. No diagnosis or individual patient attribute is inferred.

Fourteen cases supply both projections. Six different cases supply only CC and another six only MLO. Their omitted views remain outside the task. Two independent shuffles, separate crop offsets and a uniform grayscale JPEG export remove ordering and source filenames. Crops preserve the native spatial scale and include the entire annotated group. There are no artificial lesions. All singletons are positive cases for clustered calcifications, so deciding whether a crop contains calcifications cannot identify the matched set.

## Audit

Place the two CSVs and 80 JPEGs (40 full views and 40 masks) in their original csv/ and jpeg/ paths under a source directory. The required JPEG paths, SHA-256 digests and zero-based crop origins are in manifest.json. From the task root run the following with Python 3.14 and Pillow 13.0.0, using a new output directory. JPEG byte equality also depends on the encoder build.

    python3 authoring/reproduce.py SOURCE NEW_OUTPUT
    python3 authoring/check.py

The script checks the table and image hashes, study labels, series UIDs and view-specific ROI dimensions. For each mask it takes the extrema of pixels above 127 to exclude JPEG ringing around binary boundaries. Subtract the crop origin and convert the right and lower limits to inclusive coordinates. Pair by the intersection of the two tables keyed by case, laterality and abnormality, with concordant descriptors. Compare all regenerated crops byte for byte and the derived labels with tests/gt.json. No matching score or model output is used as ground truth. The oracle writes a fixed reference answer at rectangle centers.

## Reading the images

Examine the full-resolution images and local contrast residuals, e.g. subtract Gaussian smooths with standard deviations 1.35 and 5.5 pixels. Inspect compact groups at several scales. Compare a whole constellation across projections, allowing changes in angle, overlap and separation. Recheck ambiguous candidates on the original tissue. A single bright spot is rarely sufficient. In the table below every cue refers to the released pixels. The rectangles permit a point in any part of a group without requiring that an observer reproduce a radiologist's contour.

| CC | MLO | Corresponding detail |
| --- | --- | --- |
| C01 | M13 | Small round points in two loose columns. The lower points spread into a row in M13. |
| C03 | M09 | Fine marks to the left of a much stronger pair on the right. The pair is oblique in CC and closer to vertical in MLO. |
| C04 | M12 | Short vertical bright mark with a smaller point above. Two weaker spots trail below and left. |
| C06 | M04 | A faint loose left group and a much brighter right doublet separated by about 190 pixels horizontally. |
| C07 | M10 | Two irregular lobes with a branching right component. Their prominent peaks are about 32 and 34 pixels apart horizontally. |
| C08 | M05 | Faint compact cloud with a dominant point and a conspicuous isolated satellite roughly 130 pixels to its right. |
| C10 | M20 | Several irregular deposits, with two large ends and a broken chain of smaller marks between them. The chain changes slope. |
| C11 | M17 | Crowded upper cloud of fine dots, looser lower group and a far right satellite. |
| C14 | M14 | Elongated left marks and a distinct small knot farther down and right. |
| C15 | M18 | Tall column of discrete deposits with a bright oval offset to the right. |
| C17 | M06 | A short bent chain with a small branch. On M06 look just inside the skin line, away from the film edge. |
| C18 | M08 | Loose chain with a tighter subgroup of three and a weaker point farther right. |
| C19 | M07 | Compact group of fine irregular deposits, with a small outlying point above left. The diagonal vessel in C19 is separate. |
| C20 | M15 | Two dominant rounded spots with the brighter one lower and to the left. Separation contracts in MLO. |

For contrast, C05 contains a large round opacity and M03 combines a wide scattering of isolated points with a larger lower crescent. Neither is paired. The chance of a uniform random partial pairing before localization is 1 / (binom(20,14)^2 × 14!). This is a benchmark of correspondence and localization only. It does not assess malignancy or clinical readiness.

## Blind trials and limitations

Two fresh GPT-6.3 Astra High sessions received only instruction.md and the JPEGs as benchmark inputs, with local Python image tools allowed. No web search or network retrieval was used. Isolation was by session instructions, without an OS network block. Each run was asked to aim for ten minutes. These are exploratory self-tests, not measurements at the full Harbor timeout. Both inspected enhanced images and acquisition texture. Run python3 authoring/coverage.py to score the preserved outputs.

| Run | Associations | Reference points hit | Correct pairs with both hits | Reward |
| --- | --- | --- | --- | --- |
| A | 13/14 | 26/28 | 12/14 | 0 |
| B | 13/14 | 26/28 | 13/14 | 0 |

A chose M03 instead of M12 for C04 and marked a different site in M07. B matched two singletons, C16 and M01, omitting C17 and M06. Every reference pair with both points was recovered in at least one full-image run. This coverage is a diagnostic, not a combined submission. An earlier fully paired ten-case pilot scored 1. All ten cases were retained in the expanded task, with fresh crops and labels, four further matched cases and twelve unpaired views.

Two independent secondary controls used 400-pixel details centered on the annotations. One shuffled all 40 details and the other gave nine alternative MLO details per shared CC query with high-pass views. Each recovered 12/14 associations and struggled on C17 and C19. Tight crops lose important context. In the full views C17 and M06 are near the breast outline. Compare the bent chain and adjacent tissue, especially against M16. For C19 look for a wider group than the very tight bright knot in M19. In M07 the reference is in the central tissue, not the upper-right bright area.

As a cross-check, texture.py compares radial spectra on tissue tiles. The distances from C17 to M06 and M16 are 0.187 and 1.842 respectively. From C19 to M07 and M19 they are 0.202 and 0.364. This secondary cue includes acquisition characteristics and is insufficient alone. Even given the shared CC views, independent nearest-neighbor retrieval gets only 5/14 and supplies no locations. These diagnostics were run after selection and do not define the key. The source records resolve identity. The trials support visual recoverability but do not prove that local morphology alone always determines identity.
