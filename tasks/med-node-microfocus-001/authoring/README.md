# Satellite deposits in sentinel nodes

## Data and geometry

The source is the [CAMELYON16 public release](https://camelyon-dataset.s3.amazonaws.com/CAMELYON16/README.md) from Radboud University Medical Center and University Medical Center Utrecht. The TIFF slides and ASAP contour XMLs are in the images/ and annotations/ prefixes of s3://camelyon-dataset/CAMELYON16/. See NOTICE for CC0. None of the six slides is on the published list of incompletely annotated slides. These are benchmark annotations. No new diagnosis or independent pathologist review is claimed.

We chose fields with multiple separate small deposits and excluded larger lesions that cross the image edge. The images are fixed before the full-field trial. A pilot with only one deposit per field on a different set of crops scored 6/6, including a different area of test_116. No pilot crop appears in this task.

| Field | Slide | Level-zero upper left (x,y) | Enclosed Tumor indices |
|---|---|---|---|
| F1 | test_046 | 53500,25000 | 2,3 |
| F2 | test_008 | 25400,44300 | 1,2 |
| F3 | test_090 | 58200,118784 | 11,12,13 |
| F4 | test_068 | 41100,158100 | 37,44 |
| F5 | test_116 | 49100,20960 | 1,2 |
| F6 | test_016 | 46600,65110 | 29,31 |

Indices count Tumor entries only, starting at zero within each XML. The image formation script reproduces the 2048-square fields from a 4096-square source footprint. Pillow uses area-centred pixel coordinates, giving (source − origin)/2 − 0.25 for a native pixel-centre coordinate. Annotations are stored to 0.001 output pixel. The verifier tests the even-odd polygon interior and Euclidean distance to every boundary segment in integer thousandths of a pixel. The 16 px allowance exceeds sampling and coordinate precision and is small relative to inter-focus gaps. All target polygons are disjoint even with this allowance. The clipped lesions in F3, F4 and F6 are not targets. No exclusion polygon touches a field. All enclosed targets are included.

## Image evidence and limitations

The overview in multiproof.jpg follows F1 to F6 from left to right. Yellow marks show the enclosed regions. Below each field are unmarked details in polygon order. Cohesive epithelial clusters, cell size, cytoplasm and atypical nuclear arrangement distinguish deposits from lymphocytes and vascular profiles. Some are small cords in the capsule and some sit in fat near a larger mass. Use the entire field to separate an isolated group from a continuation of a clipped mass. See local-reading.md for the observations and the uncertainty, especially Q13. The task grades agreement with the supplied expert contours. Exhaustive identification by eye may vary.

## Two full-field attempts and one localization control

All three used GPT-6.3 Astra High with local code execution and web_search = 0. External access was prohibited by instruction, without an OS network sandbox. Each used a fresh context with only its own prompt and images. No scores or hints were returned to either solver.

- Full fields, first attempt. The valid submission in answer.json scored 0. Eight points were inside their target polygons. Five missed in F2, F4 and F6. See method.md and details.json for evidence and distances to polygons in px, in polygon order, after best one-to-one assignment. This is a visual search and discrimination error. The agent reported uncertainty about distinguishing small groups from vessels and nearby edge masses.
- Full fields, fresh repeat. The valid answer in repeat/ scored 0 with 9/13 hits. It recovered one more deposit in F4. Both attempts missed one target in F2, one in F4 and two in F6. All hits were inside a polygon and all misses were over 350 pixels away. The outcome does not depend on fine adjustments to the boundary allowance.
- Location-cued control, one independent attempt. Each 144-square positive detail was centred on an interior point. Three controls came from the same field, outside all tumor annotations, with similar RGB histograms. We used a 40-pixel grid, six bins per channel, nearest square-root histogram distances, and at least 150 px between centres. Within each quartet the images were shuffled. All 13 positive details were identified correctly. Run check_local.py with a scratch output path to recreate the panels. This establishes local discriminability in these four-way comparisons. It cannot establish exhaustive full-field uniqueness by itself.

## Reproduction

Run reproduce.py with a local CAMELYON16 root and scratch output directory. The six reconstructed JPEG files matched the benchmark inputs byte for byte. The script checks the enclosed polygons against the public XML. The oracle supplies an interior point per polygon. The agent receives only the six JPEG images and task description.

## Controls

There is no metadata sidecar in the workspace. Two no-image controls submit distinct points on the field diagonal or a tight row around the image centre. Both score 0. The output examples contain no coordinates. Even in F1 alone, expanding each contour's bounding box by 16 px on all sides bounds the probability of two independent uniform points hitting both in either order below 0.01%. The closest within-field bounding boxes are 83.7 pixels apart. The exact distance implementation was compared with 9,750 OpenCV point-in-polygon distance probes. See regression.py for permutation, duplicate and inclusive boundary checks.
