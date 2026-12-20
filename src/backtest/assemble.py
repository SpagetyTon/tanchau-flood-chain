import pandas as pd,numpy as np,glob,zipfile,io,xarray as xr,os,sys
R='repo/'
# H
r=pd.read_csv(R+'data/raw/mrc_portal/TanChau_water_level_manual.csv',comment='#')
r['t']=pd.to_datetime(r['Timestamp (UTC+07:00)'].str[:16]); s=r.set_index('t')['Value'].astype(float)
H=s.shift(-7,freq='h').resample('D').mean().rename('H_TanChau')
# GLDAS
G=pd.read_csv('dl/gldas_daily_new.csv',parse_dates=['date']).set_index('date').sort_index()
G=G[~G.index.duplicated()]
# IMERG
I=pd.read_csv('dl/imerg_daily_regions.csv',parse_dates=['date'])
fin=I[I.late==0].set_index('date'); lat=I[I.late==1].set_index('date')
IM=fin[['corr20k_b25','kratie','pakse']].copy()
j=fin.index.intersection(lat.index); ratio=fin.loc[j,['corr20k_b25','kratie','pakse']].sum()/lat.loc[j,['corr20k_b25','kratie','pakse']].sum()
add=lat.loc[lat.index.difference(fin.index),['corr20k_b25','kratie','pakse']]*ratio
IM=pd.concat([IM,add]).sort_index(); IM.columns=['mua_tanchau','mua_kratie','mua_pakse']
IM['imerg_late']=IM.index.isin(add.index).astype(int)
# GloFAS
mp=pd.read_csv(R+'data/intermediate/glofas/glofas_station_mapping.csv')
fs=sorted(f for f in glob.glob('dl/glofas/glofasQ_*.nc') if 'chk' not in f); Q=[]
for f in fs:
  d=xr.open_dataset(f)
  cols={f'Q_{row.station}':d['avg_dis'].sel(latitude=row.glofas_grid_lat,longitude=row.glofas_grid_lon,method='nearest').to_series() for row in mp.itertuples()}
  Q.append(pd.DataFrame(cols))
Q=pd.concat(Q).sort_index(); Q=Q[~Q.index.duplicated()]
SHIFT=int(os.environ.get('GLOFAS_SHIFT','-1'))
Q.index=pd.to_datetime(Q.index).normalize()+pd.Timedelta(days=SHIFT)
if os.environ.get('GLOFAS_CAL','1')=='1':
  import json; gc=json.load(open('glofas_cal.json'))
  for st,(k,m0) in gc.items(): Q[f'Q_{st}']=k*Q[f'Q_{st}']+m0
  print('GloFAS calibrated to training series')
# ERA5 points (47-point mean, linearly calibrated on 2015-2024 GEE series)
import json
ER=pd.read_csv('dl/era5_daily_pts.csv',parse_dates=['valid_time']).set_index('valid_time')
cal=json.load(open('era5_cal.json'))
ER=pd.DataFrame({c:cal[c][0]*ER[a]+cal[c][1] for a,c in [('d2m','diem_suong'),('u10','gio_u'),('v10','gio_v')]})
# IMERG Tan Chau corridor: scale to GEE series on the Jul-Dec 2024 overlap
eb=pd.read_csv(R+'data/raw/earth_engine/dataset_raw_2015_2024.csv.gz',parse_dates=['ngay']).set_index('ngay')
jj=IM.index.intersection(eb.index)
imerg_scale={c:float(eb.loc[jj,c].sum()/IM.loc[jj,c].sum()) for c in ['mua_tanchau','mua_kratie','mua_pakse']}
print('imerg scale',imerg_scale)
for c,v in imerg_scale.items(): IM[c]=IM[c]*v
X=pd.concat([G,Q,H,IM,ER],axis=1)
X.index.name='date'
X.to_csv('dl/assembled_cal.csv'); print(X.shape)
