#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SHARED_DATA_ROOT="${SHARED_DATA_ROOT:-/group/qtlchenggrp/Shared_data/}"

OUTFILE="${OUTFILE:-jobs/plot_pip_tools.sbatch}"
JOB_NAME="${JOB_NAME:-plot_pip_tools}"

FARM_ACCOUNT="${FARM_ACCOUNT:-qtlchenggrp}"
FARM_PARTITION="${FARM_PARTITION:-bmh}"
SLURM_OUTPUT="${SLURM_OUTPUT:-Slurm/%x_%j.out}"
SLURM_ERROR="${SLURM_ERROR:-Slurm/%x_%j.err}"
SLURM_NODES="${SLURM_NODES:-1}"
SLURM_NTASKS="${SLURM_NTASKS:-1}"
SLURM_CPUS_PER_TASK="${SLURM_CPUS_PER_TASK:-2}"
SLURM_MEM="${SLURM_MEM:-15G}"
SLURM_TIME="${SLURM_TIME:-10:00:00}"

R_MODULE="${R_MODULE:-R/}"
R_SCRIPT="${R_SCRIPT:-/quobyte/qtlchenggrp/olivia/Faemi_analysis/Analysis_BayesR3/Code/Anno_result/plot_pip_tools.R}"

is_readonly_shared_path() {
  local path="$1"
  local root="${SHARED_DATA_ROOT%/}"
  [[ "$path" == "$root" || "$path" == "$root/"* ]]
}

for write_target in "$OUTFILE" "$SLURM_OUTPUT" "$SLURM_ERROR"; do
  if is_readonly_shared_path "$write_target"; then
    echo "Refusing write target under read-only shared data root: $write_target" >&2
    echo "Use a writable output path outside ${SHARED_DATA_ROOT}." >&2
    exit 2
  fi
done

"${SCRIPT_DIR}/create_sbatch.py" \
  --outfile "$OUTFILE" \
  --job-name "$JOB_NAME" \
  --partition "$FARM_PARTITION" \
  --account "$FARM_ACCOUNT" \
  --output "$SLURM_OUTPUT" \
  --error "$SLURM_ERROR" \
  --nodes "$SLURM_NODES" \
  --ntasks "$SLURM_NTASKS" \
  --cpus-per-task "$SLURM_CPUS_PER_TASK" \
  --mem "$SLURM_MEM" \
  --time "$SLURM_TIME" \
  --module "$R_MODULE" \
  --pre-cmd "mkdir -p Slurm" \
  --command "Rscript ${R_SCRIPT} \"\$@\"" \
  "$@"
