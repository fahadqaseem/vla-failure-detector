# Two-target timing: warnings before PNR50 and before the first automatic strict onset (plan amendments 5 D and 6)

84_two_target_timing.py. Seed-0 held-out predictions of the 20-replay regression (OFT: data/gt20_gated/regression, the 116 failures kept by the replay-gate check; Pi0.5: data/gt20/regression, 37 failures); nothing refit. Threshold per held-out task = conformal quantile (alpha 0.05) of the per-run max score of the cross-fitted training-task successes. Alarm = first query step above it. Warned = alarm at or before the target step. Lead = target step minus alarm step (policy steps), median over warned runs. False alarms = held-out successes (all 10 tasks) with any alarm.

- OpenVLA-OFT: 116 failures (tasks 0, 1, 4, 6, 7). PNR50 denominator = t_pnr 50 > 0 (59 runs with t_pnr 50 = 0 and 0 without one are left out). Strict onset denominator = runs with a strict onset (15 have none: only stuck events or no event).
- Pi0.5: 37 failures (tasks 0, 1, 4, 6, 7). PNR50 denominator = t_pnr 50 > 0 (9 runs with t_pnr 50 = 0 and 0 without one are left out). Strict onset denominator = runs with a strict onset (13 have none: only stuck events or no event).

## Deployable thresholds (conformal on training-task successes, target 5%)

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

gru_act_frac exists for Pi0.5 only (OFT has no overlapping action chunks). The conformal threshold targets 5% on held-out tasks; the realized rate is the column next to it and can be above or below 5%. Figure: two_target_timing.png.

## Comparison at an equal false-alarm rate (plan amendment 6; NOT a deployable threshold)

Per policy and signal, one threshold chosen on the held-out successes themselves (all 10 tasks): alarm if the score is above the (k + 1)-th largest per-run max, k = floor(rate x n), so every signal has the same false-alarm count (fewer only with tied maxima; realized count shown). This uses the test successes, so it is a fair comparison between signals, not a threshold one could deploy.

