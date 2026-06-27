from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from src.av_baseline.baseline import METHOD_LABELS, predict_multimodal
from src.av_baseline.data import OBS_LEN, PRED_LEN, iter_samples, write_demo_dataset
from src.av_baseline.metrics import evaluate_multimodal
from src.av_baseline.visualize import plot_sample


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run an Argoverse-style trajectory forecasting baseline.")
    parser.add_argument("--data-dir", type=Path, default=Path("data/demo"), help="Directory containing Argoverse CSV files.")
    parser.add_argument("--output-dir", type=Path, default=Path("results"), help="Directory for metrics and figures.")
    parser.add_argument(
        "--methods",
        nargs="+",
        default=["constant_velocity"],
        choices=sorted(METHOD_LABELS),
        help="Baseline method(s) to evaluate.",
    )
    parser.add_argument("--k", type=int, default=6, help="Number of trajectory hypotheses.")
    parser.add_argument("--obs-len", type=int, default=OBS_LEN, help="Number of observed history frames.")
    parser.add_argument("--pred-len", type=int, default=PRED_LEN, help="Number of future frames to predict.")
    parser.add_argument("--velocity-window", type=int, default=5, help="History window used to estimate velocity.")
    parser.add_argument("--miss-threshold", type=float, default=2.0, help="FDE threshold in meters for miss rate.")
    parser.add_argument("--limit", type=int, default=None, help="Optional maximum number of samples to evaluate.")
    parser.add_argument("--max-plots", type=int, default=6, help="Maximum number of samples to visualize.")
    parser.add_argument("--make-demo", action="store_true", help="Generate a tiny Argoverse-like demo dataset first.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.make_demo:
        write_demo_dataset(args.data_dir, obs_len=args.obs_len, pred_len=args.pred_len)

    samples = iter_samples(args.data_dir, obs_len=args.obs_len, pred_len=args.pred_len)
    if args.limit is not None:
        samples = samples[: args.limit]
    if not samples:
        raise SystemExit(
            f"No valid samples found in {args.data_dir}. "
            "Run with --make-demo or point --data-dir to Argoverse forecasting CSV files."
        )

    args.output_dir.mkdir(parents=True, exist_ok=True)
    metric_names = ["ADE", "FDE", "minADE", "minFDE", "MR"]
    summaries = []
    all_rows: list[dict[str, float | str]] = []

    for method in args.methods:
        rows: list[dict[str, float | str]] = []
        for idx, sample in enumerate(samples):
            preds = predict_multimodal(
                method,
                sample.past,
                pred_len=args.pred_len,
                k=args.k,
                velocity_window=args.velocity_window,
            )
            metrics = evaluate_multimodal(preds, sample.future, miss_threshold=args.miss_threshold)
            row: dict[str, float | str] = {"method": method, "sequence_id": sample.sequence_id, **metrics}
            rows.append(row)
            all_rows.append(row)

            if idx < args.max_plots:
                plot_sample(sample, preds, args.output_dir / "figures" / method / f"{sample.sequence_id}.png")

        summary = {
            "method": method,
            "method_label": METHOD_LABELS[method],
            "num_samples": len(rows),
            "k": args.k,
            "obs_len": args.obs_len,
            "pred_len": args.pred_len,
            "velocity_window": args.velocity_window,
            "miss_threshold": args.miss_threshold,
            **{name: sum(float(r[name]) for r in rows) / len(rows) for name in metric_names},
        }
        summaries.append(summary)

        method_metrics = args.output_dir / f"metrics_{method}.csv"
        with method_metrics.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=["method", "sequence_id", "ADE", "FDE", "minADE", "minFDE", "MR", "best_mode"],
            )
            writer.writeheader()
            writer.writerows(rows)

    with (args.output_dir / "metrics.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["method", "sequence_id", "ADE", "FDE", "minADE", "minFDE", "MR", "best_mode"],
        )
        writer.writeheader()
        writer.writerows(all_rows)

    summary_payload = summaries[0] if len(summaries) == 1 else {"methods": summaries}
    with (args.output_dir / "summary.json").open("w", encoding="utf-8") as f:
        json.dump(summary_payload, f, indent=2)

    table = [
        "| Method | K | ADE | FDE | minADE | minFDE | MR |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for summary in summaries:
        table.append(
            "| "
            f"{summary['method_label']} | "
            f"{summary['k']} | "
            f"{summary['ADE']:.4f} | "
            f"{summary['FDE']:.4f} | "
            f"{summary['minADE']:.4f} | "
            f"{summary['minFDE']:.4f} | "
            f"{summary['MR']:.4f} |"
        )
    (args.output_dir / "results_table.md").write_text("\n".join(table) + "\n", encoding="utf-8")

    print(json.dumps(summary_payload, indent=2))


if __name__ == "__main__":
    main()
