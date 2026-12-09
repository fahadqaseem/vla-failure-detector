"""Evaluate causal arm-command jerk against the pinned K20 and onset benchmarks."""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess

import numpy as np
from scipy.stats import rankdata
from sklearn.isotonic import IsotonicRegression


PIN = "2324f4a5659358ea5b4a20bddec707a70b568941"
COMMANDS = 24
SIMPLE = ("clock", "progress", "command_jerk")
LEGACY = ("timer_iso", "progress_iso", "gru_phys_frac", "gru_physvla_frac", "safe_lstm")
TARGETS = ("k20", "onset_strict", "onset_any")
WINDOWS = {"whole_grid": (8, 512), "early_full_prefix": (24, 160), "whole_full_prefix": (24, 512)}
ALARM_RATES = (0.025, 0.05)


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def csv_read(path):
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def causal_jerk(actions, step):
    """Higher score means more variation; use only executed arm commands before step."""
    if step < 0 or step > len(actions) or actions.ndim != 2 or actions.shape[1] < 6:
        raise ValueError("Invalid command history or checkpoint")
    arm = actions[max(0, step - COMMANDS):step, :6]
    if len(arm) < 3:
        return np.nan
    return float(np.linalg.norm(np.diff(arm, n=2, axis=0), axis=1).mean())


def source_paths(data, policy, wanted):
    base = data if policy == "oft" else data / "pi05"
    paths = list(base.glob("natural/*/*.npz"))
    if policy == "oft":
        paths.extend(base.glob("perturbed/task0[0145678]/*.npz"))
        gated = base.glob("perturbed_v2/task*")
    else:
        gated = list(base.glob("perturbed/task??")) + list(base.glob("perturbed/task??_s1"))
    for folder in gated:
        if (folder / "GATE_PASS").is_file():
            paths.extend(folder.glob("*.npz"))
    out = {}
    for p in paths:
        if p.stem in wanted:
            require(p.stem not in out, f"Duplicate {policy} archive source: {p.stem}")
            out[p.stem] = p
    require(set(out) == set(wanted), f"Missing registered inputs for {policy}")
    return out


def load_folds(repo, policy, model, exclude_oft=True):
    directory = "gt20_gated" if policy == "oft" and exclude_oft else "gt20"
    folds = {}
    for task in range(10):
        file = repo / "data" / directory / "regression" / policy / model / "s0" / f"g{task}.json"
        fold = json.loads(file.read_text())
        require((fold["policy"], fold["model"], fold["seed"], fold["held_out"]) == (policy, model, 0, task),
                f"Invalid fold metadata: {file}")
        require(all(row["task"] == task for row in fold["rows"]), f"Cross-task row in {file}")
        folds[task] = fold
    return folds


def measured_k20(repo, policy, episode, task, step):
    file = repo / "data/gt20" / policy / episode / f"c{step:03d}.json"
    record = json.loads(file.read_text())
    require((record["episode_id"], record["task_id"], record["checkpoint"]) == (episode, task, step),
            f"Replay identity mismatch: {file}")
    branches = record["replays"]
    require(len(branches) == len({(x["seed"], x["k"]) for x in branches}) == 20,
            f"Unexpected replay roster: {file}")
    for trial in branches:
        require(trial["success"] in (0, 1) and step <= trial["end_step"] <= 720,
                f"Invalid terminal step or label: {file}")

    def key(branch):
        value = f"{PIN}|{policy}|{episode}|{step}|{branch['seed']}|{branch['k']}"
        return hashlib.sha256(value.encode()).hexdigest()

    ordered = sorted(branches, key=key)
    return np.array([1 - np.mean([r["success"] for r in bank]) for bank in (ordered[:10], ordered[10:])])


