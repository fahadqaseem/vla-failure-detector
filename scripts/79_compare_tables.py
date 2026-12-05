"""Compare or merge the tables of 61_regression_report.py (results/plan_dec05_benchmark.md, amendment 3). Login node, text only.

No number is computed here except differences: every value is read from main.md, seeds.md and backup.md written by 61.

--compare: old report folder vs new one (e.g. results/gt20 vs results/benchmark/oft_gated): the new main table, then old -> new per model.
  python scripts/79_compare_tables.py --compare results/gt20 results/benchmark/oft_gated --policy OpenVLA-OFT \
      --out results/benchmark/main_oft_gated.md
--summary: one table per model of one folder (MSE (i) / (ii) / (iii) seed 0 and over seeds, alarm columns of backup.md).
  python scripts/79_compare_tables.py --summary results/benchmark/action_regression --policy Pi0.5 \
      --out results/benchmark/action_regression/summary.md
"""

import argparse
import os

p = argparse.ArgumentParser()
p.add_argument("--compare", nargs=2, metavar=("OLD", "NEW"))
p.add_argument("--summary", metavar="DIR")
p.add_argument("--policy", required=True, help="section / policy name as written by 61 (OpenVLA-OFT or Pi0.5)")
p.add_argument("--out", required=True)
args = p.parse_args()


def section(path, policy):
    """Lines of the '## <policy>' section of main.md (up to the next heading)."""
    lines, out, on = open(path).read().splitlines(), [], False
    for ln in lines:
        if ln.startswith("#"):
            if on:
                break
            on = ln.strip() == f"## {policy}"
        elif on:
            out.append(ln)
    assert out, f"no section {policy} in {path}"
    return out


def table(lines, policy=None):
    """First markdown table in lines -> {model: {column: text}}; with policy, only rows of that policy."""
    rows = [ln for ln in lines if ln.startswith("|")]
    head = [c.strip() for c in rows[0].strip("|").split("|")]
    out = {}
    for ln in rows[2:]:
        r = dict(zip(head, [c.strip() for c in ln.strip("|").split("|")]))
        if policy is None or r.get("policy") == policy:
            out[r["model"]] = r
    return out


def load(d):
    main = section(os.path.join(d, "main.md"), args.policy)
    return dict(kept=next(ln for ln in main if ln.startswith("Kept:")), main_lines=main, main=table(main),
                seeds=table(open(os.path.join(d, "seeds.md")).read().splitlines(), args.policy),
                backup=table(open(os.path.join(d, "backup.md")).read().splitlines(), args.policy))


def arrow(a, b):
    return a if a == b else f"{a} -> {b}"


def first(x):
    return x.split(" (")[0] if x else ""


if args.compare:
    old, new = load(args.compare[0]), load(args.compare[1])
    tab = [ln for ln in new["main_lines"] if ln.startswith("|")]
    lines = [f"# {args.policy}, 20-replay truth, without the runs that fail the replay-gate check (seed 0)", "",
             f"Regression as in {args.compare[0]}/main.md (same models, folds, seeds 0 to 4, report 61_regression_report.py); the only change "
             "is that every run with scope \"run\" in results/benchmark/exclusions.csv is left out of training and evaluation "
             "(results/plan_dec05_benchmark.md, amendment 3 A; gate results in results/benchmark/action_gate_all.md). Full report with seeds, "
             f"backup alarms and per task in {args.compare[1]}/.", "", new["kept"], ""] + tab + [
             "", f"## What changed versus {args.compare[0]}/main.md", "",
             f"- Before: {old['kept']}", f"- Now: {new['kept']}", "",
             "Seed 0 unless marked; seeds = mean over seeds 0 to 4 (seeds.md); alarms from backup.md (alpha 0.025). \"a -> b\" = old -> new.", "",
             "| model | MSE (i) fail | MSE (ii) succ | MSE (iii) all | MSE (iii) seeds | Spearman fail pooled | per episode (n) | timely 50% rule | "
             "timely 70% rule | false alarms on successes |", "|---|---|---|---|---|---|---|---|---|---|"]
    for m, n in new["main"].items():
        o = old["main"].get(m)
        if o is None or "MSE (i) fail" not in n:
            continue
        so, sn, bo, bn = old["seeds"].get(m, {}), new["seeds"].get(m, {}), old["backup"].get(m, {}), new["backup"].get(m, {})
        lines.append(f"| {m} | {arrow(o['MSE (i) fail'], n['MSE (i) fail'])} | {arrow(o['MSE (ii) succ'], n['MSE (ii) succ'])} | "
                     f"{arrow(o['MSE (iii) all'], n['MSE (iii) all'])} | {arrow(first(so.get('MSE (iii) all')), first(sn.get('MSE (iii) all')))} | "
                     f"{arrow(o['Spearman fail pooled'], n['Spearman fail pooled'])} | {arrow(o['per episode (n)'], n['per episode (n)'])} | "
                     f"{arrow(bo.get('timely 50% rule', ''), bn.get('timely 50% rule', ''))} | {arrow(bo.get('timely 70% rule', ''), bn.get('timely 70% rule', ''))} | "
                     f"{arrow(bo.get('false alarms on successes', ''), bn.get('false alarms on successes', ''))} |")
else:
    d = load(args.summary)
    lines = [f"# {args.policy}: every model, failed runs vs successes, and the alarm view", "",
             f"Read from {args.summary}/main.md (seed 0), seeds.md (mean over seeds 0 to 4) and backup.md (seed 0, alpha 0.025) by "
             "79_compare_tables.py; no new runs. (i) scanned checkpoints of failed runs (20-replay truth), (ii) successes (target 0), "
             "(iii) all known points.", "", d["kept"], "",
             "| model | MSE (i) fail | MSE (ii) succ | MSE (iii) all | MSE (i) seeds | MSE (ii) seeds | MSE (iii) seeds | timely 50% rule | "
             "timely 70% rule | false alarms on successes |", "|---|---|---|---|---|---|---|---|---|---|"]
    for m, r in d["main"].items():
        if "MSE (i) fail" not in r or r["MSE (i) fail"] == "missing":
            continue
        s, b = d["seeds"].get(m, {}), d["backup"].get(m, {})
        lines.append(f"| {m} | {r['MSE (i) fail']} | {r['MSE (ii) succ']} | {r['MSE (iii) all']} | {first(s.get('MSE (i) fail'))} | "
                     f"{first(s.get('MSE (ii) succ'))} | {first(s.get('MSE (iii) all'))} | {b.get('timely 50% rule', '')} | "
                     f"{b.get('timely 70% rule', '')} | {b.get('false alarms on successes', '')} |")
    lines += ["", "Seeds columns are empty for models with one seed (const, progress_iso, timer_iso). The noise floor row of main.md is the "
              "error a perfect predictor would still have."]
open(args.out, "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
