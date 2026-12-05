"""Reproducibility of the benchmark frames (results/plan_dec05_benchmark.md, step 2): the same episodes rendered twice by
72_benchmark_render.py (first run --frames data/benchmark_frames_v1, rerun data/benchmark_frames), image by image.
Bytes are compared first; only images whose bytes differ are decoded. CPU job (reads both sets, about 3 GB).

python scripts/74_benchmark_repro.py --a data/benchmark_frames_v1 --b data/benchmark_frames --out results/benchmark/render_repro.md
"""

import argparse
import glob
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np  # noqa: E402

from pnr.frames import unpack  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("--a", default="data/benchmark_frames_v1")
p.add_argument("--b", default="data/benchmark_frames")
p.add_argument("--out", default="results/benchmark/render_repro.md")
args = p.parse_args()

lines = [f"# Benchmark frames rendered twice ({time.strftime('%Y-%m-%d %H:%M')})", "",
         f"First run {args.a} vs rerun {args.b} (same code for the images, same episodes). An image counts as different if any pixel differs.", "",
         "| policy | episodes compared | identical episodes | images compared | images different | largest share of pixels changed in one image | largest pixel change (of 255) | largest mean change in one image |",
         "|---|---|---|---|---|---|---|---|"]
detail = []
for policy in ("oft", "pi05"):
    n_ep = same_ep = n_img = n_diff = 0
    share = biggest = mean_max = 0.0
    for fb in sorted(glob.glob(os.path.join(args.b, policy, "*.npz"))):
        fa = os.path.join(args.a, policy, os.path.basename(fb))
        if not os.path.exists(fa):
            continue
        A, B = np.load(fa), np.load(fb)
        assert np.array_equal(A["steps"], B["steps"]), fb
        n_ep += 1
        diff_steps = []
        for cam in ("front", "wrist"):
            for i in range(len(B["steps"])):
                n_img += 1
                ba = A[cam + "_bytes"][A[cam + "_offsets"][i]:A[cam + "_offsets"][i + 1]]
                bb = B[cam + "_bytes"][B[cam + "_offsets"][i]:B[cam + "_offsets"][i + 1]]
                if np.array_equal(ba, bb):
                    continue
                d = np.abs(unpack(A[cam + "_bytes"], A[cam + "_offsets"], i).astype(int) - unpack(B[cam + "_bytes"], B[cam + "_offsets"], i).astype(int))
                if not d.any():
                    continue
                n_diff += 1
                share = max(share, float(d.any(-1).mean()))
                biggest = max(biggest, float(d.max()))
                mean_max = max(mean_max, float(d.mean()))
                diff_steps.append(f"{cam} {int(B['steps'][i])}")
        same_ep += not diff_steps
        if diff_steps:
            detail.append(f"- {policy} {os.path.basename(fb)[:-4]}: " + ", ".join(diff_steps))
    lines.append(f"| {policy} | {n_ep} | {same_ep} | {n_img} | {n_diff} | {100 * share:.2f}% | {biggest:.0f} | {mean_max:.3f} |")
lines += ["", "Episodes with different images (camera and query step):", ""] + (detail or ["- none"])
open(args.out, "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
