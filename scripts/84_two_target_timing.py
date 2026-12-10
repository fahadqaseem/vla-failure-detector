"""Two-target timing (results/plan_dec05_benchmark.md, amendment 5 D and E). CPU, reads the existing seed-0 held-out predictions.

For each signal, at a 5% false-alarm budget on successful runs: the share of failures warned before PNR50 (t_pnr 50 > 0) and before the
first automatic strict onset (onset_strict of actual_failure_candidates.csv), with denominators, realized false-alarm rates and median
lead time (target step minus alarm step, over warned runs).

Main rule (ours): threshold per held-out task = conformal quantile (alpha 0.05) of the per-run max score of the cross-fitted training-task
successes (as 61_regression_report.py backup, which uses 0.025); alarm = first query step with a score above it; false alarms = held-out
successes of all 10 tasks with any alarm; warned = alarm at or before the target step.

--branch_defs adds a section with the rules stated on the branch benchmark/dec08-automatic-results (dec09_command_jerk_protocol.md), applied
by this script to our scores: one threshold per policy chosen on the held-out successes of the tasks that have failed runs, allowing at most
floor(0.05 n) of them to alarm; warned = alarm strictly before the target; plus the paired PNR50 vs strict onset counts.

python scripts/84_two_target_timing.py --branch_defs
"""

import argparse
import csv
import glob
import json
import os

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("--roots", nargs=2, default=["data/gt20_gated/regression", "data/gt20/regression"], help="OFT, Pi0.5")
p.add_argument("--candidates", default="results/benchmark/actual_failure_candidates.csv")
p.add_argument("--alpha", type=float, default=0.05)
p.add_argument("--seed", type=int, default=0)
p.add_argument("--branch_defs", action="store_true")
p.add_argument("--out", default="results/benchmark/two_target_timing")
args = p.parse_args()
POLICIES = [("oft", "OpenVLA-OFT", args.roots[0]), ("pi05", "Pi0.5", args.roots[1])]
SIGNALS = ["gru_phys_frac", "gru_physvla_frac", "safe_lin", "safe_mlp", "safe_lstm", "gru_act_frac", "progress_iso", "timer_iso"]
cand = {(r["policy"], r["episode"]): r for r in csv.DictReader(open(args.candidates))}


def load(root, policy, model):
    files = sorted(glob.glob(os.path.join(root, policy, model, f"s{args.seed}", "g*.json")))
    if len(files) < 10:
        return None
    runs = [json.load(open(f)) for f in files]
    return [r for run in runs for r in run["rows"]], {run["held_out"]: [c[1] for c in run["calib"]] for run in runs}


def conformal_threshold(run_maxes, alpha):  # same as 06_train_predictor.py and 61_regression_report.py
    n = len(run_maxes)
    k = int(np.ceil((n + 1) * (1 - alpha)))
    return np.inf if k > n else float(np.sort(run_maxes)[k - 1])


def first_above(r, thr):
    return next((s for s, v in zip(r["steps"], r["pred"]) if v > thr), None)


def targets(policy, rows):
    """{eid: (t50, onset_strict)} for the failed runs (None where not defined)."""
    out = {}
    for r in rows:
        if not r["success"]:
            c = cand[(policy, r["eid"])]
            out[r["eid"]] = (r["t50"], int(c["onset_strict"]) if c["onset_strict"] else None)
    return out


def score(alarm, tg, strict):
    """Per target: (warned, denominator, median lead)."""
    res = []
    for j in (0, 1):
        ok = [e for e, t in tg.items() if t[j] not in (None, 0)]
        lead = [tg[e][j] - alarm[e] for e in ok if alarm[e] is not None and (alarm[e] < tg[e][j] if strict else alarm[e] <= tg[e][j])]
        res.append((len(lead), len(ok), float(np.median(lead)) if lead else None))
    return res


results, branch, info = {}, {}, {}
for policy, pname, root in POLICIES:
    for m in SIGNALS:
        d = load(root, policy, m)
        if d is None:
            continue
        rows, calib = d
        tg = targets(policy, rows)
        succ = [r for r in rows if r["success"]]
        thr = {g: conformal_threshold(np.array(c), args.alpha) for g, c in calib.items()}
        alarm = {r["eid"]: first_above(r, thr[r["task"]]) for r in rows}
        fa = sum(alarm[r["eid"]] is not None for r in succ)
        results[(policy, m)] = dict(fa=fa, n_succ=len(succ), t=score(alarm, tg, strict=False))
        info[policy] = dict(n_fail=len(tg), t50_0=sum(t[0] == 0 for t in tg.values()), t50_none=sum(t[0] is None for t in tg.values()),
                            no_strict=sum(t[1] is None for t in tg.values()), tasks=sorted({r["task"] for r in rows if not r["success"]}))
        if args.branch_defs:
            ctrl = [r for r in succ if r["task"] in info[policy]["tasks"]]
            mx = np.sort([max(r["pred"]) for r in ctrl])[::-1]
            k = int(np.floor(args.alpha * len(ctrl)))
            thr_b = float(mx[k])  # alarm only above the (k + 1)-th largest control max: at most k controls alarm (fewer with ties)
            alarm_b = {r["eid"]: first_above(r, thr_b) for r in rows}
            branch[(policy, m)] = dict(fa=sum(alarm_b[r["eid"]] is not None for r in ctrl), n_succ=len(ctrl), t=score(alarm_b, tg, strict=True))


def cell(w, n, lead):
    return f"{w} / {n} ({100 * w / n:.0f}%)" + (f", median lead {lead:.0f}" if lead is not None else "") if n else "n/a"


