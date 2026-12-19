from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


class GraphenePlotter:
    """Headless figure helper for QFM curves and MD temperature gradients."""

    def __init__(self, dpi: int = 200) -> None:
        self.dpi = int(dpi)

    def plot_qfm_comparison(
        self,
        crack_lengths_nm: np.ndarray,
        qfm_curve: np.ndarray,
        md_lengths_nm: np.ndarray,
        md_strengths: np.ndarray,
        output_path: str | Path,
        label_qfm: str = "QFM theory",
        label_md: str = "MD reference",
    ) -> Path:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        fig, ax = plt.subplots(figsize=(6.0, 4.2))
        ax.plot(crack_lengths_nm, qfm_curve, color="darkblue", linewidth=2.0, label=label_qfm)
        ax.scatter(md_lengths_nm, md_strengths, color="darkred", s=40, zorder=3, label=label_md)
        ax.set_xlabel("Crack length L (nm)")
        ax.set_ylabel("Fracture strength")
        ax.legend(frameon=True)
        fig.tight_layout()
        fig.savefig(out, dpi=self.dpi)
        plt.close(fig)
        return out
