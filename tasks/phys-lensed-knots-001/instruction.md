# Locate counterimages behind a massive galaxy cluster

A foreground cluster gravitationally lenses distant galaxies. For each given image of a background source, find both other catalogued images of the same source in the field. For a resolved arc, locate the corresponding knot, not the centroid of the entire arc. Each target has exactly two counterparts to recover. Features can be mirrored, stretched, blended with cluster light or magnified very differently. Compare structure, colors and relative surface brightness after allowing for foreground light and the different instrumental resolutions.

The sources are distant and often faint. Some are close companions. Do not confuse separate nearby sources or a foreground object with the target.

The seven co-registered Hubble images /workspace/images/f435w.png, f606w.png, f814w.png, f105w.png, f125w.png, f140w.png and f160w.png run from blue to near-infrared and are each 2000 by 2000. The intensity mapping is round(65+29*asinh(F/0.65)), clipped to 0 through 255, where F denotes flux density per pixel in nJy. All coordinates start at zero, x right and y down, with 0.06 arcseconds per pixel.

Two 500 by 500 single-channel 16-bit PNG maps x.png and y.png provide an approximate lens model. Pixel (i,j) corresponds to full image pixel (4i,4j). Interpolate between grid points. The deflection components in arcseconds along the two positive image axes are (value-32768)/500. An image at position P in pixels maps to a source position P - f*deflection(P)/0.06. Images of the same knot should map near each other. The distance factor f is unknown, between 0.745 and 0.805 inclusive. Each target has a single f, shared by all three images of that source. You can constrain it jointly from the geometry and light of the images. You do not need to report f. The mass model is imperfect. Several pixels of disagreement in the source plane can become tens of pixels in the image plane, especially close to a critical curve. Use the observed light to identify the actual counterparts, not just the numerical roots.

ID, anchor x and anchor y:

```
T01  1342.00  592.50
T02  392.97  1135.97
T03  1249.93  839.35
T04  323.03  1574.09
T05  902.07  1387.93
T06  314.90  1254.76
T07  1348.47  604.92
T08  559.61  1344.18
T09  1299.98  431.59
T10  1523.97  1251.53
T11  959.37  326.41
T12  1460.44  605.58
```

Write /workspace/answer.json as a JSON object with exactly keys T01 through T12. Each value must be two distinct integer [x,y] points in the 2000 by 2000 field, in either order. Do not include the given anchor. No repeated keys or extra fields. Points match within 9 pixels Euclidean distance inclusive of the corresponding catalog positions, one-to-one within each target. Use JSON integers only for coordinates. Reward is 1 for all 24 counterparts correct and 0 otherwise.
