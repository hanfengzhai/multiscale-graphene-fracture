from __future__ import annotations

import argparse
import json
from pathlib import Path

from graphene_fracture.io import GrapheneDataLoader
from graphene_fracture.qfm import QuantizedFractureModel


class GrapheneFractureRunner:
    """Command-line analysis tool for QFM curves and thermal-gradient MD outputs."""

    @staticmethod
    def build_parser() -> argparse.ArgumentParser:
        parser = argparse.ArgumentParser(description="Analyze graphene fracture and temperature profiles.")
        parser.add_argument("--k-ic", type=float, default=300.0, help="Fracture toughness constant")
        parser.add_argument("--temp-file", type=Path, default=None, help="LAMMPS fix ave/chunk temperature file")
        parser.add_argument("--mat-file", type=Path, default=None, help="Optional .mat curve archive")
        parser.add_argument("--plot-out", type=Path, default=None, help="Optional PNG output path for QFM curve")
        return parser

    def execute(self, args: argparse.Namespace) -> dict:
        qfm = QuantizedFractureModel()
        lengths, curve = qfm.evaluate_grid(args.k_ic)
        summary: dict[str, object] = {
            "tip_radius_nm": qfm.tip_radius_nm,
            "fracture_quantum_nm": qfm.fracture_quantum_nm,
            "sigma_f_at_0nm": float(curve[0]),
            "sigma_f_at_5nm": float(curve[-1]),
        }
        if args.temp_file is not None:
            profiles = GrapheneDataLoader.load_lammps_temperature_profiles(args.temp_file, allow_empty=True)
            summary["n_snapshots"] = len(profiles)
            if profiles:
                last = profiles[-1]
                summary["final_timestep"] = last.timestep
                summary["temp_min_k"] = float(last.temperature_k.min())
                summary["temp_max_k"] = float(last.temperature_k.max())
        if args.mat_file is not None:
            curves = GrapheneDataLoader.load_mat_curves(args.mat_file)
            summary["mat_keys"] = sorted(curves.keys())[:10]
        if args.plot_out is not None:
            from graphene_fracture.plotting import GraphenePlotter

            GraphenePlotter().plot_qfm_comparison(lengths, curve, args.plot_out)
            summary["plot_path"] = str(args.plot_out)
        return summary


if __name__ == "__main__":
    runner = GrapheneFractureRunner()
    parsed = runner.build_parser().parse_args()
    print(json.dumps(runner.execute(parsed), indent=2))
