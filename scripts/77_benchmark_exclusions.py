"""Benchmark exclusions (results/plan_dec05_benchmark.md, amendment 2, A). Login node is fine (small arrays of each frame npz).

results/benchmark/exclusions.csv, one row per excluded item:
- scope "run": a run that failed the replay-gate check at every checkpoint (75_action_gate.py, results/benchmark/action_gate.json), with
  the first failing checkpoint as the reason. Every analysis of the benchmark leaves it out.
- scope "frame": a query frame whose chunk had a replay vs recorded eef distance over 1 mm (drift_q_mm in data/benchmark_frames), so its
  image may differ from what the policy saw. The VLM evaluation skips it.

Amendment 3: --gate takes several files (amendment 2 file first, then data/benchmark_gate/shard_*.json); a later file wins for the same
run, and a run whose verdict differs between files is printed. Run rows get first_failing_step and max_arm_diff. --summary writes a table
of every run checked (results/benchmark/action_gate_all.md).

python scripts/77_benchmark_exclusions.py --gate results/benchmark/action_gate.json data/benchmark_gate/shard_*.json \
    --summary results/benchmark/action_gate_all.md
"""

import argparse
import csv
import glob
import json
import os

import numpy as np

p = argparse.ArgumentParser()
p.add_argument("--gate", nargs="+", default=["results/benchmark/action_gate.json"])
p.add_argument("--summary", default=None, help="markdown table of every run checked")
p.add_argument("--frames", default="data/benchmark_frames")
p.add_argument("--drift_mm", type=float, default=1.0)
p.add_argument("--out", default="results/benchmark/exclusions.csv")
args = p.parse_args()

rows, runs, changed = [], {}, []
for g in args.gate:
    gate = json.load(open(g))
    for eid, r in gate["runs"].items():
        if eid in runs and runs[eid]["passed"] != r["passed"]:
            changed.append(f"{eid}: {'pass' if runs[eid]['passed'] else 'FAIL'} in {runs[eid]['file']}, {'pass' if r['passed'] else 'FAIL'} in {g}")
        runs[eid] = dict(r, tol=gate["tol"], file=g)
for c in changed:
    print("verdict differs:", c)
for eid, r in sorted(runs.items()):
    if r["role"] == "run" and not r["passed"]:
        worst = max(r["rows"], key=lambda x: x["arm_max_diff"])
        rows.append(dict(policy="oft", episode=eid, scope="run", step="", first_failing_step=r["first_failing"],
                         max_arm_diff=f"{worst['arm_max_diff']:.4f}",
                         reason=f"replay-gate check failed at {r['failing']} of {r['checkpoints']} checkpoints (first step {r['first_failing']}, "
                                f"largest arm action difference {worst['arm_max_diff']:.3f} at step {worst['step']}; tolerance {r['tol']})"))
for policy in ("oft", "pi05"):
    for f in sorted(glob.glob(os.path.join(args.frames, policy, "*.npz"))):
        d = np.load(f)
        for step, v in zip(d["steps"], d["drift_q_mm"]):
            if v > args.drift_mm:
                rows.append(dict(policy=policy, episode=os.path.basename(f)[:-4], scope="frame", step=int(step),
                                 reason=f"replay vs recorded eef {v:.1f} mm in the chunk before this frame"))
with open(args.out, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["policy", "episode", "scope", "step", "first_failing_step", "max_arm_diff", "reason"])
    w.writeheader()
    w.writerows(rows)
print(f"{sum(r['scope'] == 'run' for r in rows)} runs and {sum(r['scope'] == 'frame' for r in rows)} frames excluded -> {args.out}")

if args.summary:
    checked = {e: r for e, r in runs.items() if r["role"] == "run"}
    bad = [e for e, r in checked.items() if not r["passed"]]
    lines = ["# Replay-gate check on every OFT failed run (results/plan_dec05_benchmark.md, amendment 3 A)", "",
             "75_action_gate.py at every recorded query: restore_query, the OFT policy once without noise, its 8 processed actions vs the "
             "recorded ones. A checkpoint passes if the largest arm difference is at most the tolerance (0.05, the replay noise sigma) and the "
             "gripper commands are the same; a run passes if every checkpoint passes. Files: " + ", ".join(args.gate[:1] + ([f"{len(args.gate) - 1} shards"] if len(args.gate) > 1 else [])) + ".", "",
             f"- Runs checked: {len(checked)}; pass: {len(checked) - len(bad)}; FAIL: {len(bad)} ({', '.join(sorted(bad)) or 'none'}).",
             f"- Runs checked twice with a different verdict: {len(changed)}" + (": " + "; ".join(changed) if changed else "."), "",
             "| run | task | checkpoints | failing | first failing step | largest arm difference | median arm difference | lowest hidden cosine | result |",
             "|---|---|---|---|---|---|---|---|---|"]
    for e, r in sorted(checked.items(), key=lambda x: (x[1]["passed"], x[0])):
        a = [x["arm_max_diff"] for x in r["rows"]]
        lines.append(f"| {e} | {r['task']} | {r['checkpoints']} | {r['failing']} | {r['first_failing']} | {max(a):.4f} | {np.median(a):.4f} | "
                     f"{min(x['hidden_cos'] for x in r['rows']):.4f} | {'pass' if r['passed'] else 'FAIL'} |")
    open(args.summary, "w").write("\n".join(lines) + "\n")
    print(f"summary -> {args.summary}")
