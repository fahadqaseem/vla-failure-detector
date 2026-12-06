#!/bin/bash
#SBATCH --job-name=bench-gate-alh6
#SBATCH --partition=galhp
#SBATCH --qos=gpu
#SBATCH --gres=gpu:nvidia_l40s:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=48G
#SBATCH --time=01:30:00
#SBATCH --nodelist=alh6
#SBATCH --array=0-4
#SBATCH --output=logs/%x-%A_%a.out
#SBATCH --mail-type=FAIL
#SBATCH --mail-user=hr4625@wayne.edu
# results/plan_dec05_benchmark.md amendment 4 A: the same replay-gate check pinned to alh6 (the node every OFT episode was collected on)
# for the 20 failing + 20 drawn passing runs (results/benchmark/gate_rerun_runs.txt), 5 shards of 8, output data/benchmark_gate_alh6/.
source slurm/common.sh
echo "node $(hostname), GPU $(nvidia-smi --query-gpu=name --format=csv,noheader)"
python scripts/75_action_gate.py --runs_file results/benchmark/gate_rerun_runs.txt --shard $SLURM_ARRAY_TASK_ID --nshards 5 \
    --out data/benchmark_gate_alh6/shard_$(printf %02d $SLURM_ARRAY_TASK_ID)
