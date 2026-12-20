import sys,glob,os,numpy as np,pandas as pd
sys.path.insert(0,'repo/src/data_collection/gldas')
import run_gldas_to_daily as g
from netCDF4 import Dataset
files=sorted(glob.glob('dl/gldas/*.nc4'))
days={}
for f in files: days.setdefault(os.path.basename(f)[:8],[]).append(f)
out='dl/gldas_daily_new.csv'
done=set(pd.read_csv(out,dtype=str)['date'].str.replace('-','')) if os.path.exists(out) else set()
W=None;rows=[]
for d,fs in sorted(days.items()):
  if len(fs)!=8 or d in done: continue
  sv={v:[] for v in g.VARS}
  for f in sorted(fs):
    with Dataset(f) as ds:
      ln,lo,lat,lon=g.detect_lat_lon(ds)
      if W is None: W=g.build_weights(lat,lon)
      for v in g.VARS: sv[v].append(g.weighted_spatial_mean(g.read_2d_variable(ds,v,ln,lo,len(lat),len(lon)),W))
  r={'date':f'{d[:4]}-{d[4:6]}-{d[6:]}'};r.update(g.aggregate_day(sv));rows.append(r)
if rows:
  pd.DataFrame(rows).to_csv(out,mode='a',header=not os.path.exists(out),index=False)
print('new',len(rows),'total',len(done)+len(rows))
