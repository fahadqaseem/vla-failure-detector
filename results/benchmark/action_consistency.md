# Action consistency: what exists and what a rerun on the 20-replay labels needs (plan_dec05_benchmark.md, step 3)

## Decision (Fahad, Dec 5; plan amendment 2, B)

- OpenVLA-OFT: NOT APPLICABLE. Its action head is deterministic (L1 regression) and predicts exactly the 8 actions it executes. Chunks
  never overlap, so no step is ever predicted twice and there is nothing to compare; the earlier H = K = 1 fallback (distance between
  successive first actions, 8 steps apart) measures motion, not consistency, and is not used.
- Pi0.5: FailureSpot's own action features computed at every query from the 50-step chunk files (76_action_consistency.py, execution
  horizon 8, EMA beta 0.8): data/pi05/action_consistency/, 1288 episodes (job 43610754). They feed the new regression model gru_act_frac
  (60_regression.py) on the 20-replay score; results in results/benchmark/action_regression/.
- FailureSpot's 0/1 output stays for the actual-failure target, once the manual labels exist.

Inventory below written Dec 5 2026 before the decision (nothing was run for it).

## Code that exists

| piece | what it does |
|---|---|
| third_party/failurespot | FailureSpot's code, used unchanged. Methods: failurespot_mlp / _lstm, actprobe_mlp / _lstm (action probe: action-consistency features, `signals.action_probe_features`), safe_mlp / _lstm, supervised_random_mlp / _lstm, logpzo (GPU). Signals in `signals.compute_action_signals` (chunk overlap consistency, EMA). All methods are binary (label 1 from t_pnr). |
| scripts/29_fs_convert.py | Our episodes to one FailureSpot cache: features_mean, actions, offsets, task, success, t_pnr. Labels come from a per_episode.json (rows of model "progress": eid, task, success, t_pnr, source). OFT: first action of each chunk (H = K = 1). Pi0.5 (`--policy pi05`): the 50-step chunks of 41_pi_chunks.py. |
| scripts/30_fs_run.py | Runs the methods: `--mode own` (its split) or `--mode loto` (leave one task out, our conformal thresholds). |
| scripts/31_fs_report.py | per_episode.json for 13_report.py plus one table (our metrics and FailureSpot's AUROCs). |
| scripts/41_pi_chunks.py, 45_check_chunks.py | All 50 predicted actions of every Pi0.5 query (re-query with the query's flow seed, GPU); check that every episode has its file. |
| scripts/53_curves.py | Uses the FailureSpot and action-probe scores in the timely-alarm curves. |
| slurm/fs_run.sbatch, fs_report.sbatch, pifs_submit.sbatch, pifs_report.sbatch, pifs_chunks.sbatch | Array jobs: one held-out task per array task; logpzo on L40S. |

Results that exist (all on the OLD labels: K 4 scans, 50% rule, binary): results/week3/failurespot (OFT, Oct 30: own, loto, table.md),
results/pi05/failurespot (Pi0.5: own, loto, loto6, table.md, table_all10.md), and the curves in results/curves.
Data caches: data/failurespot/trajectories.npz (OFT), data/pi05/failurespot.npz (Pi0.5). Pi0.5 chunk files: data/pi05/chunks has 1288
files, all 37 Pi0.5 failed runs of the benchmark included, so no new GPU chunk pass is needed for Pi0.5.

## Limits to know

- OpenVLA-OFT predicts only the 8 actions it executes (L1 head, deterministic), so chunks never overlap and FailureSpot's overlap
  consistency is undefined for OFT. 29 falls back to H = K = 1 (distance between successive first actions, 8 steps apart). A real OFT
  action-consistency signal would need new policy queries (for example a query at every step on the replayed states, or with input
  perturbation), which is new GPU work and a design choice to make first.
- FailureSpot and the action probe are classifiers; target (b) as a score (20-replay failure fraction) is a regression target.

## What a rerun on the 20-replay labels needs (both policies)

1. Labels file: a per_episode.json-style list for the regression v2 episodes (OFT 1207, Pi0.5 965) with t_pnr from the 20 replays
   (50% and 70% rules, as in results/benchmark/actual_failure_candidates.csv) and the successes. Small script; 29 then keeps only those
   episodes (it drops unlabelled ones), which also removes the Pi0.5 perturbed_l2 and other folders it globs.
2. Convert (CPU): 29_fs_convert.py with that labels file, once per policy (new cache names, the old caches kept).
3. Run (classification, target (b) as t_pnr): fs_run.sbatch in loto mode, 10 held-out tasks x (mlp group, lstm group) on CPU and
   logpzo on 1 L40S (array %2), then 31_fs_report.py. Same chain as pifs_submit.sbatch, minus the chunk step.
4. Target (b) as a score: either (i) score FailureSpot / action-probe outputs against the 20-replay fraction (Spearman, MSE after
   isotonic mapping) without retraining, or (ii) add the action-consistency features of `compute_action_signals` as one more input group
   in 60_regression.py next to phys / VLA (code change, needs Fahad's OK on the design).
5. Target (a) actual failure: needs the manual labels first (results/benchmark/actual_failure_candidates.csv), then the same steps with
   label 1 from the manual onset.
