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
    """Load MATLAB numeric archives (v5/v7/v7.3) and LAMMPS chunk temperature profiles."""

    @staticmethod
    def load_mat_curves(mat_path: str | Path) -> dict[str, np.ndarray]:
        path = Path(mat_path)
        if not path.is_file():
            raise ValueError(f"MAT file not found: {path}")
        curves: dict[str, np.ndarray] = {}
        try:
            raw = scipy.io.loadmat(str(path), squeeze_me=True)
            for key, val in raw.items():
                if key.startswith("__"):
                    continue
                arr = np.asarray(val)
                if np.issubdtype(arr.dtype, np.number):
                    curves[key] = arr.astype(np.float64, copy=False)
            return curves
        except (NotImplementedError, ValueError, OSError):
            try:
                import h5py
            except ImportError as exc:
                raise ImportError("Install h5py to read MATLAB v7.3 HDF5 archives") from exc
            with h5py.File(str(path), "r") as handle:
                for key in handle.keys():
                    if key.startswith("#"):
                        continue
                    node = handle[key]
                    if hasattr(node, "dtype") and np.issubdtype(node.dtype, np.number):
                        data = node[()]
                        curves[key] = np.transpose(data, axes=tuple(range(data.ndim - 1, -1, -1))).astype(np.float64)
            return curves

    @staticmethod
    def load_lammps_temperature_profiles(
        file_path: str | Path,
        allow_empty: bool = True,
    ) -> list[TemperatureProfile]:
        path = Path(file_path)
        if not path.is_file():
            raise ValueError(f"Temperature profile file not found: {path}")

        coord_col = 1
        ncount_col = 2
        temp_col = -1
        data_lines: list[str] = []
        for raw_line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            stripped = raw_line.strip()
            if not stripped:
                continue
            if stripped.startswith("#"):
                tokens = stripped.lstrip("#").split()
                lower = [t.lower() for t in tokens]
                if "chunk" in lower and ("ncount" in lower or any("temp" in t for t in lower)):
                    if "coord1" in lower:
                        coord_col = lower.index("coord1")
                    if "ncount" in lower:
                        ncount_col = lower.index("ncount")
                    for idx_tok, tok in enumerate(lower):
                        if "temp" in tok:
                            temp_col = idx_tok
                continue
            data_lines.append(stripped)

        profiles: list[TemperatureProfile] = []
        idx = 0
        while idx < len(data_lines):
            header = data_lines[idx].split()
            if len(header) < 2:
                idx += 1
                continue
            timestep = int(float(header[0]))
            n_chunks = int(float(header[1]))
            block = data_lines[idx + 1 : idx + 1 + n_chunks]
            if len(block) < n_chunks:
                break
            rows = np.array([[float(tok) for tok in row.split()] for row in block], dtype=np.float64)
            profiles.append(
                TemperatureProfile(
                    timestep=timestep,
                    coord=rows[:, coord_col],
                    atom_count=rows[:, ncount_col],
                    temperature_k=rows[:, temp_col],
                )
            )
            idx += 1 + n_chunks

        if not profiles and not allow_empty:
            raise ValueError(f"No temperature profile chunks parsed from {path}")
        return profiles
