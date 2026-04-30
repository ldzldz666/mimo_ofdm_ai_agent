from __future__ import annotations

import argparse
import json
from pathlib import Path

from mimo_agent.optimizer import optimize


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="AI-driven MIMO-OFDM BER simulation optimization agent"
    )
    parser.add_argument(
        "--config",
        default="configs/default.json",
        help="Path to the JSON experiment configuration.",
    )
    parser.add_argument(
        "--output",
        default="results",
        help="Directory where optimization artifacts are written.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config_path = Path(args.config)
    output_dir = Path(args.output)
    config = json.loads(config_path.read_text(encoding="utf-8"))
    summary = optimize(config, output_dir)
    best = summary["best_config"]
    metrics = summary["best_metrics"]
    print("Optimization finished.")
    print(
        "Best: "
        f"{best['modulation']} + {best['channel']} + {best['detector']} "
        f"BER={metrics['high_snr_ber']:.6f}, "
        f"score={metrics['score']:.6f}"
    )
    print(f"Artifacts written to: {output_dir.resolve()}")


if __name__ == "__main__":
    main()

