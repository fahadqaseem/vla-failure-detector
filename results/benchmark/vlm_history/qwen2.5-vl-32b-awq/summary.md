# VLM with a 4-frame history: Qwen/Qwen2.5-VL-32B-Instruct-AWQ, zero shot, OpenVLA-OFT frames

82_vlm_history.py, results/plan_dec05_benchmark.md amendment 4 B. float16 on one L40S; model load 10 s, GPU memory after load 20.8 GB, peak 21.3 GB. Input: the current and up to 3 previous query frames (front + wrist each, oldest first). One forward pass; P(Yes) renormalised over the Yes / No tokens; score = P(Yes). Frames skipped by exclusions.csv: 0. Runs among the 10 that fail the replay-gate check: none.

Context (fixed): The images show a robot arm doing this task: "<task>". They are the most recent moments of the run (up to 4, 8 policy steps apart), oldest first; for each moment the first image is from a camera facing the robot and the second from a camera on the robot's wrist.

- (c) Has the robot already failed at the task: <task>? Answer Yes or No.  score = P(Yes)
- (b) Has the robot made a mistake it cannot recover from? Answer Yes or No.  score = P(Yes)

Seconds per query (processor + one forward pass): mean 1.19, median 1.23, max 2.29; queries 954 (477 per question).

Before / after onset: failed runs only, split at the first automatic onset event (onset_any in actual_failure_candidates.csv); after = at or after that step.

| question | top token Yes or No | P(Yes) min / median / max | failed: mean before onset (n) | failed: mean at or after onset (n) | successes: mean (n) | MSE vs 20-replay truth, all | failed | successes |
|---|---|---|---|---|---|---|---|---|
| c | 477 of 477 (100.0%) | 0.165 / 0.272 / 0.484 | 0.285 (83) | 0.255 (242) | 0.307 (152) | 0.3388 (477) | 0.4525 (325) | 0.0957 (152) |
| b | 477 of 477 (100.0%) | 0.066 / 0.266 / 0.396 | 0.266 (83) | 0.239 (242) | 0.284 (152) | 0.3501 (477) | 0.4752 (325) | 0.0826 (152) |

MSE is the point-of-no-return comparison (question b); for question c it is shown only for completeness, its target is the actual failure, not the replay fraction.

| run | kind | first onset step (event) | t_pnr 50 / 70 | c: before / after onset | b: before / after onset |
|---|---|---|---|---|---|
| t00_e33_p0_s2 | failed | 240 (stuck) | 160 / 296 | 0.267 / 0.263 | 0.260 / 0.248 |
| t00_e42_n0 | failed | 72 (wrong_object) | 0 / 0 | 0.266 / 0.243 | 0.245 / 0.228 |
| t01_e48_p0_s2 | failed | 104 (missed_grasp) | 120 / 128 | 0.344 / 0.296 | 0.308 / 0.277 |
| t04_e39_p0 | failed | 80 (missed_grasp) | 0 / 0 | 0.305 / 0.226 | 0.303 / 0.236 |
| t06_e43_p0 | failed | 168 (missed_grasp) | 0 / 48 | 0.271 / 0.254 | 0.239 / 0.205 |
| t04_e05_p0_s1 | success |  |  /  | 0.332 / n/a | 0.316 / n/a |
| t04_e29_p0_s2 | success |  |  /  | 0.319 / n/a | 0.295 / n/a |
| t04_e37_p0 | success |  |  /  | 0.303 / n/a | 0.289 / n/a |
| t06_e39_n0 | success |  |  /  | 0.285 / n/a | 0.256 / n/a |
| t07_e23_n0 | success |  |  /  | 0.299 / n/a | 0.265 / n/a |

Successes have no onset: their whole run is in the before column. Plots: plots/<run>.png (black: 20-replay failure fraction or success target 0; green: question c; red: question b; gray lines: t_pnr 50 / 70; orange: automatic events, thick = first onset).

Input resolution: these frames are 256 x 256 per view; question c rerun at 512 x 512 in ../resolution.md (plan amendment 5 A).
