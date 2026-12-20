import glob,os,pickle,numpy as np,pandas as pd,netCDF4 as n
R=pickle.load(open('region_weights.pkl','rb'))['imerg']
rows=[]
for f in sorted(glob.glob('dl/imerg/*.nc4')):
  b=os.path.basename(f); late=b.startswith('L'); d=b[1:9] if late else b[:8]
  with n.Dataset(f) as ds: p=np.ma.filled(ds['precipitation'][0],np.nan).T  # (lat,lon)
  r={'date':pd.Timestamp(d),'late':int(late)}
  for k,W in R.items():
    v=np.isfinite(p)&(W>0); r[k]=float((p[v]*W[v]).sum()/W[v].sum())
  rows.append(r)
pd.DataFrame(rows).to_csv('dl/imerg_daily_regions.csv',index=False); print(len(rows))
