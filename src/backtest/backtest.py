import sys,os,json,warnings,numpy as np,pandas as pd,joblib
warnings.filterwarnings('ignore')
sys.path.insert(0,'repo/src/preprocessing'); sys.path.insert(0,'repo/src/training')
import preprocess_features as pf
pf.SAVE_INTERMEDIATE=False
X=pd.read_csv('dl/assembled_cal.csv',parse_dates=['date'])
base=pd.read_csv('repo/data/final/Mekong_TanChau_2015_2024_extended_35cols.csv',parse_dates=['date'])
cols=base.columns.tolist()
periods={'2000-2001':('2000-01-02','2001-12-31'),'2011':('2010-10-01','2011-12-31'),'2025':(os.environ.get('P25','2024-07-01'),'2025-12-31')}
out=[]
for name,(a,b) in periods.items():
  d=X[(X.date>=a)&(X.date<=b)][cols].reset_index(drop=True)
  miss=d.drop(columns='H_TanChau').isna().sum(); miss=miss[miss>0]
  if len(miss): print(name,'missing inputs',dict(miss))
  nH=d.H_TanChau.isna().sum()
  d['H_TanChau']=d.H_TanChau.interpolate(limit=5)
  f=pf.buoc2_feature(d)
  f['period']=name; f['H_missing_filled']=nH
  out.append(f)
F=pd.concat(out,ignore_index=True)
F.to_csv('dl/features_backtest.csv',index=False)
def blend(mdir,Xdf,clf=False):
  fl=json.load(open(f'{mdir}/feature_list.json'))['features']
  A=Xdf[fl]; imp=joblib.load(f'{mdir}/imputer.pkl'); sc=joblib.load(f'{mdir}/scaler.pkl')
  Ai=imp.transform(A); As=pd.DataFrame(sc.transform(Ai),columns=Ai.columns,index=Ai.index)
  w=json.load(open(f'{mdir}/blend_weights.json')); p=0; parts={}
  for k in ['dt','rf','lgbm','catboost','svr']:
    q=f'{mdir}/{k}{"_clf" if clf else ""}.pkl'
    if not os.path.exists(q): continue
    m=joblib.load(q); pr=m.predict_proba(As if k=='svr' else Ai)[:,1] if clf else m.predict(As if k=='svr' else Ai)
    parts[k]=pr; p=p+w.get(k,0)*pr
  return p,parts
P=F[['date','period','H_hientai']].copy()
for h in [1,2,3,5,7,14]:
  p,parts=blend(f'repo/models/M1_mucnuoc/ngay{h:02d}',F)
  P[f'f{h}']=p
  for k,v in parts.items(): P[f'f{h}_{k}']=v
P.to_csv('dl/backtest_predictions.csv',index=False); print(P.shape)
