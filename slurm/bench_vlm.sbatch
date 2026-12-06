#!/bin/bash
#SBATCH --job-name=bench-vlm
#SBATCH --partition=galhp
#SBATCH --qos=gpu
#SBATCH --gres=gpu:nvidia_l40s:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=48G
#SBATCH --time=02:00:00
#SBATCH --output=logs/%x-%j.out
#SBATCH --mail-type=FAIL
#SBATCH --mail-user=hr4625@wayne.edu
# results/plan_dec05_benchmark.md amendment 2 C: zero-shot Qwen2.5-VL-7B-Instruct pilot (78_vlm_pilot.py). EXTRA: e.g. --limit 3 --out ...
# Amendment 3 C: SCRIPT=scripts/80_vlm_yesno.py (yes/no token probability).
# Amendment 4 B: SCRIPT=scripts/82_vlm_history.py; 32B AWQ with EXTRA_PYTHONPATH=$HOME/envs/awq_extra (autoawq 0.2.9, --no-deps).
source $HOME/envs/pi/bin/activate
export HF_HOME="${HF_HOME:-$HOME/.cache/huggingface}" HF_HUB_OFFLINE=1 TORCHDYNAMO_DISABLE=1 PYTHONPATH="$SLURM_SUBMIT_DIR${EXTRA_PYTHONPATH:+:$EXTRA_PYTHONPATH}"
cd "$SLURM_SUBMIT_DIR"
python ${SCRIPT:-scripts/78_vlm_pilot.py} ${EXTRA}
