from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pytest

from graphene_fracture.io import GrapheneDataLoader
from graphene_fracture.metrics import FractureMetrics
from graphene_fracture.plotting import GraphenePlotter
from graphene_fracture.qfm import QuantizedFractureModel, qfm_theory


def test_qfm_constants_grid_and_exact_fit_recovery() -> None:
    model = QuantizedFractureModel()
    assert model.tip_radius_nm == pytest.approx(0.142 * (1.0 + math.sqrt(3.0) / 2.0))
    assert model.fracture_quantum_nm == pytest.approx(0.142 * math.sqrt(3.0))

    grid_curve = qfm_theory(280.0)
    assert grid_curve.shape == (501,)

    lengths = np.array([0.85, 1.59, 2.08, 2.82, 4.05])
    strengths = model.predict_strength(lengths, fracture_toughness=280.0)
    k_fit = model.fit_fracture_toughness(lengths, strengths)
    assert k_fit == pytest.approx(280.0, rel=1e-12)
    assert FractureMetrics.r2_score(strengths, model.predict_strength(lengths, k_fit)) == pytest.approx(1.0)


def test_r2_uses_observed_variance_not_predicted_variance() -> None:
    observed = np.array([10.0, 11.0, 12.0, 13.0, 14.0])
    bad_pred = np.array([30.0, 30.0, 30.0, 30.0, 30.0])
    assert FractureMetrics.r2_score(observed, bad_pred) < 0.0
    assert FractureMetrics.rmse(observed, observed) == pytest.approx(0.0)
    assert FractureMetrics.mae(observed, observed) == pytest.approx(0.0)


def test_loads_all_repo_mat_and_lammps_temperature_files(tmp_path: Path) -> None:
    mat_dir = Path("postproc/additional_data")
    if mat_dir.is_dir():
        for mf in sorted(mat_dir.glob("*.mat")):
            curves = GrapheneDataLoader.load_mat_curves(mf)
            assert len(curves) >= 1

    out_dir = Path("simulations/opt-tersoff/output")
    if out_dir.is_dir():
        non_empty = 0
        for of in sorted(out_dir.glob("*.out")):
            profiles = GrapheneDataLoader.load_lammps_temperature_profiles(of, allow_empty=True)
            if profiles:
                non_empty += 1
        assert non_empty >= 15

    model = QuantizedFractureModel()
    lengths, qfm_vals = model.evaluate_grid(300.0, step=0.05)
    out_png = GraphenePlotter().plot_qfm_comparison(lengths, qfm_vals, tmp_path / "qfm.png")
    assert out_png.is_file() and out_png.stat().st_size > 1000
