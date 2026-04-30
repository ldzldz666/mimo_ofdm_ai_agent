from __future__ import annotations

import numpy as np


def generate_channel(
    name: str,
    rng: np.random.Generator,
    subcarriers: int,
    rx_antennas: int,
    tx_antennas: int,
    rician_k: float = 4.0,
) -> np.ndarray:
    """Return H with shape [subcarriers, rx_antennas, tx_antennas]."""
    channel = name.upper()
    if channel == "AWGN":
        h = np.zeros((subcarriers, rx_antennas, tx_antennas), dtype=complex)
        diagonal = min(rx_antennas, tx_antennas)
        for sc in range(subcarriers):
            h[sc, np.arange(diagonal), np.arange(diagonal)] = 1.0
        return h

    nlos = (
        rng.normal(size=(subcarriers, rx_antennas, tx_antennas))
        + 1j * rng.normal(size=(subcarriers, rx_antennas, tx_antennas))
    ) / np.sqrt(2)

    if channel == "RAYLEIGH":
        return nlos
    if channel == "RICIAN":
        los = np.ones((subcarriers, rx_antennas, tx_antennas), dtype=complex)
        return np.sqrt(rician_k / (rician_k + 1)) * los + np.sqrt(1 / (rician_k + 1)) * nlos

    raise ValueError(f"Unsupported channel model: {name}")


def add_awgn(
    signal: np.ndarray,
    rng: np.random.Generator,
    snr_db: float,
    tx_antennas: int,
) -> np.ndarray:
    snr_linear = 10 ** (snr_db / 10)
    noise_var = tx_antennas / snr_linear
    noise = (
        rng.normal(size=signal.shape) + 1j * rng.normal(size=signal.shape)
    ) * np.sqrt(noise_var / 2)
    return signal + noise

