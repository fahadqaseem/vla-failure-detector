# Review of the branch benchmark/dec08-automatic-results (plan amendment 5 E)

Read only, at commit b170b3a (Sai, Dec 8 and 9; based on our 2324f4a). Not merged, nothing copied into this repo's code. Fahad asked for
this review on Dec 10. Our numbers below come from results/benchmark/two_target_timing.md (84_two_target_timing.py --branch_defs).

## What the branch adds

- results/benchmark: dec08_automatic.md (47 selected same-step pairs, new drop / placement-regression event rules, a rollback pilot),
  dec09_target_timing.md / .csv (PNR vs automatic event timing), dec09_command_jerk*.md / jerk csv (arm-command jerk), dec09_k20_label_ablation.md
  and dec09_controlled_replay_labels.md (new label experiments: 120 new runs, 960 continuations), dec09_two_target_followup.md.
- Code: scripts/arm_command_jerk.py, scripts/83_benchmark_command_jerk.py, and a change to our scripts/60_regression.py (new model jerk_iso,
  `from arm_command_jerk import ...`, a `signal_observed` mask). dec09_command_jerk.md links to files that are not on the branch
  (metrics.csv, alarms.csv, summary.json, results/README.md, evaluate_jerk.py; the jerk tables are there as dec09_jerk_metrics.csv and
  dec09_jerk_alarms.csv). The 47-pair cohort, the new event rules, the rollback pilot and the 120 new runs use code or data not on the
  branch, so those numbers cannot be checked from it.

## Where the definitions differ from ours

| item | ours (main) | branch |
|---|---|---|
| PNR50 rule | Jeffreys lower 0.25 quantile >= 0.5 over the 20 replays (= 12 of 20), first checkpoint of the final non-recoverable run of checkpoints | same rule (says "12/20"); also reports PNR70 the same way |
| replay deadline | t_end + 200 extra steps (720 for the 520-step timeouts) | 720 absolute; dec09_target_timing.csv also has a 520 variant (replay success counted only by step 520) |
| targets | 20-replay failure fraction (MSE), t_pnr 50 / 70; onset from 07_auto_onset.py | the same plus new targets: "strict drop" and "sustained placement regression" (new rules, not in our code), Brier on single replay outcomes, terminal failure step |
| timely rule | alarm at or before the target step | alarm strictly before the target |
| false-alarm budget | conformal threshold per held-out task from the training-task successes (cross-fitted); realized rate reported on all held-out successes (OFT 1071, Pi0.5 928) | "retrospective": one threshold chosen on the held-out (test) successes so that at most 5% alarm; also an other-task calibration. Not a deployable threshold |
| successes counted | all held-out successes, all 10 tasks | only successes of the 5 tasks with failed runs (OFT 750, Pi0.5 644) |
| task subset | 10 held-out tasks (failures only exist in tasks 0, 1, 4, 6, 7 after the gate; Pi0.5 failures in the same 5) | tasks 0, 1, 4, 6, 7 only |
| averaging | pooled over points / runs | task-macro (checkpoint -> episode -> task) for Brier; pairs with half credit for ties |
| progress baseline | progress_iso (isotonic on steps since the eef last moved > 0.01 m) | "causal progress" refit at query time; also raw progress without isotonic fit |
| models | our 8 seed-0 models | the same archived seed-0 scores, plus jerk_iso and new monitors trained on new data (controlled replay labels, DINOv2 camera features) |

## Do the numbers for shared signals agree?

Our scores, recounted under the branch's stated rules by 84_two_target_timing.py --branch_defs (two_target_timing.md, second section),
against the branch's dec09_command_jerk.md ("Warnings on the whole grid", "Archived physical + policy GRU" = our gru_physvla_frac seed 0)
and dec09_target_timing.md / dec09_two_target_followup.md (paired timing):

| what | branch | ours, branch rules | agree? |
|---|---|---|---|
| denominators: OFT PNR50 > 0 / strict onset / controls | 57 / 101 / 750 | 57 / 101 / 750 | yes |
| denominators: Pi0.5 PNR50 > 0 / strict onset / controls | 28 / 24 / 644 | 28 / 24 / 644 | yes |
| OFT gru_physvla_frac, PNR50 | 37/750 FA, 9/57, lead 96 | 37/750, 9/57, lead 96 | yes |
| OFT gru_physvla_frac, strict onset | 37/750 FA, 17/101, lead 56 | 37/750, 17/101, lead 64 | counts yes, median lead differs by 8 steps (one chunk; not explained by the branch's text) |
| Pi0.5 gru_physvla_frac, PNR50 | 32/644 FA, 7/28, lead 176 | 32/644, 7/28, lead 176 | yes |
| Pi0.5 gru_physvla_frac, strict onset | 32/644 FA, 7/24, lead 296 | 32/644, 7/24, lead 296 | yes |
| paired timing OFT (PNR50 > 0 with a strict onset) | 48 runs: 14 before, 34 after | 48: 14 before, 0 same step, 34 after | yes |
| paired timing Pi0.5 | 20 runs: 7 before, 2 same, 11 after | 20: 7 before, 2 same step, 11 after | yes |
| progress | raw "causal progress" (not our signal): OFT 33/750, 12/57 lead 132, 14/101 lead 80; Pi0.5 30/644, 7/28 lead 136, 11/24 lead 184 | progress_iso: OFT 37/750, 12/57 lead 140, 15/101 lead 80; Pi0.5 31/644, 6/28 lead 136, 11/24 lead 168 | close, not the same signal, so not expected to match |

So the shared numbers reproduce from our own scores once the branch's rules are applied. The differences that matter for reading its
tables are the rules, not the data: (1) its 5% budget is chosen on the test successes ("retrospective"), so its false-alarm counts sit at
5% by construction; with our deployable threshold (conformal on training-task successes, first section of two_target_timing.md) the
realized OFT false-alarm rate is 5.3% to 16.5% depending on the signal, not 5%; (2) warned is strictly before, ours at or before;
(3) its controls are only the 5 failure tasks.

Not checked (no code or data on the branch): the 47-pair cohort and its 70.2% jerk result (the branch itself says this was a selected
high-contrast sample; 62.1% / 47.6% on the broader pairs), the strict drop and placement-regression rules, the rollback pilot, the K20 label
ablation, and the 120 new controlled-replay runs.
