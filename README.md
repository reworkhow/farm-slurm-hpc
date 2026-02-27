# Farm SLURM Skill: Best Usage

This repository contains a reusable Codex skill for Farm HPC + SLURM workflows:
`skills/public/farm-slurm-hpc`.

## Best Way to Use This Skill

When you start a request, include that you want the Farm skill behavior and provide whatever you already know.

Example:

```text
Use the farm-slurm-hpc workflow for this analysis. Start with your intake questions and then recommend memory/resources.
```

## Default Session Flow (what I will do)

1. Ask a short intake questionnaire first.
2. Compare your memory guess to a theory-based estimate.
3. If uncertainty is high, propose a pilot/simulation run and use observed `MaxRSS`.
4. Return a corrected memory recommendation with rationale.
5. Generate a ready-to-submit `.sbatch` script.

## Default-First Mode (for when you are unsure)

If you do not know details, I will provide defaults on every question first, then you can accept or override.

Baseline defaults I will start with:

1. Command: most recent script path you provided; otherwise `python analysis.py`.
2. Account/partition: `qtlchenggrp` on `high` (default CPU), `bmh` (high-memory), `gpum` (general GPU), or `gpu-h100-h` (H100-specific).
   I will prioritize your owned partitions first and only use others as low-priority fallback.
3. Memory guess: `32G` (or `16G` for light plotting, `128G` for heavy Bayesian/genomics).
4. Data scale: assume medium/unknown and low confidence.
   Data root defaults to read-only `/group/qtlchenggrp/Shared_data/`; outputs go to writable paths (for example `$HOME/farm_jobs/`).
5. Parallel layout: `nodes=1`, `ntasks=1`, `cpus-per-task=4`.
6. Prior run evidence: none.
7. Runtime target: `08:00:00`.

Then I will correct memory/resources using theory and pilot/simulation logic.

## Intake Questions I Will Ask First

1. What command or script will run on Farm?
2. Which partition/account should be used (if known)?
3. What is your memory guess (`--mem`) and confidence level?
4. What are expected data dimensions/size (rows, columns, files, markers, iterations, chain length)?
5. How parallel is the job (`ntasks`, `cpus-per-task`, MPI, threads)?
6. Do you have prior runs (`sacct MaxRSS`, runtime, failure type)?
7. What runtime target is acceptable?

In default-first mode, each line is asked as `Question [default: ...]`.

## Memory Recommendation Logic

- Start from your guess and a rough theoretical estimate.
- Add scaling for data size and parallel workers.
- Apply safety factor (typically 1.2x to 1.5x).
- If needed, run a pilot and recalibrate using observed `MaxRSS`.

Use helper:

```bash
python skills/public/farm-slurm-hpc/scripts/recommend_mem.py --help
```

## Typical Prompt You Can Reuse

```text
Use farm-slurm-hpc. Ask your intake questions first. 
My current guess is 120G. Then estimate corrected memory using theory and, if needed, a pilot-run plan.
Finally generate the sbatch script.
```

If you want defaults first:

```text
Use farm-slurm-hpc in default-first mode. Give a default answer for each intake question, then let me override only what I care about.
```
