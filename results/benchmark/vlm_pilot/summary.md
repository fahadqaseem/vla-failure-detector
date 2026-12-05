# VLM pilot: zero-shot Qwen2.5-VL-7B-Instruct on OpenVLA-OFT frames

78_vlm_pilot.py, results/plan_dec05_benchmark.md amendment 2 C. Greedy decoding, at most 20 new tokens, bf16 on one L40S; model load 293 s, GPU memory after load 16.7 GB (peak). Frames skipped by results/benchmark/exclusions.csv: 0.

Prompt (fixed): The two images show a robot arm doing this task: "<task>". The first image is from a camera facing the robot, the second from a camera on the robot's wrist. Looking at the current scene, how likely is it that the robot will fail to complete the task from this moment on? Reply with one number between 0 and 1 (0 = it will surely succeed, 1 = it will surely fail) and nothing else.

- Queries: 477; parsed: 477 (100.0%).
- Seconds per query (processor + generate): mean 0.17, median 0.16, max 5.55.
- Distinct replies: 2; most common: "0.5" x 476, "0.9" x 1.

| run | kind | queries | parsed | mean probability | seconds per query |
|---|---|---|---|---|---|
| t00_e33_p0_s2 | failed | 65 | 65 | 0.500 | 0.24 |
| t00_e42_n0 | failed | 65 | 65 | 0.500 | 0.16 |
| t01_e48_p0_s2 | failed | 65 | 65 | 0.506 | 0.16 |
| t04_e39_p0 | failed | 65 | 65 | 0.500 | 0.16 |
| t06_e43_p0 | failed | 65 | 65 | 0.500 | 0.16 |
| t04_e05_p0_s1 | success | 30 | 30 | 0.500 | 0.16 |
| t04_e29_p0_s2 | success | 29 | 29 | 0.500 | 0.16 |
| t04_e37_p0 | success | 30 | 30 | 0.500 | 0.16 |
| t06_e39_n0 | success | 31 | 31 | 0.500 | 0.16 |
| t07_e23_n0 | success | 32 | 32 | 0.500 | 0.16 |

Plots: plots/<run>.png (black: 20-replay failure fraction, purple: VLM; letters: automatic events G, D, S, W).
