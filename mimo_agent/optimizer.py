from __future__ import annotations

import itertools
import json
from pathlib import Path

from .reporting import write_report
from .simulator import SimulationConfig, run_simulation


def optimize(config: dict, output_dir: Path) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    candidates = list(
        itertools.product(config["modulations"], config["channels"], config["detectors"])
    )
    history = []
    round_notes = []

    for round_index in range(1, int(config.get("rounds", 3)) + 1):
        results = []
        for modulation, channel, detector in candidates:
            sim_config = SimulationConfig(
                modulation=modulation,
                channel=channel,
                detector=detector,
                tx_antennas=int(config["tx_antennas"]),
                rx_antennas=int(config["rx_antennas"]),
                subcarriers=int(config["subcarriers"]),
                ofdm_symbols=int(config["ofdm_symbols"]) + (round_index - 1) * 5,
                snr_db=tuple(float(v) for v in config["snr_db"]),
                rician_k=float(config.get("rician_k", 4.0)),
                seed=int(config.get("seed", 7)) + round_index,
            )
            result = run_simulation(sim_config)
            result["round"] = round_index
            results.append(result)
            history.append(result)

        results.sort(key=lambda item: item["score"])
        top_k = min(int(config.get("top_k", 4)), len(results))
        survivors = results[:top_k]
        candidates = [
            (item["modulation"], item["channel"], item["detector"]) for item in survivors
        ]
        note = _reason_about_round(round_index, survivors, config)
        round_notes.append(note)

    best = min(history, key=lambda item: item["score"])
    summary = {
        "best_config": {
            "modulation": best["modulation"],
            "channel": best["channel"],
            "detector": best["detector"],
            "tx_antennas": best["tx_antennas"],
            "rx_antennas": best["rx_antennas"],
            "snr_db": config["snr_db"],
        },
        "best_metrics": {
            "average_ber": best["average_ber"],
            "high_snr_ber": best["high_snr_ber"],
            "spectral_efficiency_bits_per_hz": best[
                "spectral_efficiency_bits_per_hz"
            ],
            "score": best["score"],
        },
        "round_notes": round_notes,
        "history": history,
    }

    (output_dir / "best_config.json").write_text(
        json.dumps(summary["best_config"], indent=2), encoding="utf-8"
    )
    (output_dir / "history.json").write_text(
        json.dumps(history, indent=2), encoding="utf-8"
    )
    _write_csv(history, output_dir / "ber_results.csv")
    write_report(summary, output_dir / "report.md")
    return summary


def _reason_about_round(round_index: int, survivors: list[dict], config: dict) -> str:
    best = survivors[0]
    target = float(config.get("target_ber", 0.02))
    if best["high_snr_ber"] <= target:
        decision = "target BER satisfied; keep the strongest candidates for robustness validation"
    else:
        decision = "target BER not reached; prioritize lower BER candidates in the next round"
    return (
        f"Round {round_index}: best candidate is "
        f"{best['modulation']} + {best['channel']} + {best['detector']} "
        f"with high-SNR BER={best['high_snr_ber']:.6f}; {decision}."
    )


def _write_csv(history: list[dict], path: Path) -> None:
    lines = [
        "round,modulation,channel,detector,snr_db,ber,average_ber,high_snr_ber,score"
    ]
    for item in history:
        for point in item["ber_curve"]:
            lines.append(
                ",".join(
                    [
                        str(item["round"]),
                        item["modulation"],
                        item["channel"],
                        item["detector"],
                        str(point["snr_db"]),
                        f"{point['ber']:.8f}",
                        f"{item['average_ber']:.8f}",
                        f"{item['high_snr_ber']:.8f}",
                        f"{item['score']:.8f}",
                    ]
                )
            )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")

