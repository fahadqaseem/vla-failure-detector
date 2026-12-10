# Replay-gate failures vs hardware (results/plan_dec05_benchmark.md, amendment 4 A)

81_gate_hardware.py. Collection node / GPU from sacct of the collection arrays (natural 40618606, perturbed 40624750, perturbed_v2 40741831); deterministic GPU kernels at collection = array started after commit 368cf8b (2026-10-19T09:40:58); gate node from sacct of 43613917 (run i of the sorted list was in shard i % 17).

- Collection: alh6 nvidia_l40s on 136 (all 136 runs). Gate: alh2 nvidia_l40s 64, alh3 nvidia_l40s 32, alh4 nvidia_l40s 24, alh5 nvidia_l40s 16.
- So the GPU type is the same for every collection and every check; only the node and the determinism setting differ.

| factor | value | pass | FAIL | FAIL share | Fisher p (this value vs the rest) |
|---|---|---|---|---|---|
| collection node | alh6 | 116 | 20 | 0.15 |  |
| collection GPU | nvidia_l40s | 116 | 20 | 0.15 |  |
| deterministic kernels at collection | no | 9 | 5 | 0.36 | 0.0345 |
| deterministic kernels at collection | yes | 107 | 15 | 0.12 | 0.0345 |
| gate node | alh2 | 55 | 9 | 0.14 | 1 |
| gate node | alh3 | 25 | 7 | 0.22 | 0.252 |
| gate node | alh4 | 21 | 3 | 0.12 | 1 |
| gate node | alh5 | 15 | 1 | 0.06 | 0.466 |
| data set | natural | 9 | 5 | 0.36 | 0.0345 |
| data set | perturbed | 51 | 9 | 0.15 | 1 |
| data set | perturbed_v2 | 56 | 6 | 0.10 | 0.151 |
| task | 0 | 47 | 0 | 0.00 | 0.000169 |
| task | 1 | 14 | 2 | 0.12 | 1 |
| task | 2 | 0 | 1 | 1.00 | 0.147 |
| task | 4 | 27 | 4 | 0.13 | 1 |
| task | 5 | 0 | 1 | 1.00 | 0.147 |
| task | 6 | 18 | 0 | 0.00 | 0.0739 |
| task | 7 | 10 | 4 | 0.29 | 0.128 |
| task | 8 | 0 | 7 | 1.00 | 5.31e-07 |
| task | 9 | 0 | 1 | 1.00 | 0.147 |

Deterministic kernels at collection and data set "natural" are the same split here (every natural run was collected before the switch, every perturbed run after), so these two factors cannot be told apart.

Task 8 in its task definition (LIBERO bddl_files/libero_10/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove.bddl, plan amendment 5 C): it is the only LIBERO-10 task whose two objects to move are two copies of the same object (moka_pot_1 and moka_pot_2, both of type moka_pot), and both must end in the same small cook region of one stove; every other task moves objects of different types. The file alone does not show why its runs fail the gate.

## Same check on the collection node (alh6)

Job 43616117 on alh6 nvidia_l40s: 40 of 40 runs checked (20 failing and 20 passing on alh2 to alh5, the passing ones drawn with default_rng(0)).

- Failing on alh2 to alh5 but passing on alh6: 0 of 20.
- Passing on alh2 to alh5 but failing on alh6: 0 of 20.

