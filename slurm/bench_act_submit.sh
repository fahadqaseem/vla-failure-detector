#!/bin/bash
# results/plan_dec05_benchmark.md amendment 2, B: Pi0.5 action-consistency features (76, CPU) -> smoke of gru_act_frac (60 --smoke, task 0)
# -> gru_act_frac on the 20-replay target, seeds 0 to 4, 10 held-out tasks (n13_reg.sbatch, CPU) -> report of every Pi0.5 model
# (61 / 62 on data/gt20/regression) into results/benchmark/action_regression/. Nothing on GPU.
cd ~/vla-failure-detector
C="-p reqp -q requeue --requeue -o logs/%x-%j.out"
EX="--target gt20 --gt20_dir data/gt20/pi05"
f=$(sbatch --parsable $C -c 2 --mem 8G -t 00:30:00 -J bench-actfeat --wrap "source slurm/common.sh; python scripts/76_action_consistency.py --out data/pi05/action_consistency")
sm=$(sbatch --parsable $C -c 8 --mem 32G -t 01:00:00 -J bench-act-smoke --dependency=afterok:$f --wrap \
  "source slurm/common.sh; python scripts/60_regression.py --policy pi05 --model gru_act_frac --held_out 0 --seed 0 $EX --smoke --out data/benchmark_smoke_reg/pi05")
ids=()
for S in 0 1 2 3 4; do
  ids+=($(sbatch --parsable --dependency=afterok:$sm --array=0-9 --job-name=bench-act-s$S \
    --export=ALL,POL=pi05,MODEL=gru_act_frac,SEED=$S,OUT=data/gt20/regression,EXTRA="$EX" slurm/n13_reg.sbatch))
done
dep=$(IFS=:; echo "${ids[*]}")
NOTE="20-REPLAY TRUTH, Pi0.5, with the action-consistency model gru_act_frac (results/plan_dec05_benchmark.md amendment 2): GRU 64 over the last 8 queries of FailureSpot's 6 action-consistency values from the 50-step chunks (76_action_consistency.py). Every other row comes from the same runs as results/gt20/pi05/main.md."
rep=$(sbatch --parsable $C -c 2 --mem 16G -t 01:00:00 -J bench-act-report --dependency=afterok:$dep --wrap \
  "source slurm/common.sh; python scripts/61_regression_report.py --root data/gt20/regression --policies pi05 --out results/benchmark/action_regression --note \"$NOTE\" && python scripts/62_regression_plots.py --root data/gt20/regression --policies pi05 --out results/benchmark/action_regression/plots")
echo "features $f, smoke $sm, regression ${ids[0]} to ${ids[-1]} (5 arrays), report $rep"
