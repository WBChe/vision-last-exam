# Register and trace a multilayer PCB

Reassemble four disordered X-ray CT layers, register them to a fifth layer and recover the complete routing among 443 marked surface pads on one eight-layer printed circuit board. Group the pads into electrical nets, identify the vias that carry those signals and recover the centerline of every trace between consecutive terminals, including all branches and serpentine bends. Then determine the shortest continuous plated span that would preserve every required contact at each via in a redesign.

## Inputs

All files are in `/workspace/`. Use only these inputs and local computation. Pixel coordinates are zero-based with (0, 0) at the top left, x increasing to the right and y down.

- `L1.png` is the top face and defines the board coordinate frame (3584 × 5632 pixels). The internal signal layers are L3, L4 and L6. The bottom face is L8. Layer numbers increase from top to bottom. Layers 2, 5 and 7 carry no routing needed for these signals.
- `F001.png` through `F308.png` are 512 × 512 fields from L3, L4, L6 and L8, shuffled together. Each layer forms one complete rectangular mosaic with **7 columns and 11 rows** in board orientation. Neighboring fields abut with no gaps or overlap. Every field has its own unknown orientation. The fields retain the native grayscale samples, with no scaling or interpolation.
- `pads.json` contains `anchors` and `pads`. Each anchor identifies one field belonging to the specified layer. Its position and orientation are unknown. Each pad has a `field` and an `xy` point **in that file's local coordinates**. Pads on L1 refer to `L1`. The other pads are on L8.
- All mosaics are viewed from above once oriented. Match copper and CT texture across boundaries, and use the drilled rings shared with L1 to determine the global orientation and translation. Different layers have small residual registration errors. Each mosaic's upper-left corner in the L1 frame is an unknown integer pair `origin`. Each component was selected from **−80 to 80 pixels in steps of 16**, inclusive.

## What counts as a connection

- Follow continuous signal copper through bends, parallel runs and branches. Ignore components, power and ground pours, and unrelated routes. All required connections lie inside the images. Every target pad connects to at least one other target pad.
- The existing signal vias are plated through holes. Identify them by their corresponding drilled rings across slices. A hole can pass through a layer without connecting to a trace on it. A projected crossing or a faint image of a trace from another layer does not join conductors.
- A net is a maximal set of target pads connected by the copper and plated holes. Retain the union of the simple paths between its target pads. The selected routes are trees and have no ambiguous choice of path. Discard dangling branches leading to no target pad. Include every via used to move between layers on these paths.
- A terminal is a target pad or a retained via. Split the copper on each layer into individual traces between **consecutive terminals**. Stop at each intervening terminal even if the route stays on the same layer. On this selection, every branch occurs at a retained terminal. For example, if three pads A, B and C occur in that order along one conductor, submit A–B and B–C. Do not add A–C. A bend alone does not split a trace.
- All traces incident to the same physical via use one common via index. This identifies the branch location and every arm attached to it. Include every incident trace once. Ignore isolated rings.
- For each retained via, its contact layers are the layers of its incident traces. The proposed `span` is the pair of smallest and largest contact layer numbers, inclusive. This preserves every required contact. It describes a through via if it reaches both faces, a blind via if it reaches one face or a buried via if it reaches neither. These are proposed replacements. A span does not imply a copper contact at every intervening layer.

## Answer

Write UTF-8 JSON to `/workspace/answer.json`. Use exactly two top-level keys, `registration` and `nets`.

### Registration

`registration` is an object with exactly the string keys `"3"`, `"4"`, `"6"` and `"8"`. Each value is an object with exactly two keys.

- `origin` is the two-element array [dx, dy] on the grid defined above. A negative value means the mosaic begins to the left of or above the L1 image.
- `tiles` is a flat array of 77 pairs `[field_id, code]` in row-major order, left to right, top to bottom. Every field ID (filename without `.png`) must appear exactly once across all layers. The code is an integer from 0 to 7 describing how to transform the **supplied** field into the mosaic. For codes 4–7, first flip left to right, mapping (x, y) to (511 − x, y). Then, for every code, rotate clockwise by `code % 4` quarter turns. One clockwise quarter turn maps (x, y) to (511 − y, x).

