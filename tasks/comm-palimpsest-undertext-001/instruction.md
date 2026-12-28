# Read the erased lower text of a palimpsest

`/workspace/bands/` holds 16 grayscale images of the same 4880 × 812 pixel region of one parchment leaf. The images are pixel-registered: same size, same geometry, one pixel is the same spot of parchment in every image. Each was photographed under a different illumination:

- `band_365nm.png`: 365 nm ultraviolet illumination (the parchment fluoresces)
- `band_445nm.png`: 445 nm reflectance
- `band_470nm.png`: 470 nm reflectance
- `band_505nm.png`: 505 nm reflectance
- `band_530nm.png`: 530 nm reflectance
- `band_570nm.png`: 570 nm reflectance
- `band_617nm.png`: 617 nm reflectance
- `band_625nm.png`: 625 nm reflectance
- `band_700nm.png`: 700 nm reflectance
- `band_735nm.png`: 735 nm reflectance
- `band_870nm.png`: 870 nm near-infrared reflectance
- `band_tungsten.png`: broadband tungsten (visible) illumination
- `band_raking_blue_left.png`: raking blue light from the left
- `band_raking_blue_right.png`: raking blue light from the right
- `band_raking_ir_left.png`: raking near-infrared light from the left
- `band_raking_ir_right.png`: raking near-infrared light from the right

The leaf is a palimpsest. An earlier Greek text was written in horizontal lines running left to right across these images, then scraped off. The leaf was reused for a later Greek text that runs vertically (rotated 90°) and dominates every image. The erased lower text survives only as faint traces.

The region contains three lines of the erased lower text, numbered L1–L3 from top to bottom. The edges may also show traces of the neighbouring lines; ignore them. Each line lies inside this box (pixels, origin at the top-left; neighbouring boxes overlap slightly):

| line | rows (y) | columns (x) |
| --- | --- | --- |
| L1 | 10–346 | 12–4830 |
| L2 | 250–586 | 60–4878 |
| L3 | 466–802 | 30–4848 |

Transcribe lines **L2** and **L3** of the erased lower text, letter by letter, exactly as written on the leaf:
- Include every letter written on the line, including an iota written on the line after a long vowel.
- Include a heading word if it stands on the same line.
- If a word continues on the next line, give only the letters that are on this line. Do not complete, expand or correct anything.

Write `/workspace/answer.json`:

```json
{"L2": "<greek letters>", "L3": "<greek letters>"}
```

**Grading.** Each value is normalized as follows: keep only Greek letters (drop spaces, punctuation, apostrophes, accents, breathings and every other diacritic), lowercase everything, and write final sigma ς as σ. A line is correct if its edit distance (Levenshtein: letters inserted, deleted or substituted) to the reference reading is at most 4. The reward is 1 only if every requested line is correct. Otherwise it is 0. The keys must be exactly `L2`, `L3`, with no duplicates and no extra keys, and every value must be a string.
