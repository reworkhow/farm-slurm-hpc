#!/usr/bin/env python3
"""Generate and optionally submit SLURM batch scripts for Farm workflows."""

from __future__ import annotations

import argparse
import re
import shlex
import subprocess
import sys
from pathlib import Path


def parse_env_item(item: str) -> tuple[str, str]:
    if "=" not in item:
        raise ValueError(f"Invalid --env value '{item}'. Use KEY=VALUE.")
    key, value = item.split("=", 1)
    key = key.strip()
    value = value.strip()
    if not key:
        raise ValueError(f"Invalid --env value '{item}'. KEY cannot be empty.")
    if not re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", key):
        raise ValueError(
            f"Invalid environment variable name '{key}'. "
            "Use shell-safe identifiers."
        )
    return key, value


def build_script(args: argparse.Namespace) -> str:
    lines: list[str] = [args.shebang, ""]

    def add_directive(flag: str, value: str | int | None) -> None:
        if value is not None and str(value).strip():
            lines.append(f"#SBATCH --{flag}={value}")

    add_directive("job-name", args.job_name)
    add_directive("partition", args.partition)
    add_directive("account", args.account)
    add_directive("qos", args.qos)
    add_directive("time", args.time)
    add_directive("nodes", args.nodes)
    add_directive("ntasks", args.ntasks)
    add_directive("cpus-per-task", args.cpus_per_task)
    add_directive("mem", args.mem)
    add_directive("array", args.array)
    add_directive("constraint", args.constraint)
    add_directive("output", args.output)
    add_directive("error", args.error)
    add_directive("mail-user", args.mail_user)
    add_directive("mail-type", args.mail_type)

    for gres in args.gres:
        add_directive("gres", gres)
    for extra in args.extra_directive:
        lines.append(f"#SBATCH {extra}")

    lines.extend(
        [
            "",
            "set -euo pipefail",
            'echo "[$(date \'+%Y-%m-%d %H:%M:%S\')] Starting job ${SLURM_JOB_ID:-N/A} on $(hostname)"',
        ]
    )

    if args.workdir:
        lines.append(f"cd {shlex.quote(args.workdir)}")

    if args.module:
        lines.append("")
        for module_name in args.module:
            lines.append(f"module load {shlex.quote(module_name)}")

    if args.conda_env:
        lines.extend(
            [
                "",
                'if [ -f "$HOME/miniconda3/etc/profile.d/conda.sh" ]; then',
                '  source "$HOME/miniconda3/etc/profile.d/conda.sh"',
                "fi",
                f"conda activate {shlex.quote(args.conda_env)}",
            ]
        )

    if args.env:
        lines.append("")
        for raw in args.env:
            key, value = parse_env_item(raw)
            lines.append(f"export {key}={shlex.quote(value)}")

    if args.pre_cmd:
        lines.append("")
        for command in args.pre_cmd:
            lines.append(command)

    lines.extend(
        [
            "",
            args.command,
            "status=$?",
            'echo "[$(date \'+%Y-%m-%d %H:%M:%S\')] Finished with exit code ${status}"',
            "exit ${status}",
        ]
    )

    return "\n".join(lines) + "\n"


def submit_job(script_path: Path) -> str:
    try:
        proc = subprocess.run(
            ["sbatch", str(script_path)],
            check=False,
            text=True,
            capture_output=True,
        )
    except FileNotFoundError as exc:
        raise RuntimeError("sbatch is not available on this system.") from exc

    if proc.returncode != 0:
        error_message = proc.stderr.strip() or proc.stdout.strip() or "Unknown sbatch error"
        raise RuntimeError(error_message)

    output = proc.stdout.strip()
    match = re.search(r"Submitted batch job\s+(\d+)", output)
    return match.group(1) if match else output


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create a SLURM batch script and optionally submit it.",
    )
    parser.add_argument("--outfile", required=True, help="Path to write the sbatch script")
    parser.add_argument("--job-name", required=True, help="SLURM job name")
    parser.add_argument("--partition", help="SLURM partition/queue")
    parser.add_argument("--account", help="SLURM account")
    parser.add_argument("--qos", help="SLURM QOS")
    parser.add_argument("--time", default="01:00:00", help="Walltime (default: 01:00:00)")
    parser.add_argument("--nodes", type=int, default=1, help="Number of nodes")
    parser.add_argument("--ntasks", type=int, default=1, help="Number of tasks")
    parser.add_argument("--cpus-per-task", type=int, default=1, help="CPUs per task")
    parser.add_argument("--mem", default="4G", help="Memory request, e.g. 16G")
    parser.add_argument("--array", help="Job array spec, e.g. 0-99%%10")
    parser.add_argument("--constraint", help="Node constraint")
    parser.add_argument("--gres", action="append", default=[], help="Generic resource (repeatable)")
    parser.add_argument("--output", default="slurm-%j.out", help="Stdout path pattern (e.g. slurm-%%j.out)")
    parser.add_argument("--error", help="Stderr path pattern")
    parser.add_argument("--mail-user", help="Email for notifications")
    parser.add_argument("--mail-type", help="Mail event list, e.g. END,FAIL")
    parser.add_argument("--module", action="append", default=[], help="Module to load (repeatable)")
    parser.add_argument("--conda-env", help="Conda environment name to activate")
    parser.add_argument("--env", action="append", default=[], help="Export environment variable KEY=VALUE")
    parser.add_argument("--workdir", help="Working directory for the job")
    parser.add_argument(
        "--pre-cmd",
        action="append",
        default=[],
        help="Command to run before the main command (repeatable)",
    )
    parser.add_argument(
        "--extra-directive",
        action="append",
        default=[],
        help="Raw #SBATCH directive payload, e.g. --licenses=foo:1",
    )
    parser.add_argument("--command", required=True, help="Main command to execute")
    parser.add_argument("--shebang", default="#!/bin/bash", help="Script shebang")
    parser.add_argument("--force", action="store_true", help="Overwrite outfile if it exists")
    parser.add_argument("--submit", action="store_true", help="Run sbatch after writing the script")
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    try:
        script = build_script(args)
    except ValueError as exc:
        print(f"Invalid input: {exc}", file=sys.stderr)
        return 2
    out_path = Path(args.outfile).expanduser().resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    if out_path.exists() and not args.force:
        print(
            f"Refusing to overwrite existing file: {out_path}\nUse --force to overwrite.",
            file=sys.stderr,
        )
        return 2

    out_path.write_text(script)
    print(f"Wrote SLURM script: {out_path}")

    if args.submit:
        try:
            result = submit_job(out_path)
        except RuntimeError as exc:
            print(f"Submit failed: {exc}", file=sys.stderr)
            return 1
        print(f"Submit result: {result}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
