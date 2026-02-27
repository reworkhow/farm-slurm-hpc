#!/bin/bash
# Template based on existing Farm Julia workflow (large memory).
# Adjust paths/chain parameters as needed.

#SBATCH --job-name=GLP_chr1_conv_LG02_QCmaf
#SBATCH --partition=high
#SBATCH --account=qtlchenggrp
#SBATCH --mail-type=FAIL,END
#SBATCH --mail-user=dzliang@ucdavis.edu
#SBATCH --output=GLP_chr1_conv_LG02_QCmaf.out
#SBATCH --error=GLP_chr1_conv_LG02_QCmaf.err
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=400G
#SBATCH --time=72:00:00

set -euo pipefail

module load julia/

julia /quobyte/qtlchenggrp/olivia/Func_anno/Code/02_JWAS_BayesC_conv1.jl \
  --geno_arrow /quobyte/qtlchenggrp/olivia/Func_anno/01_PIC_LG02/Trait_geno_perchr/LG02_chr1.arrow \
  --pheno_txt /quobyte/qtlchenggrp/olivia/Func_anno/01_PIC_pheno/LG02_GLP_ID_y.txt \
  --train_ids /group/qtlchenggrp/olivia/private/Functional_anno/JWAS_finalQC/Test_Train_Files/LG02/LG02.GLP.ALS.train.txt \
  --test_ids /group/qtlchenggrp/olivia/private/Functional_anno/JWAS_finalQC/Test_Train_Files/LG02/LG02.GLP.ALS.test.txt \
  --outdir /quobyte/qtlchenggrp/olivia/Func_anno/02_JWAS_test_simulation/02_LG02/GLP_chr1_conv_LG02_QCmaf \
  --seed 123 \
  --chain 5000 \
  --burnin 3000 \
  --pi 0.99
