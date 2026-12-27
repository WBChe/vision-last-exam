# Will It Go In?

Watch the five numbered three-point attempts in `/workspace/input.mp4`.
For each one, predict whether the player scores on that shot. Each segment
shows the play leading to the shot, the release and part of the flight.
The cut comes before the ball reaches the basket. The side view on the
left and the overhead view on the right show **one attempt together**.

- **Make** means the whole ball passes downward through the hoop from above
  before it touches the floor or another person. Rim or backboard contact
  is allowed.
- **Miss** covers all other outcomes. Ignore any subsequent tip or putback.
  Overlap with the rim in a single view does not establish a make.

The silent 1920 × 864 video runs for 20 seconds at 18 fps. A one-second
black title card with white text precedes each three-second play. The
cards read `shot1` through `shot5`, corresponding to `shot_01` through
`shot_05` in the answer. Game footage starts at 1, 5, 9, 13 and 17 seconds.
Count frames 0–53 from the start of each play, excluding the title card.
Release occurs around local frames 32–38. Each clip ends during descent,
before any rim, board or net contact. The cameras are approximately
synchronized. Work offline using only the supplied video and instructions.
Do not search for the original game.

## Output

Write one UTF-8 JSON object to the regular file `/workspace/answer.json`.
Symbolic links score 0. Replace each placeholder with the JSON boolean
`true` for a make or `false` for a miss.

```text
{
  "shot_01": <boolean>,
  "shot_02": <boolean>,
  "shot_03": <boolean>,
  "shot_04": <boolean>,
  "shot_05": <boolean>
}
```

Use each key exactly once in any order. Names are case-sensitive and must
match exactly, including whitespace. The reward is **1 only if all five
predictions are correct**, otherwise **0**. Missing or empty files, invalid
JSON, duplicate, extra or missing keys, and non-boolean values (including
numbers and quoted booleans) score 0.

## Optional geometry for tracking

Use metres with the origin at the rim center, X toward midcourt, Y toward
the near sideline in the left view and Z up. Approximate ball radius is
0.117 m. Rim inner and outer radii are 0.225 and 0.241 m. The board lies
near X = −0.375 m with |Y| ≤ 0.90 m and −0.15 ≤ Z ≤ 0.90 m. A nominal flight
model uses downward gravity of 9.81 m/s² and linear drag of 0.13/s. Spin
and rebound behavior are unknown.

Pixel coordinates start at the top-left pixel center of each panel and
increase right and down. Subtract 1152 from the composite X coordinate in
the overhead view. For each panel, form the intrinsic matrix K from
(fx, fy, cx, cy) with zero skew. Undistort the observed pixels with K and
D using the indicated OpenCV function and K as its output matrix. The
resulting coordinates are the first two components of P [X Y Z 1]ᵀ divided
by the third. Parameters and timing are estimates. Source frame selection
can shift a sample by about one frame. For a joint fit, allow separate
exposure times for the panels. A nominal timing uncertainty of 20 ms per
panel and 20 ms of relative skew can be used as soft constraints.

Side view, OpenCV undistortPoints

    K = (1682.869688, 1682.869688, 742.002691, 422.383560)
    D = (-0.26298682, 0, -0.00113991, 0, 0)
    P = [1359.965983 -1196.572019  -300.725119  5682.852491
          -18.105974   154.167616 -1728.218832  5329.826581
           -0.316261    -0.892719    -0.320985    20.872560]

Overhead view, OpenCV fisheye.undistortPoints

    K = (466.868096, 466.657898, 537.552273, 477.268146)
    D = (-0.005943644, 0, 0, 0)
    P = [513.915274   68.500601 -481.470051   287.983190
          29.689405  516.280007 -414.661452  1736.685722
           0.092665    0.111816   -0.989399     4.019382]
