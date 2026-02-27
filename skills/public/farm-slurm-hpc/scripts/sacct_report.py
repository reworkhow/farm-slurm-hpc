#!/usr/bin/env python3
"""Summarize SLURM sacct --parsable2 output for quick job analysis."""

from __future__ import annotations

import argparse
import statistics
from collections import Counter
from pathlib import Path


DEFAULT_FIELDS = [
    "JobID",
    "JobName",
    "Partition",
    "State",
    "Elapsed",
    "AllocCPUS",
    "ReqMem",
    "MaxRSS",
    "ExitCode",
]


def parse_elapsed_to_seconds(value: str) -> int | None:
    text = value.strip()
    if not text or text in {"Unknown", "UNLIMITED"}:
        return None

    days = 0
    if "-" in text:
        day_part, text = text.split("-", 1)
        if not day_part.isdigit():
            return None
        days = int(day_part)

    parts = text.split(":")
    if len(parts) == 3:
        hh, mm, ss = parts
    elif len(parts) == 2:
        hh = "0"
        mm, ss = parts
    else:
        return None

    if not (hh.isdigit() and mm.isdigit() and ss.isdigit()):
        return None

    return days * 86400 + int(hh) * 3600 + int(mm) * 60 + int(ss)


def format_seconds(total_seconds: int) -> str:
    days, rem = divmod(total_seconds, 86400)
    hours, rem = divmod(rem, 3600)
    minutes, seconds = divmod(rem, 60)
    if days:
        return f"{days}-{hours:02d}:{minutes:02d}:{seconds:02d}"
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


def parse_mem_to_bytes(value: str) -> float | None:
    text = value.strip()
    if not text or text in {"Unknown", "N/A", "0"}:
        return None

    # SLURM can suffix memory with c/n (per CPU/node), which is not part of size.
    if text[-1:] in {"c", "n"}:
        text = text[:-1]
    if not text:
        return None

    unit = text[-1].upper() if text[-1].isalpha() else ""
    number_part = text[:-1] if unit else text

    try:
        number = float(number_part)
    except ValueError:
        return None

    factors = {
        "": 1.0,
        "K": 1024.0,
        "M": 1024.0**2,
        "G": 1024.0**3,
        "T": 1024.0**4,
        "P": 1024.0**5,
        "E": 1024.0**6,
    }
    if unit not in factors:
        return None
    return number * factors[unit]


def format_bytes(value: float) -> str:
    units = ["B", "KiB", "MiB", "GiB", "TiB", "PiB", "EiB"]
    idx = 0
    size = float(value)
    while size >= 1024.0 and idx < len(units) - 1:
        size /= 1024.0
        idx += 1
    return f"{size:.2f} {units[idx]}"


def load_rows(path: Path, delimiter: str, fields: list[str]) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for raw_line in path.read_text().splitlines():
        line = raw_line.strip()
        if not line:
            continue
        parts = line.split(delimiter)
        if len(parts) < len(fields):
            continue
        rows.append({name: parts[i].strip() for i, name in enumerate(fields)})
    return rows


def normalize_state(state: str) -> str:
    text = state.strip()
    if not text:
        return "UNKNOWN"
    return text.split(" ", 1)[0]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Summarize sacct --parsable2 output from SLURM jobs.",
    )
    parser.add_argument("--input", required=True, help="Path to sacct text output file")
    parser.add_argument("--delimiter", default="|", help="Input delimiter (default: |)")
    parser.add_argument(
        "--fields",
        default=",".join(DEFAULT_FIELDS),
        help="Comma-separated input fields in order",
    )
    parser.add_argument(
        "--include-steps",
        action="store_true",
        help="Include step rows (JobID entries with a dot)",
    )
    parser.add_argument(
        "--top-failures",
        type=int,
        default=5,
        help="Show up to this many non-completed jobs",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    path = Path(args.input).expanduser().resolve()
    if not path.exists():
        raise SystemExit(f"Input file not found: {path}")

    fields = [f.strip() for f in args.fields.split(",") if f.strip()]
    rows = load_rows(path, args.delimiter, fields)
    if not rows:
        print("No rows found.")
        return 0

    if not args.include_steps:
        rows = [r for r in rows if "." not in r.get("JobID", "")]

    if not rows:
        print("No rows left after filtering.")
        return 0

    state_counter = Counter(normalize_state(r.get("State", "")) for r in rows)

    completed_times = []
    for row in rows:
        if normalize_state(row.get("State", "")) == "COMPLETED":
            seconds = parse_elapsed_to_seconds(row.get("Elapsed", ""))
            if seconds is not None:
                completed_times.append(seconds)

    peak_row = None
    peak_rss = None
    for row in rows:
        rss = parse_mem_to_bytes(row.get("MaxRSS", ""))
        if rss is None:
            continue
        if peak_rss is None or rss > peak_rss:
            peak_rss = rss
            peak_row = row

    failures = [
        row
        for row in rows
        if normalize_state(row.get("State", "")) != "COMPLETED"
    ]

    print(f"Jobs analyzed: {len(rows)}")
    print("State counts:")
    for state, count in sorted(state_counter.items(), key=lambda item: (-item[1], item[0])):
        print(f"- {state}: {count}")

    if completed_times:
        print("Completed runtime:")
        print(f"- mean: {format_seconds(int(statistics.mean(completed_times)))}")
        print(f"- median: {format_seconds(int(statistics.median(completed_times)))}")
        print(f"- max: {format_seconds(max(completed_times))}")
    else:
        print("Completed runtime: no completed jobs with parsable elapsed time.")

    if peak_row and peak_rss is not None:
        print("Peak MaxRSS:")
        print(
            "- "
            f"{peak_row.get('JobID', 'UNKNOWN')} "
            f"({peak_row.get('JobName', 'UNKNOWN')}): {format_bytes(peak_rss)}"
        )
    else:
        print("Peak MaxRSS: unavailable.")

    if failures:
        print("Non-completed jobs:")
        for row in failures[: max(args.top_failures, 0)]:
            print(
                "- "
                f"{row.get('JobID', 'UNKNOWN')} "
                f"{normalize_state(row.get('State', 'UNKNOWN'))} "
                f"ExitCode={row.get('ExitCode', 'N/A')}"
            )
    else:
        print("Non-completed jobs: none.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