| policy | signal | rate | false alarms | warned before PNR50 | warned before strict onset |
|---|---|---|---|---|---|
| OpenVLA-OFT | gru_phys_frac | 5% | 53 / 1071 | 14 / 57 (25%), median lead 112 | 55 / 101 (54%), median lead 24 |
| OpenVLA-OFT | gru_physvla_frac | 5% | 53 / 1071 | 10 / 57 (18%), median lead 84 | 22 / 101 (22%), median lead 60 |
| OpenVLA-OFT | safe_lin | 5% | 53 / 1071 | 12 / 57 (21%), median lead 104 | 46 / 101 (46%), median lead 36 |
| OpenVLA-OFT | safe_mlp | 5% | 53 / 1071 | 8 / 57 (14%), median lead 80 | 16 / 101 (16%), median lead 72 |
| OpenVLA-OFT | safe_lstm | 5% | 53 / 1071 | 7 / 57 (12%), median lead 40 | 11 / 101 (11%), median lead 56 |
| OpenVLA-OFT | progress_iso | 5% | 51 / 1071 | 11 / 57 (19%), median lead 136 | 14 / 101 (14%), median lead 72 |
| OpenVLA-OFT | timer_iso | 5% | 49 / 1071 | 3 / 57 (5%), median lead 32 | 3 / 101 (3%), median lead 72 |
| Pi0.5 | gru_phys_frac | 5% | 46 / 928 | 7 / 28 (25%), median lead 144 | 8 / 24 (33%), median lead 192 |
| Pi0.5 | gru_physvla_frac | 5% | 46 / 928 | 7 / 28 (25%), median lead 176 | 7 / 24 (29%), median lead 296 |
| Pi0.5 | safe_lin | 5% | 0 / 928 | 0 / 28 (0%) | 0 / 24 (0%) |
| Pi0.5 | safe_mlp | 5% | 46 / 928 | 4 / 28 (14%), median lead 104 | 6 / 24 (25%), median lead 36 |
| Pi0.5 | safe_lstm | 5% | 46 / 928 | 2 / 28 (7%), median lead 156 | 0 / 24 (0%) |
| Pi0.5 | gru_act_frac | 5% | 46 / 928 | 4 / 28 (14%), median lead 172 | 8 / 24 (33%), median lead 176 |
| Pi0.5 | progress_iso | 5% | 44 / 928 | 2 / 28 (7%), median lead 184 | 9 / 24 (38%), median lead 160 |
| Pi0.5 | timer_iso | 5% | 45 / 928 | 1 / 28 (4%), median lead 16 | 3 / 24 (12%), median lead 72 |
| OpenVLA-OFT | gru_phys_frac | 2.5% | 26 / 1071 | 13 / 57 (23%), median lead 96 | 52 / 101 (51%), median lead 24 |
| OpenVLA-OFT | gru_physvla_frac | 2.5% | 26 / 1071 | 8 / 57 (14%), median lead 80 | 16 / 101 (16%), median lead 48 |
| OpenVLA-OFT | safe_lin | 2.5% | 26 / 1071 | 11 / 57 (19%), median lead 72 | 37 / 101 (37%), median lead 48 |
| OpenVLA-OFT | safe_mlp | 2.5% | 26 / 1071 | 7 / 57 (12%), median lead 80 | 10 / 101 (10%), median lead 112 |
| OpenVLA-OFT | safe_lstm | 2.5% | 26 / 1071 | 6 / 57 (11%), median lead 48 | 9 / 101 (9%), median lead 40 |
| OpenVLA-OFT | progress_iso | 2.5% | 26 / 1071 | 8 / 57 (14%), median lead 108 | 7 / 101 (7%), median lead 96 |
| OpenVLA-OFT | timer_iso | 2.5% | 25 / 1071 | 2 / 57 (4%), median lead 52 | 2 / 101 (2%), median lead 52 |
| Pi0.5 | gru_phys_frac | 2.5% | 23 / 928 | 5 / 28 (18%), median lead 128 | 6 / 24 (25%), median lead 192 |
| Pi0.5 | gru_physvla_frac | 2.5% | 23 / 928 | 5 / 28 (18%), median lead 160 | 7 / 24 (29%), median lead 192 |
| Pi0.5 | safe_lin | 2.5% | 0 / 928 | 0 / 28 (0%) | 0 / 24 (0%) |
| Pi0.5 | safe_mlp | 2.5% | 23 / 928 | 2 / 28 (7%), median lead 100 | 5 / 24 (21%), median lead 32 |
| Pi0.5 | safe_lstm | 2.5% | 23 / 928 | 2 / 28 (7%), median lead 144 | 0 / 24 (0%) |
| Pi0.5 | gru_act_frac | 2.5% | 23 / 928 | 2 / 28 (7%), median lead 156 | 7 / 24 (29%), median lead 160 |
| Pi0.5 | progress_iso | 2.5% | 23 / 928 | 1 / 28 (4%), median lead 128 | 6 / 24 (25%), median lead 124 |
| Pi0.5 | timer_iso | 2.5% | 23 / 928 | 0 / 28 (0%) | 3 / 24 (12%), median lead 40 |

Realized count well below the target (tied per-run maxima): Pi0.5 safe_lin (175 of the successes share the top score, so no threshold gives a rate between 0 and 175 of them). Its row is not a comparison at the same rate.

## Threshold-free view (plan amendment 6)

Share of failures warned (at or before the target) against the realized false-alarm rate on held-out successes, 0 to 20%, one threshold per policy and signal swept over the success maxima (step curve: at rate x, the best threshold whose realized rate is <= x). Area = mean of the curve over 0 to 10% false alarms (area divided by 0.10; 1 = every failure warned at every rate). Figure: two_target_curves.png.

| policy | signal | area to 10%, PNR50 | area to 10%, strict onset |
|---|---|---|---|
| OpenVLA-OFT | gru_phys_frac | 0.244 | 0.516 |
| OpenVLA-OFT | gru_physvla_frac | 0.162 | 0.209 |
| OpenVLA-OFT | safe_lin | 0.206 | 0.394 |
| OpenVLA-OFT | safe_mlp | 0.135 | 0.137 |
| OpenVLA-OFT | safe_lstm | 0.127 | 0.111 |
| OpenVLA-OFT | progress_iso | 0.189 | 0.119 |
| OpenVLA-OFT | timer_iso | 0.050 | 0.028 |
| Pi0.5 | gru_phys_frac | 0.240 | 0.338 |
| Pi0.5 | gru_physvla_frac | 0.249 | 0.311 |
| Pi0.5 | safe_lin | 0.000 | 0.000 |
| Pi0.5 | safe_mlp | 0.134 | 0.238 |
| Pi0.5 | safe_lstm | 0.070 | 0.000 |
| Pi0.5 | gru_act_frac | 0.163 | 0.336 |
| Pi0.5 | progress_iso | 0.119 | 0.349 |
| Pi0.5 | timer_iso | 0.079 | 0.157 |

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
