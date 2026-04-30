from __future__ import annotations

import numpy as np


class Modem:
    """Gray-coded BPSK, QPSK, and 16QAM modem with unit average power."""

    def __init__(self, name: str):
        self.name = name.upper()
        if self.name == "BPSK":
            self.bits_per_symbol = 1
            self.constellation = np.array([-1 + 0j, 1 + 0j])
            self.bit_labels = np.array([[0], [1]], dtype=np.uint8)
        elif self.name == "QPSK":
            base = np.array([-1 - 1j, -1 + 1j, 1 + 1j, 1 - 1j], dtype=complex)
            self.constellation = base / np.sqrt(2)
            self.bit_labels = np.array(
                [[0, 0], [0, 1], [1, 1], [1, 0]], dtype=np.uint8
            )
            self.bits_per_symbol = 2
        elif self.name == "16QAM":
            levels = np.array([-3, -1, 1, 3])
            gray = np.array([[0, 0], [0, 1], [1, 1], [1, 0]], dtype=np.uint8)
            symbols = []
            labels = []
            for i, re in enumerate(levels):
                for q, im in enumerate(levels):
                    symbols.append(re + 1j * im)
                    labels.append(np.concatenate([gray[i], gray[q]]))
            self.constellation = np.array(symbols, dtype=complex) / np.sqrt(10)
            self.bit_labels = np.array(labels, dtype=np.uint8)
            self.bits_per_symbol = 4
        else:
            raise ValueError(f"Unsupported modulation: {name}")

        self._label_to_index = {
            tuple(label.tolist()): idx for idx, label in enumerate(self.bit_labels)
        }

    def modulate(self, bits: np.ndarray) -> np.ndarray:
        bits = np.asarray(bits, dtype=np.uint8)
        if bits.size % self.bits_per_symbol != 0:
            raise ValueError("Bit array length must be divisible by bits_per_symbol")
        grouped = bits.reshape(-1, self.bits_per_symbol)
        indexes = [self._label_to_index[tuple(row.tolist())] for row in grouped]
        return self.constellation[np.array(indexes)]

    def demodulate(self, symbols: np.ndarray) -> np.ndarray:
        symbols = np.asarray(symbols, dtype=complex).reshape(-1)
        distances = np.abs(symbols[:, None] - self.constellation[None, :]) ** 2
        nearest = np.argmin(distances, axis=1)
        return self.bit_labels[nearest].reshape(-1)

