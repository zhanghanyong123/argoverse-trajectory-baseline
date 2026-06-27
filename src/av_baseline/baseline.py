from __future__ import annotations

import numpy as np


METHOD_LABELS = {
    "constant_velocity": "Constant Velocity",
    "constant_acceleration": "Constant Acceleration",
}


def constant_velocity(past: np.ndarray, pred_len: int = 30, velocity_window: int = 5) -> np.ndarray:
    """Predict one future trajectory by extending the recent average velocity."""
    if len(past) < 2:
        raise ValueError("past trajectory must contain at least two points")

    window = min(velocity_window, len(past) - 1)
    velocity = (past[-1] - past[-1 - window]) / window
    steps = np.arange(1, pred_len + 1, dtype=float)[:, None]
    return past[-1][None, :] + steps * velocity[None, :]


def constant_acceleration(past: np.ndarray, pred_len: int = 30, velocity_window: int = 5) -> np.ndarray:
    """Predict one future trajectory using recent velocity and acceleration."""
    if len(past) < 3:
        return constant_velocity(past, pred_len=pred_len, velocity_window=velocity_window)

    window = min(velocity_window, len(past) - 2)
    recent_velocity = (past[-1] - past[-1 - window]) / window
    previous_velocity = (past[-1 - window] - past[-1 - 2 * window]) / window if len(past) > 2 * window else past[-1] - past[-2]
    acceleration = (recent_velocity - previous_velocity) / window

    steps = np.arange(1, pred_len + 1, dtype=float)[:, None]
    return past[-1][None, :] + steps * recent_velocity[None, :] + 0.5 * (steps**2) * acceleration[None, :]


def _multimodal_from_base(past: np.ndarray, base: np.ndarray, pred_len: int, k: int) -> np.ndarray:
    """Generate K candidate trajectories around a base extrapolation."""
    first_step = base[0] - past[-1]
    norm = float(np.linalg.norm(first_step))
    if norm < 1e-6:
        normal = np.array([0.0, 1.0])
    else:
        direction = first_step / norm
        normal = np.array([-direction[1], direction[0]])

    modes = [base]
    recipes = [
        (0.85, 0.0),
        (1.15, 0.0),
        (1.00, 0.08),
        (1.00, -0.08),
        (0.95, 0.14),
    ]

    steps = np.arange(1, pred_len + 1, dtype=float)[:, None]
    displacement = base - past[-1][None, :]
    for speed_scale, lateral_scale in recipes[: max(0, k - 1)]:
        scaled = past[-1][None, :] + displacement * speed_scale
        lateral = normal[None, :] * lateral_scale * steps
        modes.append(scaled + lateral)

    return np.stack(modes[:k], axis=0)


def constant_velocity_multimodal(
    past: np.ndarray,
    pred_len: int = 30,
    k: int = 6,
    velocity_window: int = 5,
) -> np.ndarray:
    """Generate K simple trajectory hypotheses around the constant velocity baseline."""
    base = constant_velocity(past, pred_len=pred_len, velocity_window=velocity_window)
    return _multimodal_from_base(past, base, pred_len=pred_len, k=k)


def constant_acceleration_multimodal(
    past: np.ndarray,
    pred_len: int = 30,
    k: int = 6,
    velocity_window: int = 5,
) -> np.ndarray:
    """Generate K simple trajectory hypotheses around the constant acceleration baseline."""
    base = constant_acceleration(past, pred_len=pred_len, velocity_window=velocity_window)
    return _multimodal_from_base(past, base, pred_len=pred_len, k=k)


def predict_multimodal(
    method: str,
    past: np.ndarray,
    pred_len: int = 30,
    k: int = 6,
    velocity_window: int = 5,
) -> np.ndarray:
    if method == "constant_velocity":
        return constant_velocity_multimodal(past, pred_len=pred_len, k=k, velocity_window=velocity_window)
    if method == "constant_acceleration":
        return constant_acceleration_multimodal(past, pred_len=pred_len, k=k, velocity_window=velocity_window)
    raise ValueError(f"Unknown method: {method}")
