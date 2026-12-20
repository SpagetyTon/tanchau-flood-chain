# data/mrc_derived — files derived from Mekong River Commission (MRC) data

| File | Content |
|---|---|
| `forecast_test.json` | Observed daily-mean Tan Chau stage for 2023-01-01 .. 2024-12-31 and the project's model forecasts (M1–M4) and day-of-year climatology band for the same days |
| `calib.json` | Calibration derived from MRC gauge series: exceedance curve of the Tan Chau stage 1984–2021, water-surface gradients (Tan Chau – Chau Doc – My Thuan – Can Tho, 2000–2026), annual maximum stages 1979–2025, discharge classes at Kratie |

**Acknowledgement.** Base Data/Data provided by Mekong River Commission and reproduced with permission.

**Source and licence.** Water-level data (manual) from MRC stations VN_019803 Tan Chau, VN_039801 Chau Doc, VN_039803 Can Tho and
VN_019804 My Thuan, obtained under the MRC Non-commercial Data Use Licence (order mrc20260822084617, 22 August 2026). The raw gauge
series are **not** included here; they can be requested from MRC (mrcdata@mrcmekong.org, https://portal.mrcmekong.org). The files above are
products derived from those data and are to be used for non-commercial purposes only.

**Permission.** MRC (Technical Support Division, Secretariat) confirmed in writing, by e-mail, that these two derived files may be published in this repository on the basis described above (non-commercial use, MRC acknowledged as above, raw data not redistributed).

**Other files derived from MRC data.** `data/processed/` and `data/targets/` (features and targets built from the Tan Chau gauge series) are **not** in the repository (excluded by `.gitignore`). The repository does contain the model description files in `models/` (feature lists, Blend weights, thresholds, training logs; the `.pkl` model files are excluded) and `results/feature_ablation.csv` (feature-group ablation, Table S9). The same terms apply to them.
