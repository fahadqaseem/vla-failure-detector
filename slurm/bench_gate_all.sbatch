#!/bin/bash
#SBATCH --job-name=bench-gate-all
#SBATCH --partition=galhp
#SBATCH --qos=gpu
#SBATCH --gres=gpu:nvidia_l40s:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=48G
#SBATCH --time=01:30:00
#SBATCH --array=0-16
#SBATCH --output=logs/%x-%A_%a.out
#SBATCH --mail-type=FAIL
#SBATCH --mail-user=hr4625@wayne.edu
# results/plan_dec05_benchmark.md amendment 3 A: replay-gate check (75_action_gate.py) on the 136 OFT failed runs of regression v2,
# 17 shards of 8 runs, output data/benchmark_gate/shard_XX.json.
source slurm/common.sh
python scripts/75_action_gate.py --runs_file results/gt20/targets_oft.txt --shard $SLURM_ARRAY_TASK_ID --nshards 17 \
    --out data/benchmark_gate/shard_$(printf %02d $SLURM_ARRAY_TASK_ID)
