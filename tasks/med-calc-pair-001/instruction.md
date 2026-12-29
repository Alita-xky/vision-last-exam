# Recover calcification correspondences in a partially paired mammography archive

In /workspace/images, C01 through C20 are craniocaudal mammogram crops and M01 through M20 are mediolateral oblique crops. Every image is a 1792 by 1792 grayscale JPEG at its source pixel scale. Exactly 14 breasts occur in both sets. Each of the other 12 breasts occurs once. All 40 images contain a clinically annotated calcification group, including the unmatched images. Find the 14 pairs showing the same group in two projections and locate that group in both images of each pair. No diagnosis is requested.

Compare shapes, relative sizes, spacing, subgroups of bright deposits and surrounding tissue. Compression and viewing angle can change the arrangement, superimpose deposits and shift tissue. Crop origins vary independently. Isolated bright flecks, film artifacts and other incidental densities can occur. Aim near the middle of the group. A point anywhere inside its reference region's axis-aligned bounding rectangle, including the edges, counts.

Write /workspace/answer.json as a JSON object with exactly two keys, "pairs" and "points". "pairs" must be an object mapping exactly 14 distinct C labels to 14 distinct M labels. "points" must be an object mapping exactly those 28 labels to one [x,y] each in that image. Omit unmatched labels from both objects. Use labels without extensions. Pixel coordinates must be JSON integers from 0 through 1791. The top left is [0,0], x increases right and y down. Duplicate keys, extra fields, booleans, floats and nonfinite constants are invalid.

Reward is 1 only if all 14 pairings and all 28 locations are correct, otherwise 0.
