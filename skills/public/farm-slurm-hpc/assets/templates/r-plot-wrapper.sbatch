#!/bin/bash
# Template based on existing Farm R plotting wrapper.

#SBATCH --job-name=plot_pip_tools
#SBATCH --output=Slurm/%x_%j.out
#SBATCH --error=Slurm/%x_%j.err
#SBATCH --account=qtlchenggrp
#SBATCH --partition=bml
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=15G
#SBATCH --time=10:00:00

set -euo pipefail

module load R/
Rscript /quobyte/qtlchenggrp/olivia/Faemi_analysis/Analysis_BayesR3/Code/Anno_result/plot_pip_tools.R "$@"
