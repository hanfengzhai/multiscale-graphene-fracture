from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pytest

from graphene_fracture.io import GrapheneDataLoader
from graphene_fracture.metrics import FractureMetrics
from graphene_fracture.plotting import GraphenePlotter
from graphene_fracture.qfm import QuantizedFractureModel


def test_qfm_constants_and_exact_fit_recovery() -> None:
    model = QuantizedFractureModel()
    assert model.tip_radius_nm == pytest.approx(0.142 * (1.0 + math.sqrt(3.0) / 2.0))
    assert model.fracture_quantum_nm == pytest.approx(0.142 * math.sqrt(3.0))

    lengths = np.array([0.85, 1.59, 2.08, 2.82, 4.05])
    strengths = model.predict_strength(lengths, fracture_toughness=280.0)
    k_fit = model.fit_fracture_toughness(lengths, strengths)
    assert k_fit == pytest.approx(280.0, rel=1e-12)
    assert FractureMetrics.r2_score(strengths, model.predict_strength(lengths, k_fit)) == pytest.approx(1.0)


def test_r2_uses_observed_variance_not_predicted_variance() -> None:
    observed = np.array([10.0, 11.0, 12.0, 13.0, 14.0])
    bad_pred = np.array([30.0, 30.0, 30.0, 30.0, 30.0])
    # Genuine R^2 = 1 - SSE / SST must be strictly negative for a shifted constant prediction
    assert FractureMetrics.r2_score(observed, bad_pred) < 0.0
    assert FractureMetrics.rmse(observed, observed) == pytest.approx(0.0)
    assert FractureMetrics.mae(observed, observed) == pytest.approx(0.0)


def test_loads_repo_mat_and_lammps_temperature_profiles(tmp_path: Path) -> None:
    mat_path = Path("postproc/additional_data/project_plot.mat")
    if mat_path.is_file():
        curves = GrapheneDataLoader.load_mat_curves(mat_path)
        assert "crack10" in curves
        assert curves["crack10"].shape == (501, 3)

    temp_path = Path("simulations/opt-tersoff/output/c10_temp.out")
    if temp_path.is_file():
        profiles = GrapheneDataLoader.load_lammps_temperature_profiles(temp_path)
        assert len(profiles) >= 1
        assert profiles[0].temperature_k.size == 51

    model = QuantizedFractureModel()
    lengths = np.linspace(0.0, 5.0, 101)
    qfm_vals = model.predict_strength(lengths, 300.0)
    out_png = GraphenePlotter().plot_qfm_comparison(
        lengths, qfm_vals, lengths[::20], qfm_vals[::20], tmp_path / "qfm.png"
    )
    assert out_png.is_file() and out_png.stat().st_size > 1000