def extract_episode(repo, policy, path, roster_row, truth):
    episode = path.stem
    task = roster_row["task"]
    success = bool(roster_row["success"])
    phys = repo / "data" / ("physical" if policy == "oft" else "pi05/physical") / f"{episode}.npz"
    with np.load(path, allow_pickle=False) as ep, np.load(phys, allow_pickle=False) as ph:
        steps, actions = ep["query_steps"], ep["actions"]
        length = int(ep["t_end"])
        require(bool(ep["success"]) == success and int(ep["task_id"]) == task, f"Roster mismatch: {episode}")
        require(actions.shape == (length, 7) and np.array_equal(steps, np.arange(0, length, 8)),
                f"Episode cadence or actions mismatch: {episode}")
        require(np.array_equal(ph["query_steps"], steps) and list(steps) == roster_row["steps"],
                f"Physical or archived grid mismatch: {episode}")
        names = ph["names"].tolist()
        eef = ph["x"][:, [names.index(k) for k in ("eef_x", "eef_y", "eef_z")]]
    require(np.isfinite(actions).all() and np.isfinite(eef).all(), f"Nonfinite source signal: {episode}")
    moved = np.r_[True, np.linalg.norm(np.diff(eef, axis=0), axis=1) > 0.01]
    query_index = np.arange(len(steps))
    progress = query_index - np.maximum.accumulate(np.where(moved, query_index, 0))
    jerk = np.array([causal_jerk(actions, int(step)) for step in steps])
    require(np.isnan(jerk[0]) and np.isfinite(jerk[1:]).all(), f"Unexpected jerk availability: {episode}")
    base = repo / "data" if policy == "oft" else repo / "data/pi05"
    data = {"id": episode, "task": task, "success": success, "step": steps, "length": length,
            "group": re.match(r"t\d+_e\d+", episode).group(), "source": path.relative_to(base).parts[0],
            "inputs": dict(zip(SIMPLE, (steps, progress, jerk))), "targets": {}, "events": {}}
    if success:
        return data
    require(truth["manual_onset"] == "" and int(truth["t_end"]) == length and int(truth["task"]) == task,
            f"Unexpected labeled episode metadata: {episode}")
    data["targets"]["k20"] = np.stack([measured_k20(repo, policy, episode, task, int(t)) for t in steps])
    data["events"]["terminal_failure"] = length
    for target in ("t_pnr50", "t_pnr70", "onset_strict", "onset_any"):
        label = truth[target]
        if label == "":
            continue
        onset = int(label)
        data["events"][target] = onset
        if target.startswith("onset"):
            y = (steps >= onset).astype(float)
            data["targets"][target] = np.column_stack((y, y))
    return data


def mask(episode, window):
    low, high = WINDOWS[window]
    return (episode["step"] >= low) & (episode["step"] <= high)


def training_episodes(episodes, task, target, window):
    return [ep for ep in episodes if ep["task"] != task and target in ep["targets"] and mask(ep, window).any()]


def control_maxima(episodes, task, fit_groups, signal, window, transform):
    controls = [ep for ep in episodes if ep["task"] != task and ep["success"] and ep["group"] not in fit_groups]
    return np.array([transform(ep["inputs"][signal][mask(ep, window)]).max()
                     for ep in controls if mask(ep, window).any()])


def trained_scores(episodes, target, signal, window):
    results, calibration = {}, {}
    for task in sorted({ep["task"] for ep in episodes}):
        train = training_episodes(episodes, task, target, window)
        selected = [mask(ep, window) for ep in train]
        x = np.concatenate([ep["inputs"][signal][ix] for ep, ix in zip(train, selected)])
        y = np.concatenate([ep["targets"][target][ix, 0] for ep, ix in zip(train, selected)])
        weight = np.concatenate([np.repeat(1 / ix.sum(), ix.sum()) for ix in selected])
        model = IsotonicRegression(y_min=0, y_max=1, increasing=True, out_of_bounds="clip")
        model.fit(x, y, sample_weight=weight)
        fit_groups = {ep["group"] for ep in train}
        calibration[task] = control_maxima(episodes, task, fit_groups, signal, window, model.predict)
        for ep in episodes:
            if ep["task"] == task and mask(ep, window).any():
                results[ep["id"]] = model.predict(ep["inputs"][signal][mask(ep, window)])
    return results, calibration


def raw_alarm_scores(episodes, target, signal, window):
    scores = {ep["id"]: ep["inputs"][signal][mask(ep, window)] for ep in episodes if mask(ep, window).any()}
    calibration = {}
    for task in sorted({ep["task"] for ep in episodes}):
        groups = {ep["group"] for ep in training_episodes(episodes, task, target, window)}
        calibration[task] = control_maxima(episodes, task, groups, signal, window, np.asarray)
    return scores, calibration


