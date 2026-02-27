# Legacy Script Conversions

Use these recipes to regenerate your two existing scripts with `scripts/create_sbatch.py`.

## 1) Julia BayesC Job (`GLP_chr1_conv_LG02_QCmaf.sh`)

### Direct conversion command

```bash
FARM_ACCOUNT=qtlchenggrp
FARM_PARTITION=high
SLURM_MAIL_USER=dzliang@ucdavis.edu

JWAS_SCRIPT=/quobyte/qtlchenggrp/olivia/Func_anno/Code/02_JWAS_BayesC_conv1.jl
GENO_ARROW=/quobyte/qtlchenggrp/olivia/Func_anno/01_PIC_LG02/Trait_geno_perchr/LG02_chr1.arrow
PHENO_TXT=/quobyte/qtlchenggrp/olivia/Func_anno/01_PIC_pheno/LG02_GLP_ID_y.txt
TRAIN_IDS=/group/qtlchenggrp/olivia/private/Functional_anno/JWAS_finalQC/Test_Train_Files/LG02/LG02.GLP.ALS.train.txt
TEST_IDS=/group/qtlchenggrp/olivia/private/Functional_anno/JWAS_finalQC/Test_Train_Files/LG02/LG02.GLP.ALS.test.txt
OUTDIR=/quobyte/qtlchenggrp/olivia/Func_anno/02_JWAS_test_simulation/02_LG02/GLP_chr1_conv_LG02_QCmaf

python scripts/create_sbatch.py \
  --outfile jobs/GLP_chr1_conv_LG02_QCmaf.sbatch \
  --job-name GLP_chr1_conv_LG02_QCmaf \
  --partition "${FARM_PARTITION}" \
  --account "${FARM_ACCOUNT}" \
  --mail-type FAIL,END \
  --mail-user "${SLURM_MAIL_USER}" \
  --output GLP_chr1_conv_LG02_QCmaf.out \
  --error GLP_chr1_conv_LG02_QCmaf.err \
  --nodes 1 \
  --ntasks 1 \
  --cpus-per-task 8 \
  --mem 400G \
  --time 72:00:00 \
  --module julia/ \
  --command "julia ${JWAS_SCRIPT} --geno_arrow ${GENO_ARROW} --pheno_txt ${PHENO_TXT} --train_ids ${TRAIN_IDS} --test_ids ${TEST_IDS} --outdir ${OUTDIR} --seed 123 --chain 5000 --burnin 3000 --pi 0.99"
```

### Parameterized wrapper

```bash
scripts/generate_julia_bayesc_job.sh
scripts/generate_julia_bayesc_job.sh --submit
```

Override defaults by exporting env vars before running:

```bash
export SLURM_MAIL_USER=your_email@ucdavis.edu
export OUTDIR=/quobyte/qtlchenggrp/<your-path>/output
scripts/generate_julia_bayesc_job.sh --submit
```

## 2) R Plotting Job (`plot_pip_tools.sh`)

### Direct conversion command

```bash
FARM_ACCOUNT=qtlchenggrp
FARM_PARTITION=bml
R_SCRIPT=/quobyte/qtlchenggrp/olivia/Faemi_analysis/Analysis_BayesR3/Code/Anno_result/plot_pip_tools.R

python scripts/create_sbatch.py \
  --outfile jobs/plot_pip_tools.sbatch \
  --job-name plot_pip_tools \
  --partition "${FARM_PARTITION}" \
  --account "${FARM_ACCOUNT}" \
  --output "Slurm/%x_%j.out" \
  --error "Slurm/%x_%j.err" \
  --nodes 1 \
  --ntasks 1 \
  --cpus-per-task 2 \
  --mem 15G \
  --time 10:00:00 \
  --module R/ \
  --pre-cmd "mkdir -p Slurm" \
  --command "Rscript ${R_SCRIPT} \"\$@\""
```

### Parameterized wrapper

```bash
scripts/generate_plot_pip_job.sh
scripts/generate_plot_pip_job.sh --submit
```

Note: the wrapper defaults to owned partition `bmh` for priority.
To exactly match the legacy `bml` behavior:

```bash
export FARM_PARTITION=bml
scripts/generate_plot_pip_job.sh --submit
```

Override defaults by exporting env vars before running:

```bash
export R_SCRIPT=/quobyte/qtlchenggrp/<your-path>/plot_pip_tools.R
export SLURM_TIME=04:00:00
scripts/generate_plot_pip_job.sh --submit
```
