#!/bin/bash
#SBATCH --job-name=gt20-oft-sweep
#SBATCH --partition=galhp
#SBATCH --qos=gpu
#SBATCH --gres=gpu:nvidia_l40s:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=48G
#SBATCH --time=7-00:00:00
#SBATCH --output=logs/%x-%j.out
#SBATCH --mail-type=FAIL
#SBATCH --mail-user=hr4625@wayne.edu
# Nov 27: one worker after all worker jobs of policy P (oft|pi05) end (afterany). Runs exactly the P branch of slurm/gt20_worker.sbatch
# (same script and settings: OFT noise 0.05, Pi0.5 noise 0 as its scans; every 8, K 20, seed 20, +200); 67_gt20_worker.py passes until
# no checkpoint is missing, taking over stale locks of timed-out workers. Then 70_gt20_complete.py. GPU cap: if the next GPU array was
# throttled to 4 while this runs, PI05_JOB names it and this job sets it back to 5 at the end (OFT sweeper only; nothing for Pi0.5).
cd ~/vla-failure-detector
P=${P:-oft}
P=$P bash slurm/gt20_worker.sbatch
rc=$?
python scripts/70_gt20_complete.py --targets results/gt20/targets_$P.txt --dir data/gt20/$P
[ -n "$PI05_JOB" ] && scontrol update JobId=$PI05_JOB ArrayTaskThrottle=5
exit $rc
