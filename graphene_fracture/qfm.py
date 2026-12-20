from __future__ import annotations

import math

import numpy as np


class QuantizedFractureModel:
    """Quantized fracture mechanics (QFM) strength model for cracked graphene."""

    BOND_LENGTH_NM = 0.142

    def __init__(self, bond_length_nm: float = BOND_LENGTH_NM) -> None:
        if bond_length_nm <= 0.0:
            raise ValueError("bond_length_nm must be positive")
        self.bond_length_nm = float(bond_length_nm)
        self.tip_radius_nm = self.bond_length_nm * (1.0 + math.sqrt(3.0) / 2.0)
        self.fracture_quantum_nm = self.bond_length_nm * math.sqrt(3.0)

    def geometry_factor(self, crack_length_nm: np.ndarray | float) -> np.ndarray:
        lengths = np.asarray(crack_length_nm, dtype=np.float64)
        if np.any(lengths < 0.0):
            raise ValueError("crack_length_nm must be non-negative")
        numer = 1.0 + self.tip_radius_nm / (2.0 * self.fracture_quantum_nm)
        denom = np.pi * (lengths + 0.5 * self.fracture_quantum_nm)
        return np.sqrt(numer / denom)

    def predict_strength(
        self, crack_length_nm: np.ndarray | float, fracture_toughness: float
    ) -> np.ndarray:
        if fracture_toughness <= 0.0:
            raise ValueError("fracture_toughness must be positive")
        return float(fracture_toughness) * self.geometry_factor(crack_length_nm)

    def evaluate_grid(
        self,
        fracture_toughness: float,
        l_min: float = 0.0,
        l_max: float = 5.0,
        step: float = 0.01,
    ) -> tuple[np.ndarray, np.ndarray]:
        if step <= 0.0 or l_max < l_min:
            raise ValueError("step must be positive and l_max >= l_min")
        n_pts = int(round((l_max - l_min) / step)) + 1
        lengths = np.linspace(l_min, l_max, n_pts, dtype=np.float64)
        return lengths, self.predict_strength(lengths, fracture_toughness)

    def fit_fracture_toughness(
        self, crack_length_nm: np.ndarray, measured_strength: np.ndarray
    ) -> float:
        g_vec = self.geometry_factor(crack_length_nm).ravel()
        y_vec = np.asarray(measured_strength, dtype=np.float64).ravel()
        if g_vec.shape != y_vec.shape or g_vec.size == 0:
            raise ValueError("crack_length_nm and measured_strength must share non-empty length")
        denom = float(np.dot(g_vec, g_vec))
        if denom <= 0.0:
            raise ValueError("Degenerate geometry factor vector")
        return float(np.dot(g_vec, y_vec) / denom)


def qfm_theory(fracture_toughness: float) -> np.ndarray:
    """Backward-compatible helper matching postproc/QFM_theory.m (L = 0:0.01:5 nm)."""
    _, strength = QuantizedFractureModel().evaluate_grid(fracture_toughness)
    return strength
