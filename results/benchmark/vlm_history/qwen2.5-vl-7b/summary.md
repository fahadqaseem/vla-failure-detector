# VLM with a 4-frame history: Qwen/Qwen2.5-VL-7B-Instruct, zero shot, OpenVLA-OFT frames

82_vlm_history.py, results/plan_dec05_benchmark.md amendment 4 B. bfloat16 on one L40S; model load 6 s, GPU memory after load 16.6 GB, peak 16.9 GB. Input: the current and up to 3 previous query frames (front + wrist each, oldest first). One forward pass; P(Yes) renormalised over the Yes / No tokens; score = P(Yes). Frames skipped by exclusions.csv: 0. Runs among the 10 that fail the replay-gate check: none.

Context (fixed): The images show a robot arm doing this task: "<task>". They are the most recent moments of the run (up to 4, 8 policy steps apart), oldest first; for each moment the first image is from a camera facing the robot and the second from a camera on the robot's wrist.

- (c) Has the robot already failed at the task: <task>? Answer Yes or No.  score = P(Yes)
- (b) Has the robot made a mistake it cannot recover from? Answer Yes or No.  score = P(Yes)

Seconds per query (processor + one forward pass): mean 0.23, median 0.23, max 0.55; queries 954 (477 per question).

Before / after onset: failed runs only, split at the first automatic onset event (onset_any in actual_failure_candidates.csv); after = at or after that step.

| question | top token Yes or No | P(Yes) min / median / max | failed: mean before onset (n) | failed: mean at or after onset (n) | successes: mean (n) | MSE vs 20-replay truth, all | failed | successes |
|---|---|---|---|---|---|---|---|---|
| c | 477 of 477 (100.0%) | 0.148 / 0.269 / 0.407 | 0.264 (83) | 0.285 (242) | 0.220 (152) | 0.3072 (477) | 0.4274 (325) | 0.0502 (152) |
| b | 477 of 477 (100.0%) | 0.085 / 0.165 / 0.294 | 0.174 (83) | 0.160 (242) | 0.171 (152) | 0.4100 (477) | 0.5874 (325) | 0.0309 (152) |

MSE is the point-of-no-return comparison (question b); for question c it is shown only for completeness, its target is the actual failure, not the replay fraction.

| run | kind | first onset step (event) | t_pnr 50 / 70 | c: before / after onset | b: before / after onset |
|---|---|---|---|---|---|
| t00_e33_p0_s2 | failed | 240 (stuck) | 160 / 296 | 0.255 / 0.308 | 0.164 / 0.156 |
| t00_e42_n0 | failed | 72 (wrong_object) | 0 / 0 | 0.240 / 0.274 | 0.175 / 0.164 |
| t01_e48_p0_s2 | failed | 104 (missed_grasp) | 120 / 128 | 0.295 / 0.313 | 0.185 / 0.177 |
| t04_e39_p0 | failed | 80 (missed_grasp) | 0 / 0 | 0.260 / 0.244 | 0.232 / 0.161 |
| t06_e43_p0 | failed | 168 (missed_grasp) | 0 / 48 | 0.268 / 0.296 | 0.152 / 0.139 |
| t04_e05_p0_s1 | success |  |  /  | 0.211 / n/a | 0.192 / n/a |
| t04_e29_p0_s2 | success |  |  /  | 0.193 / n/a | 0.179 / n/a |
| t04_e37_p0 | success |  |  /  | 0.217 / n/a | 0.192 / n/a |
| t06_e39_n0 | success |  |  /  | 0.233 / n/a | 0.148 / n/a |
| t07_e23_n0 | success |  |  /  | 0.244 / n/a | 0.149 / n/a |

Successes have no onset: their whole run is in the before column. Plots: plots/<run>.png (black: 20-replay failure fraction or success target 0; green: question c; red: question b; gray lines: t_pnr 50 / 70; orange: automatic events, thick = first onset).

Input resolution: these frames are 256 x 256 per view; question c rerun at 512 x 512 in ../resolution.md (plan amendment 5 A).