def loss_rank(episodes, scores, target, window):
    by_task = defaultdict(list)
    ranked = defaultdict(list)
    pooled = defaultdict(list)
    for ep in episodes:
        sel = mask(ep, window)
        if target not in ep["targets"] or ep["id"] not in scores or not sel.any():
            continue
        p, y = np.asarray(scores[ep["id"]]).reshape(-1), ep["targets"][target][sel, 1]
        steps = ep["step"][sel]
        require(len(steps) == len(p) == len(y) and np.isfinite(p).all(), f"Score alignment: {ep['id']}")
        loss = np.mean(p**2 - 2*p*y + y)
        by_task[ep["task"]].append((loss, len(y)))
        if len(y) > 1 and np.ptp(p) and np.ptp(y):
            ranked[ep["task"]].append(float(np.corrcoef(rankdata(p), rankdata(y))[0, 1]))
        for step, a, b in zip(steps, p, y):
            pooled[ep["task"], ep["source"], int(step)].append((a, b))
    by_ranking_task = defaultdict(lambda: [0., 0])
    for (task, _, _), values in pooled.items():
        s, y = np.asarray(values).T
        a, b = np.triu_indices(len(values), k=1)
        contrast = y[a] != y[b]
        credit = (1 + np.sign(s[a] - s[b]) * np.sign(y[a] - y[b])) / 2
        by_ranking_task[task][0] += float(credit[contrast].sum())
        by_ranking_task[task][1] += int(contrast.sum())
    concordance = [credits / n for credits, n in by_ranking_task.values() if n]
    return {"task_macro_branch_brier": float(np.mean([np.mean([a for a, _ in v]) for v in by_task.values()])),
            "episode_count": sum(map(len, by_task.values())), "checkpoints": sum(sum(b for _, b in v) for v in by_task.values()),
            "task_count": len(by_task), "within_run_spearman": float(np.mean([np.mean(r) for r in ranked.values()])) if ranked else None,
            "within_run_nonconstant_n": sum(map(len, ranked.values())),
            "same_task_source_step_concordance": float(np.mean(concordance)) if concordance else None,
            "non_tied_reference_pairs": sum(n for _, n in by_ranking_task.values())}


def alarm_scores(episodes, scores, calibration, window, event, rate):
    controls = [ep for ep in episodes if ep["success"] and ep["id"] in scores]
    cases = [ep for ep in episodes if event in ep["events"] and ep["events"][event] > 0 and ep["id"] in scores]
    controls_max = sorted((float(scores[ep["id"]].max()) for ep in controls), reverse=True)
    matched_cut = controls_max[int(rate * len(controls))]
    cutoffs = {}
    for task, values in calibration.items():
        rank = int(np.ceil((len(values) + 1) * (1 - rate)))
        cutoffs[task] = float(np.sort(values)[rank - 1]) if rank <= len(values) else np.inf
    output = []
    for mode in (("realized", "matched") if cutoffs else ("matched",)):
        far = 0
        leads = []
        disabled_controls = disabled_cases = 0
        for ep in controls + cases:
            cutoff = cutoffs[ep["task"]] if mode == "realized" else matched_cut
            if not np.isfinite(cutoff):
                disabled_controls += ep["success"]
                disabled_cases += not ep["success"]
            fired = np.flatnonzero(scores[ep["id"]] > cutoff)
            if ep["success"]:
                far += bool(len(fired))
            elif len(fired):
                first = ep["step"][mask(ep, window)][fired[0]]
                if first < ep["events"][event]:
                    leads.append(ep["events"][event] - first)
        output.append({"mode": mode, "nominal_far": rate, "false_alarms": far, "success_controls": len(controls),
                       "timely": len(leads), "event_cases": len(cases), "median_lead_steps": float(np.median(leads)) if leads else None,
                       "disabled_control_alarms": disabled_controls, "disabled_event_alarms": disabled_cases,
                       "case_with_query_before_event": sum(bool(ep["step"][mask(ep, window)][0] < ep["events"][event])
                                                           for ep in cases)})
    return output


