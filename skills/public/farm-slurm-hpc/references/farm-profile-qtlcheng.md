# Farm Site Profile (qtlcheng Group)

This profile captures defaults observed from existing Farm scripts so Codex can generate compatible job files faster.

## Known Defaults

- Login alias: `ssh farm`
- Account: `qtlchenggrp`
- Shared data root: `/group/qtlchenggrp/Shared_data/`
- Shared data policy: treat `/group/qtlchenggrp/Shared_data/` as read-only input data; do not write outputs/logs there.
- Module style: `module load <tool>/` (examples: `julia/`, `R/`)

## Owned Capacity (Preferred Partitions)

Use these partitions first for normal jobs under account `qtlchenggrp`.
Use other partitions only as low-priority fallback.

| Partition | CPUs | MEM(G) | GPUs |
| --- | ---: | ---: | ---: |
| `bmh` | 256 | 2000 | 0 |
| `gpu-h100-h` | 96 | 384 | 1 |
| `gpuh` | 6 | 93 | 1 |
| `gpum` | 60 | 960 | 6 |
| `high` | 608 | 1250 | 0 |

Partition selection heuristic:
- CPU/general jobs: `high`
- High-memory CPU jobs: `bmh`
- GPU jobs (general): `gpum`
- GPU jobs (single smaller footprint): `gpuh`
- H100-specific workloads: `gpu-h100-h`

## Logging Conventions Seen

- Explicit filenames:
  - `--output=<job_name>.out`
  - `--error=<job_name>.err`
- Slurm directory style:
  - `--output=Slurm/%x_%j.out`
  - `--error=Slurm/%x_%j.err`

Prefer `%x_%j` patterns for multi-run traceability unless the user requests static names.

## Example Resource Envelopes

- Heavy Julia BayesC run:
  - partition `high`
  - `cpus-per-task=8`
  - `mem=400G`
  - `time=72:00:00`
- R plotting run:
  - partition `bmh` (preferred owned partition; legacy scripts may use `bml`)
  - `cpus-per-task=2`
  - `mem=15G`
  - `time=10:00:00`

## Translation Guidance

When converting user scripts to `create_sbatch.py`:

1. Preserve account/partition unless user asks to change.
2. Keep module-load lines explicit.
3. Preserve positional argument forwarding semantics where relevant:
   - e.g., R wrappers using `"$@"`.
4. If original script hardcodes absolute data paths, keep them unchanged unless user asks to parameterize.
