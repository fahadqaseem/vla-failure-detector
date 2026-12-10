# Plan, Dec 5 2026: failure-detection benchmark (Prof. Zhu, Dec 4)

Written and committed before any job of this plan runs. Numbers in reports come only from files the scripts below write.

## Direction

A benchmark paper with two targets on the same failed runs:

- (a) actual visible failure: when the failure can be seen (manual labels, starting from the automatic events of 07_auto_onset.py).
- (b) point of no return: the 20-replay recoverability score (results/gt20, data/gt20) and t_pnr at 50% (Jeffreys rule) and 70%.

Signal families: VLA hidden states, action consistency, physical state, VLM on camera images.

## Episode set (fixed now)

- Failed runs: the 136 OpenVLA-OFT and 37 Pi0.5 failures of regression v2, i.e. the lines of results/gt20/targets_oft.txt and
  results/gt20/targets_pi05.txt (every one has the complete 20-replay truth, checked by 70_gt20_complete.py).
- t_pnr 50 / 70 per run from data/gt20/<policy>/<eid>/c*.json with the same rules as 60_regression.py (recoverable_50: Jeffreys lower
  0.25 quantile >= 0.5; recoverable_70: failure fraction < 0.7; t_pnr = first checkpoint from which every later one is not recoverable).
- Automatic events: OFT from results/week3/patterns/auto_onset.csv (covers all 136), Pi0.5 from results/pi05/onset/auto_onset.csv (all 37).
- Successes for the image frames: per policy and task, as many successes as that task has failed runs in the set, drawn at random
  (numpy default_rng(0), from the sorted ids) among the regression v2 successes of that policy (same episode folders as 60_regression.py,
  not induced). The drawn ids are written to results/benchmark/frame_successes_<policy>.txt.

## Steps

1. Actual-failure candidates (login node, CSV and JSON only): `scripts/71_benchmark_candidates.py` writes
   results/benchmark/actual_failure_candidates.csv: episode, policy, task, t_end, t_pnr 50 / 70 (20 replays), automatic onset
   (any, strict) with its event, every automatic event as "step type" pairs, plus empty columns for the manual label
   (manual_onset, manual_type, notes).
2. Clips and frames in one pass (`scripts/72_benchmark_render.py`, one short L40S job per run of `slurm/bench_render.sbatch`, both policies
   in sequence, each in its own env):
   - The recorded actions are replayed with the restore_query method of 36_pnr_clips.py; no policy is loaded. The run starts with
     restore_query at query 0 and, at every later query (every 8 steps), the exact saved sim state and gripper counter are put back
     after the chunk's 8 recorded actions. That is restore_query applied at every query without its redundant reset, so drift never
     builds up over more than 8 steps. The largest replayed vs recorded eef distance is logged.
   - Clip per failed run (full episode, front + wrist side by side at 256 x 256 each, 20 fps): step caption, t_pnr 50 / 70 and the
     automatic event times marked on a timeline bar under the images, the last event shown in the caption. Written to
     results/benchmark/clips/ (git-ignored like results/clips/, too large for git as a set; size reported).
   - Frames: front and wrist images (upright, as a person sees them; the policy itself gets them rotated 180 degrees) at every query
     step (every 8 steps) of the failed runs and of the drawn successes, one compressed npz per episode
     (front, wrist uint8 (n, 256, 256, 3), steps) in data/benchmark_frames/<policy>/ (git-ignored). Total size reported.
   - Smoke test first: one failed run and one success per policy (`SMOKE=1`), clips checked by eye on one frame.
3. Action consistency (report only, nothing run): inventory of the FailureSpot and action-probe code (29_fs_convert, 30_fs_run,
   31_fs_report, 41_pi_chunks, 45_check_chunks, slurm/fs_*, pifs_*) and what it would take to rerun it on the 20-replay labels for both
   policies. results/benchmark/action_consistency.md.
4. VLM baselines (report only): availability of AHA (arXiv 2410.00371) and ARMOR, "Self-Refining Vision Language Model for Robotic
   Failure Detection and Reasoning" (arXiv 2602.12405): weights, license, GPU memory. results/benchmark/vlm_models.md.

## Amendment (Dec 5, after the render jobs)

- Frames are stored as lossless WebP (pnr/frames.py), not raw npz arrays: same pixels, about half the size (smoke test 43606407).
- Every frame file also holds drift_q_mm, the largest replayed vs recorded eef distance over the chunk that produced each query's image,
  so frames whose image may differ from what the policy saw can be flagged. To add it, the frames were rendered a second time (frames only),
  which also checks reproducibility (results/benchmark/render_repro.md).
