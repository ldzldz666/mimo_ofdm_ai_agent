# AI-Driven MIMO-OFDM Simulation Optimization Agent

This project implements a compact AI-style optimization agent for MIMO-OFDM BER simulation. The agent automatically combines modulation formats, channel models, and detection algorithms, runs BER simulations, reasons over the results for several rounds, and writes the best configuration.

## Features

- Supports `BPSK`, `QPSK`, and `16QAM`.
- Supports `AWGN`, `Rayleigh`, and `Rician` channel models.
- Supports `ZF`, `MMSE`, and small-scale exhaustive `ML` MIMO detection.
- Runs multi-round candidate pruning based on BER, spectral efficiency, and target BER.
- Generates `best_config.json`, `history.json`, `ber_results.csv`, and `report.md`.

## Project Structure

```text
mimo_ofdm_ai_agent/
  configs/default.json        # Default experiment settings
  mimo_agent/                 # Simulator and optimization agent package
  results/                    # Generated outputs
  run_agent.py                # CLI entry point
  requirements.txt            # Python dependencies
  README.md                   # Usage guide
```

## Quick Start

1. Create a virtual environment, if desired:

```bash
python -m venv .venv
.venv\Scripts\activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the optimization agent:

```bash
python run_agent.py --config configs/default.json --output results
```

4. Open the generated report:

```bash
type results\report.md
```

## Configuration

Edit `configs/default.json` to change the experiment:

- `tx_antennas` and `rx_antennas`: MIMO dimensions.
- `subcarriers`: number of OFDM subcarriers.
- `ofdm_symbols`: baseline number of OFDM symbols per SNR point.
- `snr_db`: SNR sweep in dB.
- `modulations`, `channels`, `detectors`: candidate search space.
- `rounds`: number of agent reasoning and pruning rounds.
- `top_k`: number of surviving candidates per round.
- `target_ber`: target high-SNR BER used in the reasoning trace.

## How the Agent Selects the Best Configuration

For every candidate combination, the simulator generates random bits, maps them to modulation symbols, applies a per-subcarrier MIMO channel, adds AWGN noise, detects the transmitted vector, and computes BER over the SNR grid.

The optimizer uses a score that rewards low high-SNR BER and low average BER while giving a small preference to higher spectral efficiency. After each round, it keeps the top candidates and increases the validation workload slightly. The final report includes the reasoning trace and the best measured configuration.

## Notes

- The `ML` detector is exhaustive and intended for small antenna counts and modest constellations.
- Results are stochastic. Use the `seed` field for reproducible runs.
- Increase `ofdm_symbols` and `subcarriers` for more stable BER estimates.

