# Find small pulmonary nodules through branching vessels

Four chest CT volumes A through D are supplied. Find the consensus pulmonary nodules in each, including those touching the pleural surface or nearby vessels. Follow neighboring slices and orthogonal reformats to distinguish nodules from crossing vessels, smooth branching structures and pleural interfaces. This is a localization benchmark. No diagnosis or malignancy prediction is requested.

Use these counts and approximate diameters in mm (order irrelevant).

- A has four (6.5, 7.0, 7.6, 8.9)
- B has four (5.3, 6.0, 6.0, 6.4)
- C has three (5.6, 6.3, 6.5)
- D has three (5.2, 5.7, 8.5)

Each volume contains all slices of the specified resampled field. The references are lesions accepted by at least three of four radiologists. There may be other incidental opacities or smaller nodules.

Each volume has six grayscale JPEG sheets /workspace/images/<letter>0.jpg through <letter>5.jpg. Each sheet contains four rows and five columns of contiguous 384 by 384 axial slices in row-major order. Coordinates are [x,y,z] starting at zero, x right, y down within a slice. Slice index z increases from inferior to superior, from 0 to 119. Sheet j contains slices 20*j through 20*j+19. Sampling is 1, 1, 2.5 mm along x,y,z. Intensities before JPEG are round((HU + 1100)/6), clipped to [0,255].

Write /workspace/answer.json as one JSON object with exactly keys A, B, C, D. Each value must be an array of the required number of distinct [x,y,z] integer points, in any order. Each point must lie within the volume. No duplicate keys, extra fields, floats, booleans or nonfinite constants. A point matches when Euclidean distance in physical space to the reference center is at most 5.0 mm inclusive. Reward 1 requires a one-to-one match for all 14 nodules, otherwise 0.