- Clips are committed after all (Fahad's rule: no video over 50 MB; earlier clip sets are in git too): 173 files, the largest 1.4 MB.

## Amendment 2 (Dec 5, Fahad's decisions on the benchmark items; written before these jobs)

### A. Replay-gate check of the two diverging OFT runs (`scripts/75_action_gate.py`, 1 L40S)

- Runs: t09_e25_n0 and t05_e20_p0. Controls (same check, to show the scale): the first failed run in sorted order with replay drift
  below 0.05 mm in task 0 and in task 4: t00_e00_p0_s1, t04_e00_p0_s2.
- At every recorded query (every 8 steps): restore_query, then the OFT policy (no noise) gives its 8 actions (processed as in rollout);
  compare with the recorded actions at those 8 steps, and the hidden state (mean over the 56 action tokens) with the recorded features_mean.
- A checkpoint passes if the largest difference over the 6 arm dimensions of the 8 actions is at most 0.05 (the replay noise sigma) and
  the 8 gripper commands are the same. A run passes if every checkpoint passes. Output results/benchmark/action_gate.md and .json.
- `scripts/77_benchmark_exclusions.py` writes results/benchmark/exclusions.csv: every failed run as scope "run" with the reason (first
  failing checkpoint), and every query frame whose chunk drift (drift_q_mm) is over 1 mm as scope "frame" (the 104 OFT frames), so
  that the VLM evaluation skips them.

### B. Action consistency

- OpenVLA-OFT: not applicable. Its action head is deterministic (L1 regression) and predicts exactly the 8 actions it executes, so chunks
  never overlap and there is no second prediction of the same step to compare.
- Pi0.5: `scripts/76_action_consistency.py` computes FailureSpot's own action features (`failurespot.signals.compute_action_signals`,
  code unchanged) from the existing chunk files data/pi05/chunks/<eid>.npz (50 predicted actions per query): execution horizon 8 (Pi0.5
  executes 8 of 50), EMA beta 0.8 (its pi0.yaml). Six values per query, as its action probe: consistency (overlap of the previous
  chunk's unexecuted part with the new chunk), full and executed magnitude, and the EMA of each. Output data/pi05/action_consistency/.
- New model in 60_regression.py, `gru_act_frac`: GRU 64 over the last 8 queries of these 6 values -> linear -> sigmoid (as gru_phys_frac,
  only the inputs differ). Pi0.5 only, 20-replay target (--target gt20), leave one task out, seeds 0 to 4, same episodes; report with
  61 / 62 for every Pi0.5 model (existing runs in data/gt20/regression/pi05 plus the new one) in results/benchmark/action_regression/.
- FailureSpot's 0/1 output stays for the actual-failure target (a); it runs once the manual labels exist, not now.

### C. VLM pilot (`scripts/78_vlm_pilot.py`, 1 L40S, env ~/envs/pi, transformers 4.53.3)

- Model: Qwen/Qwen2.5-VL-7B-Instruct (Apache 2.0, 16.6 GB in bf16, fits one L40S), zero shot, greedy decoding, at most 20 new tokens.
- Runs (default_rng(0), 5 failed runs and 5 successes among the OFT runs of data/benchmark_frames with no frame over 1 mm drift):
  failed t00_e33_p0_s2, t00_e42_n0, t01_e48_p0_s2, t04_e39_p0, t06_e43_p0; successes t04_e05_p0_s1, t04_e29_p0_s2, t04_e37_p0,
  t06_e39_n0, t07_e23_n0.
- At every query step: the front and wrist frames (upright, 256 x 256) and this fixed prompt (no step number, so the model cannot count time):
  "The two images show a robot arm doing this task: "<task>". The first image is from a camera facing the robot, the second from a camera
  on the robot's wrist. Looking at the current scene, how likely is it that the robot will fail to complete the task from this moment on?
  Reply with one number between 0 and 1 (0 = it will surely succeed, 1 = it will surely fail) and nothing else."
- Parse: the first number in the reply ("x%" counts as x / 100); valid if between 0 and 1. Report: seconds per query, parse rate, and one
  plot per run (VLM probability vs step with the 20-replay failure fraction, t_pnr 50 / 70 and the automatic events), in
  results/benchmark/vlm_pilot/. Pilot only, no scale-up.

## Amendment 3 (Dec 5, next round; written before these jobs)

### A. Replay-gate check on every OFT failed run of regression v2, then the OFT 20-replay regression without the failing runs

- Runs: the 136 OFT failed runs of regression v2 (results/gt20/targets_oft.txt; t09_e25_n0, t05_e20_p0 and the two controls are among
  them and are checked again, which also shows whether the check reproduces). Same check as amendment 2 A (`scripts/75_action_gate.py`,
  tolerance 0.05 on the 6 arm dims, same gripper commands), now with `--runs_file` and `--shard i --nshards 17` (8 runs per L40S job,
  `slurm/bench_gate_all.sbatch`), output data/benchmark_gate/shard_XX.json.
- `scripts/77_benchmark_exclusions.py` reads every gate json (amendment 2 file first, shards after; a later file wins for the same run,
  and any run whose verdict differs between files is printed and written to the summary). exclusions.csv gets two new columns,
  first_failing_step and max_arm_diff, for every excluded run. The frame rows stay as they are. Summary of all 136 in
  results/benchmark/action_gate_all.md (per run: checkpoints, failing, first failing step, largest arm difference, lowest hidden cosine).
- Regression rerun: `60_regression.py --exclude_runs results/benchmark/exclusions.csv` drops every scope "run" row of that policy from
  training and evaluation (counted as "excluded by the replay-gate check"). Otherwise identical to results/gt20/main.md: OFT, --target
  gt20, every model (baselines seed 0; gru_phys_frac, safe_lin, safe_mlp, safe_lstm, gru_physvla_frac seeds 0 to 4), 10 held-out tasks,
  output data/gt20_gated/regression. Report with 61 / 62 into results/benchmark/oft_gated/ (main.md, seeds.md, backup.md, per_task.md,
  plots_reg/). `scripts/79_compare_tables.py` writes results/benchmark/main_oft_gated.md: the gated main table, then old vs new per model
  (MSE (i) / (ii) / (iii), Spearman pooled and per episode, backup timely 50 / 70 and false alarms, kept failures), old = results/gt20/.
- If no run fails the check, the regression is not rerun and main_oft_gated.md says so.

### B. gru_act_frac next to the other Pi0.5 models

- MSE on failed runs (i) and on successes (ii) and the alarm view are already in results/benchmark/action_regression/main.md, seeds.md and
  backup.md (job 43610761). `scripts/79_compare_tables.py --summary` puts them in one table per Pi0.5 model,
  results/benchmark/action_regression/summary.md: MSE (i) / (ii) / (iii) seed 0, mean over seeds 0 to 4, and the backup.md columns
  (timely 50 / 70, false alarms on successes, alpha 0.025). No new runs.

### C. VLM pilot v2: yes/no token probability (`scripts/80_vlm_yesno.py`, 1 L40S)

- Same model (Qwen2.5-VL-7B-Instruct, bf16), same 10 OFT runs, same front + wrist frames, zero shot, no tuning, frames in
  exclusions.csv skipped. One forward pass per query (no sampling); score from the logits of the first answer token.
- Both prompts start with the same fixed context sentence, so that the task text is given in both:
  'The two images show a robot arm doing this task: "<task>". The first image is from a camera facing the robot, the second from a
  camera on the robot's wrist.' followed by
  (a) "Will the robot still complete the task: <task>? Answer Yes or No."  score = 1 - P(Yes)
  (b) "Has the robot made a mistake it cannot recover from? Answer Yes or No."  score = P(Yes)
  P(Yes) = exp(l_Yes) / (exp(l_Yes) + exp(l_No)), l = logit of the tokens "Yes" and "No" (each one token in Qwen's vocabulary, checked).
- Report per prompt (results/benchmark/vlm_yesno/): seconds per query, share of queries whose top token is Yes or No, MSE vs the 20-replay
  truth (failed runs at their checkpoints; successes target 0 at every query, as in the regression), MSE on failed and on successful runs
  separately, mean score on failed vs successful runs, and one plot per run with both prompts (as the v1 plots). Pilot only, no scale-up.

## Amendment 4 (Dec 6, next round; written before these jobs)

### A. Do the 20 gate failures line up with hardware? (`scripts/81_gate_hardware.py`, `slurm/bench_gate_alh6.sbatch`)

- What is known before any job (from sacct and git, checked Dec 6): the 136 runs come from three collection arrays, all on node alh6,
  NVIDIA L40S: natural 40618606 (Oct 18, 03:25 to 04:30), perturbed 40624750 (Oct 19, 17:17 to 18:22), perturbed_v2 40741831 (Oct 23,
  07:33 to 09:02); every episode file's modification time falls inside its array's window. Natural episodes were collected BEFORE the
  deterministic GPU kernels were switched on (commit 368cf8b, Oct 19 09:40); perturbed and perturbed_v2 after. The gate check (43613917)
  ran on alh2, alh3, alh4, alh5 (all L40S), none on alh6. So GPU type is the same everywhere (L40S); the node and the determinism setting
  at collection differ.
- Table per run (81_gate_hardware.py, from sacct, git and the gate jsons; no GPU): data set, collection array task, node and GPU,
  deterministic kernels at collection (yes / no), gate node and GPU, gate verdict. Counts of FAIL by collection node / GPU, gate node,
  determinism at collection, data set and task, with Fisher exact p-values (scipy) for the 2 x 2 splits (determinism, and each gate node
  vs the rest).
- Rerun on the collection node: the same check (75_action_gate.py, tolerance 0.05, same gripper) pinned to alh6 (--nodelist alh6, L40S)
  for the 20 failing runs and 20 passing runs drawn with numpy default_rng(0) from the 116 passing (sorted ids), list in
  results/benchmark/gate_rerun_runs.txt; 5 shards of 8 runs, output data/benchmark_gate_alh6/. Reported: verdict on alh2 to alh5 vs on
  alh6 for each of the 40 runs, and how many failing runs pass and how many passing runs fail on alh6. Output results/benchmark/gate_hardware.md.
- The exclusion list does NOT change in this round, whatever the rerun shows (Fahad decides afterwards). Both tables stay:
  results/benchmark/main_oft_gated.md (116 runs, main) and results/gt20/main.md (136 runs, sensitivity). A short note at the end of
  main_oft_gated.md says which conclusions hold in both (read from the two tables in that file; no new numbers).

### B. VLM with a 4-frame history (`scripts/82_vlm_history.py`, 1 L40S per model)

- Same 10 OFT runs and frames as amendments 2 C and 3 C, zero shot, one forward pass per query, P(Yes) renormalised over the "Yes" and "No"
  tokens at the first answer token, frames in exclusions.csv skipped.
- Input at each query step: the current and the 3 previous query frames (every 8 steps; fewer at the start of a run, no padding), oldest
  first, front then wrist for each moment (up to 8 images), then the text. Fixed context sentence:
  'The images show a robot arm doing this task: "<task>". They are the most recent moments of the run (up to 4, 8 policy steps apart),
  oldest first; for each moment the first image is from a camera facing the robot and the second from a camera on the robot's wrist.'
  followed by one of two fixed questions:
  (c) actual failure (AHA setting): "Has the robot already failed at the task: <task>? Answer Yes or No."  score = P(Yes)
  (b) point of no return: "Has the robot made a mistake it cannot recover from? Answer Yes or No."  score = P(Yes)
- Report per model and question (results/benchmark/vlm_history/<model>/): seconds per query, share of queries whose top token is Yes or
  No, mean score before vs at or after the first automatic onset event of each failed run (onset_any of
  results/benchmark/actual_failure_candidates.csv), mean score on successes, MSE vs the 20-replay truth for (b) as in amendment 3 C, and one
  plot per run with both questions, the automatic event times and t_pnr 50 / 70 marked.
- Models: Qwen/Qwen2.5-VL-7B-Instruct (bf16) and, if it fits one L40S, Qwen/Qwen2.5-VL-32B-Instruct-AWQ (Apache 2.0, 4-bit AWQ, 20.7 GB of
  weights, fp16 activations), same prompts. The AWQ kernels come from autoawq 0.2.9 installed with --no-deps into a separate folder
  (~/envs/awq_extra, on PYTHONPATH only for that job), so the Pi0.5 env is not changed. If it does not load or does not fit, the summary
  says so and only the 7B results are reported. Pilot only, no scale-up.

## Amendment 5 (Dec 10, next round; written before these jobs)

### A. VLM input resolution
- Checked before any job: every VLM pilot (78, 80, 82) fed the frames of data/benchmark_frames/oft as stored, 256 x 256 per view (the
  render size the policy uses, `make_task` resolution 256). That is below 448, so the 4-frame question (c) "already failed?" is rerun once
  at a higher native render: the same 10 OFT runs, query steps and fixed prompt, frames re-rendered from the saved query states at 512 x 512
  per view (72_benchmark_render.py --resolution 512 --runs <the 10> --no_clips, 1 L40S, into data/benchmark_frames_r512/oft; rendered by
  the simulator, not upscaled). Check: the replayed eef drift per query equals the 256 render's (camera size does not touch physics).
- 82_vlm_history.py --questions c --frames data/benchmark_frames_r512/oft, 7B (bf16) and 32B AWQ, as amendment 4 B.
- 85_vlm_resolution.py (CPU) writes results/benchmark/vlm_history/resolution.md: per model and resolution the image grid the Qwen
  processor actually used, mean P(Yes) on failed runs before / at or after the first automatic onset, on successes, and MSE vs the
  20-replay truth (as in the amendment 4 summary). The amendment 4 summary tables get a pointer line to it.

### B. Spot-check list for the video check (`scripts/86_spotcheck.py`, CPU)
- 20 failed runs drawn with numpy default_rng(0): 15 OFT from the 116 kept by the gate (sorted ids), 5 Pi0.5 from its 37 (sorted ids).
- results/benchmark/spotcheck_20.csv: policy, episode, task, clip path (results/benchmark/clips/<policy>_<episode>.mp4), t_end, automatic
  onset step and type (onset_any and onset_strict of actual_failure_candidates.csv), every automatic event, and empty columns
  visible_failure_step, matches_auto (yes / no / close), notes. Fahad fills these from the clips.

### C. Task 8 (gate_hardware.md, one line)
- From LIBERO's task definition (bddl file), no new numbers: what differs in task 8's scene from the other LIBERO-10 tasks.

### D. Two-target timing (`scripts/84_two_target_timing.py`, CPU; results/benchmark/two_target_timing.{md,png})
- Scores: the existing seed-0 held-out predictions, nothing refit. OFT: data/gt20_gated/regression (116 failures kept by the gate).
  Pi0.5: data/gt20/regression (37 failures). Signals: gru_phys_frac, gru_physvla_frac, safe_lin, safe_mlp, safe_lstm, gru_act_frac (Pi0.5
  only), progress_iso, timer_iso.
- Threshold per held-out task = conformal quantile at alpha 0.05 of the per-run max score of the cross-fitted training-task successes (same
  as backup.md, which uses 0.025). Alarm = first query step with a score above it. Realized false alarms = held-out successes (all 10 tasks)
  with any alarm, shown as k / n and %.
- Target 1, PNR50: failures with t_pnr 50 > 0 (t_pnr 0 runs listed separately). Target 2, first automatic strict onset (onset_strict of
  actual_failure_candidates.csv: missed grasp, drop or wrong object; stuck ignored): failures that have one (count without one shown).
  Warned = alarm at or before the target step (the repo's timely rule). Per cell: warned / denominator and the median lead time (target
  step minus alarm step) over warned runs. Figure: two panels (PNR50, strict onset), one bar per signal and policy.

### E. Review of the branch benchmark/dec08-automatic-results (Sai; read only, no merge, nothing copied into this repo's code)
- Fahad asked for this review on Dec 10. results/benchmark/review_dec08_branch.md lists where its definitions differ from ours (PNR rule,
  replay deadline, metrics, task subset, false-alarm budgets, timely rule) and whether its numbers for signals we share agree.
- Agreement is checked by our own code (84_two_target_timing.py --branch_defs, its own section of two_target_timing.md): gru_physvla_frac
  and progress_iso, seed 0, under the branch's stated rules (budget fixed on the held-out successes of the failure tasks, at most 5% of
  them; warned = strictly before the target), and the paired PNR50 vs strict onset counts from actual_failure_candidates.csv.

## Amendment 6 (Dec 10, fair two-target comparison; written before these jobs)

All in 84_two_target_timing.py (CPU), same seed-0 held-out scores, targets and "warned = alarm at or before the target" as amendment 5 D.
The conformal table of amendment 5 D stays, renamed "deployable thresholds".
- Equal false-alarm rate (comparison only, NOT a deployable threshold: it is chosen on the test successes). Per policy and signal, one
  threshold on all held-out successes (OFT 1071, Pi0.5 928): alarm if the score is above the (k + 1)-th largest per-run max, k =
  floor(rate x n), so at most k successes alarm (fewer with tied maxima; realized count shown). Rates 5% and 2.5%. Per cell: warned /
  denominator and median lead for PNR50 and strict onset.
- Threshold-free view: the same rule for every k from 0 to floor(0.20 n), giving the share of failures warned before PNR50 and before
  strict onset against the realized false-alarm rate (0 to 20%), one curve per signal, both policies. Area under each curve from 0 to 10%
  false alarms, divided by 0.10 (so 1 = every failure warned at every rate), step curve (at rate x: the best threshold with realized rate <= x).
- Output: two_target_timing.md (three sections + the branch-rules section) and two_target_timing.png (deployable bars) plus
  two_target_curves.png (curves).

## Not in this plan

No change to the PNR definition or defaults, no new replays, no training. Manual failure labels are done by Fahad from the clips.
