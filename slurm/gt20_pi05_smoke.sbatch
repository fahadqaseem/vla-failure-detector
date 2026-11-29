#!/bin/bash
#SBATCH --job-name=gt20-pi05-smoke
#SBATCH --partition=reqp
#SBATCH --qos=requeue
#SBATCH --cpus-per-task=8
#SBATCH --mem=48G
#SBATCH --time=02:00:00
#SBATCH --output=logs/%x-%j.out
# Nov 28 smoke test of the Pi0.5 gt20 regression chain. Input = a stand-in 20-replay folder built from the existing Pi0.5 K 4 scans (the
# same 4 replays per checkpoint, every 8), so --target gt20 must give exactly the raw targets. Checks: completeness check passes with
# --gt20_K 4 and fails on the real (unfinished) data/gt20/pi05; gt20 rows == raw rows (target, t50, t70) on held-out task 0 for
# baselines and safe_mlp (--smoke); report and plots run (--min_groups 1) into data/gt20/smoke_pi05/report.
source slurm/common.sh
export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK
S=data/gt20/smoke_pi05; rm -rf $S; mkdir -p $S/input
python - <<'PY' || exit 1
import glob, json, os
scans = {}
for g in ["data/pi05/full_scans/*.json", "data/pi05/perturbed_scans/*.json"]:
    for f in glob.glob(g):
        s = json.load(open(f))
        if "successes" in s:
            scans[s["episode_id"]] = s
n = 0
for line in open("results/gt20/targets_pi05.txt"):
    eid = os.path.splitext(os.path.basename(line.strip()))[0]
    s = scans[eid]
    os.makedirs(f"data/gt20/smoke_pi05/input/{eid}", exist_ok=True)
    for c, succ in zip(s["checkpoints"], s["successes"]):
        if int(c) % 8 == 0:
            json.dump(dict(episode_id=eid, checkpoint=int(c), replays=[dict(seed=0, k=k, success=int(v)) for k, v in enumerate(succ)]),
                      open(f"data/gt20/smoke_pi05/input/{eid}/c{int(c):03d}.json", "w"))
            n += 1
print("stand-in checkpoints", n)
PY
python scripts/70_gt20_complete.py --targets results/gt20/targets_pi05.txt --dir $S/input --K 4 || exit 1
python scripts/70_gt20_complete.py --targets results/gt20/targets_pi05.txt --dir data/gt20/pi05 --progress $S/progress_test.md >/dev/null 2>&1 \
  && { echo "completeness check should fail on the unfinished data/gt20/pi05"; exit 1; } || echo "completeness check fails on data/gt20/pi05, as it should"
for M in baselines safe_mlp; do
  python scripts/60_regression.py --policy pi05 --model $M --held_out 0 --seed 0 --smoke --out $S/raw/pi05 || exit 1
  python scripts/60_regression.py --policy pi05 --model $M --held_out 0 --seed 0 --smoke --target gt20 --gt20_dir $S/input --gt20_K 4 \
    --out $S/gt20/pi05 || exit 1
done
python - <<'PY' || exit 1
import glob, json, os
bad = 0; n = 0
for f in glob.glob("data/gt20/smoke_pi05/raw/pi05/*/s0/g*.json"):
    g = f.replace("/raw/", "/gt20/")
    a = {r["eid"]: r for r in json.load(open(f))["rows"]}
    b = {r["eid"]: r for r in json.load(open(g))["rows"]}
    assert a.keys() == b.keys(), f
    for e in a:
        n += 1
        if any(a[e].get(k) != b[e].get(k) for k in ("target", "t50", "t70", "success")):
            bad += 1
print(f"rows compared {n}, different {bad}")
assert n and not bad
PY
SMOKE=1 O=$S/report ROOT=$S/gt20 REPORT_EXTRA="--min_groups 1" bash slurm/gt20_report_pi05.sbatch || exit 1
ls $S/report/pi05 $S/report/plots_reg_pi05 | head
echo SMOKE PASSED
