import pandas as pd,numpy as np,json
P=pd.read_csv('dl/backtest_predictions.csv',parse_dates=['date'])
H=P.set_index('date')['H_hientai']
events={'2000':('2000-07-01','2000-12-31'),'2001':('2001-07-01','2001-12-31'),'2011':('2011-07-01','2011-12-31'),'2025':('2025-07-01','2025-12-31')}
rows=[];alarm=[]
for ev,(a,b) in events.items():
  for h in [1,2,3,5,7,14]:
    s=P.set_index('date')[f'f{h}']
    tgt=H.shift(-h)        # observed at t+h
    m=(s.index>=a)&(s.index<=b)
    y=tgt[m]; f=s[m]; ok=y.notna()&f.notna(); y,f=y[ok],f[ok]
    pers=H[m][ok]          # persistence forecast H(t)
    rmse=np.sqrt(((f-y)**2).mean()); rp=np.sqrt(((pers-y)**2).mean())
    nse=1-((f-y)**2).sum()/((y-y.mean())**2).sum()
    # peak
    obs_peak=H[a:b].max(); obs_peak_d=H[a:b].idxmax()
    fv=s.copy(); fv.index=fv.index+pd.Timedelta(days=h); fv=fv[a:b]
    rows.append(dict(event=ev,h=h,n=len(y),RMSE=rmse,RMSE_persist=rp,skill_vs_persist=1-rmse/rp,MAE=(f-y).abs().mean(),bias=(f-y).mean(),NSE=nse,
      obs_peak=obs_peak,obs_peak_date=obs_peak_d.date(),fc_peak=fv.max(),fc_peak_date=fv.idxmax().date(),peak_err=fv.max()-obs_peak))
    for thr,lab in [(3.0,'Watch 3.0'),(3.5,'Alarm I 3.5'),(4.0,'Alarm II 4.0'),(4.5,'Alarm III 4.5')]:
      ob=(y>=thr); fc=(f>=thr); hits=(ob&fc).sum(); miss=(ob&~fc).sum(); fa=(~ob&fc).sum()
      first_obs=y[ob].index.min()+pd.Timedelta(days=h) if ob.any() else None
      # first issue date at which this horizon warned of exceedance at its valid day
      first_fc_valid=(f[fc].index.min()+pd.Timedelta(days=h)) if fc.any() else None
      alarm.append(dict(event=ev,h=h,level=lab,obs_days=int(ob.sum()),hits=int(hits),misses=int(miss),false_alarms=int(fa),
        POD=hits/(hits+miss) if hits+miss else np.nan,FAR=fa/(hits+fa) if hits+fa else np.nan,CSI=hits/(hits+miss+fa) if hits+miss+fa else np.nan,
        first_obs_exceed=first_obs.date() if first_obs is not None else None,first_fc_exceed=first_fc_valid.date() if first_fc_valid is not None else None))
R=pd.DataFrame(rows);A=pd.DataFrame(alarm)
R.to_csv('dl/bt_metrics.csv',index=False);A.to_csv('dl/bt_alarms.csv',index=False)
pd.set_option('display.width',250)
print(R[['event','h','n','RMSE','RMSE_persist','skill_vs_persist','bias','NSE','obs_peak','fc_peak','peak_err','obs_peak_date','fc_peak_date']].round(3).to_string(index=False))
print(A[A.obs_days>0][['event','h','level','obs_days','hits','misses','false_alarms','POD','FAR','CSI','first_obs_exceed','first_fc_exceed']].round(2).to_string(index=False))
