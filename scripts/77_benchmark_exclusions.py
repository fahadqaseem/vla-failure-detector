"""Benchmark exclusions (results/plan_dec05_benchmark.md, amendment 2, A). Login node is fine (small arrays of each frame npz).

results/benchmark/exclusions.csv, one row per excluded item:
- scope "run": a run that failed the replay-gate check at every checkpoint (75_action_gate.py, results/benchmark/action_gate.json), with
  the first failing checkpoint as the reason. Every analysis of the benchmark leaves it out.
- scope "frame": a query frame whose chunk had a replay vs recorded eef distance over 1 mm (drift_q_mm in data/benchmark_frames), so its
  image may differ from what the policy saw. The VLM evaluation skips it.

python scripts/77_benchmark_exclusions.py
"""

import argparse
import csv
import glob
import json
import os

import numpy as np

p = argparse.ArgumentParser()
p.add_argument("--gate", default="results/benchmark/action_gate.json")
p.add_argument("--frames", default="data/benchmark_frames")
p.add_argument("--drift_mm", type=float, default=1.0)
p.add_argument("--out", default="results/benchmark/exclusions.csv")
args = p.parse_args()

rows = []
gate = json.load(open(args.gate))
for eid, r in gate["runs"].items():
    if r["role"] == "run" and not r["passed"]:
        worst = max(r["rows"], key=lambda x: x["arm_max_diff"])
        rows.append(dict(policy="oft", episode=eid, scope="run", step="",
                         reason=f"replay-gate check failed at {r['failing']} of {r['checkpoints']} checkpoints (first step {r['first_failing']}, "
                                f"largest arm action difference {worst['arm_max_diff']:.3f} at step {worst['step']}; tolerance {gate['tol']})"))
for policy in ("oft", "pi05"):
    for f in sorted(glob.glob(os.path.join(args.frames, policy, "*.npz"))):
        d = np.load(f)
        for step, v in zip(d["steps"], d["drift_q_mm"]):
            if v > args.drift_mm:
                rows.append(dict(policy=policy, episode=os.path.basename(f)[:-4], scope="frame", step=int(step),
                                 reason=f"replay vs recorded eef {v:.1f} mm in the chunk before this frame"))
with open(args.out, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["policy", "episode", "scope", "step", "reason"])
    w.writeheader()
    w.writerows(rows)
print(f"{sum(r['scope'] == 'run' for r in rows)} runs and {sum(r['scope'] == 'frame' for r in rows)} frames excluded -> {args.out}")
