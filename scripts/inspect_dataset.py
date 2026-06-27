from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path


REQUIRED_COLUMNS = {"TIMESTAMP", "OBJECT_TYPE", "X", "Y"}


def inspect_csv(path: Path, min_agent_rows: int) -> dict[str, object]:
    try:
        with path.open("r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            columns = set(reader.fieldnames or [])
            missing = sorted(REQUIRED_COLUMNS - columns)
            if missing:
                return {"valid": False, "reason": f"missing columns: {missing}", "city": None}

            agent_rows = 0
            city = None
            for row in reader:
                if city is None:
                    city = row.get("CITY_NAME") or None
                if row.get("OBJECT_TYPE") == "AGENT":
                    agent_rows += 1

            if agent_rows < min_agent_rows:
                return {"valid": False, "reason": f"only {agent_rows} AGENT rows", "city": city}
            return {"valid": True, "reason": "ok", "city": city}
    except Exception as exc:
        return {"valid": False, "reason": f"{type(exc).__name__}: {exc}", "city": None}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Inspect Argoverse-style forecasting CSV files.")
    parser.add_argument("--data-dir", type=Path, default=Path("data/demo"))
    parser.add_argument("--obs-len", type=int, default=20)
    parser.add_argument("--pred-len", type=int, default=30)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    csv_paths = sorted(args.data_dir.rglob("*.csv"))
    min_agent_rows = args.obs_len + args.pred_len

    valid = 0
    invalid_examples: list[dict[str, str]] = []
    city_counts: Counter[str] = Counter()

    for path in csv_paths:
        result = inspect_csv(path, min_agent_rows=min_agent_rows)
        if result["valid"]:
            valid += 1
            city_counts[str(result["city"] or "UNKNOWN")] += 1
        elif len(invalid_examples) < 10:
            invalid_examples.append({"file": str(path), "reason": str(result["reason"])})

    report = {
        "data_dir": str(args.data_dir),
        "csv_files": len(csv_paths),
        "valid_sequences": valid,
        "invalid_sequences": len(csv_paths) - valid,
        "required_agent_rows": min_agent_rows,
        "city_counts": dict(city_counts),
        "invalid_examples": invalid_examples,
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
