# Provenance: med-fcd-mri-localize-001

## Source
- **Dataset:** OpenNeuro ds004199 v1.0.6, "An open presurgery MRI dataset of people with epilepsy and focal cortical dysplasia type II" (Schuch et al., *Sci Data* 10, 475, 2023). License: CC0.
- **Subjects:** sub-00100 → P1, sub-00066 → P2, sub-00107 → P3, sub-00062 → P4. In `participants.tsv` all four have `mri_diagnosis = none`, which means the clinical radiology report described no abnormalities (MRI-negative). The paper reports that 5 of the 85 FCD cases are MRI-negative.
- **Files used per subject:** `*_FLAIR.nii.gz`, `*_FLAIR_roi.nii.gz` (the lesion mask) and `*_T1w.nii.gz`. The images were already defaced by the dataset.

## Lesion masks (reference)
From the paper, Methods, "Region of interest":
- The ground-truth lesion masks were labelled manually on the 3D FLAIR by two board-certified neurologists. One rater created each mask and the other reviewed it.
- Where they disagreed on extent, they used all available information (MAP, SPECT, PET, invasive EEG, postoperative MRI) until both agreed. This made masks possible even for MRI-negative cases.
- The FCD type II diagnosis is histopathological.

The masks were converted to voxel lists in `tests/gt.json` by script, unchanged. No model produced or edited any label.

## Conversion (`authoring/build_fcd.py`)
- The T1 is resampled onto the FLAIR grid via the scanner affine (trilinear).
- Crop: the same rule for every subject, and independent of the lesion. It keeps the top 140 axial slices from the vertex plus the head bounding box with a 3-voxel margin. The script asserts that the crop never cuts the lesion.
- Each volume is rescaled linearly to 0–255 (0 to the 99.8th percentile) and saved as 8-bit axial PNG slices with no metadata.
- Orientation: rows run anterior → posterior, and columns run patient left → right.
- **T1 registration** (`authoring/fcd_register_t1.py`): the scanner affines alone left P2's T1 misaligned, because its T1 and FLAIR come from separate sessions on the same day. So every T1 is rigidly registered to its FLAIR by maximizing normalized mutual information: a coarse translation search, then Powell over 6 parameters on 2 mm volumes. The transform is applied once to the original T1. Corrections (`t1_registration.json`): P2 8.4° and about 20 mm; P3 about 2° and 3 mm; P1 and P4 under 1° and 0.5 mm. FLAIR and the lesion masks are untouched.

The recorded hemisphere matches the lesion side of each mask. P1 and P2 have left-sided lesions (centroid columns 52 and 40 of 160). P3 and P4 have right-sided lesions (columns 107 and 87).

## Human difficulty
Walger et al., "A public benchmark for human performance in the detection of focal cortical dysplasia", *Epilepsia Open* 10(3):778–786 (2025), tested readers on this open cohort. Each reader gave a single coordinate per case.
- Average detection rate: experts 68%, non-experts 45%, laypersons 27%.
- On the benchmark test set, experts reached 49%. The hardest subjects were found by at most 3 of 28 readers.

## Baselines
- **Text only:** Claude Opus 5.6, given the prompt and the volume shapes but no images, placed all four points 31–55 mm from the lesions (reward 0). Its answer is in `baselines/text_only_opus-5.6_answer.json`.
- **Naive FLAIR:** `naive_baseline.py` takes the top-10 FLAIR hyperintensity maxima and adds a left–right asymmetry check. It puts no point within 5 mm in any examination.
- **Random:** a 5 mm ball around each lesion is far below 1% of the head volume, and all four points must be correct.
