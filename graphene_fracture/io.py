from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import scipy.io


@dataclass(frozen=True)
class TemperatureProfile:
    timestep: int
    coord: np.ndarray
    atom_count: np.ndarray
    temperature_k: np.ndarray


class GrapheneDataLoader:
    """Load MATLAB stress-strain archives and LAMMPS chunk-averaged temperature profiles."""

    @staticmethod
    def load_mat_curves(mat_path: str | Path) -> dict[str, np.ndarray]:
        path = Path(mat_path)
        if not path.is_file():
            raise ValueError(f"MAT file not found: {path}")
        raw = scipy.io.loadmat(str(path))
        curves: dict[str, np.ndarray] = {}
        for key, val in raw.items():
            if not key.startswith("__") and isinstance(val, np.ndarray):
                curves[key] = np.asarray(val, dtype=np.float64)
        return curves

    @staticmethod
    def load_lammps_temperature_profiles(file_path: str | Path) -> list[TemperatureProfile]:
        path = Path(file_path)
        if not path.is_file():
            raise ValueError(f"Temperature profile file not found: {path}")
        lines = [ln.strip() for ln in path.read_text(encoding="utf-8", errors="replace").splitlines() if ln.strip() and not ln.strip().startswith("#")]
        profiles: list[TemperatureProfile] = []
        idx = 0
        while idx < len(lines):
            header = lines[idx].split()
            if len(header) < 2:
                idx += 1
                continue
            timestep = int(float(header[0]))
            n_chunks = int(float(header[1]))
            block = lines[idx + 1 : idx + 1 + n_chunks]
            if len(block) < n_chunks:
                break
            rows = np.array([[float(tok) for tok in row.split()[:4]] for row in block], dtype=np.float64)
            profiles.append(
                TemperatureProfile(
                    timestep=timestep,
                    coord=rows[:, 1],
                    atom_count=rows[:, 2],
                    temperature_k=rows[:, 3],
                )
            )
            idx += 1 + n_chunks
        if not profiles:
            raise ValueError(f"No temperature profile chunks parsed from {path}")
        return profiles
