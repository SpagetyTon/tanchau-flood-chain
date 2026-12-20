# Hindcast / out-of-sample check (2000, 2001, 2011, 2025)

Saved models (`models/`, trained 2015–2021) run unchanged on four flood seasons outside the training data.
Scripts: `src/backtest/` (run from a working folder containing `repo/`=this repository, `hybas/` (HydroBASINS lev07), `.secrets/` (cdsapirc, netrc)).

Inputs rebuilt from public sources:
* GLDAS Noah 2.1 3-hourly via Earthdata Cloud OPeNDAP → identical to `data/intermediate/gldas` on the 2024 overlap (max diff 1e-13).
* IMERG V07 Final daily (Late run for Oct–Dec 2025, scaled to Final on Jul–Sep 2025); Tan Chau corridor = HydroBASINS lev07 upstream cells with UP_AREA ≥ 20,000 km², buffered 25 km (r = 0.992 vs the Earth Engine series, Jul–Dec 2024); Kratie/Pakse identical.
* ERA5-Land (dew point, u, v): mean of 47 points (0.5° lattice) in the corridor from `reanalysis-era5-land-timeseries`, linear calibration on 2015–2024 (r ≥ 0.998) – `era5_cal.json`.
* GloFAS v4 consolidated (`avg_dis`). The current product is 17–40 % higher than the series used in training (r 0.87–0.98, Jul–Dec 2020 and 2024). Main results use a per-station linear mapping (`glofas_cal.json`, *Qcal*); *Qraw* = unmapped, sensitivity.
* Tan Chau stage: MRC series (licence), daily mean 07:00–07:00.

Files: `bt_metrics_*` (RMSE, persistence, NSE, peaks, Jul–Dec), `bt_alarms_*` (POD/FAR/CSI per alert level), `bt_by_algorithm.csv`, `chain2025_sar.csv` (map at forecast level vs Sentinel-1, 3/9/15 Oct 2025), `chain2025_peak.csv` (exposure on the peak day by lead).
The daily forecast files `predictions_Qcal.csv` and `predictions_Qraw.csv` contain observed MRC water levels and are therefore not included in the public repository (MRC non-commercial licence); they are rebuilt by `src/backtest/backtest.py` from the MRC series.
