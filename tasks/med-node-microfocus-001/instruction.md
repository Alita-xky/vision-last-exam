# Map isolated carcinoma deposits in six lymph-node fields

Each 2048 × 2048 JPEG in /workspace/images/ is a different H&E field from a breast cancer sentinel lymph node slide. Find every distinct metastatic breast carcinoma focus wholly contained in the field. Some are tiny groups of epithelial cells. Large tumor masses cut off at a field boundary are excluded. Normal vessels, sinus histiocytes and germinal centres are not deposits.

Use the following number of separate, fully enclosed deposits per field. F1, F2, F4, F5 and F6 each have two. F3 has three. Mark one point well within each deposit. A point in a different part of an already marked deposit does not count as a second focus.

Write /workspace/answer.json as one JSON object with exactly the six distinct keys F1 through F6. Each value is an array of the specified number of distinct [x,y] points in any order. Each coordinate must be a JSON integer from 0 to 2047 inclusive. The top-left pixel is [0,0], x increases rightward and y downward. No extra fields, duplicate keys, floats, booleans or nonfinite constants.

For each field there must be a one-to-one matching between the submitted points and the fully enclosed reference tumor polygons. A point is accepted inside its matched polygon or within 16 pixels of its boundary by Euclidean distance, inclusive. All 13 deposits must pass for reward 1, otherwise 0.
