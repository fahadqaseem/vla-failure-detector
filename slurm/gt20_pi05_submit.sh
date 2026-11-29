#!/bin/bash
# Nov 28: Pi0.5 side of the 20-replay chain, as OFT. Sweeper (1 L40S, Pi0.5 branch of gt20_worker.sbatch, noise 0) after all Pi0.5
# worker jobs (afterany; it starts only when they have all ended, so at most 1 GPU job); regression on the Pi0.5 20-replay truth after
# the sweeper (60_regression.py --policy pi05 --target gt20, completeness check first), every model, seeds 0 to 4, baselines seed 0;
# report results/gt20/pi05/ + plots_reg_pi05/ + Pi0.5 section appended to results/gt20/main.md.
cd ~/vla-failure-detector
PI05_WORKERS=${PI05_WORKERS:-43506766}
sw=$(sbatch --parsable --job-name=gt20-pi05-sweep --dependency=afterany:$PI05_WORKERS --export=ALL,P=pi05 slurm/gt20_sweeper.sbatch)
EX="--target gt20 --gt20_dir data/gt20/pi05"
ids=($(sbatch --parsable --dependency=afterany:$sw --array=0-9 --job-name=gt20r-pi05-baselines \
  --export=ALL,POL=pi05,MODEL=baselines,SEED=0,OUT=data/gt20/regression,EXTRA="$EX" slurm/n13_reg.sbatch))
for M in gru_phys_frac safe_lin safe_mlp safe_lstm gru_physvla_frac; do for S in 0 1 2 3 4; do
  ids+=($(sbatch --parsable --dependency=afterany:$sw --array=0-9 --job-name=gt20r-pi05-$M-s$S \
    --export=ALL,POL=pi05,MODEL=$M,SEED=$S,OUT=data/gt20/regression,EXTRA="$EX" slurm/n13_reg.sbatch))
done; done
dep=$(IFS=:; echo "${ids[*]}")
rep=$(sbatch --parsable --dependency=afterok:$dep slurm/gt20_report_pi05.sbatch)
echo "pi05 sweeper $sw, regression ${ids[0]} to ${ids[-1]} (${#ids[@]} arrays), report $rep"
