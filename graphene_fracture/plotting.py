from __future__ import annotations

from pathlib import Path

import numpy as np
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure


class GraphenePlotter:
    """Thread-safe headless figure builder without mutating global Matplotlib backends."""

    def __init__(self, dpi: int = 200) -> None:
        self.dpi = int(dpi)

    def plot_qfm_comparison(
        self,
        crack_lengths_nm: np.ndarray,
        qfm_curve: np.ndarray,
        output_path: str | Path,
        md_lengths_nm: np.ndarray | None = None,
        md_strengths: np.ndarray | None = None,
        label_qfm: str = "QFM theory",
        label_md: str = "MD reference",
    ) -> Path:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        fig = Figure(figsize=(6.0, 4.2), dpi=self.dpi)
        FigureCanvasAgg(fig)
        ax = fig.add_subplot(111)
        ax.plot(crack_lengths_nm, qfm_curve, color="darkblue", linewidth=2.0, label=label_qfm)
        if md_lengths_nm is not None and md_strengths is not None:
            ax.scatter(md_lengths_nm, md_strengths, color="darkred", s=40, zorder=3, label=label_md)
        ax.set_xlabel("Crack length L (nm)")
        ax.set_ylabel("Fracture strength")
        ax.legend(frameon=True)
        fig.tight_layout()
        fig.savefig(out, dpi=self.dpi)
        return out
