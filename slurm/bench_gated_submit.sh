#!/bin/bash
# results/plan_dec05_benchmark.md amendment 3 A, after the gate array (GATE=job id of slurm/bench_gate_all.sbatch):
# exclusions + gate summary (77, CPU) -> smoke of 60 with --exclude_runs (task 0) -> OFT 20-replay regression without the failing runs,
# every model, seeds 0 to 4 (n13_reg.sbatch, CPU, data/gt20_gated/regression) -> 61 / 62 into results/benchmark/oft_gated and
# 79_compare_tables.py into results/benchmark/main_oft_gated.md. Committed and pushed by hand afterwards.
cd ~/vla-failure-detector
C="-p reqp -q requeue --requeue -o logs/%x-%j.out"
EX="--target gt20 --gt20_dir data/gt20/oft --exclude_runs results/benchmark/exclusions.csv"
ex=$(sbatch --parsable $C -c 2 --mem 8G -t 00:30:00 -J bench-gate-excl --dependency=afterok:$GATE --wrap \
  "source slurm/common.sh; python scripts/77_benchmark_exclusions.py --gate results/benchmark/action_gate.json data/benchmark_gate/shard_*.json --summary results/benchmark/action_gate_all.md")
sm=$(sbatch --parsable $C -c 8 --mem 48G -t 01:00:00 -J bench-gated-smoke --dependency=afterok:$ex --wrap \
  "source slurm/common.sh; python scripts/60_regression.py --policy oft --model gru_phys_frac --held_out 0 --seed 0 $EX --smoke --out data/benchmark_smoke_reg/oft_gated")
ids=($(sbatch --parsable --dependency=afterok:$sm --array=0-9 --job-name=bench-gated-baselines \
  --export=ALL,POL=oft,MODEL=baselines,SEED=0,OUT=data/gt20_gated/regression,EXTRA="$EX" slurm/n13_reg.sbatch))
for M in gru_phys_frac safe_lin safe_mlp safe_lstm gru_physvla_frac; do for S in 0 1 2 3 4; do
  ids+=($(sbatch --parsable --dependency=afterok:$sm --array=0-9 --job-name=bench-gated-$M-s$S \
    --export=ALL,POL=oft,MODEL=$M,SEED=$S,OUT=data/gt20_gated/regression,EXTRA="$EX" slurm/n13_reg.sbatch))
done; done
dep=$(IFS=:; echo "${ids[*]}")
NOTE="20-REPLAY TRUTH, OpenVLA-OFT, WITHOUT the runs that fail the replay-gate check (results/plan_dec05_benchmark.md amendment 3 A; results/benchmark/exclusions.csv, action_gate_all.md). Everything else as results/gt20/main.md."
O=results/benchmark/oft_gated
rep=$(sbatch --parsable $C -c 2 --mem 16G -t 01:00:00 -J bench-gated-report --dependency=afterok:$dep --wrap \
  "source slurm/common.sh; python scripts/61_regression_report.py --root data/gt20_gated/regression --policies oft --out $O --note \"$NOTE\" && python scripts/62_regression_plots.py --root data/gt20_gated/regression --policies oft --out $O/plots_reg && python scripts/79_compare_tables.py --compare results/gt20 $O --policy OpenVLA-OFT --out results/benchmark/main_oft_gated.md")
echo "exclusions $ex, smoke $sm, regression ${ids[0]} to ${ids[-1]} (${#ids[@]} arrays), report $rep"
