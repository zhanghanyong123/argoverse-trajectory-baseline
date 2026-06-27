from __future__ import annotations

import argparse
import tarfile
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Extract official Argoverse forecasting sample archive.")
    parser.add_argument("--archive", type=Path, default=Path("forecasting_sample.tar.gz"))
    parser.add_argument("--output-dir", type=Path, default=Path("data/argoverse_sample"))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if not args.archive.exists():
        raise SystemExit(f"Archive not found: {args.archive}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    output_root = args.output_dir.resolve()
    with tarfile.open(args.archive, "r:gz") as archive:
        for member in archive.getmembers():
            target = (args.output_dir / member.name).resolve()
            if output_root not in target.parents and target != output_root:
                raise SystemExit(f"Unsafe archive member path: {member.name}")
        archive.extractall(args.output_dir)

    csv_count = len(list(args.output_dir.rglob("*.csv")))
    print(f"Extracted {args.archive} to {args.output_dir}")
    print(f"Found {csv_count} CSV files")


if __name__ == "__main__":
    main()
