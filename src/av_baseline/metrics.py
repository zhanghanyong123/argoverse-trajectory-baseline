from __future__ import annotations

import numpy as np


def displacement_errors(pred: np.ndarray, gt: np.ndarray) -> np.ndarray:
    return np.linalg.norm(pred - gt, axis=-1)


def ade(pred: np.ndarray, gt: np.ndarray) -> float:
    return float(displacement_errors(pred, gt).mean())


def fde(pred: np.ndarray, gt: np.ndarray) -> float:
    return float(displacement_errors(pred, gt)[-1])


def evaluate_multimodal(preds: np.ndarray, gt: np.ndarray, miss_threshold: float = 2.0) -> dict[str, float]:
    """Evaluate K predicted trajectories against one ground-truth trajectory."""
    ades = np.array([ade(pred, gt) for pred in preds], dtype=float)
    fdes = np.array([fde(pred, gt) for pred in preds], dtype=float)
    best_idx = int(np.argmin(fdes))
    return {
        "ADE": float(ades[0]),
        "FDE": float(fdes[0]),
        "minADE": float(ades.min()),
        "minFDE": float(fdes.min()),
        "MR": float(fdes.min() > miss_threshold),
        "best_mode": float(best_idx),
    }

