# src/analysis — recomputation of the paper's results (E1–E7)

Run `python -m analysis.reproduce_all` from `src/` (add `--full` for E6 and the Monte Carlo checks, a few minutes).
It recomputes the tables below and compares **every value** with the paper; see "Status" for what matches.

| Module | Experiments |
|---|---|
| `flood_model.py` | Flood map from satellite-calibrated trigger levels, exposure per cell and commune (Table `explev`, E5) |
| `forecast_skill.py` | E1 (RMSE, MAE, bias, NSE, block bootstrap, Diebold–Mariano, alert detection), E2 (M2, M3b, M4), E6 (forecast error → exposure) |
| `sensitivity.py` | E4 (threshold, satellite-frequency, stage, population and DEM uncertainty) and the layer ablation of E7 |
| `population_sources.py` | E5 comparison WorldPop vs GHS-POP R2023A |
| `sar_validation.py` | E3: Sentinel-1 scenes from Microsoft Planetary Computer → water masks (Otsu) → comparison with the map |
| `reproduce_table.py`, `reproduce_all.py` | Checks against the paper |

Notebooks: `notebooks/01_flood_map_and_exposure`, `02_forecast_skill`, `03_sensitivity_and_ablation`, `04_sentinel1_validation`, `05_feature_group_ablation`.

## Status (371 values compared in the default run, 424 with `--full`)

* 286 identical to the paper; 85 close; 0 differ (the full run, `--full`, compares 424 values: 334 identical, 90 close, 0 differ). The total at 4.70 m is 609,880.5 people, exactly at a rounding boundary: the paper and Python's round-half-even give 609,880.)
* Close: 24 bootstrap confidence limits (within 1 percentage point, random-stream dependent), RF CSI of M4 at 15 days
  (0.593 vs 0.596), six GHS-POP totals (within 0.02 %), and the E3 values (below).
* **E3** was rebuilt from the open Sentinel-1 archive, not from the authors' original masks. IoU agrees within 0.01
  (0.501–0.591 vs 0.498–0.589), the comparison domain is 2,147 km² (paper 2,126), the SAR extent differs by up to
  27 km², commune rank correlations by up to 0.07. The paper states (Table S9) that moving the Otsu threshold by ±2 dB changes the map's IoU by at most 0.04 for five scenes and by up to 0.08 for 20 Oct 2023, and that the map stays above the DEM-only baseline at every shift (smallest gap 0.01); `Sentinel1Validation.threshold_sensitivity(scene_dir)` recomputes it.
* **E7, "DEM only, flat surface" at 4.70 m** (1,058,948 people, Spearman 0.834) used to differ from the paper
  (1,027,917 and 0.827). The cause was a tie: 9,786 cells have a DEM value of exactly 4.7 m, and the original computation compared the
  float32 DEM with a double-precision water level, so these cells count as flooded, while the first recomputation compared in float32 and
  did not. `FloodModel.flood` now keeps the flat surface in float64, and all eight E7 rows match the paper.
* **E7 feature-group ablation** (Table S8): `feature_ablation.py`, notebook `05_feature_group_ablation`. It refits M1 with the
  hyper-parameters stored in `models/M1_mucnuoc/*/training_log.json` and needs `data/processed/` (derived from MRC data) and
  scikit-learn, lightgbm, catboost (about 6 min). 14 of the 15 Blend RMSEs equal the paper at four decimals; the fifteenth,
  full model at 7 d, is 0.15694 (paper 0.157). The "soil moisture / GLDAS runoff" group is 22 columns: `SoilMoi*`, `dSoilMoi*`,
  `RootMoist_inst`, `CanopInt_inst`, `Qs_acc*`, `Qsb_acc*`. Results are stored in `results/feature_ablation.csv`.

Inputs: `data/derived/` (open data), `data/mrc_derived/` (derived from MRC data; read its README).
