"""Summary of the benchmark clips and frames (results/plan_dec05_benchmark.md, step 2), after slurm/bench_render.sbatch.
Login node is fine: file sizes and the small arrays of each npz (steps, offsets, drift), no image is decoded.

python scripts/73_benchmark_render_summary.py --out results/benchmark/render.md
"""

import argparse
import os
import time
from collections import Counter

import numpy as np

p = argparse.ArgumentParser()
p.add_argument("--clips", default="results/benchmark/clips")
p.add_argument("--frames", default="data/benchmark_frames")
p.add_argument("--out", default="results/benchmark/render.md")
args = p.parse_args()

lines = [f"# Benchmark clips and frames ({time.strftime('%Y-%m-%d %H:%M')})", "",
         "72_benchmark_render.py (slurm/bench_render.sbatch): recorded actions replayed with the restore_query method, exact saved state put "
         "back at every query (every 8 steps); no policy. Frames: front and wrist at every query step, lossless WebP, upright "
         "(pnr/frames.py), data/benchmark_frames/<policy>/ (git-ignored). Clips: failed runs only, results/benchmark/clips/ (git-ignored).", "",
         "| policy | kind | episodes expected | written | query frames (each = front + wrist) | frames on disk | clips | clips on disk | largest clip | max replay vs recorded eef |",
         "|---|---|---|---|---|---|---|---|---|---|"]
tot_frames = tot_clips = 0
missing = []
for policy in ("oft", "pi05"):
    fails = [os.path.splitext(os.path.basename(x.strip()))[0] for x in open(f"results/gt20/targets_{policy}.txt") if x.strip()]
    succ = [os.path.splitext(os.path.basename(x.strip()))[0] for x in open(f"results/benchmark/frame_successes_{policy}.txt") if x.strip()]
    for kind, eids in (("failed", fails), ("success", succ)):
        n_q = size = n_clip = clip_size = 0
        big, drift, done = 0.0, 0.0, 0
        for eid in eids:
            f = os.path.join(args.frames, policy, eid + ".npz")
            if not os.path.exists(f):
                missing.append(f"{policy} {kind} {eid}")
                continue
            d = np.load(f)
            assert bool(d["success"]) == (kind == "success"), f
            done += 1
            n_q += len(d["steps"])
            size += os.path.getsize(f)
            drift = max(drift, float(d["drift_mm"]))
            c = os.path.join(args.clips, f"{policy}_{eid}.mp4")
            if kind == "failed":
                if os.path.exists(c):
                    n_clip += 1
                    clip_size += os.path.getsize(c)
                    big = max(big, os.path.getsize(c))
                else:
                    missing.append(f"{policy} clip {eid}")
        tot_frames += size
        tot_clips += clip_size
        lines.append(f"| {policy} | {kind} | {len(eids)} | {done} | {n_q} | {size / 1e9:.2f} GB | {n_clip if kind == 'failed' else '-'} | "
                     + (f"{clip_size / 1e9:.2f} GB | {big / 1e6:.1f} MB" if kind == "failed" else "- | -") + f" | {drift:.2f} mm |")
    tasks = Counter(int(e[1:3]) for e in succ)
    lines.append(f"\n{policy} successes per task (= failed runs per task): " + ", ".join(f"task {t}: {n}" for t, n in sorted(tasks.items())))
lines += ["", f"Total: frames {tot_frames / 1e9:.2f} GB, clips {tot_clips / 1e9:.2f} GB. Missing: {len(missing)}"
          + (" (" + ", ".join(missing[:10]) + ")" if missing else "") + "."]
open(args.out, "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
