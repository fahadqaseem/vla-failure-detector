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

## Not in this plan

No change to the PNR definition or defaults, no new replays, no training. Manual failure labels are done by Fahad from the clips.
