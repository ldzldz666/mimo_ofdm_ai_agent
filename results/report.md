# MIMO-OFDM AI Agent Optimization Report

## Best Configuration

- Modulation: BPSK
- Channel model: Rayleigh
- Detector: ML
- TX/RX antennas: 2x2
- SNR grid: [0, 5, 10, 15, 20]

## Metrics

- Average BER: 0.03531250
- High-SNR BER: 0.00000000
- Spectral efficiency: 2 bits/s/Hz
- Optimization score: 0.00835937

## Agent Reasoning Trace

- Round 1: best candidate is BPSK + Rayleigh + ML with high-SNR BER=0.000781; target BER satisfied; keep the strongest candidates for robustness validation.
- Round 2: best candidate is BPSK + Rayleigh + ML with high-SNR BER=0.000000; target BER satisfied; keep the strongest candidates for robustness validation.
- Round 3: best candidate is BPSK + Rayleigh + ML with high-SNR BER=0.000000; target BER satisfied; keep the strongest candidates for robustness validation.

## Output Files

- `best_config.json`: machine-readable best configuration.
- `history.json`: full candidate evaluation history.
- `ber_results.csv`: BER curve rows for plotting or spreadsheet analysis.
- `report.md`: this human-readable report.
