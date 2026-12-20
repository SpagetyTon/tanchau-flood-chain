# Submits the GloFAS requests one at a time (EWDS allows one queued job per dataset), saves results; resumable.
import json,os,time,sys
from ecmwf.datastores import Client
cfg=dict(l.split(': ',1) for l in open('.secrets/cdsapirc').read().splitlines() if ': ' in l)
c=Client(url='https://ewds.climate.copernicus.eu/api',key=cfg['key'].strip())
base={'system_version':['version_4_0'],'hydrological_model':['lisflood'],'product_type':['consolidated'],'timespan':['time_mean'],
 'variable':['average_river_discharge_in_the_last_24_hours'],'day':[f'{d:02d}' for d in range(1,32)],'data_format':'netcdf','download_format':'unarchived','area':[20.4,100.0,12.4,106.1]}
REQ=[('Y2025',['2025'],range(1,13)),('Y2024_2010',['2010','2024'],range(7,13)),('Y2011',['2011'],range(1,13)),('Y2020chk',['2020'],range(7,13)),('Y2001',['2001'],range(1,13)),('Y2000',['2000'],range(1,13))]
st='dl/glofas_queue_state.json'; S=json.load(open(st)) if os.path.exists(st) else {}
for name,years,ms in REQ:
  o=f'dl/glofas/glofasQ_{name}.nc'
  if os.path.exists(o): continue
  if name not in S:
    r=c.submit('cems-glofas-historical',dict(base,year=years,month=[f'{m:02d}' for m in ms]))
    S[name]=r.request_id; json.dump(S,open(st,'w')); print('submitted',name,r.request_id,flush=True)
  while True:
    rr=c.get_remote(S[name]); s=rr.status
    if s=='successful': rr.download(o); print('OK',name,flush=True); break
    if s in('failed','rejected','dismissed','deleted'): print('BAD',name,s,flush=True); del S[name]; json.dump(S,open(st,'w')); sys.exit(1)
    time.sleep(30)
print('ALLDONE',flush=True)
