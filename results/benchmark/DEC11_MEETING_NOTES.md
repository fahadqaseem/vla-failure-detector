# VLA failure benchmark meeting — December 11

## Open with the two targets

“We’re comparing signal families on OpenVLA-OFT and π0.5. The first question is whether a signal warns by the point of no return. We estimate that point by restarting the same policy from saved checkpoints and checking how often it finishes. The second question is whether a signal warns by the first actual failure. Right now we use the first strict simulator event to estimate that time.”

## Walk through the timing figure

- On the left, a warning counts if it arrives at or before the 50% PNR cutoff. On the right, it counts if it arrives at or before the first strict simulator event. The bars are the share of eligible failures warned in time. The 5% budget is set on held-out successful runs for a descriptive comparison. Read the actual false alarms below the chart and use the timing CSV for 2.5%, exact counts, and median lead.
- The panels use different eligible failures. A run can have both markers, just one, or neither. Among cases with a positive PNR and an automatic onset, the automatic event comes after PNR in 34 of 48 OFT runs and 11 of 20 π0.5 runs. The simulator event still needs the video check.
- Command jerk measures changes in the executed arm commands. It uses the same leave-one-task-out risk fitting and scoring protocol as the other signals in this comparison. It can be evaluated on both policies. The common decision grid begins at step 8 because jerk needs executed commands. Physical GRU warns on more cases on both targets and both policies at the same realized false-alarm counts as jerk.

## Explain the replay check in one minute

“The 20-replay check covers the full archived failure timelines and one saved checkpoint at step 64 per originally successful run. For π0.5, the mixed fit with measured success labels drops overall fraction MSE from 0.1985 to 0.1590, while the failed-run error goes from 0.1059 to 0.1338. The two mixed fits are close on this sample. Eight of the 18 originally successful states still had a failed replay. Let’s report the all-run score and the failed-run score together.”

The label comparison uses the same readout and task averaging in all three arms. It uses 116 replay-checked OFT failures as primary, all 136 as a sensitivity, and 37 π0.5 failures. The success panel has 10 OFT and eight π0.5 checkpoints. After 20 continuations each, 185/200 and 155/160 finish by step 720. [Full label comparison](dec11_k20_label_ablation.md)

## Leave with three decisions

1. **Use one pipeline.** Use `60_regression.py` for held-out predictions, `61_regression_report.py` for fraction MSE, and `84_two_target_timing.py` for the two timing panels. Add jerk as another signal in those folds. Keep the earlier `83` results as a sensitivity. With identical rows and weights Brier equals fraction MSE plus a replay-variance term, so the choice between them cannot change model order by itself. The earlier evaluation also changes the fitted heads, query grid, test controls, and cutoff rule. In one check with the same scores and cutoff rule, dropping step 0 changed the median lead of OFT physical-plus-policy from 64 to 56 steps with the same 17 of 101 onset warnings.
2. **Lock the scoring rules.** Propose the 116 replay-checked OFT failures and 37 π0.5 failures with all ten tasks’ successful controls. Agree on step 8 for the shared figure and whether to include an alarm at the cutoff. Show both 2.5% and 5% budgets with realized false alarms. If we report train-calibrated thresholds for the shared step-8 grid, recompute the calibration maxima on that grid.
3. **Agree on actual-failure labels.** The 20 clips are selected and still need the video check. Ask Prof. Zhu how far to extend review if the automatic timestamp and first visible error disagree. Sai can take the jerk integration and rerun. Fahad and Sai can verify the final figure and numbers from the same output.

[Detection timing results](dec11_timing_reconciliation.md) · [Timing CSV](dec11_timing.csv) · [Meeting slides](Dec11_Benchmark_Meeting.pptx)

