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
         "(pnr/frames.py), data/benchmark_frames/<policy>/ (git-ignored). Clips: failed runs only, results/benchmark/clips/ (in git; every file under 50 MB). Frames were rendered twice; results/benchmark/render_repro.md compares the two runs.", "",
         "Replay check: drift = replayed vs recorded eef distance; the saved state is put back at every query, so it never builds up over "
         "more than one 8-step chunk. A query frame is flagged when the chunk that produced its image had a drift over 1 mm (drift_q_mm in the "
         "npz); its image may then differ from what the policy saw.", "",
         "| policy | kind | episodes expected | written | query frames (each = front + wrist) | flagged over 1 mm (over 10 mm) | frames on disk | clips | clips on disk | largest clip | max drift |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
flagged, per_task = [], []
tot_frames = tot_clips = 0
missing = []
for policy in ("oft", "pi05"):
    fails = [os.path.splitext(os.path.basename(x.strip()))[0] for x in open(f"results/gt20/targets_{policy}.txt") if x.strip()]
    succ = [os.path.splitext(os.path.basename(x.strip()))[0] for x in open(f"results/benchmark/frame_successes_{policy}.txt") if x.strip()]
    for kind, eids in (("failed", fails), ("success", succ)):
        n_q = size = n_clip = clip_size = n1 = n10 = 0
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
            dq = d["drift_q_mm"]
            n1, n10 = n1 + int((dq > 1).sum()), n10 + int((dq > 10).sum())
            if (dq > 1).any():
                flagged.append(f"| {policy} | {eid} | {kind} | {float(dq.max()):.1f} | "
                               + ", ".join(f"{int(t)} ({v:.1f})" for t, v in zip(d["steps"], dq) if v > 1) + " |")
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
        lines.append(f"| {policy} | {kind} | {len(eids)} | {done} | {n_q} | {n1} ({n10}) | {size / 1e9:.2f} GB | {n_clip if kind == 'failed' else '-'} | "
                     + (f"{clip_size / 1e9:.2f} GB | {big / 1e6:.1f} MB" if kind == "failed" else "- | -") + f" | {drift:.2f} mm |")
    tasks = Counter(int(e[1:3]) for e in succ)
    per_task.append(f"- {policy} successes per task (= failed runs per task): " + ", ".join(f"task {t}: {n}" for t, n in sorted(tasks.items())))
lines += [""] + per_task
lines += ["", "Episodes with flagged query frames (query step and drift of the chunk before it, mm):", "",
          "| policy | episode | kind | largest chunk drift (mm) | flagged query steps |", "|---|---|---|---|---|"] + flagged
lines += ["", f"Total: frames {tot_frames / 1e9:.2f} GB, clips {tot_clips / 1e9:.2f} GB. Missing: {len(missing)}"
          + (" (" + ", ".join(missing[:10]) + ")" if missing else "") + "."]
open(args.out, "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
