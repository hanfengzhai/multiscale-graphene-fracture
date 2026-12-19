# Multiscale Mechanics of Thermal Gradient-Coupled Graphene Fracture

Source code and data for molecular dynamics simulations of thermal-gradient effects on crack propagation in graphene ([arXiv:2212.07897](https://arxiv.org/abs/2212.07897)).

![Graphene fracture overview](doc/graphene_web.png)

## Modern Python Analysis Package

The repository now provides a clean, installable Python package (`graphene_fracture/`) alongside the original LAMMPS decks and MATLAB post-processing scripts in `simulations/` and `postproc/`.

Key improvements:

1. Exact Python implementation of the quantized fracture mechanics (QFM) strength relation σ<sub>f</sub>(L) = K<sub>IC</sub> √[(1 + ρ / (2L<sub>0</sub>)) / (π (L + L<sub>0</sub> / 2))] with least-squares K<sub>IC</sub> fitting.
2. Corrected R² calculation (`1 - SSE / SST`) using observed MD variance in the denominator, fixing the denominator bug in the legacy `postproc/compute_R2.m` script.
3. Parsers for the repository `.mat` stress-strain archives and LAMMPS chunk-averaged temperature profiles (`simulations/opt-tersoff/output/c*_temp.out`).
4. Headless Matplotlib plotting without blocking GUI windows.

### Installation

```bash
pip install -e .
```

### Quick Start

```bash
python -m graphene_fracture.cli --k-ic 300 --temp-file simulations/opt-tersoff/output/c10_temp.out --mat-file postproc/additional_data/project_plot.mat
```

### Run Tests

```bash
pytest -v
```

## Citation

```bibtex
@misc{zhai2022multiscale,
  title         = {Multiscale mechanics of thermal gradient coupled graphene fracture: A molecular dynamics study},
  author        = {Hanfeng Zhai and Jingjie Yeo},
  year          = {2022},
  eprint        = {2212.07897},
  archivePrefix = {arXiv},
  primaryClass  = {cond-mat.mtrl-sci}
}
```
