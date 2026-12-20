import xarray as xr,pandas as pd,numpy as np,json
mp=pd.read_csv('repo/data/intermediate/glofas/glofas_station_mapping.csv')
b=pd.read_csv('repo/data/intermediate/glofas/GloFAS_6stations_daily.csv',parse_dates=['date']).set_index('date')
cal={}
for r in mp.itertuples():
  xs=[]
  for f in ['dl/glofas/glofasQ_Y2020chk.nc','dl/glofas/glofasQ_Y2024_2010.nc']:
    d=xr.open_dataset(f); q=d['avg_dis'].sel(latitude=r.glofas_grid_lat,longitude=r.glofas_grid_lon,method='nearest').to_series(); q.index=pd.to_datetime(q.index).normalize(); xs.append(q)
  q=pd.concat(xs); j=q.index.intersection(b.index); y=b.loc[j,f'Q_{r.station}']; x=q[j]
  k,m=np.polyfit(x,y,1); res=y-(k*x+m)
  cal[r.station]=(k,m); print(r.station,len(j),'slope=%.3f int=%.0f r=%.4f mae_raw=%.0f mae_cal=%.0f'%(k,m,x.corr(y),(x-y).abs().mean(),res.abs().mean()))
json.dump(cal,open('glofas_cal.json','w'))
