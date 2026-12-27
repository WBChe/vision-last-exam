"""Reference estimate from manual, panel-local clicks on visible flight frames.

The CSV caches measurements from input.mp4. It contains no post-cut frames.
A fit to the ball center is a prediction heuristic when the ball hits metal.
Recorded game outcomes are graded independently.
"""

import json
from pathlib import Path
import sys

import cv2
import numpy as np
from scipy.optimize import brentq, least_squares

FPS, BLOCK, TITLE = 18, 72, 18
GRAVITY, DRAG, RIM = 9.81, 0.13, 0.225
# Intrinsics, distortion and undistorted projection as supplied in the prompt.
CAMERAS = [
    (cv2, np.array([[1682.869688, 0, 742.002691],
                    [0, 1682.869688, 422.383560], [0, 0, 1]]),
     np.array([-0.26298682, 0, -0.00113991, 0, 0]),
     np.array([[1359.965983, -1196.572019, -300.725119, 5682.852491],
               [-18.105974, 154.167616, -1728.218832, 5329.826581],
               [-0.316261, -0.892719, -0.320985, 20.872560]])),
    (cv2.fisheye, np.array([[466.868096, 0, 537.552273],
                            [0, 466.657898, 477.268146], [0, 0, 1]]),
     np.array([-0.005943644, 0, 0, 0]),
     np.array([[513.915274, 68.500601, -481.470051, 287.983190],
               [29.689405, 516.280007, -414.661452, 1736.685722],
               [0.092665, 0.111816, -0.989399, 4.019382]])),
]


def flight(state, t):
    """Position at time t relative to the last pair. State holds position and velocity."""
    f = -np.expm1(-DRAG * t) / DRAG
    p = state[:3] + np.expand_dims(f, -1) * state[3:6]
    p[..., 2] -= GRAVITY * (t - f) / DRAG
    return p


def initial(points, t):
    tracks = []
    for j, (lens, K, D, _) in enumerate(CAMERAS):
        samples = np.ascontiguousarray(points[:, j]).reshape(-1, 1, 2)
        tracks.append(lens.undistortPoints(samples, K, D, P=K).reshape(-1, 2).T)
    h = cv2.triangulatePoints(CAMERAS[0][-1], CAMERAS[1][-1], *tracks)
    xyz = (h[:3] / h[3]).T
    xyz[:, 2] += 0.5 * GRAVITY * t**2
    return np.linalg.lstsq(np.column_stack([np.ones_like(t), t]), xyz, rcond=None)[0].ravel()


def estimate(points):
    t = (np.arange(len(points)) - len(points) + 1) / FPS
    # Source sampling and synchronization have small, independent errors.
    # Fit in the original pixels so fisheye stretching cannot dominate the loss.
    matrices = [np.linalg.solve(K, P) for _, K, _, P in CAMERAS]

    def residual(params):
        shift = params[6:].reshape(-1, 2)
        projected = []
        for j, (lens, K, D, _) in enumerate(CAMERAS):
            xyz = flight(params, t + shift[:, j])
            rays = xyz @ matrices[j][:, :3].T + matrices[j][:, 3]
            pix, _ = lens.projectPoints(rays.reshape(-1, 1, 3), np.zeros(3), np.zeros(3), K, D)
            projected.append(pix.reshape(-1, 2))
        error = np.stack(projected, axis=1) - points
        # Nominal 2 pixels per click, 20 ms per view and 20 ms relative skew.
        return np.r_[error.ravel()/2, shift.ravel()/.020, (shift[:, 0]-shift[:, 1])/.020]

    seed = np.r_[initial(points, t), np.zeros(points.shape[0]*2)]
    fit = least_squares(residual, seed, loss="soft_l1", f_scale=1.5)
    if not fit.success:
        raise RuntimeError("Trajectory fit failed")
    crossing = brentq(lambda u: flight(fit.x, u)[2], 0, 1)
    return np.linalg.norm(flight(fit.x, crossing)[:2])


def tracks():
    rows = np.loadtxt(Path(__file__).with_name("centers.csv"), delimiter=",", skiprows=1)
    for i in range(5):
        start = i * BLOCK
        clip = rows[(rows[:, 0] >= start + TITLE) & (rows[:, 0] < start + BLOCK)]
        assert np.array_equal(clip[:, 0], np.arange(start + BLOCK - len(clip), start + BLOCK))
        yield f"shot_{i+1:02d}", clip[:, 1:].reshape(-1, 2, 2)


if __name__ == "__main__":
    guesses = {shot: bool(estimate(points) < RIM) for shot, points in tracks()}
    (Path(sys.argv[1]) / "answer.json").write_text(json.dumps(guesses) + "\n")
