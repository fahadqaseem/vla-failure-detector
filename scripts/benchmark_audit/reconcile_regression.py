"""Reproduce script 61's original rows and score the candidate on shared c8+ queries."""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

from reconcile_timing import (MEETING_MODELS, POLICIES, REVISION, SIGNALS, compare_support, load_rows, require,
                              source_file, write_csv)


REPORTS = {"oft": "results/benchmark/oft_gated/main.md", "pi05": "results/benchmark/action_regression/main.md"}


def number(x):
    return "n/a" if x is None else f"{x:.4f}"


def rho(x, y):
    if np.ptp(x) > 0 and np.ptp(y) > 0:
        return float(spearmanr(x, y)[0])
    return None


def error_scores(rows, points):
    pooled, per_episode = [], []
    for eid, row in rows.items():
        selected = [(row["pred"][i], row["target"][i], row["success"]) for i in points[eid] if row["target"][i] is not None]
        pooled.extend(selected)
        if selected and not row["success"]:
            data = np.asarray(selected)
            correlation = rho(data[:, 0], data[:, 1])
            if correlation is not None:
                per_episode.append(correlation)
    pred, target, truth = np.asarray(pooled).T
    truth = truth.astype(bool)
    output = {}
    for name, mask in (("fail", ~truth), ("success", truth), ("all", np.ones(len(pred), dtype=bool))):
        difference = pred[mask] - target[mask]
        output.update({f"{name}_mse": float((difference**2).mean()), f"{name}_mae": float(np.abs(difference).mean()),
                       f"{name}_queries": int(mask.sum())})
    output.update(spearman_fail_pooled=rho(pred[~truth], target[~truth]),
                  spearman_fail_episode_median=float(np.median(per_episode)) if per_episode else None,
                  spearman_fail_episodes=len(per_episode))
    return output


def published(root, policy):
    text = source_file(root, REPORTS[policy]).decode()
    results = {}
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        name, *cells = [part.strip() for part in line.strip("|").split("|")]
        if name in (*SIGNALS, "const") and cells[0] != "missing":
            require(len(cells) == 8, f"Published regression table width changed for {policy}/{name}")
            results[name] = cells
    return results


def reference_form(scores):
    values = [number(scores[f"{part}_{score}"]) for part in ("fail", "success", "all") for score in ("mse", "mae")]
    values += [number(scores["spearman_fail_pooled"]),
               f"{number(scores['spearman_fail_episode_median'])} ({scores['spearman_fail_episodes']})"]
    return values


def report(args):
    rows, checked, generated = [], [], []
    for policy in POLICIES:
        stage = "gt20_gated" if policy == "oft" else "gt20"
        models = {signal: load_rows(args.source / "data" / stage / "regression" / policy / signal / "s0", policy, signal)
                  for signal in (*SIGNALS, "const") if signal != "gru_act_frac" or policy == "pi05"}
        models["jerk_iso"] = load_rows(args.folds / policy / "jerk_iso" / "s0", policy, "jerk_iso")
        reference, _ = compare_support(models, policy)
        for signal, signals in models.items():
            require(all(row["target"] == reference[eid]["target"] and row["K"] == reference[eid]["K"] for eid, row in signals.items()),
                    f"{policy}/{signal}: scoring labels differ")
        original = {eid: list(range(len(row["steps"]))) for eid, row in reference.items()}
        common = {eid: [i for i, step in enumerate(row["steps"]) if step >= 8 and all(
            "signal_observed" not in sig[eid] or sig[eid]["signal_observed"][i] for sig in models.values())] for eid, row in reference.items()}
        table = published(args.source, policy)
        require(set(table) == set(models) - {"jerk_iso"}, f"Original report and known folds differ for {policy}")
        for signal, signals in models.items():
            if signal != "jerk_iso":
                verified = reference_form(error_scores(signals, original))
                require(verified == table[signal], f"Script-61 parity failed at {policy}/{signal}: {verified} vs {table[signal]}")
                checked.append({"policy": policy, "signal": signal, "report": REPORTS[policy]})
            scores = error_scores(signals, common)
            rows.append(dict(policy=policy, signal=signal, **scores))
            if signal in MEETING_MODELS:
                generated.append(dict(policy=POLICIES[policy], signal=MEETING_MODELS[signal], **scores))
    require(len(checked) == 17, "Expected to reproduce 17 usable official rows")
    args.out.mkdir(exist_ok=True, parents=True)
    write_csv(args.out / "regression_c8.csv", rows)
    meta = {"source_commit": REVISION, "official_table_rows_verified": checked, "fields_verified_per_official_row": 8,
            "aggregation": "point-pooled across all held-out tasks and scoreable policy queries, as in 61", "first_step": 8, "rows": rows}
    (args.out / "regression_c8.json").write_text(json.dumps(meta, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    text = ["# Held-out failure-fraction prediction on shared step-8-and-later queries", "",
            "Script 61 pools scoreable query points across held-out tasks. Failed-run targets are measured K20 fractions. Successful-run targets follow the original labels, mostly zero, with the existing short OFT scans retained. Gate-passing OFT failures are the main set. The check reproduced all eight statistic cells on each of the 17 available published c0+ rows before applying the common c8+ grid.", "",
            "| Policy | Signal | Failure MSE | Failure queries | Successful-run MSE | All MSE |",
            "| --- | --- | ---: | ---: | ---: | ---: |"]
    for row in generated:
        text.append(f"| {row['policy']} | {row['signal']} | {number(row['fail_mse'])} | {row['fail_queries']} | "
                    f"{number(row['success_mse'])} | {number(row['all_mse'])} |")
    (args.out / "regression_table.md").write_text("\n".join(text) + "\n", encoding="utf-8")
    print(f"Reproduced {len(checked)} published rows of eight metrics each. Wrote {len(rows)} regression candidate rows.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--folds", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    report(parser.parse_args())
