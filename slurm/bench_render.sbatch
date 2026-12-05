#!/bin/bash
#SBATCH --job-name=bench-render
#SBATCH --partition=galhp
#SBATCH --qos=gpu
#SBATCH --gres=gpu:nvidia_l40s:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=06:00:00
#SBATCH --array=0-2
#SBATCH --output=logs/%x-%A_%a.out
#SBATCH --mail-type=FAIL
#SBATCH --mail-user=hr4625@wayne.edu
# results/plan_dec05_benchmark.md step 2: clips of the failed runs and frames at every query (72_benchmark_render.py). No policy loaded.
# Array task 0, 1: OpenVLA-OFT halves (shard 0 / 1 of 2); 2: Pi0.5. Each policy in its own env. Episodes already written are skipped.
# SMOKE=1: one failed run and one success per policy (no sharding), into data/benchmark_smoke. EXTRA: more options for the script.
case $SLURM_ARRAY_TASK_ID in
    0) P=oft; S=0; N=2 ;;
    1) P=oft; S=1; N=2 ;;
    2) P=pi05; S=0; N=1 ;;
esac
X=""
if [ "${SMOKE:-0}" = 1 ]; then S=0; N=1; X="--smoke --clips data/benchmark_smoke/clips --frames data/benchmark_smoke/frames"; fi
if [ $P = oft ]; then source slurm/common.sh; else export PNR_POLICY=pi05; source slurm/common_pi.sh; fi
python scripts/72_benchmark_render.py --policy $P --shard $S --nshards $N $X ${EXTRA}
