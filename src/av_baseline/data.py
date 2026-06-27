from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

import numpy as np


OBS_LEN = 20
PRED_LEN = 30


@dataclass(frozen=True)
class TrajectorySample:
    sequence_id: str
    past: np.ndarray
    future: np.ndarray
    city: str | None = None


def load_argoverse_csv(path: Path, obs_len: int = OBS_LEN, pred_len: int = PRED_LEN) -> TrajectorySample | None:
    """Load one Argoverse 1 forecasting CSV and return the AGENT trajectory."""
    rows: list[dict[str, str]] = []
    with path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row.get("OBJECT_TYPE") == "AGENT":
                rows.append(row)

    if len(rows) < obs_len + pred_len:
        return None

    rows.sort(key=lambda r: float(r["TIMESTAMP"]))
    points = np.array([[float(r["X"]), float(r["Y"])] for r in rows[: obs_len + pred_len]], dtype=float)
    city = rows[0].get("CITY_NAME") or None
    return TrajectorySample(
        sequence_id=path.stem,
        past=points[:obs_len],
        future=points[obs_len : obs_len + pred_len],
        city=city,
    )


def iter_samples(data_dir: Path, obs_len: int = OBS_LEN, pred_len: int = PRED_LEN) -> list[TrajectorySample]:
    csv_paths = sorted(data_dir.rglob("*.csv"))
    samples: list[TrajectorySample] = []
    for path in csv_paths:
        sample = load_argoverse_csv(path, obs_len=obs_len, pred_len=pred_len)
        if sample is not None:
            samples.append(sample)
    return samples


def write_demo_dataset(data_dir: Path, num_sequences: int = 12, obs_len: int = OBS_LEN, pred_len: int = PRED_LEN) -> None:
    """Create tiny Argoverse-like CSV files so the project runs without the full dataset."""
    data_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(7)
    total_len = obs_len + pred_len

    for seq_idx in range(num_sequences):
        speed = rng.uniform(0.7, 1.8)
        heading = rng.uniform(-0.5, 0.5)
        turn_rate = rng.uniform(-0.012, 0.012)
        start = rng.normal(0, 8, size=2)

        positions = []
        pos = start.copy()
        for t in range(total_len):
            theta = heading + turn_rate * max(0, t - 12)
            vel = np.array([np.cos(theta), np.sin(theta)]) * speed
            pos = pos + vel + rng.normal(0, 0.03, size=2)
            positions.append(pos.copy())

        out_path = data_dir / f"demo_{seq_idx:03d}.csv"
        with out_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["TIMESTAMP", "TRACK_ID", "OBJECT_TYPE", "X", "Y", "CITY_NAME"])
            for t, point in enumerate(positions):
                writer.writerow([t * 0.1, f"agent-{seq_idx}", "AGENT", point[0], point[1], "PIT"])

