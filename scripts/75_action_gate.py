"""Replay-gate check at every checkpoint (results/plan_dec05_benchmark.md, amendment 2, A). OpenVLA-OFT, GPU.

For each run and every recorded query: restore_query, ask the policy once (no noise), process its 8 actions as rollout does and compare
them with the recorded actions of those 8 steps; compare the hidden state (mean over the 56 action tokens) with the recorded features_mean.
A checkpoint passes if the largest arm difference (6 dims, 8 actions) is at most --tol (0.05, the replay noise sigma) and the 8 gripper
commands are equal. A run passes if every checkpoint passes.

python scripts/75_action_gate.py --runs t09_e25_n0 t05_e20_p0 --controls t00_e00_p0_s1 t04_e00_p0_s2
python scripts/75_action_gate.py --runs_file results/gt20/targets_oft.txt --shard 0 --nshards 17 --out data/benchmark_gate/shard_00
  (amendment 3: every OFT failed run of regression v2, run i of the sorted list goes to shard i % nshards)
"""

import argparse
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np  # noqa: E402

from pnr.sim import MODEL_FAMILY, Policy, make_task, process_action, restore_query  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("--runs", nargs="+", default=[])
p.add_argument("--runs_file", default=None, help="text file, one episode path or id per line (added to --runs)")
p.add_argument("--shard", type=int, default=0)
p.add_argument("--nshards", type=int, default=1)
p.add_argument("--controls", nargs="+", default=[])
p.add_argument("--tol", type=float, default=0.05)
p.add_argument("--out", default="results/benchmark/action_gate")
args = p.parse_args()
if args.runs_file:
    args.runs += [os.path.splitext(os.path.basename(x.strip()))[0] for x in open(args.runs_file) if x.strip()]
args.runs = sorted(set(args.runs))[args.shard::args.nshards]

policy = Policy()
res = {}
for eid in args.runs + args.controls:
    f = [g for d in ("natural", "perturbed", "perturbed_v2") for g in glob.glob(f"data/{d}/*/{eid}.npz")][0]
    ep = dict(np.load(f, allow_pickle=True))
    env, desc, _ = make_task(int(ep["task_id"]))
    rows = []
    for qi, t in enumerate(int(s) for s in ep["query_steps"]):
        obs = restore_query(env, ep, qi)
        chunk = np.array([process_action(np.array(a, dtype=np.float64, copy=True), MODEL_FAMILY) for a in policy.act(obs, desc)])
        rec = ep["actions"][t:t + len(chunk)]
        chunk = chunk[: len(rec)]  # the last chunk may be cut by t_end
        arm = float(np.abs(chunk[:, :6] - rec[:, :6]).max())
        grip_same = bool(np.array_equal(np.sign(chunk[:, 6]), np.sign(rec[:, 6])))
        h, h_rec = policy.last_features().mean(0), ep["features_mean"][qi].astype(np.float32)
        cos = float(h @ h_rec / (np.linalg.norm(h) * np.linalg.norm(h_rec)))
        rows.append(dict(step=t, arm_max_diff=arm, gripper_same=grip_same, hidden_cos=cos, ok=arm <= args.tol and grip_same))
    env.close()
    bad = [r for r in rows if not r["ok"]]
    res[eid] = dict(role="run" if eid in args.runs else "control", task=int(ep["task_id"]), checkpoints=len(rows), failing=len(bad),
                    first_failing=bad[0]["step"] if bad else None, passed=not bad, rows=rows)
    print(f"{eid}: {len(rows) - len(bad)} of {len(rows)} checkpoints pass, largest arm difference "
          f"{max(r['arm_max_diff'] for r in rows):.4f}, lowest hidden cosine {min(r['hidden_cos'] for r in rows):.4f}", flush=True)

os.makedirs(os.path.dirname(args.out), exist_ok=True)
json.dump(dict(tol=args.tol, runs=res), open(args.out + ".json", "w"), indent=1)
lines = ["# Replay-gate check at every checkpoint (OpenVLA-OFT)", "",
         f"75_action_gate.py: restore_query at every recorded query, the policy once without noise, its 8 processed actions vs the recorded "
         f"ones. A checkpoint passes if the largest arm difference is at most {args.tol} (replay noise sigma) and the gripper commands are "
         "the same; a run passes if every checkpoint passes. Hidden cosine = recorded vs re-computed features_mean.", "",
         "| run | role | task | checkpoints | failing | first failing step | largest arm difference | median arm difference | lowest hidden cosine | result |",
         "|---|---|---|---|---|---|---|---|---|---|"]
for eid, r in res.items():
    a = [x["arm_max_diff"] for x in r["rows"]]
    lines.append(f"| {eid} | {r['role']} | {r['task']} | {r['checkpoints']} | {r['failing']} | {r['first_failing']} | {max(a):.4f} | "
                 f"{np.median(a):.4f} | {min(x['hidden_cos'] for x in r['rows']):.4f} | {'pass' if r['passed'] else 'FAIL'} |")
for eid, r in res.items():
    if not r["passed"]:
        lines += ["", f"{eid} failing checkpoints (step: arm difference, gripper same, hidden cosine): "
                  + ", ".join(f"{x['step']}: {x['arm_max_diff']:.3f}, {x['gripper_same']}, {x['hidden_cos']:.3f}" for x in r["rows"] if not x["ok"])]
open(args.out + ".md", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
