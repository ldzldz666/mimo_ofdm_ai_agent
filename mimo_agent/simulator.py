from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .channels import add_awgn, generate_channel
from .detectors import detect
from .modulation import Modem


@dataclass(frozen=True)
class SimulationConfig:
    modulation: str
    channel: str
    detector: str
    tx_antennas: int
    rx_antennas: int
    subcarriers: int
    ofdm_symbols: int
    snr_db: tuple[float, ...]
    rician_k: float = 4.0
    seed: int = 7


def run_simulation(config: SimulationConfig) -> dict:
    rng = np.random.default_rng(config.seed)
    modem = Modem(config.modulation)
    ber_by_snr = []
    total_bits_per_snr = (
        config.tx_antennas
        * config.subcarriers
        * config.ofdm_symbols
        * modem.bits_per_symbol
    )

    for snr in config.snr_db:
        bit_errors = 0
        total_bits = 0
        noise_var = config.tx_antennas / (10 ** (snr / 10))

        for _ in range(config.ofdm_symbols):
            for _subcarrier in range(config.subcarriers):
                tx_bits = rng.integers(
                    0,
                    2,
                    size=config.tx_antennas * modem.bits_per_symbol,
                    dtype=np.uint8,
                )
                x = modem.modulate(tx_bits)
                h = generate_channel(
                    config.channel,
                    rng,
                    1,
                    config.rx_antennas,
                    config.tx_antennas,
                    config.rician_k,
                )[0]
                y = add_awgn(h @ x, rng, snr, config.tx_antennas)
                x_hat = detect(config.detector, y, h, noise_var, modem.constellation)
                rx_bits = modem.demodulate(x_hat)
                bit_errors += int(np.count_nonzero(tx_bits != rx_bits))
                total_bits += tx_bits.size

        ber_by_snr.append(
            {
                "snr_db": float(snr),
                "ber": bit_errors / max(total_bits, 1),
                "bit_errors": bit_errors,
                "total_bits": total_bits,
            }
        )

    average_ber = float(np.mean([point["ber"] for point in ber_by_snr]))
    high_snr_ber = float(ber_by_snr[-1]["ber"])
    spectral_efficiency = config.tx_antennas * modem.bits_per_symbol
    score = high_snr_ber + 0.35 * average_ber - 0.002 * spectral_efficiency

    return {
        "modulation": config.modulation,
        "channel": config.channel,
        "detector": config.detector,
        "tx_antennas": config.tx_antennas,
        "rx_antennas": config.rx_antennas,
        "spectral_efficiency_bits_per_hz": spectral_efficiency,
        "average_ber": average_ber,
        "high_snr_ber": high_snr_ber,
        "score": float(score),
        "ber_curve": ber_by_snr,
        "bits_per_snr": total_bits_per_snr,
    }

