"""Estimate each split from the final pour using annotated rim endpoints."""
import json
import math
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

# Frame before the last pour stops, then high and low rim points in the crop.
# Coordinates are in the 420 x 230 images returned by pour_windows.
RIMS = [
    (643, (265, 53), (205, 141)),
    (1566, (234, 19), (186, 116)),
    (1931, (224, 2), (266, 97)),
    (2568, (215, 42), (246, 134)),
]
SHARES = [Fraction(0), Fraction(1, 3), Fraction(1, 2), Fraction(2, 3), Fraction(1)]
DIAMETER = 0.95  # In units of cup height.


def pour_windows(video):
    select = "+".join(f"between(n\\,{t-2}\\,{t+2})" for t, _, _ in RIMS)
    data = subprocess.check_output([
        "ffmpeg", "-v", "error", "-nostdin", "-threads", "1", "-filter_threads", "1",
        "-i", str(video), "-an", "-vf",
        f"select={select},crop=840:460:280:0,extractplanes=y,scale=420:230:flags=area",
        "-vsync", "0", "-pix_fmt", "gray", "-threads", "1", "-f", "rawvideo", "-",
    ])
    return np.frombuffer(data, dtype=np.uint8).reshape(len(RIMS), 5, 230, 420)


def filled_volume(tilt, head):
    """Integrate circular segments below the water plane in a tilted frustum."""
    z = np.linspace(0, 1, 1000)
    top = DIAMETER / 2
    radius = top * (0.75 + 0.25 * z)
    # Signed distance from the slice center to the waterline, in slice radii.
    cut = ((1 - z) * math.cos(tilt) + head) / math.sin(tilt) - top
    u = np.clip(cut / radius, -1, 1)
    area_fraction = 0.5 + (np.arcsin(u) + u * np.sqrt(1 - u**2)) / np.pi
    return np.average(area_fraction, weights=radius**2)


def estimate(frames, high, low):
    x, y = low
    dx, dy = x - high[0], y - high[1]
    tilt = math.atan2(dy, abs(dx))
    # The bright crest falls roughly one pixel per pixel away from the lip.
    # Sample just outside the paper rim against the dark red background.
    offsets = np.arange(3, 6)
    columns = x + np.sign(dx) * offsets
    heights = (frames[:, y-25:y, columns] > 120).sum(axis=1)
    crest = np.median(np.where(heights > 0, heights + offsets, 0))
    head = crest * DIAMETER / math.hypot(dx, dy)

    # The first flow begins around 27 degrees. Use that volume as one unit.
    remaining = filled_volume(tilt, head) / filled_volume(math.radians(27), 0)
    source = min(SHARES, key=lambda share: abs(float(share) - remaining))
    # A rim sloping down to the right belongs to the left-hand source cup.
    left = source if dx > 0 else 1 - source
    return [str(left), str(1 - left)]


def main(workspace):
    windows = pour_windows(workspace / "input.mp4")
    answer = {
        f"round{i}": estimate(frames, high, low)
        for i, (frames, (_, high, low)) in enumerate(zip(windows, RIMS), 1)
    }
    (workspace / "answer.json").write_text(json.dumps(answer) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
