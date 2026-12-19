from __future__ import annotations

import numpy as np


class FractureMetrics:
    """Standard goodness-of-fit metrics using observed variance in R^2."""

    @staticmethod
    def _validate_pair(observed: np.ndarray, predicted: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        y_true = np.asarray(observed, dtype=np.float64).ravel()
        y_pred = np.asarray(predicted, dtype=np.float64).ravel()
        if y_true.shape != y_pred.shape or y_true.size == 0:
            raise ValueError("observed and predicted must have identical non-empty shapes")
        return y_true, y_pred

    @classmethod
    def r2_score(cls, observed: np.ndarray, predicted: np.ndarray) -> float:
        y_true, y_pred = cls._validate_pair(observed, predicted)
        sse = float(np.sum((y_true - y_pred) ** 2))
        sst = float(np.sum((y_true - np.mean(y_true)) ** 2))
        if sst <= 1e-15:
            return 1.0 if sse <= 1e-15 else 0.0
        return 1.0 - sse / sst

    @classmethod
    def rmse(cls, observed: np.ndarray, predicted: np.ndarray) -> float:
        y_true, y_pred = cls._validate_pair(observed, predicted)
        return float(np.sqrt(np.mean((y_true - y_pred) ** 2)))

    @classmethod
    def mae(cls, observed: np.ndarray, predicted: np.ndarray) -> float:
        y_true, y_pred = cls._validate_pair(observed, predicted)
        return float(np.mean(np.abs(y_true - y_pred)))
