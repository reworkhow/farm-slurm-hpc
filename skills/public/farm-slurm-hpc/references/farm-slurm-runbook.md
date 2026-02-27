# Farm + SLURM Runbook

## Quick Start Checklist

1. Log in to Farm:
- `ssh farm`
2. Run intake questions and capture user memory guess:
- command/script path
- user `--mem` guess and confidence
- expected data scale
- parallel layout (`ntasks`, `cpus-per-task`, MPI/threads)
- prior evidence (`MaxRSS`, OOM, elapsed)
  - if user is unsure, prefill defaults from `references/default-intake-baselines.md`
3. Confirm compute target and runtime envelope:
- partition/queue
- account/project
- walltime
- CPU, memory, GPU requirements
4. Estimate corrected memory:
- start with theory estimate
- if uncertain, use pilot/simulation sizing from `references/memory-sizing-playbook.md`
- optionally compute recommendation with `scripts/recommend_mem.py`
5. Build a reproducible script:
- use `scripts/create_sbatch.py`
- keep modules/conda activation explicit
6. Submit and monitor:
- `sbatch job.sbatch`
- `squeue -j <job_id>`
7. Analyze after completion:
- export `sacct` rows
- summarize with `scripts/sacct_report.py`

## Baseline Commands

### Log in to Farm

```bash
ssh farm
```

For onboarding, support channels, and policy details, see `references/farm-ops-and-support.md`.

### Discover cluster status

```bash
sinfo
squeue -u "$USER"
```

### Preferred partitions for `qtlchenggrp`

Use owned partitions first; use others only as low-priority fallback.

| Partition | CPUs | MEM(G) | GPUs |
| --- | ---: | ---: | ---: |
| `bmh` | 256 | 2000 | 0 |
| `gpu-h100-h` | 96 | 384 | 1 |
| `gpuh` | 6 | 93 | 1 |
| `gpum` | 60 | 960 | 6 |
| `high` | 608 | 1250 | 0 |

### Submit batch job

```bash
sbatch job.sbatch
```

### Submit from local machine in one command

```bash
ssh farm 'cd /path/on/farm/project && sbatch jobs/my_job.sbatch'
```

### Start interactive shell

```bash
salloc -p <farm-partition> -t 01:00:00 --cpus-per-task=4 --mem=16G
srun --pty bash -i
```

### Cancel jobs

```bash
scancel <job_id>
```

### Collect accounting data for one job

```bash
sacct -j <job_id> --parsable2 --noheader \
  --format JobID,JobName,Partition,State,Elapsed,AllocCPUS,ReqMem,MaxRSS,ExitCode \
  > sacct.txt
python scripts/sacct_report.py --input sacct.txt
```

### Quick memory recommendation calculation

```bash
python scripts/recommend_mem.py \
  --user-guess-gib 120 \
  --pilot-maxrss-gib 46 \
  --pilot-work-units 0.2 \
  --target-work-units 1.0 \
  --alpha 1.0 \
  --safety-factor 1.3
```

### Data transfer shortcuts

```bash
scp -r local-directory username@farm.cse.ucdavis.edu:~/destination/
scp -r username@farm.cse.ucdavis.edu:~/farmdata local-directory
rsync -aP -e ssh username@farm.cse.ucdavis.edu:~/farmdata ./
```

Shared lab data folder on Farm:
```bash
/group/qtlchenggrp/Shared_data/
```
Treat it as read-only input data. Write logs/results to a writable location (for example `$HOME/farm_jobs/`).

## Job Script Patterns

### Single-job pattern

```bash
python scripts/create_sbatch.py \
  --outfile jobs/train.sbatch \
  --job-name train-model \
  --partition <farm-partition> \
  --account <farm-account> \
  --time 04:00:00 \
  --cpus-per-task 8 \
  --mem 32G \
  --module python/3.11 \
  --conda-env myenv \
  --command "python train.py --config config.yaml"
```

### Reuse existing lab templates

```bash
cp assets/templates/julia-large-memory.sbatch my_job.sbatch
cp assets/templates/r-plot-wrapper.sbatch my_plot.sbatch
```

Then edit only changed paths/parameters and submit with `sbatch`.

### Regenerate legacy jobs programmatically

```bash
scripts/generate_julia_bayesc_job.sh
scripts/generate_plot_pip_job.sh
```

Use env vars to override hardcoded values (email, script paths, output paths), then pass `--submit` to submit immediately.
For detailed mappings, read `references/legacy-script-conversions.md`.

### Array pattern

```bash
python scripts/create_sbatch.py \
  --outfile jobs/sweep.sbatch \
  --job-name sweep \
  --partition <farm-partition> \
  --account <farm-account> \
  --time 02:00:00 \
  --array 0-99%10 \
  --cpus-per-task 2 \
  --mem 8G \
  --command "python run_case.py --case ${SLURM_ARRAY_TASK_ID}"
```

## Failure Debugging Heuristics

### PENDING forever

- Inspect pending reason:
```bash
squeue -j <job_id> -o "%.18i %.9P %.20j %.8T %.10M %.9l %.6D %R"
```
- Common causes: invalid partition/account, quota limits, oversized request.

### OUT_OF_MEMORY

- Compare `ReqMem` and `MaxRSS` in `sacct`.
- Increase memory with a small safety margin instead of a large jump.

### TIMEOUT

- Compare `Elapsed` with requested walltime.
- Increase walltime gradually or checkpoint work.

### Environment/import errors

- Reproduce in interactive mode with the same module/conda lines.
- Confirm data paths are visible from compute nodes.
