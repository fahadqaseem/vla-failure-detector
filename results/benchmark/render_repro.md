# Benchmark frames rendered twice (2026-12-05 05:05)

First run data/benchmark_frames_v1 vs rerun data/benchmark_frames (same code for the images, same episodes). An image counts as different if any pixel differs.

| policy | episodes compared | identical episodes | images compared | images different | largest share of pixels changed in one image | largest pixel change (of 255) | largest mean change in one image |
|---|---|---|---|---|---|---|---|
| oft | 272 | 271 | 26778 | 2 | 0.00% | 1 | 0.000 |
| pi05 | 74 | 44 | 7206 | 175 | 47.31% | 114 | 1.263 |

Episodes with different images (camera and query step):

- oft t08_e38_p0: wrist 168, wrist 336
- pi05 t00_e01_p0_s1: front 280, wrist 280
- pi05 t00_e03_p0_s1: front 208, front 216, wrist 64, wrist 208, wrist 216, wrist 224
- pi05 t00_e06_p0_s1: front 200, front 424, front 432, front 472, front 512, wrist 200, wrist 424, wrist 432, wrist 472, wrist 512
- pi05 t00_e10_n0: front 96, front 152, front 160, wrist 72, wrist 88, wrist 96, wrist 152, wrist 160
- pi05 t00_e10_p0_s1: front 200, front 456, front 464, front 472, front 480, front 488, front 496, front 504, wrist 200, wrist 456, wrist 464, wrist 472, wrist 480, wrist 488, wrist 496, wrist 504
- pi05 t00_e14_n0: front 448, wrist 128, wrist 448, wrist 456
- pi05 t00_e14_p0: front 64, front 80, wrist 64, wrist 80
- pi05 t00_e24_p0: front 56, wrist 56
- pi05 t00_e25_p0: front 192, wrist 192
- pi05 t00_e30_p0: front 208, wrist 208
- pi05 t00_e32_p0_s1: front 136, front 144, front 232, wrist 128, wrist 136, wrist 144, wrist 232
- pi05 t00_e41_p0_s1: front 128, front 184, front 192, front 200, front 208, front 216, front 224, front 496, front 504, front 512, wrist 80, wrist 128, wrist 184, wrist 192, wrist 200, wrist 208, wrist 216, wrist 224, wrist 496, wrist 504, wrist 512
- pi05 t00_e49_n0: front 80, wrist 80
- pi05 t01_e13_n0: front 192, wrist 112, wrist 120, wrist 192, wrist 208
- pi05 t01_e16_p0: front 352, front 456, front 472, front 512, wrist 112, wrist 136, wrist 352, wrist 456, wrist 472, wrist 512
- pi05 t01_e23_p0_s1: front 64, front 72, front 80, front 96, front 104, front 112, front 128, front 168, wrist 64, wrist 72, wrist 80, wrist 96, wrist 104, wrist 112, wrist 128, wrist 168
- pi05 t01_e26_n0: front 80, wrist 80
- pi05 t01_e27_n0: front 80, front 96, wrist 80, wrist 96
- pi05 t01_e32_p0_s1: front 112, front 128, wrist 112, wrist 128
- pi05 t01_e34_p0: front 88, front 112, front 224, front 352, wrist 88, wrist 96, wrist 112, wrist 224, wrist 352
- pi05 t01_e40_p0: front 464, wrist 464
- pi05 t01_e41_n0: front 112, front 120, wrist 112, wrist 120
- pi05 t01_e46_n0: front 96, front 112, front 120, wrist 88, wrist 96, wrist 112, wrist 120
- pi05 t07_e06_p0_s1: wrist 208
- pi05 t07_e28_p0_s1: front 80, front 96, front 120, front 176, wrist 80, wrist 96, wrist 120, wrist 176, wrist 272
- pi05 t07_e29_p0_s1: front 128, wrist 128
- pi05 t07_e34_n0: front 480, wrist 480
- pi05 t07_e42_p0_s1: front 200, front 208, front 216, front 232, wrist 56, wrist 200, wrist 208, wrist 216, wrist 232
- pi05 t07_e43_n0: wrist 96
- pi05 t07_e49_p0_s1: front 72, wrist 72
