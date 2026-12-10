"""Do the replay-gate failures line up with hardware? (results/plan_dec05_benchmark.md, amendment 4 A). CPU, needs sacct.

Per OFT failed run of regression v2: collection array task, node and GPU (sacct), deterministic kernels at collection (array start
after commit 368cf8b, Oct 19 09:40), gate node and GPU (shard of 43613917), verdict; then counts of FAIL per factor with Fisher exact
p-values, and the rerun of 20 failing + 20 passing runs pinned to alh6 (the collection node). Output results/benchmark/gate_hardware.md.

python scripts/81_gate_hardware.py --rerun_job <job id of slurm/bench_gate_alh6.sbatch>
"""

import argparse
import collections
import glob
import json
import os
import subprocess

from scipy.stats import fisher_exact

p = argparse.ArgumentParser()
p.add_argument("--targets", default="results/gt20/targets_oft.txt")
p.add_argument("--gate_job", default="43613917")
p.add_argument("--gate_dir", default="data/benchmark_gate")
p.add_argument("--nshards", type=int, default=17)
p.add_argument("--rerun_job", required=True)
p.add_argument("--rerun_dir", default="data/benchmark_gate_alh6")
p.add_argument("--rerun_runs", default="results/benchmark/gate_rerun_runs.txt")
p.add_argument("--out", default="results/benchmark/gate_hardware.md")
args = p.parse_args()
# collection arrays (sacct and results/LOG.md); array index -> task
COLLECT = {"natural": ("40618606", list(range(10))), "perturbed": ("40624750", list(range(10))),
           "perturbed_v2": ("40741831", [0, 1, 4, 5, 6, 7, 8])}
DET_COMMIT = "368cf8b"


def sacct(job):
    """{array index: (node, gpu type, start)} of a job array."""
    out = subprocess.run(["sacct", "-j", job, "-X", "-n", "-P", "--format=JobID,NodeList,AllocTRES,Start"], capture_output=True, text=True).stdout
    res = {}
    for ln in out.strip().splitlines():
        jid, node, tres, start = ln.split("|")
        gpu = next((t.split(":")[1].split("=")[0] for t in tres.split(",") if t.startswith("gres/gpu:")), "?")
        if jid.split("_")[-1].isdigit():  # pending ranges ([2-4]) have no node yet
            res[int(jid.split("_")[1])] = (node, gpu, start)
    return res


det_time = subprocess.run(["git", "show", "-s", "--format=%cI", DET_COMMIT], capture_output=True, text=True).stdout.strip()[:19]
runs = sorted({os.path.splitext(os.path.basename(x.strip()))[0]: x.strip() for x in open(args.targets) if x.strip()}.items())
gate = {}
for f in sorted(glob.glob(os.path.join(args.gate_dir, "shard_*.json"))):
    gate.update(json.load(open(f))["runs"])
gate_nodes, coll = sacct(args.gate_job), {k: sacct(v[0]) for k, v in COLLECT.items()}
rows = []
for i, (eid, path) in enumerate(runs):
    ds = path.split("/")[1]
    task = int(eid[1:3])
    node, gpu, start = coll[ds][COLLECT[ds][1].index(task)]
    gnode, ggpu, _ = gate_nodes[i % args.nshards]
    r = gate[eid]
    rows.append(dict(eid=eid, ds=ds, task=task, cnode=node, cgpu=gpu, cstart=start, det="yes" if start >= det_time else "no",
                     gnode=gnode, ggpu=ggpu, passed=r["passed"], failing=r["failing"], first=r["first_failing"],
                     arm=max(x["arm_max_diff"] for x in r["rows"])))


def split(key):
    c = collections.defaultdict(lambda: [0, 0])
    for r in rows:
        c[r[key]][0 if r["passed"] else 1] += 1
    return dict(sorted(c.items()))


def fisher(key, value):
    a = sum(1 for r in rows if r[key] == value and not r["passed"]), sum(1 for r in rows if r[key] == value and r["passed"])
    b = sum(1 for r in rows if r[key] != value and not r["passed"]), sum(1 for r in rows if r[key] != value and r["passed"])
    return fisher_exact([a, b])[1]


lines = ["# Replay-gate failures vs hardware (results/plan_dec05_benchmark.md, amendment 4 A)", "",
         f"81_gate_hardware.py. Collection node / GPU from sacct of the collection arrays ({', '.join(f'{k} {v[0]}' for k, v in COLLECT.items())}); "
         f"deterministic GPU kernels at collection = array started after commit {DET_COMMIT} ({det_time}); gate node from sacct of "
         f"{args.gate_job} (run i of the sorted list was in shard i % {args.nshards}).", "",
         f"- Collection: {', '.join(f'{k} on {v}' for k, v in collections.Counter((r['cnode'] + ' ' + r['cgpu']) for r in rows).items())} "
         f"(all {len(rows)} runs). Gate: " + ", ".join(f"{k} {v}" for k, v in sorted(collections.Counter(r['gnode'] + ' ' + r['ggpu'] for r in rows).items())) + ".",
         "- So the GPU type is the same for every collection and every check; only the node and the determinism setting differ.", "",
         "| factor | value | pass | FAIL | FAIL share | Fisher p (this value vs the rest) |", "|---|---|---|---|---|---|"]
