#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SHARED_DATA_ROOT="${SHARED_DATA_ROOT:-/group/qtlchenggrp/Shared_data/}"

OUTFILE="${OUTFILE:-jobs/GLP_chr1_conv_LG02_QCmaf.sbatch}"
JOB_NAME="${JOB_NAME:-GLP_chr1_conv_LG02_QCmaf}"

FARM_ACCOUNT="${FARM_ACCOUNT:-qtlchenggrp}"
FARM_PARTITION="${FARM_PARTITION:-high}"
SLURM_MAIL_TYPE="${SLURM_MAIL_TYPE:-FAIL,END}"
SLURM_MAIL_USER="${SLURM_MAIL_USER:-dzliang@ucdavis.edu}"
SLURM_OUTPUT="${SLURM_OUTPUT:-${JOB_NAME}.out}"
SLURM_ERROR="${SLURM_ERROR:-${JOB_NAME}.err}"
SLURM_NODES="${SLURM_NODES:-1}"
SLURM_NTASKS="${SLURM_NTASKS:-1}"
SLURM_CPUS_PER_TASK="${SLURM_CPUS_PER_TASK:-8}"
SLURM_MEM="${SLURM_MEM:-400G}"
SLURM_TIME="${SLURM_TIME:-72:00:00}"

JULIA_MODULE="${JULIA_MODULE:-julia/}"
JWAS_SCRIPT="${JWAS_SCRIPT:-/quobyte/qtlchenggrp/olivia/Func_anno/Code/02_JWAS_BayesC_conv1.jl}"
GENO_ARROW="${GENO_ARROW:-/quobyte/qtlchenggrp/olivia/Func_anno/01_PIC_LG02/Trait_geno_perchr/LG02_chr1.arrow}"
PHENO_TXT="${PHENO_TXT:-/quobyte/qtlchenggrp/olivia/Func_anno/01_PIC_pheno/LG02_GLP_ID_y.txt}"
TRAIN_IDS="${TRAIN_IDS:-/group/qtlchenggrp/olivia/private/Functional_anno/JWAS_finalQC/Test_Train_Files/LG02/LG02.GLP.ALS.train.txt}"
TEST_IDS="${TEST_IDS:-/group/qtlchenggrp/olivia/private/Functional_anno/JWAS_finalQC/Test_Train_Files/LG02/LG02.GLP.ALS.test.txt}"
OUTDIR="${OUTDIR:-/quobyte/qtlchenggrp/olivia/Func_anno/02_JWAS_test_simulation/02_LG02/GLP_chr1_conv_LG02_QCmaf}"
JWAS_SEED="${JWAS_SEED:-123}"
JWAS_CHAIN="${JWAS_CHAIN:-5000}"
JWAS_BURNIN="${JWAS_BURNIN:-3000}"
JWAS_PI="${JWAS_PI:-0.99}"

is_readonly_shared_path() {
  local path="$1"
  local root="${SHARED_DATA_ROOT%/}"
  [[ "$path" == "$root" || "$path" == "$root/"* ]]
}

for write_target in "$OUTFILE" "$OUTDIR" "$SLURM_OUTPUT" "$SLURM_ERROR"; do
  if is_readonly_shared_path "$write_target"; then
    echo "Refusing write target under read-only shared data root: $write_target" >&2
    echo "Use a writable output path outside ${SHARED_DATA_ROOT}." >&2
    exit 2
  fi
done

cmd=(
  julia
  "$JWAS_SCRIPT"
  --geno_arrow "$GENO_ARROW"
  --pheno_txt "$PHENO_TXT"
  --train_ids "$TRAIN_IDS"
  --test_ids "$TEST_IDS"
  --outdir "$OUTDIR"
  --seed "$JWAS_SEED"
  --chain "$JWAS_CHAIN"
  --burnin "$JWAS_BURNIN"
  --pi "$JWAS_PI"
)

printf -v MAIN_COMMAND '%q ' "${cmd[@]}"
MAIN_COMMAND="${MAIN_COMMAND% }"

"${SCRIPT_DIR}/create_sbatch.py" \
  --outfile "$OUTFILE" \
  --job-name "$JOB_NAME" \
  --partition "$FARM_PARTITION" \
  --account "$FARM_ACCOUNT" \
  --mail-type "$SLURM_MAIL_TYPE" \
  --mail-user "$SLURM_MAIL_USER" \
  --output "$SLURM_OUTPUT" \
  --error "$SLURM_ERROR" \
  --nodes "$SLURM_NODES" \
  --ntasks "$SLURM_NTASKS" \
  --cpus-per-task "$SLURM_CPUS_PER_TASK" \
  --mem "$SLURM_MEM" \
  --time "$SLURM_TIME" \
  --module "$JULIA_MODULE" \
  --command "$MAIN_COMMAND" \
  "$@"
