# Memory Sizing Playbook

Use this reference when users ask for memory recommendations, uncertainty checks, or correction of a guessed `--mem` value.

## Intake-First Rule

Ask these before recommending memory:

1. What exact command/script runs?
2. What is the user's current memory guess?
3. What data scale is expected (samples, features, files, iterations)?
4. What parallel layout is planned (`ntasks`, `cpus-per-task`, MPI, threads)?
5. Any prior job evidence (`MaxRSS`, OOM, timeout, elapsed)?

If user has no details, prefill defaults from `references/default-intake-baselines.md` and mark confidence as low.

## Estimation Strategy

## 1) User Prior

- Treat user guess as prior information, not final answer.
- Record confidence (high/medium/low).

## 2) Theory Estimate

- Build rough peak-memory estimate from workload shape.
- Common baseline:
  - dense numeric array bytes ~= `rows * cols * dtype_bytes`
  - multiply by active copies/buffers/checkpoints (often 1.2x to 3x)
  - multiply by per-process replication for parallel workers when applicable

For MCMC-like or iterative models, consider:
- model state size
- temporary work buffers
- output accumulation

## 3) Pilot or Simulation Estimate

If uncertainty is high or stakes are high:

1. Run a pilot job on reduced scale (for example 5% to 20% data and/or shorter chain).
2. Capture `MaxRSS` from `sacct`.
3. Scale to target using:
   - `pred ~= pilot_maxrss * (target_units / pilot_units)^alpha`
   - `alpha=1.0` as default linear scaling assumption unless domain evidence suggests otherwise.
4. Apply safety factor (default 1.3x).

Use helper script:

```bash
python scripts/recommend_mem.py \
  --user-guess-gib 120 \
  --pilot-maxrss-gib 46 \
  --pilot-work-units 0.2 \
  --target-work-units 1.0 \
  --alpha 1.0 \
  --safety-factor 1.3
```

## 4) Final Recommendation Output

Always return:

1. User guess and whether it seems low/close/high.
2. Corrected memory recommendation (GiB).
3. Short rationale (theory/pilot evidence).
4. Suggested fallback if OOM still occurs (for example +25% and retry).

## Pilot Planning Guidance

- Keep pilot representative of real code path.
- Preserve module/environment and command structure.
- Only reduce scale dimensions (subset data, fewer iterations, shorter chain).
- Use the same partition family when possible for comparable memory behavior.
