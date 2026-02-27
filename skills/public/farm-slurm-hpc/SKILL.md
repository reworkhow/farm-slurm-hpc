---
name: farm-slurm-hpc
description: Submit, monitor, and debug scripts or analysis workloads on the Farm university HPC cluster with SLURM. Use when requests mention Farm, HPC, sbatch/srun/salloc/squeue/sacct/scancel, resource sizing (CPU, memory, GPU, walltime), job arrays, or post-run job performance analysis.
---

# Farm SLURM HPC

Use this skill to convert analysis requests into reproducible SLURM workflows on Farm.

## Intake Questions (Ask First)

Before recommending resources or writing scripts, ask:

1. What exact command/script should run?
2. What is the user's memory guess (`--mem`) and confidence level?
3. What data scale is expected (files, rows/columns, markers, iterations, chain length)?
4. What parallel layout is planned (`ntasks`, `cpus-per-task`, MPI, threads)?
5. Are there prior runs with `MaxRSS`, OOM failures, or elapsed runtime?
6. What runtime target and queue constraints matter most?

If the user provides partial information, proceed with explicit assumptions and mark unknowns.

When the user does not know details, use a default-first intake:
- Read `references/default-intake-baselines.md`.
- Ask each question with a prefilled default guess in brackets.
- Ask user to accept all defaults or override specific lines.

## Workflow

1. Collect execution requirements before writing jobs
- Capture `partition`, `account`, `time`, `cpus-per-task`, `mem`, `nodes`, and optional `gres`.
- Prefer owned partitions for `qtlchenggrp` (`high`, `bmh`, `gpuh`, `gpum`, `gpu-h100-h`) before other low-priority partitions.
- Treat `/group/qtlchenggrp/Shared_data/` as read-only input data and route outputs/logs elsewhere.
- Choose batch mode (`sbatch`) for production runs or interactive mode (`salloc`/`srun`) for debugging.
- If Farm-specific defaults are unknown, keep explicit placeholders like `<farm-partition>` and ask for confirmation.

2. Estimate and correct memory request
- Start from user guess and compare against a theory estimate.
- If uncertainty is high, propose a pilot/simulation run and project target memory from observed `MaxRSS`.
- Use `scripts/recommend_mem.py` for reproducible calculations.
- Return a corrected recommendation with short rationale before writing the final script.

3. Generate a consistent job script
- Prefer `scripts/create_sbatch.py` to create reproducible headers and runtime setup.
- Keep environment setup explicit (`module load`, `conda activate`, `export KEY=VALUE`).
- Keep the executable command as one clear line so reruns are easy.

4. Submit and monitor jobs
- Submit with `sbatch <script>`.
- Track with `squeue -j <job_id>`.
- Inspect logs from `slurm-<job_id>.out` or custom `--output/--error` paths.
- Cancel with `scancel <job_id>` when needed.

5. Analyze completed runs
- Export accounting rows:
```bash
sacct -j <job_id> --parsable2 --noheader \
  --format JobID,JobName,Partition,State,Elapsed,AllocCPUS,ReqMem,MaxRSS,ExitCode \
  > sacct.txt
```
- Summarize with:
```bash
python scripts/sacct_report.py --input sacct.txt
```
- Adjust future requests using runtime and memory trends.

## Common Commands

Batch submit:
```bash
sbatch job.sbatch
```

Interactive debug allocation:
```bash
salloc -p <farm-partition> -t 01:00:00 --cpus-per-task=4 --mem=16G
srun --pty bash -i
```

Queue view:
```bash
squeue -u "$USER"
```

Fast failure triage:
```bash
sacct -j <job_id> --format JobID,State,Elapsed,ExitCode,ReqMem,MaxRSS
```

## Failure Triage

- Diagnose `PENDING` jobs by checking `squeue -j <job_id> -o "%.18i %.9P %.20j %.8T %.10M %.9l %.6D %R"` and reading the reason column.
- Diagnose memory failures by comparing `ReqMem` vs `MaxRSS`; increase `--mem` only when justified by observed peaks.
- Diagnose timeout failures by comparing `Elapsed` vs requested `--time`; increase time conservatively.
- Diagnose environment failures by reproducing in interactive mode and validating module/conda activation lines.

## Resources

- Read `references/farm-slurm-runbook.md` for command patterns and decision guidance.
- Read `references/farm-profile-qtlcheng.md` for known Farm defaults inferred from existing lab scripts.
- Read `references/farm-ops-and-support.md` when requests involve account access, modules/software availability, transfer, storage, partition policy, or HPC support processes.
- Read `references/default-intake-baselines.md` when users want suggested defaults for every intake question.
- Read `references/memory-sizing-playbook.md` when correcting memory guesses or planning pilot/simulation sizing.
- Read `references/legacy-script-conversions.md` to regenerate known legacy scripts with `create_sbatch.py`.
- Use `scripts/create_sbatch.py` to generate and optionally submit job scripts.
- Use `scripts/generate_julia_bayesc_job.sh` for a parameterized version of `GLP_chr1_conv_LG02_QCmaf.sh`.
- Use `scripts/generate_plot_pip_job.sh` for a parameterized version of `plot_pip_tools.sh`.
- Use `scripts/recommend_mem.py` to compute corrected `--mem` recommendations from user/theory/pilot estimates.
- Use `scripts/sacct_report.py` to summarize `sacct --parsable2` output.
- Reuse templates in `assets/templates/` when user requests workflows similar to existing Julia/R pipelines.
