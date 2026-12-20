import cdsapi,os,time,pickle,sys
from concurrent.futures import ThreadPoolExecutor
cfg=dict(l.split(': ',1) for l in open('.secrets/cdsapirc').read().splitlines() if ': ' in l)
pts=pickle.load(open('/home/claude/hc/era5_pts.pkl','rb'))
def get(p):
  o=f'dl/era5ts/pt_{p[0]}_{p[1]}.zip'
  c=cdsapi.Client(url='https://cds.climate.copernicus.eu/api',key=cfg['key'].strip(),quiet=True,progress=False)
  for t in range(10):
    if os.path.exists(o): return
    try:
      c.retrieve('reanalysis-era5-land-timeseries',{'variable':['2m_dewpoint_temperature','10m_u_component_of_wind','10m_v_component_of_wind'],
        'location':{'longitude':p[0],'latitude':p[1]},'date':['1999-12-01/2025-12-31'],'data_format':'csv'},o+'.part')
      os.rename(o+'.part',o); print('OK',p,flush=True)
    except Exception as e: print('ERR',p,str(e)[:200].replace('\n',' '),flush=True); time.sleep(30)
for p in pts: get(p)
print('DONE',flush=True)
