"""Spot-check list for the video check of the automatic onset (results/plan_dec05_benchmark.md, amendment 5 B). CPU, CSV only.

20 failed runs drawn with numpy default_rng(0): 15 OpenVLA-OFT from the 116 kept by the replay-gate check (sorted ids), then 5 Pi0.5 from
its 37 (sorted ids). Writes results/benchmark/spotcheck_20.csv with the automatic onset (any / strict) and every automatic event, plus empty
columns for Fahad: visible_failure_step, matches_auto (yes / no / close), notes.

python scripts/86_spotcheck.py
"""

import argparse
import csv
import os

import numpy as np

p = argparse.ArgumentParser()
p.add_argument("--candidates", default="results/benchmark/actual_failure_candidates.csv")
p.add_argument("--exclusions", default="results/benchmark/exclusions.csv")
p.add_argument("--clips", default="results/benchmark/clips")
p.add_argument("--n", nargs=2, type=int, default=[15, 5], help="OFT, Pi0.5")
p.add_argument("--out", default="results/benchmark/spotcheck_20.csv")
args = p.parse_args()

cand = list(csv.DictReader(open(args.candidates)))
gate_out = {r["episode"] for r in csv.DictReader(open(args.exclusions)) if r["policy"] == "oft" and r["scope"] == "run"}
pools = {"oft": sorted(r["episode"] for r in cand if r["policy"] == "oft" and r["episode"] not in gate_out),
         "pi05": sorted(r["episode"] for r in cand if r["policy"] == "pi05")}
assert len(pools["oft"]) == 116 and len(pools["pi05"]) == 37, {k: len(v) for k, v in pools.items()}
rng = np.random.default_rng(0)
by = {(r["policy"], r["episode"]): r for r in cand}
out = []
for policy, n in zip(("oft", "pi05"), args.n):
    for i in sorted(rng.choice(len(pools[policy]), n, replace=False)):
        r = by[(policy, pools[policy][i])]
        clip = os.path.join(args.clips, f"{policy}_{r['episode']}.mp4")
        assert os.path.exists(clip), clip
        out.append(dict(policy=policy, episode=r["episode"], task=r["task"], clip=clip, t_end=r["t_end"],
                        auto_onset_any_step=r["onset_any"], auto_onset_any_type=r["onset_any_event"],
                        auto_onset_strict_step=r["onset_strict"], auto_onset_strict_type=r["onset_strict_event"],
                        auto_events=r["auto_events"], visible_failure_step="", matches_auto="", notes=""))
with open(args.out, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0]))
    w.writeheader()
    w.writerows(out)
print(f"{len(out)} runs -> {args.out}: " + ", ".join(f"{r['policy']} {r['episode']}" for r in out))
