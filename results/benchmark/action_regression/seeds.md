# Every learned model, seeds 0 to 4: mean (min to max) over the seeds found

Same metrics as main.md. Seeds change the torch initialisation and the PCA; data, folds and thresholds are the same.

| policy | model | MSE (i) fail | MSE (ii) succ | MSE (iii) all | MAE (i) | Spearman fail pooled | seeds |
|---|---|---|---|---|---|---|---|
| Pi0.5 | gru_phys_frac | 0.3964 (0.3895 to 0.4024) | 0.0111 (0.0086 to 0.0131) | 0.0402 (0.0379 to 0.0416) | 0.5279 (0.5210 to 0.5332) | 0.2395 (0.2275 to 0.2494) | 5 |
| Pi0.5 | safe_lin | 0.1963 (0.1688 to 0.2059) | 0.2261 (0.2075 to 0.2505) | 0.2238 (0.2072 to 0.2470) | 0.3382 (0.3162 to 0.3481) | 0.2765 (0.2361 to 0.3168) | 5 |
| Pi0.5 | safe_mlp | 0.4779 (0.4748 to 0.4807) | 0.0050 (0.0048 to 0.0052) | 0.0407 (0.0404 to 0.0410) | 0.6139 (0.6115 to 0.6160) | 0.3325 (0.3265 to 0.3424) | 5 |
| Pi0.5 | safe_lstm | 0.6339 (0.6121 to 0.6438) | 0.0103 (0.0082 to 0.0127) | 0.0574 (0.0551 to 0.0600) | 0.7215 (0.7022 to 0.7306) | -0.0682 (-0.1195 to -0.0179) | 5 |
| Pi0.5 | gru_physvla_frac | 0.4152 (0.3945 to 0.4355) | 0.0220 (0.0205 to 0.0243) | 0.0517 (0.0496 to 0.0533) | 0.5318 (0.5109 to 0.5550) | 0.1995 (0.1734 to 0.2633) | 5 |
| Pi0.5 | gru_act_frac | 0.3895 (0.3870 to 0.3914) | 0.0053 (0.0053 to 0.0054) | 0.0344 (0.0342 to 0.0345) | 0.5477 (0.5457 to 0.5492) | 0.4474 (0.4430 to 0.4517) | 5 |
