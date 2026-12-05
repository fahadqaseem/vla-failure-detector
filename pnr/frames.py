"""Compact camera frames for the benchmark (results/plan_dec05_benchmark.md, step 2).

Every image is stored as lossless WebP (pixels exactly as rendered, about 50 KB for a 256 x 256 image instead of 196 KB raw) and all
images of one camera are packed into one uint8 array plus offsets, one npz per episode (no pickle needed to read it):
steps (n,), front_bytes, front_offsets (n + 1,), wrist_bytes, wrist_offsets, success, drift_mm (largest replayed vs recorded
eef distance in the episode) and drift_q_mm (n,): the same over the chunk that produced each query's image (0 at query 0).
Images are upright (as a person sees them); the policy itself gets them rotated 180 degrees.
"""

import cv2
import numpy as np


def pack(images):
    """List of RGB uint8 images -> (bytes, offsets): lossless WebP (quality above 100), concatenated."""
    blobs = []
    for img in images:
        ok, b = cv2.imencode(".webp", cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_WEBP_QUALITY, 101])
        assert ok, "WebP encoding failed"
        blobs.append(b.ravel())
    return np.concatenate(blobs), np.cumsum([0] + [len(b) for b in blobs])


def unpack(data, offsets, i):
    """Image i as RGB uint8."""
    return cv2.cvtColor(cv2.imdecode(data[offsets[i]:offsets[i + 1]], cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB)


def load(path):
    """One episode: dict(steps, front (n, H, W, 3), wrist (n, H, W, 3), success, drift_mm, drift_q_mm)."""
    d = np.load(path)
    n = len(d["steps"])
    return dict(steps=d["steps"], success=bool(d["success"]), drift_mm=float(d["drift_mm"]), drift_q_mm=d["drift_q_mm"],
                front=np.stack([unpack(d["front_bytes"], d["front_offsets"], i) for i in range(n)]),
                wrist=np.stack([unpack(d["wrist_bytes"], d["wrist_offsets"], i) for i in range(n)]))
