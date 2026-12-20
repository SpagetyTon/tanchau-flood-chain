import geopandas as gpd,numpy as np
from shapely.geometry import Point,box
from shapely.ops import unary_union
b=gpd.read_file('hybas/hybas_as_lev07_v1c.shp')
up=gpd.read_file('up_lev7.geojson').geometry[0]; mk=gpd.read_file('mekong_lev7.geojson').geometry[0]
ea='EPSG:32648'
def buf(g,m): return gpd.GeoSeries([g],crs=4326).to_crs(ea).buffer(m).to_crs(4326)[0]
upb=b[b.intersects(up)&(b.UP_AREA>=39000)]
reg={}
for thr in [20000,39000,80000]:
  c=unary_union(b[b.within(up.buffer(0.01))&(b.UP_AREA>=thr)].geometry)
  reg[f'corr{thr//1000}k']=c.intersection(up)
  reg[f'corr{thr//1000}k_b25']=buf(c,25000).intersection(up)
reg['upstream']=up
reg['kratie']=buf(Point(106.03,12.48),50000).intersection(mk)
reg['pakse']=buf(Point(105.783,15.117),50000).intersection(mk)
def weights(lat,lon,g,d):
  W=np.zeros((len(lat),len(lon)))
  gb=g.bounds
  for i,la in enumerate(lat):
    if la+d/2<gb[1] or la-d/2>gb[3]: continue
    for j,lo in enumerate(lon):
      if lo+d/2<gb[0] or lo-d/2>gb[2]: continue
      c=box(lo-d/2,la-d/2,lo+d/2,la+d/2)
      if c.intersects(g): W[i,j]=c.intersection(g).area*np.cos(np.radians(la))
  return W
if __name__=='__main__':
  import netCDF4 as n,glob,pickle
  out={}
  d=n.Dataset(sorted(glob.glob('dl/imerg/*.nc4'))[0]); lat=d['lat'][:];lon=d['lon'][:]
  out['imerg']={k:weights(lat,lon,g,0.1) for k,g in reg.items()}; out['imerg_ll']=(lat,lon)
  for k,g in reg.items(): print(k, round(gpd.GeoSeries([g],crs=4326).to_crs(6933).area[0]/1e6), (out['imerg'][k]>0).sum())
  pickle.dump(out,open('region_weights.pkl','wb'))