def run(repo, out, jobs):
    commit = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    require(commit == PIN, "Use the exact source checkout pinned with the K20 labels")
    candidates = {(row["policy"], row["episode"]): row for row in csv_read(repo / "results/benchmark/actual_failure_candidates.csv")}
    report = {"pin": commit, "coverage": {}, "metrics": [], "alarms": []}
    for policy in ("oft", "pi05"):
        reference = load_folds(repo, policy, "const")
        tasks = {task for task, fold in reference.items() if any(not row["success"] for row in fold["rows"])}
        roster = {row["eid"]: row for task in tasks for row in reference[task]["rows"]}
        expected = {eid for (p, eid), row in candidates.items() if p == policy and int(row["task"]) in tasks}
        if policy == "oft":
            excluded = {row["episode"] for row in csv_read(repo / "results/benchmark/exclusions.csv")
                        if row["policy"] == "oft" and row["scope"] == "run"}
            expected -= excluded
        require(expected == {eid for eid, row in roster.items() if not row["success"]}, "Unexpected failure roster")
        paths = source_paths(repo / "data", policy, roster)

        def load(eid):
            return extract_episode(repo, policy, paths[eid], roster[eid], candidates.get((policy, eid)))

        with ThreadPoolExecutor(max_workers=jobs) as executor:
            episodes = list(executor.map(load, sorted(roster)))
        print(f"{policy} extracted {len(episodes)} trajectories", flush=True)
        legacy = {}
        for model in LEGACY + (("gru_act_frac",) if policy == "pi05" else ()):
            folds = load_folds(repo, policy, model)
            by_episode = {row["eid"]: row for task in tasks for row in folds[task]["rows"]}
            require(set(by_episode) == set(roster), f"Comparator support differs: {policy}/{model}")
            for ep in episodes:
                row = by_episode[ep["id"]]
                require(list(ep["step"]) == row["steps"] and ep["success"] == row["success"], f"Comparator grid {row['eid']}")
            legacy[model] = {eid: np.asarray(r["pred"], dtype=float).reshape(-1) for eid, r in by_episode.items()}
            require(all(len(legacy[model][eid]) == len(r["steps"]) for eid, r in by_episode.items()),
                    f"Comparator score is not scalar per checkpoint: {policy}/{model}")
        report["coverage"][policy] = {
            "tasks": sorted(tasks), "success": sum(ep["success"] for ep in episodes), "failed": len(expected),
            "failure_events": dict(Counter(event for ep in episodes for event in ep["events"])),
            "events_with_positive_step": dict(Counter(event for ep in episodes for event, t in ep["events"].items() if t > 0)),
            "checkpoints": {str(t): sum(t in ep["step"] for ep in episodes) for t in (0, 8, 16, 24, 160, 512)},
        }
        for window in WINDOWS:
            for target in TARGETS:
                fit_and_controls = {name: trained_scores(episodes, target, name, window) for name in SIMPLE}
                for name, values in legacy.items():
                    scores = {ep["id"]: values[ep["id"]][mask(ep, window)] for ep in episodes if mask(ep, window).any()}
                    fit_and_controls["archived_"+name] = scores, {}
                for name, (scores, calibration) in fit_and_controls.items():
                    row = {"policy": policy, "window": window, "target": target, "signal": name}
                    report["metrics"].append(dict(row, **loss_rank(episodes, scores, target, window)))
                    if name == "command_jerk":
                        raw = {ep["id"]: ep["inputs"][name][mask(ep, window)] for ep in episodes if mask(ep, window).any()}
                        stats = loss_rank(episodes, raw, target, window)
                        report["metrics"][-1].update({f"raw_{k}": v for k, v in stats.items()
                                                     if k.startswith("within_run") or k.endswith("concordance")})
                    events = ("t_pnr50", "t_pnr70", "terminal_failure") if target == "k20" else (target,)
                    for event in events:
                        for far in ALARM_RATES:
                            report["alarms"].extend(dict(row, event=event, **alarm) for alarm in
                                                   alarm_scores(episodes, scores, calibration, window, event, far))
                    if name in SIMPLE:
                        raw, raw_calibration = raw_alarm_scores(episodes, target, name, window)
                        raw_row = dict(row, signal=f"raw_{name}")
                        for event in events:
                            for far in ALARM_RATES:
                                report["alarms"].extend(dict(raw_row, event=event, **alarm) for alarm in
                                                       alarm_scores(episodes, raw, raw_calibration, window, event, far))
        print(f"{policy} scored all windows", flush=True)
    out.mkdir(exist_ok=True, parents=True)
    (out / "summary.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    for label in ("metrics", "alarms"):
        fields = list(dict.fromkeys(key for item in report[label] for key in item))
        with (out / f"{label}.csv").open("w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=fields)
            writer.writeheader()
            writer.writerows(report[label])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()
    run(args.repo, args.out, args.workers)
