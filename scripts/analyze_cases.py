from __future__ import annotations

import argparse
import csv
from pathlib import Path


METRIC_COLUMNS = ["ADE", "FDE", "minADE", "minFDE", "MR"]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Find best and worst trajectory forecasting cases.")
    parser.add_argument("--metrics", type=Path, default=Path("results_sample/metrics.csv"))
    parser.add_argument("--output", type=Path, default=Path("results_sample/case_analysis.md"))
    parser.add_argument("--sort-by", choices=METRIC_COLUMNS, default="minFDE")
    parser.add_argument("--method", default=None, help="Optional method name to filter in combined metrics.csv.")
    return parser.parse_args()


def load_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def format_row(row: dict[str, str]) -> str:
    values = [row["sequence_id"]]
    values.extend(f"{float(row[name]):.4f}" for name in METRIC_COLUMNS)
    values.append(str(int(float(row["best_mode"]))))
    return "| " + " | ".join(values) + " |"


def main() -> None:
    args = parse_args()
    rows = load_rows(args.metrics)
    if args.method is not None:
        rows = [row for row in rows if row.get("method") == args.method]
    if not rows:
        raise SystemExit(f"No rows found in {args.metrics}")

    sorted_rows = sorted(rows, key=lambda row: float(row[args.sort_by]))
    best = sorted_rows[0]
    worst = sorted_rows[-1]

    lines = [
        "# Case Analysis",
        "",
        f"Sorted by `{args.sort_by}`. Lower is better.",
        f"Method: `{args.method or rows[0].get('method', 'unknown')}`.",
        "",
        "## Best Case",
        "",
        "| sequence_id | ADE | FDE | minADE | minFDE | MR | best_mode |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
        format_row(best),
        "",
        f"Figure: `figures/{best['sequence_id']}.png`",
        "",
        "## Worst Case",
        "",
        "| sequence_id | ADE | FDE | minADE | minFDE | MR | best_mode |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
        format_row(worst),
        "",
        f"Figure: `figures/{worst['sequence_id']}.png`",
        "",
        "## Interpretation",
        "",
        (
            "The best case usually matches the constant-velocity assumption more closely. "
            "The worst case often contains turning, acceleration, deceleration, or other behavior "
            "that cannot be captured by a simple extrapolation baseline."
        ),
        "",
    ]

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {args.output}")
    print(f"Best: {best['sequence_id']} {args.sort_by}={float(best[args.sort_by]):.4f}")
    print(f"Worst: {worst['sequence_id']} {args.sort_by}={float(worst[args.sort_by]):.4f}")


if __name__ == "__main__":
    main()
