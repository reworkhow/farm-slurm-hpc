# Default-First Intake Baselines

Use this reference when users do not know job details. Start with these defaults, show them explicitly, and let users accept/override.

## Intake Template with Defaults

1. Command/script to run
- Default: use the most recent script path provided by the user.
- If none provided: `python analysis.py`.

2. Partition/account
- Default account: `qtlchenggrp`
- Default partition by workload type:
  - unknown/general CPU: `high`
  - high-memory CPU: `bmh`
  - general GPU: `gpum`
  - H100-specific GPU: `gpu-h100-h`
- Use non-owned partitions only as low-priority fallback.

3. Memory guess (`--mem`)
- Default by workload type:
  - plotting/reporting/light R: `16G`
  - unknown general analysis: `32G`
  - large Bayesian/genomics Julia-like workflow: `128G`
- If workload type is unclear: start at `32G` and mark low confidence.

4. Data scale assumption
- Default: "medium dataset" with unknown exact dimensions.
- Default data root path (read-only inputs): `/group/qtlchenggrp/Shared_data/`
- Default writable output root: `$HOME/farm_jobs/`
- Assume memory scales approximately linearly with active data volume until evidence indicates otherwise.

5. Parallel layout
- Default: `--nodes=1 --ntasks=1 --cpus-per-task=4`
- MPI default: off.

6. Prior evidence
- Default: none available.
- Ask for any `sacct` output if user has run history.

7. Runtime target
- Default: `--time=08:00:00`

## Default Safety Policy

- Apply memory safety factor `1.3x`.
- If still uncertain, recommend pilot run (5% to 20% scale) and recalibrate using `MaxRSS`.
- If pilot is not possible, prefer conservative memory increase over repeated OOM retries.

## Response Format

When asking questions, use this style:

- `Command [default: ...]`
- `Partition/account [default: ...]`
- `Memory [default: ...]`
- `Data scale [default: ...]`
- `Parallel layout [default: ...]`
- `Prior runs [default: none]`
- `Runtime target [default: ...]`

Then ask user to:
- accept all defaults,
- or override specific lines.
