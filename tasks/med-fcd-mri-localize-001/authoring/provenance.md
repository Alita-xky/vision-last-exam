# Provenance: med-fcd-mri-localize-001

## Source
- **Dataset:** OpenNeuro ds004199 v1.0.6, "An open presurgery MRI dataset of people with epilepsy and focal cortical dysplasia type II" (Schuch et al., *Sci Data* 10, 475, 2023). License: CC0.
- **Subjects:** sub-00136 → P1, sub-00066 → P2, sub-00107 → P3, sub-00062 → P4. All four were operated on, have FCD type II on histopathology, and belong to the dataset's benchmark test split. That split holds the 15 cases most predictive of reader performance and the 13 cases found by at most 3 of 28 readers; the dataset does not say which case is in which group.

  | exam | subject | clinical MRI report (`mri_diagnosis`) | histology | Engel outcome, 12 months / latest |
  | --- | --- | --- | --- | --- |
  | P1 | sub-00136 | FCD II suspected | IIb | IA / IA (2 years) |
  | P2 | sub-00066 | no abnormality | IIb | IA / IA (5 years) |
  | P3 | sub-00107 | no abnormality | IIa | IA / IIIA (4 years) |
  | P4 | sub-00062 | no abnormality | IIb | IB / IA (2 years) |
- **Replaced case.** P1 was sub-00100 until review. That lesion has only 294 voxels, shows no sign we could point to in the images, was missed by 87–111 mm in both blind runs, and the patient was not seizure-free after surgery (Engel IIIA). The replacement was chosen before the new build was blind-tested, among the cases that meet all of these conditions: benchmark test split, FCD suspected on the clinical MRI, histology, Engel IA at both time points, 1 mm 3D FLAIR, one connected lesion of at least 500 voxels, same side and lobe as the case it replaces, and a visible sign in the supplied sequences. P2, P3 and P4 are unchanged.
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
- **T1 registration** (`authoring/fcd_register_t1.py`): the scanner affines alone left P2's T1 misaligned, because its T1 and FLAIR come from separate sessions on the same day. So every T1 is rigidly registered to its FLAIR by maximizing normalized mutual information: a coarse translation search, then Powell over 6 parameters on 2 mm volumes. The transform is applied once to the original T1. Corrections (`t1_registration.json`): P2 8.4° and about 20 mm; P3 about 2° and 3 mm; P1 and P4 under 0.2° and 0.8 mm. FLAIR and the lesion masks are untouched.

The recorded hemisphere matches the lesion side of each mask. P1 and P2 have left-sided lesions (centroid columns 71 and 40 of 160). P3 and P4 have right-sided lesions (columns 107 and 87).

## Evidence that the supplied images show each lesion
**Figures.** `case_evidence.py` reads only the released PNGs and writes `case_evidence/P1.png` … `P4.png`: three planes through each lesion, FLAIR and T1, with and without the reference outline.

| exam | visible sign in the supplied images |
| --- | --- |
| P1 | FLAIR-bright, blurred cortex on the inner side of the left superior frontal gyrus, with a tail that narrows toward the ventricle (coronal and sagittal) |
| P2 | thick, FLAIR-bright left insula and operculum; the bright area extends past the cortex seen on T1 |
| P3 | blurred cortex at the bottom of a right superior frontal sulcus, with a faint tail toward the ventricle (sagittal) |
| P4 | thick, FLAIR-bright cortex around the right cingulate sulcus, clearly larger than on the left (axial and coronal) |

**Localization from the images alone.** In each blind run the solver had only the PNG stacks and the prompt. Distance of its point to the reference mask (0 = inside the mask):

| exam | run 1 | run 2 | run 3 (current build) |
| --- | --- | --- | --- |
| P1 (sub-00136) | not shown | not shown | **2.4 mm** |
| P2 | **0 mm** | **0 mm** | **0 mm** |
| P3 | 55.3 mm | **0 mm** | **1.0 mm** |
| P4 | **0 mm** | 37.7 mm | 46.3 mm |

- Every exam was localized within 5 mm at least once, and the correct points came with a matching description of the lesion (see `final_message` in each `run_summary.json`).
- When the solver found a lesion, its error was 0–2.4 mm. The misses were 38 mm or more. The 5 mm tolerance therefore separates the two outcomes cleanly.
- P2, P3 and P4 FLAIR files and masks are identical in all three runs. Between runs 1 and 2 the T1 stacks were re-registered; run 1's P2 T1 was misaligned by about 20 mm.
- **Limits.** The signs are subtle and P4 is the weakest: one of three runs chose it, and in run 2 the runner-up site `[86, 84, 88]` was 1.0 mm from its mask. `case_evidence.json` compares each lesion with its mirror region. FLAIR is higher in P1, P3 and P4. In P2 it is not (113.8 vs 118.2), so P2 rests on the thickness and extent of the bright area.

## Human difficulty
Walger et al., "A public benchmark for human performance in the detection of focal cortical dysplasia", *Epilepsia Open* 10(3):778–786 (2025), tested readers on this open cohort. Each reader gave a single coordinate per case.
- Average detection rate: experts 68%, non-experts 45%, laypersons 27%.
- On the benchmark test set, experts reached 49%. The hardest subjects were found by at most 3 of 28 readers.

## Baselines
- **Text only:** Claude Opus 5.6, given the prompt and the volume shapes but no images, placed all four points 31–42 mm from the lesions (reward 0). Its answer is in `baselines/text_only_opus-5.6_answer.json`.
- **Naive FLAIR:** `naive_baseline.py` takes the top-10 FLAIR hyperintensity maxima and adds a left–right asymmetry check. It puts no point within 5 mm in any examination.
- **Random:** a 5 mm ball around each lesion is far below 1% of the head volume, and all four points must be correct.
