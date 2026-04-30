from __future__ import annotations

import itertools

import numpy as np


def detect(
    detector: str,
    y: np.ndarray,
    h: np.ndarray,
    noise_var: float,
    constellation: np.ndarray,
) -> np.ndarray:
    detector = detector.upper()
    if detector == "ZF":
        estimate = np.linalg.pinv(h) @ y
        return _slice_to_constellation(estimate, constellation)
    if detector == "MMSE":
        tx = h.shape[1]
        weight = np.linalg.inv(h.conj().T @ h + noise_var * np.eye(tx)) @ h.conj().T
        estimate = weight @ y
        return _slice_to_constellation(estimate, constellation)
    if detector == "ML":
        return _ml_detect(y, h, constellation)
    raise ValueError(f"Unsupported detector: {detector}")


def _slice_to_constellation(values: np.ndarray, constellation: np.ndarray) -> np.ndarray:
    distances = np.abs(values[:, None] - constellation[None, :]) ** 2
    return constellation[np.argmin(distances, axis=1)]


def _ml_detect(y: np.ndarray, h: np.ndarray, constellation: np.ndarray) -> np.ndarray:
    tx = h.shape[1]
    combos = np.array(list(itertools.product(constellation, repeat=tx)), dtype=complex)
    predicted = combos @ h.T
    errors = np.sum(np.abs(predicted - y[None, :]) ** 2, axis=1)
    return combos[np.argmin(errors)]