For example, the fictitious entry `["EX_TILE", 5]` means flip left to right, then rotate 90° clockwise. If the oriented pixel has coordinates (u, v) and the tile is at zero-based index i, its board point is (dx + 512 × (i mod 7) + u, dy + 512 × floor(i / 7) + v).

### Routing

`nets` is a list with one object per net. Each net has exactly two keys. Use the L1 frame for all via positions and trace paths.

- `vias` is a list of objects with exactly `xy` (the estimated drill center in the common frame) and `span` (two physical layer numbers). Each via has a **zero-based integer index local to this net**, given by its position in this list. Use one entry per physical via.
- `traces` is a list of objects, each with exactly `layer`, `ends` and `path`. The layer is 1, 3, 4, 6 or 8. The two entries of `ends` are distinct terminals. A string is a pad ID and an integer is a local via index. Use each pad on its specified layer in exactly one net. A terminal can be shared by multiple traces.
- A `path` is a polyline of at least two integer pixel pairs, from the first terminal in `ends` to the second. Follow the middle of the copper through every bend, extending to the centers of pads and holes. Use as many vertices as needed. Small offsets between slices are allowed, so path endpoints need not be identical to the common via estimate. The grader computes the length directly from your polyline.

The following example shows just one element of `nets`. This fictitious net has a branch at via 0. Two traces on the top face and one internal trace meet there.

```json
{
  "vias": [
    {"xy": [200, 200], "span": [1, 3]},
    {"xy": [260, 400], "span": [3, 8]}
  ],
  "traces": [
    {"layer": 1, "ends": ["EX_A", 0], "path": [[100, 200], [200, 200]]},
    {"layer": 1, "ends": [0, "EX_B"], "path": [[200, 200], [300, 200]]},
    {"layer": 3, "ends": [0, 1], "path": [[200, 200], [200, 340], [260, 400]]},
    {"layer": 8, "ends": [1, "EX_C"], "path": [[260, 400], [340, 480]]}
  ]
}
```

## Scoring

The reward is 1 only if all field IDs, tile positions, orientation codes and discrete origins are exactly correct, the complete pad partition, via counts, proposed spans, trace endpoints and layer assignments match, and all geometric checks below pass. Otherwise the reward is 0.

1. Match each via one-to-one on its net within **12 pixels** of its reference center in Euclidean distance. Use the same match for all of its incident traces.
2. For each trace, the pixel-sampled discrete Fréchet distance between the submitted and reference centerlines must be at most **12 pixels**. This checks both endpoints, every bend and their order.
3. For each trace, the absolute difference between its length and the reference length must be at most **the larger of 12 pixels and 4% of the reference length**. Length is the sum of the Euclidean lengths of consecutive straight edges before rasterization. No vertical barrel length is included. All tolerances are inclusive.

For the Fréchet check, start with the first vertex. On each edge let `n = max(abs(dx), abs(dy))`. Append samples at fractions `1/n, 2/n, ..., n/n`, rounding each coordinate to the nearest integer with halves rounded upward. Zero-length edges add no samples. The two sample sequences must admit a traversal from their first to their last samples, staying within 12 pixels at each step. Each step advances one sequence or both by one sample.

Net order, trace order and object key order are free. A trace may be reversed by reversing both `ends` and `path`. The vias may be reordered if all indices are updated. Pad IDs and field names must match exactly. All via and trace coordinates must satisfy 0 ≤ x < 3584 and 0 ≤ y < 5632. Coordinates, orientation codes, physical layers and via indices must be JSON integers. Booleans and floats are invalid.

Missing or extra entries, duplicate JSON keys at any depth, repeated traces, invalid JSON, a byte order mark, a missing file, files larger than 8 MiB (8,388,608 bytes) or more than 1,500,000 total raster steps (sum of `n` over all submitted edges) score 0.
