"""Pi0.5 action-consistency features at every query (results/plan_dec05_benchmark.md, amendment 2, B). CPU.

FailureSpot's own code (third_party/failurespot, `signals.compute_action_signals`, unchanged) on the 50-step chunks of 41_pi_chunks.py
(data/pi05/chunks/<eid>.npz, chunks (n_queries, 50, 7)): execution horizon 8 (Pi0.5 executes 8 of 50), EMA beta 0.8 (its pi0.yaml).
Six values per query, in the order of its action probe (`action_probe_features`): consistency, consistency EMA, full magnitude, its EMA,
executed magnitude, its EMA. Consistency at query k = mean distance between the unexecuted part of chunk k - 1 (steps 8 to 15) and the
first 8 steps of chunk k, i.e. two predictions of the same 8 steps; 0 at query 0. OpenVLA-OFT: not applicable (one prediction per step).

python scripts/76_action_consistency.py --out data/pi05/action_consistency
"""

import argparse
import glob
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "third_party", "failurespot", "src"))
from failurespot.signals import compute_action_signals  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("--chunks", default="data/pi05/chunks")
p.add_argument("--execution_horizon", type=int, default=8)
p.add_argument("--beta", type=float, default=0.8)
p.add_argument("--out", default="data/pi05/action_consistency")
args = p.parse_args()
os.makedirs(args.out, exist_ok=True)
files = sorted(glob.glob(os.path.join(args.chunks, "*.npz")))
cons = []
for f in files:
    c = np.load(f)["chunks"].astype(np.float32)
    s = compute_action_signals(c, args.execution_horizon, args.beta)
    x = np.stack([s.consistency, s.consistency_ema, s.full_magnitude, s.full_magnitude_ema, s.executed_magnitude, s.executed_magnitude_ema], -1)
    np.savez(os.path.join(args.out, os.path.basename(f)), x=x.astype(np.float32))
    cons.append(s.consistency[1:])
cons = np.concatenate(cons)
print(f"{len(files)} episodes, {len(cons)} queries after the first: consistency median {np.median(cons):.4f}, "
      f"90th percentile {np.percentile(cons, 90):.4f}, max {cons.max():.4f} -> {args.out}")
