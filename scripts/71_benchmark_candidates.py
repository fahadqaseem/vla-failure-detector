"""Actual-failure label candidates (results/plan_dec05_benchmark.md, step 1). Login node is fine: CSV and JSON only.

One row per failed run of regression v2 (results/gt20/targets_<policy>.txt): t_pnr 50 / 70 from the 20 replays (data/gt20, same rules as
60_regression.py), the automatic onset (07_auto_onset.py) and every automatic event, plus empty columns for the manual label.

python scripts/71_benchmark_candidates.py --out results/benchmark/actual_failure_candidates.csv
"""

import argparse
import csv
import glob
import json
import os

from scipy.stats import beta

p = argparse.ArgumentParser()
p.add_argument("--out", default="results/benchmark/actual_failure_candidates.csv")
args = p.parse_args()

ONSETS = {"oft": "results/week3/patterns/auto_onset.csv", "pi05": "results/pi05/onset/auto_onset.csv"}


def recoverable_50(s):
    return beta.ppf(0.25, sum(s) + 0.5, len(s) - sum(s) + 0.5) >= 0.5


def recoverable_70(s):
    return 1 - sum(s) / len(s) < 0.7


def t_pnr(cps, succ, ok_rule):
    """Same as 60_regression.py: first checkpoint from which every later checkpoint is not recoverable; None if the last one is."""
    ok = [ok_rule(s) for s in succ]
    if ok[-1]:
        return None
    i = len(ok) - 1
    while i > 0 and not ok[i - 1]:
        i -= 1
    return cps[i]


def gt20_t_pnr(policy, eid):
    """t_pnr 50 / 70 from the 20 replays of every checkpoint (every 8 steps)."""
    cs = [json.load(open(f)) for f in sorted(glob.glob(f"data/gt20/{policy}/{eid}/c*.json"))]
    assert cs and all(len(c["replays"]) >= 20 for c in cs), f"{eid}: 20-replay truth incomplete"
    cps, succ = [c["checkpoint"] for c in cs], [[r["success"] for r in c["replays"]] for c in cs]
    return t_pnr(cps, succ, recoverable_50), t_pnr(cps, succ, recoverable_70)


cols = ["episode", "policy", "task", "t_end", "t_pnr50", "t_pnr70", "onset_any", "onset_any_event", "onset_strict", "onset_strict_event",
        "n_missed_grasp", "n_drop", "n_stuck", "n_wrong_object", "auto_events", "manual_onset", "manual_type", "notes"]
rows = []
for policy in ("oft", "pi05"):
    onset = {r["episode_id"]: r for r in csv.DictReader(open(ONSETS[policy]))}
    for line in open(f"results/gt20/targets_{policy}.txt"):
        if not line.strip():
            continue
        eid = os.path.splitext(os.path.basename(line.strip()))[0]
        o = onset[eid]
        assert o["success"] == "0", eid
        t50, t70 = gt20_t_pnr(policy, eid)
        rows.append(dict(episode=eid, policy=policy, task=int(o["task_id"]), t_end=int(o["t_end"]), t_pnr50=t50, t_pnr70=t70,
                         **{k: o[k] for k in cols[6:14]}, auto_events=o["events"], manual_onset="", manual_type="", notes=""))
os.makedirs(os.path.dirname(args.out), exist_ok=True)
with open(args.out, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols)
    w.writeheader()
    w.writerows(rows)
for policy in ("oft", "pi05"):
    r = [x for x in rows if x["policy"] == policy]
    print(f"{policy}: {len(r)} failed runs, t_pnr50 = 0 in {sum(x['t_pnr50'] == 0 for x in r)}, t_pnr70 none in "
          f"{sum(x['t_pnr70'] is None for x in r)}, with an automatic event {sum(bool(x['auto_events']) for x in r)}, "
          f"with a strict onset {sum(bool(x['onset_strict']) for x in r)}")
print("written:", args.out)