L = ["# Two-target timing: warnings before PNR50 and before the first automatic strict onset (plan amendment 5 D)", "",
     f"84_two_target_timing.py. Seed-0 held-out predictions of the 20-replay regression (OFT: {args.roots[0]}, the 116 failures kept by "
     f"the replay-gate check; Pi0.5: {args.roots[1]}, 37 failures); nothing refit. Threshold per held-out task = conformal quantile (alpha "
     f"{args.alpha}) of the per-run max score of the cross-fitted training-task successes. Alarm = first query step above it. Warned = alarm "
     "at or before the target step. Lead = target step minus alarm step (policy steps), median over warned runs. False alarms = held-out "
     "successes (all 10 tasks) with any alarm.", ""]
for policy, pname, _ in POLICIES:
    i = info[policy]
    L.append(f"- {pname}: {i['n_fail']} failures (tasks {', '.join(map(str, i['tasks']))}). PNR50 denominator = t_pnr 50 > 0 "
             f"({i['t50_0']} runs with t_pnr 50 = 0 and {i['t50_none']} without one are left out). Strict onset denominator = runs with a "
             f"strict onset ({i['no_strict']} have none: only stuck events or no event).")
L += ["", "| policy | signal | realized false alarms on successes | warned before PNR50 | warned before strict onset |", "|---|---|---|---|---|"]
for (policy, m), r in results.items():
    L.append(f"| {dict((a, b) for a, b, _ in POLICIES)[policy]} | {m} | {r['fa']} / {r['n_succ']} ({100 * r['fa'] / r['n_succ']:.1f}%) | "
             f"{cell(*r['t'][0])} | {cell(*r['t'][1])} |")
L += ["", "gru_act_frac exists for Pi0.5 only (OFT has no overlapping action chunks). The conformal threshold targets 5% on held-out "
      "tasks; the realized rate is the column next to it and can be above or below 5%.", "", "Figure: two_target_timing.png."]

if args.branch_defs:
    L += ["", "## Same scores under the branch benchmark/dec08-automatic-results rules (plan amendment 5 E)", "",
          "One threshold per policy on the held-out successes of the tasks that have failed runs (at most floor(0.05 n) of them alarm; "
          "fewer with tied maxima); warned = alarm strictly before the target. Only for comparing with the branch's numbers.", "",
          "| policy | signal | false alarms on successes of the failure tasks | warned before PNR50 | warned before strict onset |",
          "|---|---|---|---|---|"]
    for (policy, m), r in branch.items():
        if m in ("gru_physvla_frac", "progress_iso", "timer_iso"):
            L.append(f"| {dict((a, b) for a, b, _ in POLICIES)[policy]} | {m} | {r['fa']} / {r['n_succ']} | {cell(*r['t'][0])} | "
                     f"{cell(*r['t'][1])} |")
    L += ["", "Paired timing (actual_failure_candidates.csv, failures with t_pnr 50 > 0 and a strict onset): strict onset before / at / "
          "after t_pnr 50.", ""]
    for policy, pname, root in POLICIES:
        rows, _ = load(root, policy, "timer_iso")
        tg = [t for t in targets(policy, rows).values() if t[0] not in (None, 0) and t[1] is not None]
        L.append(f"- {pname}: {len(tg)} runs; onset before t_pnr 50: {sum(o < t for t, o in tg)}, same step: {sum(o == t for t, o in tg)}, "
                 f"after: {sum(o > t for t, o in tg)}.")

os.makedirs(os.path.dirname(args.out), exist_ok=True)
open(args.out + ".md", "w").write("\n".join(L) + "\n")
print("\n".join(L))

# figure: two panels, one bar per signal and policy (share warned), labels k / n and the realized false-alarm rate
COL = {"oft": "#257de0", "pi05": "#f47230"}
fig, axes = plt.subplots(1, 2, figsize=(12, 5.2), sharey=True)
for j, (ax, title) in enumerate(zip(axes, ["Warned before PNR50", "Warned before first automatic strict onset"])):
    y = np.arange(len(SIGNALS))
    for k, (policy, pname, _) in enumerate(POLICIES):
        for i, m in enumerate(SIGNALS):
            r = results.get((policy, m))
            if r is None:
                continue
            w, n, lead = r["t"][j]
            yy = i - (k - 0.5) * 0.38
            ax.barh(yy, w / n, height=0.34, color=COL[policy], label=pname if i == 0 else None)
            ax.text(w / n + 0.01, yy, f"{w}/{n}, FA {100 * r['fa'] / r['n_succ']:.1f}%" + (f", lead {lead:.0f}" if lead is not None else ""),
                    va="center", fontsize=7.5, color="#333333")
    ax.set_yticks(np.arange(len(SIGNALS)))
    ax.set_yticklabels(SIGNALS)
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ax.set_xlabel("share of failures warned (5% false-alarm target on successes)")
    ax.set_title(title, fontsize=11)
    ax.grid(axis="x", color="#e5e5e5", lw=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
h, lab = axes[0].get_legend_handles_labels()
seen = {}
for hh, ll in zip(h, lab):
    seen.setdefault(ll, hh)
axes[1].legend(seen.values(), seen.keys(), loc="upper right", frameon=False)
fig.suptitle("Two targets, seed-0 held-out scores (OFT: 116 gated failures, Pi0.5: 37); label = warned / denominator, realized "
             "false alarms, median lead (steps)", fontsize=9)
fig.tight_layout()
fig.savefig(args.out + ".png", dpi=130)
