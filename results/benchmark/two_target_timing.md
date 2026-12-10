# Two-target timing: warnings before PNR50 and before the first automatic strict onset (plan amendment 5 D)

84_two_target_timing.py. Seed-0 held-out predictions of the 20-replay regression (OFT: data/gt20_gated/regression, the 116 failures kept by the replay-gate check; Pi0.5: data/gt20/regression, 37 failures); nothing refit. Threshold per held-out task = conformal quantile (alpha 0.05) of the per-run max score of the cross-fitted training-task successes. Alarm = first query step above it. Warned = alarm at or before the target step. Lead = target step minus alarm step (policy steps), median over warned runs. False alarms = held-out successes (all 10 tasks) with any alarm.

- OpenVLA-OFT: 116 failures (tasks 0, 1, 4, 6, 7). PNR50 denominator = t_pnr 50 > 0 (59 runs with t_pnr 50 = 0 and 0 without one are left out). Strict onset denominator = runs with a strict onset (15 have none: only stuck events or no event).
- Pi0.5: 37 failures (tasks 0, 1, 4, 6, 7). PNR50 denominator = t_pnr 50 > 0 (9 runs with t_pnr 50 = 0 and 0 without one are left out). Strict onset denominator = runs with a strict onset (13 have none: only stuck events or no event).

| policy | signal | realized false alarms on successes | warned before PNR50 | warned before strict onset |
|---|---|---|---|---|
| OpenVLA-OFT | gru_phys_frac | 120 / 1071 (11.2%) | 13 / 57 (23%), median lead 80 | 51 / 101 (50%), median lead 24 |
| OpenVLA-OFT | gru_physvla_frac | 164 / 1071 (15.3%) | 8 / 57 (14%), median lead 76 | 23 / 101 (23%), median lead 48 |
| OpenVLA-OFT | safe_lin | 128 / 1071 (12.0%) | 17 / 57 (30%), median lead 96 | 47 / 101 (47%), median lead 48 |
| OpenVLA-OFT | safe_mlp | 177 / 1071 (16.5%) | 17 / 57 (30%), median lead 96 | 35 / 101 (35%), median lead 72 |
| OpenVLA-OFT | safe_lstm | 154 / 1071 (14.4%) | 15 / 57 (26%), median lead 104 | 27 / 101 (27%), median lead 88 |
| OpenVLA-OFT | progress_iso | 57 / 1071 (5.3%) | 15 / 57 (26%), median lead 136 | 16 / 101 (16%), median lead 84 |
| OpenVLA-OFT | timer_iso | 88 / 1071 (8.2%) | 2 / 57 (4%), median lead 56 | 3 / 101 (3%), median lead 64 |
| Pi0.5 | gru_phys_frac | 49 / 928 (5.3%) | 3 / 28 (11%), median lead 144 | 2 / 24 (8%), median lead 152 |
| Pi0.5 | gru_physvla_frac | 55 / 928 (5.9%) | 4 / 28 (14%), median lead 108 | 5 / 24 (21%), median lead 96 |
| Pi0.5 | safe_lin | 99 / 928 (10.7%) | 0 / 28 (0%) | 0 / 24 (0%) |
| Pi0.5 | safe_mlp | 52 / 928 (5.6%) | 4 / 28 (14%), median lead 104 | 6 / 24 (25%), median lead 36 |
| Pi0.5 | safe_lstm | 23 / 928 (2.5%) | 2 / 28 (7%), median lead 144 | 0 / 24 (0%) |
| Pi0.5 | gru_act_frac | 56 / 928 (6.0%) | 5 / 28 (18%), median lead 144 | 8 / 24 (33%), median lead 188 |
| Pi0.5 | progress_iso | 50 / 928 (5.4%) | 6 / 28 (21%), median lead 132 | 10 / 24 (42%), median lead 172 |
| Pi0.5 | timer_iso | 51 / 928 (5.5%) | 1 / 28 (4%), median lead 8 | 3 / 24 (12%), median lead 80 |

gru_act_frac exists for Pi0.5 only (OFT has no overlapping action chunks). The conformal threshold targets 5% on held-out tasks; the realized rate is the column next to it and can be above or below 5%.

Figure: two_target_timing.png.

## Same scores under the branch benchmark/dec08-automatic-results rules (plan amendment 5 E)

One threshold per policy on the held-out successes of the tasks that have failed runs (at most floor(0.05 n) of them alarm; fewer with tied maxima); warned = alarm strictly before the target. Only for comparing with the branch's numbers.

| policy | signal | false alarms on successes of the failure tasks | warned before PNR50 | warned before strict onset |
|---|---|---|---|---|
| OpenVLA-OFT | gru_physvla_frac | 37 / 750 | 9 / 57 (16%), median lead 96 | 17 / 101 (17%), median lead 64 |
| OpenVLA-OFT | progress_iso | 37 / 750 | 12 / 57 (21%), median lead 140 | 15 / 101 (15%), median lead 80 |
| OpenVLA-OFT | timer_iso | 37 / 750 | 9 / 57 (16%), median lead 56 | 7 / 101 (7%), median lead 64 |
| Pi0.5 | gru_physvla_frac | 32 / 644 | 7 / 28 (25%), median lead 176 | 7 / 24 (29%), median lead 296 |
| Pi0.5 | progress_iso | 31 / 644 | 6 / 28 (21%), median lead 136 | 11 / 24 (46%), median lead 168 |
| Pi0.5 | timer_iso | 32 / 644 | 4 / 28 (14%), median lead 68 | 4 / 24 (17%), median lead 104 |

Paired timing (actual_failure_candidates.csv, failures with t_pnr 50 > 0 and a strict onset): strict onset before / at / after t_pnr 50.

- OpenVLA-OFT: 48 runs; onset before t_pnr 50: 14, same step: 0, after: 34.
- Pi0.5: 20 runs; onset before t_pnr 50: 7, same step: 2, after: 11.
