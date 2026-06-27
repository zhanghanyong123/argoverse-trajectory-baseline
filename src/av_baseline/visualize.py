from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from .data import TrajectorySample


def plot_sample(sample: TrajectorySample, preds: np.ndarray, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(7, 7))
    ax.plot(sample.past[:, 0], sample.past[:, 1], "o-", color="#2563eb", label="history", linewidth=2)
    ax.plot(sample.future[:, 0], sample.future[:, 1], "o-", color="#16a34a", label="ground truth", linewidth=2)

    for idx, pred in enumerate(preds):
        label = "prediction" if idx == 0 else None
        alpha = 0.95 if idx == 0 else 0.35
        ax.plot(pred[:, 0], pred[:, 1], "o--", color="#dc2626", alpha=alpha, label=label, linewidth=1.6)

    ax.scatter(sample.past[-1, 0], sample.past[-1, 1], s=90, color="#111827", marker="x", label="current")
    ax.set_title(f"Trajectory forecasting: {sample.sequence_id}")
    ax.set_xlabel("x / meters")
    ax.set_ylabel("y / meters")
    ax.axis("equal")
    ax.grid(True, linestyle="--", alpha=0.35)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_path, dpi=160)
    plt.close(fig)