| run | data set | det. at collection | gate node | verdict there | failing / first / largest arm diff there | verdict on alh6 | failing / first / largest arm diff on alh6 |
|---|---|---|---|---|---|---|---|
| t01_e07_p0_s1 | perturbed_v2 | yes | alh3 | FAIL | 1 / 96 / 0.0082 | FAIL | 1 / 96 / 0.0082 |
| t01_e30_p0_s2 | perturbed_v2 | yes | alh2 | FAIL | 1 / 472 / 0.0137 | FAIL | 1 / 472 / 0.0137 |
| t02_e10_n0 | natural | no | alh3 | FAIL | 15 / 48 / 0.1395 | FAIL | 15 / 48 / 0.1395 |
| t04_e01_p0_s2 | perturbed_v2 | yes | alh2 | FAIL | 2 / 408 / 0.0278 | FAIL | 2 / 408 / 0.0278 |
| t04_e03_p0 | perturbed | yes | alh2 | FAIL | 5 / 424 / 0.1080 | FAIL | 5 / 424 / 0.1080 |
| t04_e11_n0 | natural | no | alh3 | FAIL | 1 / 504 / 0.0260 | FAIL | 1 / 504 / 0.0260 |
| t04_e16_p0 | perturbed | yes | alh5 | FAIL | 2 / 480 / 0.0301 | FAIL | 2 / 480 / 0.0301 |
| t05_e20_p0 | perturbed | yes | alh4 | FAIL | 16 / 104 / 0.1154 | FAIL | 16 / 104 / 0.1154 |
| t07_e10_p0_s1 | perturbed_v2 | yes | alh2 | FAIL | 1 / 112 / 0.0548 | FAIL | 1 / 112 / 0.0548 |
| t07_e29_p0 | perturbed | yes | alh3 | FAIL | 1 / 240 / 0.1064 | FAIL | 1 / 240 / 0.1064 |
| t07_e29_p0_s1 | perturbed_v2 | yes | alh3 | FAIL | 1 / 72 / 0.1213 | FAIL | 1 / 72 / 0.1213 |
| t07_e33_p0_s1 | perturbed_v2 | yes | alh2 | FAIL | 1 / 472 / 0.0396 | FAIL | 1 / 472 / 0.0396 |
| t08_e04_n0 | natural | no | alh4 | FAIL | 3 / 96 / 0.0681 | FAIL | 3 / 96 / 0.0681 |
| t08_e04_p0 | perturbed | yes | alh4 | FAIL | 11 / 0 / 0.1859 | FAIL | 11 / 0 / 0.1859 |
| t08_e08_p0 | perturbed | yes | alh2 | FAIL | 4 / 112 / 0.1326 | FAIL | 4 / 112 / 0.1326 |
| t08_e10_p0 | perturbed | yes | alh3 | FAIL | 3 / 88 / 0.0858 | FAIL | 3 / 88 / 0.0858 |
| t08_e23_p0 | perturbed | yes | alh3 | FAIL | 7 / 104 / 0.1411 | FAIL | 7 / 104 / 0.1411 |
| t08_e38_n0 | natural | no | alh2 | FAIL | 10 / 128 / 0.1684 | FAIL | 10 / 128 / 0.1684 |
| t08_e38_p0 | perturbed | yes | alh2 | FAIL | 16 / 0 / 0.1630 | FAIL | 16 / 0 / 0.1630 |
| t09_e25_n0 | natural | no | alh2 | FAIL | 17 / 0 / 0.2538 | FAIL | 17 / 0 / 0.2538 |
| t00_e01_p0_s1 | perturbed_v2 | yes | alh2 | pass | 0 / None / 0.0083 | pass | 0 / None / 0.0083 |
| t00_e06_p0_s1 | perturbed_v2 | yes | alh2 | pass | 0 / None / 0.0033 | pass | 0 / None / 0.0033 |
| t00_e08_p0_s1 | perturbed_v2 | yes | alh5 | pass | 0 / None / 0.0075 | pass | 0 / None / 0.0075 |
| t00_e18_p0 | perturbed | yes | alh2 | pass | 0 / None / 0.0066 | pass | 0 / None / 0.0066 |
| t00_e27_p0_s2 | perturbed_v2 | yes | alh4 | pass | 0 / None / 0.0066 | pass | 0 / None / 0.0066 |
| t00_e32_p0_s1 | perturbed_v2 | yes | alh2 | pass | 0 / None / 0.0179 | pass | 0 / None / 0.0179 |
| t01_e32_p0_s1 | perturbed_v2 | yes | alh2 | pass | 0 / None / 0.0040 | pass | 0 / None / 0.0040 |
| t01_e41_n0 | natural | no | alh2 | pass | 0 / None / 0.0055 | pass | 0 / None / 0.0055 |
| t04_e00_p0_s2 | perturbed_v2 | yes | alh3 | pass | 0 / None / 0.0025 | pass | 0 / None / 0.0025 |
| t04_e02_p0 | perturbed | yes | alh2 | pass | 0 / None / 0.0000 | pass | 0 / None / 0.0000 |
| t04_e05_p0 | perturbed | yes | alh2 | pass | 0 / None / 0.0029 | pass | 0 / None / 0.0029 |
| t04_e11_p0 | perturbed | yes | alh2 | pass | 0 / None / 0.0047 | pass | 0 / None / 0.0047 |
| t04_e15_p0 | perturbed | yes | alh5 | pass | 0 / None / 0.0027 | pass | 0 / None / 0.0027 |
| t04_e21_p0_s1 | perturbed_v2 | yes | alh4 | pass | 0 / None / 0.0222 | pass | 0 / None / 0.0222 |
| t04_e42_p0_s1 | perturbed_v2 | yes | alh3 | pass | 0 / None / 0.0033 | pass | 0 / None / 0.0033 |
| t04_e45_p0 | perturbed | yes | alh2 | pass | 0 / None / 0.0000 | pass | 0 / None / 0.0000 |
| t04_e48_p0_s1 | perturbed_v2 | yes | alh5 | pass | 0 / None / 0.0055 | pass | 0 / None / 0.0055 |
| t06_e28_p0 | perturbed | yes | alh2 | pass | 0 / None / 0.0382 | pass | 0 / None / 0.0382 |
| t07_e08_p0_s1 | perturbed_v2 | yes | alh3 | pass | 0 / None / 0.0075 | pass | 0 / None / 0.0075 |
| t07_e09_p0_s2 | perturbed_v2 | yes | alh2 | pass | 0 / None / 0.0000 | pass | 0 / None / 0.0000 |

