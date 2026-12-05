# Benchmark clips and frames (2026-12-05 05:11)

72_benchmark_render.py (slurm/bench_render.sbatch): recorded actions replayed with the restore_query method, exact saved state put back at every query (every 8 steps); no policy. Frames: front and wrist at every query step, lossless WebP, upright (pnr/frames.py), data/benchmark_frames/<policy>/ (git-ignored). Clips: failed runs only, results/benchmark/clips/ (in git; every file under 50 MB). Frames were rendered twice; results/benchmark/render_repro.md compares the two runs.

Replay check: drift = replayed vs recorded eef distance; the saved state is put back at every query, so it never builds up over more than one 8-step chunk. A query frame is flagged when the chunk that produced its image had a drift over 1 mm (drift_q_mm in the npz); its image may then differ from what the policy saw.

| policy | kind | episodes expected | written | query frames (each = front + wrist) | flagged over 1 mm (over 10 mm) | frames on disk | clips | clips on disk | largest clip | max drift |
|---|---|---|---|---|---|---|---|---|---|---|
| oft | failed | 136 | 136 | 8840 | 94 (26) | 0.80 GB | 136 | 0.14 GB | 1.4 MB | 38.31 mm |
| oft | success | 136 | 136 | 4549 | 10 (1) | 0.43 GB | - | - | - | 39.62 mm |
| pi05 | failed | 37 | 37 | 2405 | 0 (0) | 0.23 GB | 37 | 0.04 GB | 1.3 MB | 0.32 mm |
| pi05 | success | 37 | 37 | 1198 | 0 (0) | 0.11 GB | - | - | - | 0.06 mm |

- oft successes per task (= failed runs per task): task 0: 47, task 1: 16, task 2: 1, task 4: 31, task 5: 1, task 6: 18, task 7: 14, task 8: 7, task 9: 1
- pi05 successes per task (= failed runs per task): task 0: 9, task 1: 5, task 4: 4, task 6: 15, task 7: 4

Episodes with flagged query frames (query step and drift of the chunk before it, mm):

| policy | episode | kind | largest chunk drift (mm) | flagged query steps |
|---|---|---|---|---|
| oft | t02_e10_n0 | failed | 3.7 | 64 (1.4), 72 (1.4), 88 (1.0), 96 (1.9), 104 (3.7), 208 (2.4), 216 (2.1), 224 (1.6), 232 (1.1), 240 (2.5) |
| oft | t04_e01_p0_s2 | failed | 3.8 | 384 (3.8), 408 (1.1), 464 (1.5) |
| oft | t04_e03_p0 | failed | 3.7 | 424 (3.4), 432 (1.8), 480 (1.5), 488 (3.7), 512 (1.2) |
| oft | t04_e04_p0_s2 | failed | 3.0 | 472 (1.9), 480 (1.7), 504 (3.0) |
| oft | t04_e11_n0 | failed | 5.9 | 496 (5.9) |
| oft | t04_e16_p0 | failed | 8.3 | 488 (8.3) |
| oft | t04_e21_p0_s1 | failed | 2.1 | 472 (2.1) |
| oft | t04_e41_p0_s2 | failed | 5.1 | 496 (5.1) |
| oft | t05_e20_p0 | failed | 17.0 | 320 (6.1), 328 (12.6), 336 (13.2), 344 (14.7), 352 (17.0), 360 (16.4), 368 (15.7), 376 (13.7), 384 (13.6), 392 (11.3), 400 (9.0), 408 (11.4), 416 (13.2), 424 (12.6), 432 (9.4), 440 (6.4), 472 (3.1), 480 (10.6), 488 (1.6) |
| oft | t07_e29_p0 | failed | 2.3 | 240 (2.3) |
| oft | t09_e25_n0 | failed | 38.3 | 128 (29.5), 136 (38.3), 144 (34.8), 152 (35.0), 160 (35.2), 168 (33.8), 176 (32.9), 184 (33.5), 192 (32.7), 200 (31.9), 208 (30.7), 216 (28.9), 224 (28.8), 232 (5.7), 240 (1.1), 248 (1.5), 256 (1.4), 264 (2.6), 272 (2.1), 280 (2.3), 288 (2.6), 296 (2.9), 304 (3.1), 312 (3.2), 320 (3.3), 328 (3.3), 336 (3.4), 344 (3.5), 352 (3.5), 360 (3.4), 368 (3.8), 376 (4.2), 384 (5.4), 392 (4.8), 400 (5.2), 408 (5.9), 416 (5.7), 424 (5.4), 432 (6.1), 440 (6.1), 448 (5.7), 456 (6.1), 464 (8.6), 472 (7.9), 480 (6.9), 488 (6.9), 496 (5.6), 504 (5.7), 512 (5.8) |
| oft | t02_e47_n0 | success | 3.0 | 80 (3.0), 88 (2.1), 96 (2.0), 104 (1.2) |
| oft | t05_e05_p0 | success | 39.6 | 184 (39.6) |
| oft | t09_e43_n0 | success | 6.1 | 144 (4.2), 152 (4.6), 160 (6.1), 224 (1.2), 232 (2.0) |

Total: frames 1.58 GB, clips 0.17 GB. Missing: 0.