for key, name in (("cnode", "collection node"), ("cgpu", "collection GPU"), ("det", "deterministic kernels at collection"),
                  ("gnode", "gate node"), ("ds", "data set"), ("task", "task")):
    for v, (ok, bad) in split(key).items():
        pv = "" if len(split(key)) < 2 else f"{fisher(key, v):.3g}"
        lines.append(f"| {name} | {v} | {ok} | {bad} | {bad / (ok + bad):.2f} | {pv} |")

if {r["eid"] for r in rows if r["det"] == "no"} == {r["eid"] for r in rows if r["ds"] == "natural"}:
    lines += ["", "Deterministic kernels at collection and data set \"natural\" are the same split here (every natural run was collected "
              "before the switch, every perturbed run after), so these two factors cannot be told apart."]
TASK8 = ("Task 8 in its task definition (LIBERO bddl_files/libero_10/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove.bddl, plan amendment 5 C): "
         "it is the only LIBERO-10 task whose two objects to move are two copies of the same object (moka_pot_1 and moka_pot_2, both of type "
         "moka_pot), and both must end in the same small cook region of one stove; every other task moves objects of different types. The file "
         "alone does not show why its runs fail the gate.")
lines += ["", TASK8]

# rerun on alh6
rr = {}
for f in sorted(glob.glob(os.path.join(args.rerun_dir, "shard_*.json"))):
    rr.update(json.load(open(f))["runs"])
want = [x.strip() for x in open(args.rerun_runs) if x.strip()]
rnodes = sacct(args.rerun_job)
by = {r["eid"]: r for r in rows}
fail_now_pass = [e for e in want if e in rr and not by[e]["passed"] and rr[e]["passed"]]
pass_now_fail = [e for e in want if e in rr and by[e]["passed"] and not rr[e]["passed"]]
lines += ["", "## Same check on the collection node (alh6)", "",
          f"Job {args.rerun_job} on " + ", ".join(sorted({f'{n} {g}' for n, g, _ in rnodes.values()})) + f": {len(rr)} of {len(want)} runs "
          f"checked ({sum(not by[e]['passed'] for e in want)} failing and {sum(by[e]['passed'] for e in want)} passing on alh2 to alh5, the "
          "passing ones drawn with default_rng(0)).", "",
          f"- Failing on alh2 to alh5 but passing on alh6: {len(fail_now_pass)} of {sum(not by[e]['passed'] for e in want if e in rr)}"
          + (f" ({', '.join(fail_now_pass)})" if fail_now_pass else "") + ".",
          f"- Passing on alh2 to alh5 but failing on alh6: {len(pass_now_fail)} of {sum(by[e]['passed'] for e in want if e in rr)}"
          + (f" ({', '.join(pass_now_fail)})" if pass_now_fail else "") + ".", "",
          "| run | data set | det. at collection | gate node | verdict there | failing / first / largest arm diff there | verdict on alh6 | "
          "failing / first / largest arm diff on alh6 |", "|---|---|---|---|---|---|---|---|"]
for e in want:
    r, a = by[e], rr.get(e)
    alh6 = "not run" if a is None else ("pass" if a["passed"] else "FAIL")
    adet = "" if a is None else f"{a['failing']} / {a['first_failing']} / {max(x['arm_max_diff'] for x in a['rows']):.4f}"
    lines.append(f"| {e} | {r['ds']} | {r['det']} | {r['gnode']} | {'pass' if r['passed'] else 'FAIL'} | {r['failing']} / {r['first']} / "
                 f"{r['arm']:.4f} | {alh6} | {adet} |")
lines += ["", "## Every run", "", "| run | data set | collection array task, node, GPU, start | det. | gate node, GPU | verdict |",
          "|---|---|---|---|---|---|"]
for r in rows:
    lines.append(f"| {r['eid']} | {r['ds']} | {COLLECT[r['ds']][0]}_{COLLECT[r['ds']][1].index(r['task'])}, {r['cnode']}, {r['cgpu']}, "
                 f"{r['cstart']} | {r['det']} | {r['gnode']}, {r['ggpu']} | {'pass' if r['passed'] else 'FAIL'} |")
open(args.out, "w").write("\n".join(lines) + "\n")
print("\n".join(lines[:40]))