## Every run

| run | data set | collection array task, node, GPU, start | det. | gate node, GPU | verdict |
|---|---|---|---|---|---|
| t00_e00_p0_s1 | perturbed_v2 | 40741831_0, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh4, nvidia_l40s | pass |
| t00_e01_p0_s1 | perturbed_v2 | 40741831_0, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh2, nvidia_l40s | pass |
| t00_e01_p0_s2 | perturbed_v2 | 40741831_0, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh3, nvidia_l40s | pass |
| t00_e04_p0_s1 | perturbed_v2 | 40741831_0, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh3, nvidia_l40s | pass |
| t00_e06_p0_s1 | perturbed_v2 | 40741831_0, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh2, nvidia_l40s | pass |
| t00_e07_p0 | perturbed | 40624750_0, alh6, nvidia_l40s, 2026-10-19T17:17:17 | yes | alh2, nvidia_l40s | pass |
| t00_e08_n0 | natural | 40618606_0, alh6, nvidia_l40s, 2026-10-18T03:25:44 | no | alh2, nvidia_l40s | pass |
| t00_e08_p0_s1 | perturbed_v2 | 40741831_0, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh5, nvidia_l40s | pass |
| t00_e08_p0_s2 | perturbed_v2 | 40741831_0, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh5, nvidia_l40s | pass |
| t00_e09_p0 | perturbed | 40624750_0, alh6, nvidia_l40s, 2026-10-19T17:17:17 | yes | alh4, nvidia_l40s | pass |
| t00_e09_p0_s1 | perturbed_v2 | 40741831_0, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh4, nvidia_l40s | pass |
| t00_e10_p0_s1 | perturbed_v2 | 40741831_0, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh2, nvidia_l40s | pass |
| t00_e13_p0 | perturbed | 40624750_0, alh6, nvidia_l40s, 2026-10-19T17:17:17 | yes | alh3, nvidia_l40s | pass |
| t00_e14_n0 | natural | 40618606_0, alh6, nvidia_l40s, 2026-10-18T03:25:44 | no | alh3, nvidia_l40s | pass |
| t00_e14_p0_s2 | perturbed_v2 | 40741831_0, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh2, nvidia_l40s | pass |
| t00_e15_p0_s2 | perturbed_v2 | 40741831_0, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh2, nvidia_l40s | pass |
| t00_e17_p0_s1 | perturbed_v2 | 40741831_0, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh2, nvidia_l40s | pass |
| t00_e17_p0_s2 | perturbed_v2 | 40741831_0, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh4, nvidia_l40s | pass |
| t00_e18_p0 | perturbed | 40624750_0, alh6, nvidia_l40s, 2026-10-19T17:17:17 | yes | alh2, nvidia_l40s | pass |
| t00_e18_p0_s2 | perturbed_v2 | 40741831_0, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh3, nvidia_l40s | pass |
| t00_e20_p0 | perturbed | 40624750_0, alh6, nvidia_l40s, 2026-10-19T17:17:17 | yes | alh3, nvidia_l40s | pass |
| t00_e20_p0_s2 | perturbed_v2 | 40741831_0, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh2, nvidia_l40s | pass |
| t00_e23_p0_s1 | perturbed_v2 | 40741831_0, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh2, nvidia_l40s | pass |
| t00_e24_p0_s1 | perturbed_v2 | 40741831_0, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh2, nvidia_l40s | pass |
| t00_e26_p0_s1 | perturbed_v2 | 40741831_0, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh5, nvidia_l40s | pass |
| t00_e27_n0 | natural | 40618606_0, alh6, nvidia_l40s, 2026-10-18T03:25:44 | no | alh5, nvidia_l40s | pass |
| t00_e27_p0_s2 | perturbed_v2 | 40741831_0, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh4, nvidia_l40s | pass |
| t00_e28_p0 | perturbed | 40624750_0, alh6, nvidia_l40s, 2026-10-19T17:17:17 | yes | alh4, nvidia_l40s | pass |
| t00_e28_p0_s1 | perturbed_v2 | 40741831_0, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh2, nvidia_l40s | pass |
| t00_e29_p0 | perturbed | 40624750_0, alh6, nvidia_l40s, 2026-10-19T17:17:17 | yes | alh3, nvidia_l40s | pass |
| t00_e32_p0 | perturbed | 40624750_0, alh6, nvidia_l40s, 2026-10-19T17:17:17 | yes | alh3, nvidia_l40s | pass |
| t00_e32_p0_s1 | perturbed_v2 | 40741831_0, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh2, nvidia_l40s | pass |
| t00_e32_p0_s2 | perturbed_v2 | 40741831_0, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh2, nvidia_l40s | pass |
| t00_e33_p0_s2 | perturbed_v2 | 40741831_0, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh2, nvidia_l40s | pass |
| t00_e36_p0_s2 | perturbed_v2 | 40741831_0, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh4, nvidia_l40s | pass |
| t00_e39_p0_s2 | perturbed_v2 | 40741831_0, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh2, nvidia_l40s | pass |
| t00_e41_p0 | perturbed | 40624750_0, alh6, nvidia_l40s, 2026-10-19T17:17:17 | yes | alh3, nvidia_l40s | pass |
| t00_e41_p0_s1 | perturbed_v2 | 40741831_0, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh3, nvidia_l40s | pass |
| t00_e42_n0 | natural | 40618606_0, alh6, nvidia_l40s, 2026-10-18T03:25:44 | no | alh2, nvidia_l40s | pass |
| t00_e42_p0 | perturbed | 40624750_0, alh6, nvidia_l40s, 2026-10-19T17:17:17 | yes | alh2, nvidia_l40s | pass |
| t00_e42_p0_s1 | perturbed_v2 | 40741831_0, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh2, nvidia_l40s | pass |
| t00_e43_p0 | perturbed | 40624750_0, alh6, nvidia_l40s, 2026-10-19T17:17:17 | yes | alh5, nvidia_l40s | pass |
| t00_e44_p0 | perturbed | 40624750_0, alh6, nvidia_l40s, 2026-10-19T17:17:17 | yes | alh5, nvidia_l40s | pass |
| t00_e46_p0_s1 | perturbed_v2 | 40741831_0, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh4, nvidia_l40s | pass |
| t00_e48_p0 | perturbed | 40624750_0, alh6, nvidia_l40s, 2026-10-19T17:17:17 | yes | alh4, nvidia_l40s | pass |
| t00_e48_p0_s1 | perturbed_v2 | 40741831_0, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh2, nvidia_l40s | pass |
| t00_e49_p0_s2 | perturbed_v2 | 40741831_0, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh3, nvidia_l40s | pass |
| t01_e07_p0_s1 | perturbed_v2 | 40741831_1, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh3, nvidia_l40s | FAIL |
| t01_e18_p0_s1 | perturbed_v2 | 40741831_1, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh2, nvidia_l40s | pass |
| t01_e25_p0_s1 | perturbed_v2 | 40741831_1, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh2, nvidia_l40s | pass |
| t01_e30_p0_s2 | perturbed_v2 | 40741831_1, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh2, nvidia_l40s | FAIL |
| t01_e31_p0 | perturbed | 40624750_1, alh6, nvidia_l40s, 2026-10-19T17:35:47 | yes | alh4, nvidia_l40s | pass |
| t01_e32_p0_s1 | perturbed_v2 | 40741831_1, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh2, nvidia_l40s | pass |
| t01_e33_p0 | perturbed | 40624750_1, alh6, nvidia_l40s, 2026-10-19T17:35:47 | yes | alh3, nvidia_l40s | pass |
| t01_e34_p0 | perturbed | 40624750_1, alh6, nvidia_l40s, 2026-10-19T17:35:47 | yes | alh3, nvidia_l40s | pass |
| t01_e35_p0_s2 | perturbed_v2 | 40741831_1, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh2, nvidia_l40s | pass |
| t01_e41_n0 | natural | 40618606_1, alh6, nvidia_l40s, 2026-10-18T03:35:19 | no | alh2, nvidia_l40s | pass |
| t01_e41_p0_s2 | perturbed_v2 | 40741831_1, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh2, nvidia_l40s | pass |
| t01_e43_p0_s1 | perturbed_v2 | 40741831_1, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh5, nvidia_l40s | pass |
| t01_e43_p0_s2 | perturbed_v2 | 40741831_1, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh5, nvidia_l40s | pass |
| t01_e45_p0_s1 | perturbed_v2 | 40741831_1, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh4, nvidia_l40s | pass |
| t01_e48_p0_s1 | perturbed_v2 | 40741831_1, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh4, nvidia_l40s | pass |
| t01_e48_p0_s2 | perturbed_v2 | 40741831_1, alh6, nvidia_l40s, 2026-10-23T07:33:57 | yes | alh2, nvidia_l40s | pass |
| t02_e10_n0 | natural | 40618606_2, alh6, nvidia_l40s, 2026-10-18T03:43:38 | no | alh3, nvidia_l40s | FAIL |
| t04_e00_p0_s2 | perturbed_v2 | 40741831_2, alh6, nvidia_l40s, 2026-10-23T07:53:00 | yes | alh3, nvidia_l40s | pass |
| t04_e01_p0_s2 | perturbed_v2 | 40741831_2, alh6, nvidia_l40s, 2026-10-23T07:53:00 | yes | alh2, nvidia_l40s | FAIL |
| t04_e02_p0 | perturbed | 40624750_4, alh6, nvidia_l40s, 2026-10-19T17:48:59 | yes | alh2, nvidia_l40s | pass |
| t04_e03_p0 | perturbed | 40624750_4, alh6, nvidia_l40s, 2026-10-19T17:48:59 | yes | alh2, nvidia_l40s | FAIL |
| t04_e04_p0_s2 | perturbed_v2 | 40741831_2, alh6, nvidia_l40s, 2026-10-23T07:53:00 | yes | alh4, nvidia_l40s | pass |
| t04_e05_p0 | perturbed | 40624750_4, alh6, nvidia_l40s, 2026-10-19T17:48:59 | yes | alh2, nvidia_l40s | pass |
| t04_e08_p0 | perturbed | 40624750_4, alh6, nvidia_l40s, 2026-10-19T17:48:59 | yes | alh3, nvidia_l40s | pass |
| t04_e11_n0 | natural | 40618606_4, alh6, nvidia_l40s, 2026-10-18T03:59:04 | no | alh3, nvidia_l40s | FAIL |
| t04_e11_p0 | perturbed | 40624750_4, alh6, nvidia_l40s, 2026-10-19T17:48:59 | yes | alh2, nvidia_l40s | pass |
| t04_e12_p0 | perturbed | 40624750_4, alh6, nvidia_l40s, 2026-10-19T17:48:59 | yes | alh2, nvidia_l40s | pass |
| t04_e13_p0 | perturbed | 40624750_4, alh6, nvidia_l40s, 2026-10-19T17:48:59 | yes | alh2, nvidia_l40s | pass |
| t04_e15_p0 | perturbed | 40624750_4, alh6, nvidia_l40s, 2026-10-19T17:48:59 | yes | alh5, nvidia_l40s | pass |
| t04_e16_p0 | perturbed | 40624750_4, alh6, nvidia_l40s, 2026-10-19T17:48:59 | yes | alh5, nvidia_l40s | FAIL |
| t04_e21_p0 | perturbed | 40624750_4, alh6, nvidia_l40s, 2026-10-19T17:48:59 | yes | alh4, nvidia_l40s | pass |
| t04_e21_p0_s1 | perturbed_v2 | 40741831_2, alh6, nvidia_l40s, 2026-10-23T07:53:00 | yes | alh4, nvidia_l40s | pass |
| t04_e24_p0_s2 | perturbed_v2 | 40741831_2, alh6, nvidia_l40s, 2026-10-23T07:53:00 | yes | alh2, nvidia_l40s | pass |
| t04_e32_p0 | perturbed | 40624750_4, alh6, nvidia_l40s, 2026-10-19T17:48:59 | yes | alh3, nvidia_l40s | pass |
| t04_e33_p0_s1 | perturbed_v2 | 40741831_2, alh6, nvidia_l40s, 2026-10-23T07:53:00 | yes | alh3, nvidia_l40s | pass |
| t04_e33_p0_s2 | perturbed_v2 | 40741831_2, alh6, nvidia_l40s, 2026-10-23T07:53:00 | yes | alh2, nvidia_l40s | pass |
| t04_e35_p0 | perturbed | 40624750_4, alh6, nvidia_l40s, 2026-10-19T17:48:59 | yes | alh2, nvidia_l40s | pass |
| t04_e39_p0 | perturbed | 40624750_4, alh6, nvidia_l40s, 2026-10-19T17:48:59 | yes | alh2, nvidia_l40s | pass |
| t04_e41_p0 | perturbed | 40624750_4, alh6, nvidia_l40s, 2026-10-19T17:48:59 | yes | alh4, nvidia_l40s | pass |
| t04_e41_p0_s2 | perturbed_v2 | 40741831_2, alh6, nvidia_l40s, 2026-10-23T07:53:00 | yes | alh2, nvidia_l40s | pass |
| t04_e42_p0 | perturbed | 40624750_4, alh6, nvidia_l40s, 2026-10-19T17:48:59 | yes | alh3, nvidia_l40s | pass |
| t04_e42_p0_s1 | perturbed_v2 | 40741831_2, alh6, nvidia_l40s, 2026-10-23T07:53:00 | yes | alh3, nvidia_l40s | pass |
| t04_e45_p0 | perturbed | 40624750_4, alh6, nvidia_l40s, 2026-10-19T17:48:59 | yes | alh2, nvidia_l40s | pass |
| t04_e45_p0_s2 | perturbed_v2 | 40741831_2, alh6, nvidia_l40s, 2026-10-23T07:53:00 | yes | alh2, nvidia_l40s | pass |
| t04_e47_p0 | perturbed | 40624750_4, alh6, nvidia_l40s, 2026-10-19T17:48:59 | yes | alh2, nvidia_l40s | pass |
| t04_e48_p0 | perturbed | 40624750_4, alh6, nvidia_l40s, 2026-10-19T17:48:59 | yes | alh5, nvidia_l40s | pass |
| t04_e48_p0_s1 | perturbed_v2 | 40741831_2, alh6, nvidia_l40s, 2026-10-23T07:53:00 | yes | alh5, nvidia_l40s | pass |
| t04_e49_p0 | perturbed | 40624750_4, alh6, nvidia_l40s, 2026-10-19T17:48:59 | yes | alh4, nvidia_l40s | pass |
| t05_e20_p0 | perturbed | 40624750_5, alh6, nvidia_l40s, 2026-10-19T17:50:27 | yes | alh4, nvidia_l40s | FAIL |
| t06_e04_p0 | perturbed | 40624750_6, alh6, nvidia_l40s, 2026-10-19T17:50:47 | yes | alh2, nvidia_l40s | pass |
| t06_e11_p0 | perturbed | 40624750_6, alh6, nvidia_l40s, 2026-10-19T17:50:47 | yes | alh3, nvidia_l40s | pass |
| t06_e12_p0 | perturbed | 40624750_6, alh6, nvidia_l40s, 2026-10-19T17:50:47 | yes | alh3, nvidia_l40s | pass |
| t06_e23_n0 | natural | 40618606_6, alh6, nvidia_l40s, 2026-10-18T04:09:57 | no | alh2, nvidia_l40s | pass |
| t06_e24_p0 | perturbed | 40624750_6, alh6, nvidia_l40s, 2026-10-19T17:50:47 | yes | alh2, nvidia_l40s | pass |
| t06_e25_n0 | natural | 40618606_6, alh6, nvidia_l40s, 2026-10-18T04:09:57 | no | alh2, nvidia_l40s | pass |
| t06_e26_n0 | natural | 40618606_6, alh6, nvidia_l40s, 2026-10-18T04:09:57 | no | alh4, nvidia_l40s | pass |
| t06_e26_p0 | perturbed | 40624750_6, alh6, nvidia_l40s, 2026-10-19T17:50:47 | yes | alh2, nvidia_l40s | pass |
| t06_e27_n0 | natural | 40618606_6, alh6, nvidia_l40s, 2026-10-18T04:09:57 | no | alh3, nvidia_l40s | pass |
| t06_e27_p0 | perturbed | 40624750_6, alh6, nvidia_l40s, 2026-10-19T17:50:47 | yes | alh3, nvidia_l40s | pass |
| t06_e28_p0 | perturbed | 40624750_6, alh6, nvidia_l40s, 2026-10-19T17:50:47 | yes | alh2, nvidia_l40s | pass |
| t06_e30_p0 | perturbed | 40624750_6, alh6, nvidia_l40s, 2026-10-19T17:50:47 | yes | alh2, nvidia_l40s | pass |
| t06_e31_p0 | perturbed | 40624750_6, alh6, nvidia_l40s, 2026-10-19T17:50:47 | yes | alh2, nvidia_l40s | pass |
| t06_e33_p0 | perturbed | 40624750_6, alh6, nvidia_l40s, 2026-10-19T17:50:47 | yes | alh5, nvidia_l40s | pass |
| t06_e35_p0 | perturbed | 40624750_6, alh6, nvidia_l40s, 2026-10-19T17:50:47 | yes | alh5, nvidia_l40s | pass |
| t06_e43_p0 | perturbed | 40624750_6, alh6, nvidia_l40s, 2026-10-19T17:50:47 | yes | alh4, nvidia_l40s | pass |
| t06_e45_p0 | perturbed | 40624750_6, alh6, nvidia_l40s, 2026-10-19T17:50:47 | yes | alh4, nvidia_l40s | pass |
| t06_e46_p0 | perturbed | 40624750_6, alh6, nvidia_l40s, 2026-10-19T17:50:47 | yes | alh2, nvidia_l40s | pass |
| t07_e03_p0 | perturbed | 40624750_7, alh6, nvidia_l40s, 2026-10-19T18:00:27 | yes | alh3, nvidia_l40s | pass |
| t07_e08_p0_s1 | perturbed_v2 | 40741831_5, alh6, nvidia_l40s, 2026-10-23T08:19:57 | yes | alh3, nvidia_l40s | pass |
| t07_e09_p0_s2 | perturbed_v2 | 40741831_5, alh6, nvidia_l40s, 2026-10-23T08:19:57 | yes | alh2, nvidia_l40s | pass |
| t07_e10_p0_s1 | perturbed_v2 | 40741831_5, alh6, nvidia_l40s, 2026-10-23T08:19:57 | yes | alh2, nvidia_l40s | FAIL |
| t07_e14_p0 | perturbed | 40624750_7, alh6, nvidia_l40s, 2026-10-19T18:00:27 | yes | alh2, nvidia_l40s | pass |
| t07_e19_p0 | perturbed | 40624750_7, alh6, nvidia_l40s, 2026-10-19T18:00:27 | yes | alh4, nvidia_l40s | pass |
| t07_e28_p0_s1 | perturbed_v2 | 40741831_5, alh6, nvidia_l40s, 2026-10-23T08:19:57 | yes | alh2, nvidia_l40s | pass |
| t07_e29_p0 | perturbed | 40624750_7, alh6, nvidia_l40s, 2026-10-19T18:00:27 | yes | alh3, nvidia_l40s | FAIL |
| t07_e29_p0_s1 | perturbed_v2 | 40741831_5, alh6, nvidia_l40s, 2026-10-23T08:19:57 | yes | alh3, nvidia_l40s | FAIL |
| t07_e33_p0_s1 | perturbed_v2 | 40741831_5, alh6, nvidia_l40s, 2026-10-23T08:19:57 | yes | alh2, nvidia_l40s | FAIL |
| t07_e33_p0_s2 | perturbed_v2 | 40741831_5, alh6, nvidia_l40s, 2026-10-23T08:19:57 | yes | alh2, nvidia_l40s | pass |
| t07_e34_p0_s1 | perturbed_v2 | 40741831_5, alh6, nvidia_l40s, 2026-10-23T08:19:57 | yes | alh2, nvidia_l40s | pass |
| t07_e43_p0_s1 | perturbed_v2 | 40741831_5, alh6, nvidia_l40s, 2026-10-23T08:19:57 | yes | alh5, nvidia_l40s | pass |
| t07_e47_p0 | perturbed | 40624750_7, alh6, nvidia_l40s, 2026-10-19T18:00:27 | yes | alh5, nvidia_l40s | pass |
| t08_e04_n0 | natural | 40618606_8, alh6, nvidia_l40s, 2026-10-18T04:18:24 | no | alh4, nvidia_l40s | FAIL |
| t08_e04_p0 | perturbed | 40624750_8, alh6, nvidia_l40s, 2026-10-19T18:01:07 | yes | alh4, nvidia_l40s | FAIL |
| t08_e08_p0 | perturbed | 40624750_8, alh6, nvidia_l40s, 2026-10-19T18:01:07 | yes | alh2, nvidia_l40s | FAIL |
| t08_e10_p0 | perturbed | 40624750_8, alh6, nvidia_l40s, 2026-10-19T18:01:07 | yes | alh3, nvidia_l40s | FAIL |
| t08_e23_p0 | perturbed | 40624750_8, alh6, nvidia_l40s, 2026-10-19T18:01:07 | yes | alh3, nvidia_l40s | FAIL |
| t08_e38_n0 | natural | 40618606_8, alh6, nvidia_l40s, 2026-10-18T04:18:24 | no | alh2, nvidia_l40s | FAIL |
| t08_e38_p0 | perturbed | 40624750_8, alh6, nvidia_l40s, 2026-10-19T18:01:07 | yes | alh2, nvidia_l40s | FAIL |
| t09_e25_n0 | natural | 40618606_9, alh6, nvidia_l40s, 2026-10-18T04:18:38 | no | alh2, nvidia_l40s | FAIL |
