import pandas as pd,re
man=open('repo/data/support/manifest/subset_GLDAS_NOAH025_3H_2.1_20260904_154257_.txt').read().split()
t=[u for u in man if 'HTTP_services' in u][0]
periods=[('2000-01-01','2001-12-31'),('2010-10-01','2011-12-31'),('2024-07-01','2025-12-31')]
out=[]
for a,b in periods:
  for d in pd.date_range(a,b):
    for h in range(0,24,3):
      ds=d.strftime('%Y%m%d'); doy=d.strftime('%j'); y=d.strftime('%Y'); hh=f'{h:02d}00'
      u=t.replace('%2F2015%2F001%2F',f'%2F{y}%2F{doy}%2F').replace('A20150101.0000',f'A{ds}.{hh}')
      out.append(f'{u}\t{ds}.{hh}')
open('gldas_urls.tsv','w').write('\n'.join(out)+'\n'); print(len(out)); print(out[0][:400])
