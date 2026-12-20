import sys,numpy as np,pandas as pd
sys.path.insert(0,'repo/src')
from analysis.flood_model import FloodModel
from analysis.sar_validation import Sentinel1Validation as SV
m=FloodModel('repo/data/derived/grids_public.npz','repo/data/mrc_derived/calib.json')
v=SV(m,'repo/data/derived/sentinel1_water_masks.npz')
P=pd.read_csv('dl/backtest_predictions.csv',parse_dates=['date']).set_index('date')
H=P['H_hientai']
rows=[]
for sd in ['2025-10-03','2025-10-09','2025-10-15']:
  sar=v.masks[sd]&v.domain; t=pd.Timestamp(sd); obsL=H[t]
  for h in [0,1,2,3,5,7,14]:
    L=obsL if h==0 else P.loc[t-pd.Timedelta(days=h),f'f{h}']
    _,dm=m.flood(L); pm=(dm>0)&v.domain
    iou,f1,pr,rc=v._metrics(pm,sar); s=m.stats(L)
    rows.append(dict(scene=sd,lead_days=h,level_m=round(float(L),3),IoU=round(iou,3),F1=round(f1,3),map_km2=round(pm.sum()*m.grid.cell_km2,1),SAR_km2=round(sar.sum()*m.grid.cell_km2,1),people=round(s['people'])))
A=pd.DataFrame(rows); A.to_csv('dl/chain2025_sar.csv',index=False); print(A.to_string(index=False))
# peak exposure by lead: forecast of the peak day 2025-10-11
pk=H['2025-07-01':'2025-12-31'].idxmax(); obs=m.stats(H[pk])['people']; R=[]
for h in [0,1,2,3,5,7,14]:
  L=H[pk] if h==0 else P.loc[pk-pd.Timedelta(days=h),f'f{h}']
  R.append(dict(peak_day=pk.date(),lead_days=h,level_m=round(float(L),3),people=round(m.stats(L)['people']),err_pct=round(100*(m.stats(L)['people']/obs-1),1)))
R=pd.DataFrame(R); R.to_csv('dl/chain2025_peak.csv',index=False); print(R.to_string(index=False))
