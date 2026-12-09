# What command jerk adds on the full K20 benchmark

Causal arm-command jerk adds some early discrimination for OpenVLA-OFT. Its K20 Brier score is 0.1999 over c24–160, compared with 0.2082 for elapsed step and 0.2135 for progress. Over c8–512, the clock has the lowest Brier among the three simple isotonic readouts. π0.5 favors the clock for K20 Brier in both windows. Raw jerk gives better same-task, same-collection, same-step ranking of recorded automatic strict events than K20 outcomes in both policies, while early alarms before those events favor raw progress at the 5% budget. [Full scoring table](metrics.csv) · [Alarm operating points](alarms.csv)

The eligible tasks are 0, 1, 4, 6, and 7. The roster contains 116 gated OFT failures and 750 successful controls, and 37 π0.5 failures and 644 successful controls. Every episode has a logged c0 and c8. Jerk is unavailable at c0, uses eight past commands at c8 and sixteen at c16, and uses the full 24 from c24 onwards. The following comparisons align all signals to the same scored grid. [Protocol](../README.md) · [Coverage](summary.json)

## Held-out probability scores

Lower Brier is better. Each simple readout is refit on other tasks under the corresponding target and window. The archived physical-plus-policy GRU uses the upstream fitting protocol. The automatic-onset score asks whether the strict proxy event has occurred at the query, conditional on having a recorded proxy event in the episode.

| Policy | Score | K20 Brier c8–512 | K20 Brier c24–160 | Strict onset Brier c8–512 | Strict onset Brier c24–160 |
| --- | --- | ---: | ---: | ---: | ---: |
| OpenVLA-OFT | Elapsed step | 0.1172 | 0.2082 | 0.1085 | 0.1692 |
| OpenVLA-OFT | Causal progress | 0.1283 | 0.2135 | 0.2032 | 0.2276 |
| OpenVLA-OFT | Arm-command jerk | 0.1201 | 0.1999 | 0.1824 | 0.1969 |
| OpenVLA-OFT | Archived physical + policy GRU | 0.2049 | 0.3758 | 0.1400 | 0.2296 |
| π0.5 | Elapsed step | 0.1538 | 0.2467 | 0.1794 | 0.2543 |
| π0.5 | Causal progress | 0.1624 | 0.2490 | 0.2540 | 0.2865 |
| π0.5 | Arm-command jerk | 0.1836 | 0.2619 | 0.2425 | 0.2078 |
| π0.5 | Archived physical + policy GRU | 0.4753 | 0.4926 | 0.3553 | 0.2389 |

Over c24–160, raw jerk concordance is 62.1% for OFT and 47.6% for π0.5 on comparable K20 pairs. Raw strict-event concordance is 69.5% and 78.6%. Over the whole grid, raw jerk's within-run K20 Spearman is 0.300 for OFT and 0.093 for π0.5, while the fitted clock reaches 0.569 and 0.576. These rank statistics answer different questions. The earlier 70.2% result was 33/47 on selected extreme-contrast pairs. The 47-pair audit reproduced the underlying 94 raw jerk scores exactly from recorded actions. [Full scoring table](metrics.csv) · [Selected pilot](https://github.com/fahadqaseem/vla-failure-detector/blob/c38dfe6de9b571ed11415aad41752efad2f77cea/results/benchmark/dec08_automatic.md)

## Warnings on the whole grid

The table uses a retrospective 5% false-alarm budget. Each cell reports false alarms on recorded-success controls, timely warnings, and median lead in simulator steps. Tied scores can use less than the full budget. The raw-signal comparisons assess thresholding without isotonic ties. The archived GRU comparison includes simulator state.

| Policy | Event | Raw jerk | Raw progress | Archived physical + policy GRU |
| --- | --- | --- | --- | --- |
| OpenVLA-OFT | PNR50 | 37/750 FA, 11/57 timely, 56 steps | 33/750 FA, 12/57 timely, 132 steps | 37/750 FA, 9/57 timely, 96 steps |
| OpenVLA-OFT | Automatic strict onset | 37/750 FA, 9/101 timely, 56 steps | 33/750 FA, 14/101 timely, 80 steps | 37/750 FA, 17/101 timely, 56 steps |
| π0.5 | PNR50 | 32/644 FA, 3/28 timely, 200 steps | 30/644 FA, 7/28 timely, 136 steps | 32/644 FA, 7/28 timely, 176 steps |
| π0.5 | Automatic strict onset | 32/644 FA, 2/24 timely, 60 steps | 30/644 FA, 11/24 timely, 184 steps | 32/644 FA, 7/24 timely, 296 steps |

Other-task calibration at the 5% target gives the raw jerk monitor 46/750 realized false alarms and 12/57 PNR50 warnings for OFT, and 36/644 and 3/28 for π0.5. For strict onset the corresponding values are 43/750 and 10/101, and 36/644 and 2/24. Calibrating jerk by the isotonic risk readout can produce broad ties. In π0.5, the nominal matched 5% K20 threshold for calibrated jerk uses only 3/644 false alarms and yields 0/28 timely PNR50 warnings. The accompanying table includes both 2.5% and 5% targets, held-out false-alarm counts, PNR70, automatic any-event onset and original terminal failure, and the early-prefix and full-prefix sensitivities. [Full alarm table](alarms.csv)

PNR50 has 57 OFT and 28 π0.5 cases with a defined positive cutoff. The implemented rule is the pinned Jeffreys cutoff with 12/20 qualifying successes. Automatic strict onset covers 101/116 OFT failures and 24/37 π0.5 failures. Automatic any-event onset covers 114/116 and 37/37. Terminal failure uses the original failed trajectory's end step and is tracked separately. The manual onset fields are empty. Video verification remains a separate check before treating these simulator proxies as visible failure annotations. [Pinned candidates](https://github.com/fahadqaseem/vla-failure-detector/blob/2324f4a5659358ea5b4a20bddec707a70b568941/results/benchmark/actual_failure_candidates.csv)

## Code and aggregate tables

The regression runner accepts `--model jerk_iso` for both policies. Its fold output includes a `signal_observed` mask. Use that mask when comparing measured signals at a shared checkpoint.

- [Signal implementation](../../scripts/arm_command_jerk.py) and [regression runner](../../scripts/60_regression.py)
- [Two-target evaluator](../../scripts/83_benchmark_command_jerk.py), run against the pinned archive with `--repo` and `--out`
- [Metric table](dec09_jerk_metrics.csv) and [alarm operating points](dec09_jerk_alarms.csv)
- [Comparison protocol](dec09_command_jerk_protocol.md)
