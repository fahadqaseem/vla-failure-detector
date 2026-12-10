"""Apply Fahad's two-target held-out budget rule to common, observed c8+ scores."""

import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess

import numpy as np


REVISION = "5ebbe13f5afea6b9ae08886f1581f1745b044767"
SIGNALS = ("gru_phys_frac", "gru_physvla_frac", "safe_lin", "safe_mlp", "safe_lstm", "gru_act_frac", "progress_iso", "timer_iso")
POLICIES = {"oft": "OpenVLA-OFT", "pi05": "Pi0.5"}
RATES = (0.025, 0.05)
TARGETS = ("pnr50", "strict_onset")
MEETING_MODELS = {"jerk_iso": "Command jerk", "gru_phys_frac": "Physical GRU", "gru_physvla_frac": "Physical + VLA GRU",
                  "safe_lin": "SAFE linear", "gru_act_frac": "Action-chunk GRU", "progress_iso": "Progress"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def source_file(root, path):
    return subprocess.check_output(["git", "-c", f"safe.directory={root}", "-C", str(root), "show", f"{REVISION}:{path}"])


def load_rows(folder, policy, signal):
    paths = sorted(folder.glob("g*.json"))
    require(len(paths) == 10, f"Expected ten held-out folds at {folder}")
    rows, fold_ids = {}, set()
    for path in paths:
        fold = json.loads(path.read_text(encoding="utf-8"))
        task = fold["held_out"]
        require((fold["policy"], fold["model"], fold["seed"]) == (policy, signal, 0) and task not in fold_ids,
                f"Wrong or duplicate policy / task / model at {path}")
        fold_ids.add(task)
        for row in fold["rows"]:
            eid = row["eid"]
            require(eid not in rows and row["task"] == task, f"Episode leaks across folds at {path}/{eid}")
            steps, values = row["steps"], row["pred"]
            observed = row.get("signal_observed", [True] * len(steps))
            require(len(steps) == len(values) == len(observed) and steps == list(range(0, len(steps) * 8, 8)), f"Wrong grid at {path}/{eid}")
            require(all(np.isfinite(values)) and all(type(flag) is bool for flag in observed), f"Wrong scores or mask at {path}/{eid}")
            if signal == "jerk_iso":
                require(observed == [step >= 8 for step in steps], f"Jerk observation mask changed: {path}/{eid}")
            rows[eid] = row
    require(fold_ids == set(range(10)), f"Wrong task folds at {folder}")
    return rows


def compare_support(models, policy):
    reference = models["gru_phys_frac"]
    fields = ("task", "source", "success", "steps", "t50", "t70")
    for signal, rows in models.items():
        require(rows.keys() == reference.keys(), f"{policy}/{signal}: episode cohort differs")
        require(all(all(row[field] == reference[eid][field] for field in fields) for eid, row in rows.items()),
                f"{policy}/{signal}: affiliation, checkpoints or target changed")
    counts = Counter("successful" if row["success"] else "failed" for row in reference.values())
    expected = {"oft": (1071, 116), "pi05": (928, 37)}
    require((counts["successful"], counts["failed"]) == expected[policy], f"{policy}: official counts differ")
    return reference, dict(counts)


def score_budget(rows, points, targets, rate, *, count=None):
    successes = [eid for eid, row in rows.items() if row["success"]]
    maxima = {eid: max((rows[eid]["pred"][i] for i in points[eid]), default=-np.inf) for eid in successes}
    budget = int(np.floor(rate * len(successes))) if count is None else count
    threshold = sorted(maxima.values(), reverse=True)[budget]
    alarms = {eid: next((row["steps"][i] for i in points[eid] if row["pred"][i] > threshold), None) for eid, row in rows.items()}
    false_alarms = sum(alarms[eid] is not None for eid in successes)
    output = {"budget": rate, "allowed_false_alarms": budget, "false_alarms": false_alarms,
              "successes": len(successes), "realized_rate": false_alarms / len(successes),
              "threshold": float(threshold) if np.isfinite(threshold) else None,
              "successes_tied_at_threshold": sum(value == threshold for value in maxima.values())}
    for target in TARGETS:
        selected = {eid: values[target] for eid, values in targets.items() if values[target] not in (None, 0)}
        leads = [step - alarms[eid] for eid, step in selected.items() if alarms[eid] is not None and alarms[eid] <= step]
        output[target + "_warning"] = len(leads)
        output[target + "_denominator"] = len(selected)
        output[target + "_median_lead"] = float(np.median(leads)) if leads else None
        output[target + "_reachable"] = sum(any(rows[eid]["steps"][i] <= step for i in points[eid]) for eid, step in selected.items())
    return output


def official_cells(document):
    part = document.split("## Comparison at an equal false-alarm rate", 1)[1].split("## Threshold-free view", 1)[0]
    by_name = {value: key for key, value in POLICIES.items()}
    cells = {}
    for line in part.splitlines():
        if not line.startswith("|") or (items := [value.strip() for value in line.strip("|").split("|")])[0] not in by_name:
            continue
        name, signal, rate, fa, pnr, onset = items
        def parse(value):
            numbers = re.match(r"(\d+)\s*/\s*(\d+)", value)
            lead = re.search(r"median lead (\d+)", value)
            return int(numbers[1]), int(numbers[2]), int(lead[1]) if lead else None
        cells[by_name[name], signal, float(rate.strip("%")) / 100] = (parse(fa), parse(pnr), parse(onset))
    return cells


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def write_meeting_table(path, rows, matched_rows=()):
    text = ["# Shared step-8-and-later operating points", "",
            "Retrospective thresholds chosen on the same official held-out successes for every signal. The table reports realized false alarms, and tied maxima may make these fall below the stated budget. A warning counts at or before the target.", "",
            "| Policy | Signal | Nominal budget | Realized false alarms | PNR50 warnings | Automatic strict onset warnings |",
            "| --- | --- | ---: | ---: | ---: | ---: |"]
    indexed = {(row["policy"], row["budget"], row["signal"]): row for row in rows}
    for policy in POLICIES:
        for budget in RATES:
            for model, label in MEETING_MODELS.items():
                row = indexed.get((policy, budget, model))
                if row is None:
                    continue
                text.append(f"| {POLICIES[policy]} | {label} | {100 * budget:g}% | {row['false_alarms']}/{row['successes']} | "
                            f"{row['pnr50_warning']}/{row['pnr50_denominator']} | {row['strict_onset_warning']}/{row['strict_onset_denominator']} |")
    if matched_rows:
        text += ["", "## Comparison at the false-alarm count attained by jerk", "",
                 "| Policy | Signal | Realized false alarms | PNR50 warnings | Automatic strict onset warnings |",
                 "| --- | --- | ---: | ---: | ---: |"]
        for row in matched_rows:
            if row["signal"] in MEETING_MODELS:
                text.append(f"| {POLICIES[row['policy']]} | {MEETING_MODELS[row['signal']]} | {row['false_alarms']}/{row['successes']} | "
                            f"{row['pnr50_warning']}/{row['pnr50_denominator']} | {row['strict_onset_warning']}/{row['strict_onset_denominator']} |")
    path.write_text("\n".join(text) + "\n", encoding="utf-8")


def run(args):
    official_doc = source_file(args.source, "results/benchmark/two_target_timing.md")
    official_code = source_file(args.source, "scripts/84_two_target_timing.py")
    candidate_csv = source_file(args.source, "results/benchmark/actual_failure_candidates.csv")
    candidates = {(row["policy"], row["episode"]): row for row in csv.DictReader(candidate_csv.decode().splitlines())}
    expected = official_cells(official_doc.decode())
    require(len(expected) == 30, "Pinned official comparison did not contain the expected 30 cells")
    output, matched_to_jerk, cohort, checked = [], [], {}, set()
    for policy in POLICIES:
        source_stage = "gt20_gated" if policy == "oft" else "gt20"
        models = {signal: load_rows(args.source / "data" / source_stage / "regression" / policy / signal / "s0", policy, signal)
                  for signal in SIGNALS if signal != "gru_act_frac" or policy == "pi05"}
        models["jerk_iso"] = load_rows(args.folds / policy / "jerk_iso" / "s0", policy, "jerk_iso")
        reference, counts = compare_support(models, policy)
        targets = {}
        for eid, row in reference.items():
            if row["success"]:
                continue
            candidate = candidates[policy, eid]
            targets[eid] = {"pnr50": row["t50"], "strict_onset": int(candidate["onset_strict"]) if candidate["onset_strict"] else None}
        original = {eid: list(range(len(row["steps"]))) for eid, row in reference.items()}
        current = {eid: [i for i, step in enumerate(row["steps"]) if step >= 8 and all(
            "signal_observed" not in entries[eid] or entries[eid]["signal_observed"][i] for entries in models.values())]
                   for eid, row in reference.items()}
        counts.update(success_tasks=sorted({row["task"] for row in reference.values() if row["success"]}),
                      failure_tasks=sorted({row["task"] for row in reference.values() if not row["success"]}),
                      original_queries=sum(map(len, original.values())), common_queries=sum(map(len, current.values())),
                      no_common_steps=sum(not steps for steps in current.values()))
        cohort[policy] = counts
        for signal, rows in models.items():
            for rate in RATES:
                identity = policy, signal, rate
                if signal != "jerk_iso":
                    before = score_budget(rows, original, targets, rate)
                    observed = ((before["false_alarms"], before["successes"], None),
                        *[(before[key + "_warning"], before[key + "_denominator"], before[key + "_median_lead"]) for key in TARGETS])
                    require(observed == expected[identity], f"Pinned c0+ 84 parity failure: {identity}: {observed} vs {expected[identity]}")
                    checked.add(identity)
                output.append(dict(policy=policy, signal=signal, **score_budget(rows, current, targets, rate)))
        jerk_counts = {row["false_alarms"] for row in output if row["policy"] == policy and row["signal"] == "jerk_iso"}
        for count in sorted(jerk_counts):
            for signal, rows in models.items():
                result = score_budget(rows, current, targets, count / counts["successful"], count=count)
                matched_to_jerk.append(dict(policy=policy, signal=signal, **result))
    require(checked == set(expected), "Some published official operating points were not covered")
    metadata = dict(source_commit=REVISION, original_code_sha256=hashlib.sha256(official_code).hexdigest(),
                    original_report_sha256=hashlib.sha256(official_doc).hexdigest(), original_c0_operating_points_verified=len(checked),
                    evaluation_grid="shared observed c8+ queries per episode", inclusive_warning=True,
                    control_cohort="Official held-out successes from all ten tasks", threshold_estimated_on_test_controls=True,
                    note="Meeting candidate. The official c0+ results are unchanged. A tied score can fall below the allowed alarm count.",
                    cohorts=cohort, rows=output, rows_matched_to_attained_jerk_count=matched_to_jerk)
    args.out.mkdir(exist_ok=True, parents=True)
    (args.out / "matched_c8.json").write_text(json.dumps(metadata, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    write_csv(args.out / "matched_c8.csv", output)
    write_csv(args.out / "matched_to_jerk_count.csv", matched_to_jerk)
    write_meeting_table(args.out / "meeting_table.md", output, matched_to_jerk)
    print(f"Reproduced {len(checked)} published c0+ operating points, then wrote {len(output)} common c8+ candidate rows.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--folds", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    run(parser.parse_args())
