from __future__ import annotations

from pathlib import Path


def write_report(summary: dict, path: Path) -> None:
    best = summary["best_config"]
    metrics = summary["best_metrics"]
    notes = "\n".join(f"- {note}" for note in summary["round_notes"])
    content = f"""# MIMO-OFDM AI Agent Optimization Report

## Best Configuration

- Modulation: {best["modulation"]}
- Channel model: {best["channel"]}
- Detector: {best["detector"]}
- TX/RX antennas: {best["tx_antennas"]}x{best["rx_antennas"]}
- SNR grid: {best["snr_db"]}

## Metrics

- Average BER: {metrics["average_ber"]:.8f}
- High-SNR BER: {metrics["high_snr_ber"]:.8f}
- Spectral efficiency: {metrics["spectral_efficiency_bits_per_hz"]} bits/s/Hz
- Optimization score: {metrics["score"]:.8f}

## Agent Reasoning Trace

{notes}

## Output Files

- `best_config.json`: machine-readable best configuration.
- `history.json`: full candidate evaluation history.
- `ber_results.csv`: BER curve rows for plotting or spreadsheet analysis.
- `report.md`: this human-readable report.
"""
    path.write_text(content, encoding="utf-8")

