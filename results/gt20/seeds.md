# Every learned model, seeds 0 to 4: mean (min to max) over the seeds found

Same metrics as main.md. Seeds change the torch initialisation and the PCA; data, folds and thresholds are the same.

| policy | model | MSE (i) fail | MSE (ii) succ | MSE (iii) all | MAE (i) | Spearman fail pooled | seeds |
|---|---|---|---|---|---|---|---|
| OpenVLA-OFT | gru_phys_frac | 0.2396 (0.2338 to 0.2489) | 0.0199 (0.0158 to 0.0253) | 0.0648 (0.0623 to 0.0690) | 0.3596 (0.3540 to 0.3689) | 0.4966 (0.4908 to 0.5115) | 5 |
| OpenVLA-OFT | safe_lin | 0.1398 (0.1382 to 0.1416) | 0.2127 (0.2108 to 0.2148) | 0.1978 (0.1959 to 0.1996) | 0.2234 (0.2219 to 0.2252) | 0.4192 (0.4171 to 0.4209) | 5 |
| OpenVLA-OFT | safe_mlp | 0.2349 (0.2279 to 0.2438) | 0.1216 (0.1149 to 0.1286) | 0.1448 (0.1386 to 0.1522) | 0.3630 (0.3549 to 0.3716) | 0.3459 (0.3403 to 0.3507) | 5 |
| OpenVLA-OFT | safe_lstm | 0.2794 (0.2719 to 0.2941) | 0.0955 (0.0902 to 0.1013) | 0.1331 (0.1293 to 0.1370) | 0.3794 (0.3714 to 0.3913) | 0.3550 (0.3378 to 0.3653) | 5 |
| OpenVLA-OFT | gru_physvla_frac | 0.1799 (0.1747 to 0.1849) | 0.0600 (0.0535 to 0.0691) | 0.0846 (0.0801 to 0.0914) | 0.2887 (0.2825 to 0.2943) | 0.5421 (0.5378 to 0.5467) | 5 |
