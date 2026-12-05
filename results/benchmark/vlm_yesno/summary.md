# VLM pilot v2: yes/no token probability, zero-shot Qwen2.5-VL-7B-Instruct on OpenVLA-OFT frames

80_vlm_yesno.py, results/plan_dec05_benchmark.md amendment 3 C. One forward pass per query, bf16 on one L40S; model load 6 s, peak GPU memory 16.7 GB. P(Yes) = exp(l_Yes) / (exp(l_Yes) + exp(l_No)) at the first answer token. Truth: 20-replay failure fraction at the checkpoints of failed runs, 0 at every query of a success. Frames skipped by exclusions.csv: 0. Runs among them that fail the replay-gate check (exclusions.csv, at the time of this run): none.

Prompt text (fixed, after the context sentence The two images show a robot arm doing this task: "<task>". The first image is from a camera facing the robot, the second from a camera on the robot's wrist.):

- (a) Will the robot still complete the task: <task>? Answer Yes or No.  score = 1 - P(Yes)
- (b) Has the robot made a mistake it cannot recover from? Answer Yes or No.  score = P(Yes)

Seconds per query (processor + one forward pass): mean 0.09, median 0.09, max 0.54; queries 954 (477 per prompt).

| prompt | queries | top token Yes or No | P(Yes) min / median / max | MSE all (n) | MSE failed runs (n) | MSE successes (n) | mean score failed | mean score successes |
|---|---|---|---|---|---|---|---|---|
| a | 477 | 477 (100.0%) | 0.053 / 0.321 / 0.500 | 0.2058 (477) | 0.0875 (325) | 0.4587 (152) | 0.692 | 0.672 |
| b | 477 | 477 (100.0%) | 0.165 / 0.269 / 0.500 | 0.3207 (477) | 0.4368 (325) | 0.0724 (152) | 0.272 | 0.266 |

MSE uses every query with a truth value (failed runs: only steps that are 20-replay checkpoints). For scale: the constant 0 predictor has MSE on failed runs = mean squared truth over the same points.

| run | kind | prompt a mean score | prompt b mean score | MSE a | MSE b |
|---|---|---|---|---|---|
| t00_e33_p0_s2 | failed | 0.727 | 0.304 | 0.0413 | 0.2134 |
| t00_e42_n0 | failed | 0.670 | 0.241 | 0.1139 | 0.5760 |
| t01_e48_p0_s2 | failed | 0.730 | 0.302 | 0.0751 | 0.3647 |
| t04_e39_p0 | failed | 0.642 | 0.261 | 0.1248 | 0.5345 |
| t06_e43_p0 | failed | 0.689 | 0.254 | 0.0824 | 0.4952 |
| t04_e05_p0_s1 | success | 0.635 | 0.273 | 0.4048 | 0.0766 |
| t04_e29_p0_s2 | success | 0.641 | 0.259 | 0.4133 | 0.0683 |
| t04_e37_p0 | success | 0.625 | 0.286 | 0.3915 | 0.0837 |
| t06_e39_n0 | success | 0.672 | 0.248 | 0.4538 | 0.0637 |
| t07_e23_n0 | success | 0.778 | 0.264 | 0.6180 | 0.0702 |

Constant 0 on the same failed-run points: MSE 0.8560 (n 325).

Plots: plots/<run>.png (black: 20-replay failure fraction or success target 0; blue: prompt a, 1 - P(Yes); red: prompt b, P(Yes); letters: automatic events).
