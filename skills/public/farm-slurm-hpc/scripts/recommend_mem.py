#!/usr/bin/env python3
"""Recommend SLURM memory request from user guess, theory, and/or pilot evidence."""

from __future__ import annotations

import argparse
import math
from dataclasses import dataclass


@dataclass
class Estimate:
    source: str
    gib: float


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Estimate recommended --mem (GiB) using user/theory/pilot inputs.",
    )
    parser.add_argument("--user-guess-gib", type=float, help="User-provided memory guess in GiB")
    parser.add_argument("--theory-gib", type=float, help="Theory-based estimate in GiB")
    parser.add_argument("--pilot-maxrss-gib", type=float, help="Observed pilot MaxRSS in GiB")
    parser.add_argument(
        "--pilot-work-units",
        type=float,
        help="Relative pilot workload units (for example 0.2 means 20%% of target)",
    )
    parser.add_argument(
        "--target-work-units",
        type=float,
        default=1.0,
        help="Relative target workload units (default: 1.0)",
    )
    parser.add_argument(
        "--alpha",
        type=float,
        default=1.0,
        help="Scaling exponent for pilot->target projection (default: 1.0)",
    )
    parser.add_argument(
        "--safety-factor",
        type=float,
        default=1.3,
        help="Safety multiplier applied to the largest estimate (default: 1.3)",
    )
    parser.add_argument(
        "--round-gib",
        type=float,
        default=1.0,
        help="Round recommendation up to this GiB step (default: 1)",
    )
    parser.add_argument(
        "--min-gib",
        type=float,
        default=4.0,
        help="Minimum recommendation floor in GiB (default: 4)",
    )
    return parser.parse_args()


def validate_positive(name: str, value: float | None) -> None:
    if value is not None and value <= 0:
        raise ValueError(f"{name} must be > 0.")


def main() -> int:
    args = parse_args()

    validate_positive("user-guess-gib", args.user_guess_gib)
    validate_positive("theory-gib", args.theory_gib)
    validate_positive("pilot-maxrss-gib", args.pilot_maxrss_gib)
    validate_positive("pilot-work-units", args.pilot_work_units)
    validate_positive("target-work-units", args.target_work_units)
    validate_positive("alpha", args.alpha)
    validate_positive("safety-factor", args.safety_factor)
    validate_positive("round-gib", args.round_gib)
    validate_positive("min-gib", args.min_gib)

    estimates: list[Estimate] = []

    if args.user_guess_gib is not None:
        estimates.append(Estimate("user_guess", args.user_guess_gib))
    if args.theory_gib is not None:
        estimates.append(Estimate("theory", args.theory_gib))

    if args.pilot_maxrss_gib is not None:
        if args.pilot_work_units is None:
            pilot_projected = args.pilot_maxrss_gib
            source = "pilot_observed"
        else:
            scale = (args.target_work_units / args.pilot_work_units) ** args.alpha
            pilot_projected = args.pilot_maxrss_gib * scale
            source = "pilot_scaled"
        estimates.append(Estimate(source, pilot_projected))

    if not estimates:
        raise SystemExit(
            "No estimates provided. Supply at least one of: --user-guess-gib, "
            "--theory-gib, --pilot-maxrss-gib."
        )

    base = max(item.gib for item in estimates)
    base_source = ", ".join(item.source for item in estimates if item.gib == base)
    raw_recommendation = max(args.min_gib, base * args.safety_factor)
    rounded = math.ceil(raw_recommendation / args.round_gib) * args.round_gib

    print("Inputs:")
    for item in estimates:
        print(f"- {item.source}: {item.gib:.2f} GiB")
    print(f"- safety_factor: {args.safety_factor:.2f}")
    print(f"- floor: {args.min_gib:.2f} GiB")
    print()
    print(f"Base estimate: {base:.2f} GiB (source: {base_source})")
    print(f"Recommended --mem: {rounded:.2f}G")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
