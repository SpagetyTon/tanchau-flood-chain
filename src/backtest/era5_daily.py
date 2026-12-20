import pandas as pd,glob,zipfile,io,numpy as np,json
E=[]
for z in sorted(glob.glob('dl/era5ts/pt_*.zip')):
  zz=zipfile.ZipFile(z); parts=[pd.read_csv(io.BytesIO(zz.read(n)),parse_dates=['valid_time'],usecols=lambda c:c!='latitude' and c!='longitude').set_index('valid_time') for n in zz.namelist()]
  x=pd.concat(parts,axis=1); E.append(x[['d2m','u10','v10']].resample('D').mean())
ER=sum(E)/len(E); ER.to_csv('dl/era5_daily_pts.csv')
b=pd.read_csv('repo/data/raw/earth_engine/dataset_raw_2015_2024.csv.gz',parse_dates=['ngay']).set_index('ngay')
j=ER.index.intersection(b.index); print(len(E),len(j))
cal={}
for a,c in [('d2m','diem_suong'),('u10','gio_u'),('v10','gio_v')]:
  x,y=ER.loc[j,a],b.loc[j,c]; k,m=np.polyfit(x,y,1); yh=k*x+m
  print(c,'r=%.4f raw_mae=%.3f  cal: slope=%.3f int=%.3f mae=%.3f'%(x.corr(y),(x-y).abs().mean(),k,m,(yh-y).abs().mean())); cal[c]=(k,m)
json.dump(cal,open('era5_cal.json','w'))
