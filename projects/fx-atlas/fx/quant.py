"""Independent research candidates. No changes to the live paper strategy."""
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score, brier_score_loss, accuracy_score
from sklearn.preprocessing import StandardScaler
from .model import features, FEATURES, models
from .intelligence import digest, regimes, replay
from .execution import Policy

def benchmark(d, deep=False, boosters=False):
    x=features(d); x=x.dropna(subset=['target']); n=len(x)
    # Hold out final 25%, and leave one label embargo before each boundary.
    cut=int(n*.75); fit=int(cut*.8); tr=x.iloc[:fit-1]; cal=x.iloc[fit:cut-1]; te=x.iloc[cut:]
    if len(te)<50 or tr.target.nunique()<2: raise ValueError('Insufficient varied data for research.')
    y=te.target.to_numpy(); rows=[]; probabilities={}; errors=[]
    candidates=models()
    if boosters:
        try:
            from xgboost import XGBClassifier
            candidates['XGBoost']=XGBClassifier(n_estimators=60,max_depth=3,learning_rate=.05,n_jobs=1,random_state=19,verbosity=0)
        except ImportError: errors.append('XGBoost unavailable')
        try:
            from lightgbm import LGBMClassifier
            candidates['LightGBM']=LGBMClassifier(n_estimators=60,num_leaves=9,learning_rate=.05,n_jobs=1,random_state=19,verbosity=-1)
        except ImportError: errors.append('LightGBM unavailable')
    def record(name,p):
        p=np.asarray(p,dtype=float); probabilities[name]=p
        rows.append(dict(model=name,auc=float(roc_auc_score(y,p)) if len(set(y))>1 else None,brier=float(brier_score_loss(y,p)),accuracy=float(accuracy_score(y,p>=.5)),samples=len(y)))
    for name,model in candidates.items():
        model.fit(tr[FEATURES],tr.target); record(name,model.predict_proba(te[FEATURES])[:,1])
    record('Constant prior',np.full(len(y),tr.target.mean()))
    if deep:
        try:
            from .sequence import forecasts
            for name,p in forecasts(x,fit,cut): record(name,p)
        except ImportError: errors.append('PyTorch unavailable')
    # Split-conformal residual interval around a fixed zero-return baseline.
    realized=d.close.shift(-1)/d.close-1
    contiguous=d.index.to_series().shift(-1)-d.index.to_series()==pd.Timedelta(hours=1)
    residual=realized.where(contiguous).reindex(cal.index).dropna().abs().to_numpy(); m=len(residual)
    q=float(np.sort(residual)[min(m-1,int(np.ceil((m+1)*.9))-1)]) if m else None
    r=realized.where(contiguous).reindex(te.index).dropna(); coverage=float((r.abs()<=q).mean()) if q is not None and len(r) else None
    ret=d.close.pct_change().where(d.index.to_series().diff()==pd.Timedelta(hours=1)).dropna(); var=ret.pow(2).ewm(alpha=.06,adjust=False).mean()
    rg=regimes(x); arena=[]
    for name in ['Fixed ML baseline','Adaptive challenger','Trend baseline','Range baseline','No trade']:
        a=replay(d,x,dict(zip(te.index,probabilities['Logistic'])),rg,Policy(),name)
        curve=np.array([10000]+[z['equity'] for z in a.pop('curve')]); returns=np.diff(curve)/curve[:-1]; downside=np.sqrt(np.mean(np.minimum(returns,0)**2)); sd=returns.std()
        arena.append(dict(name=name,**a,sharpe_per_bar=float(returns.mean()/sd) if sd else None,sortino_per_bar=float(returns.mean()/downside) if downside else None))
    input_hash=digest([{'time':t.isoformat(),**{k:float(v) for k,v in row.items()}} for t,row in d.iterrows()])
    return dict(models=rows,train=len(tr),calibration=len(cal),test=len(te),test_start=te.index[0].isoformat(),test_end=te.index[-1].isoformat(),input_sha256=input_hash,interval=dict(nominal=.9,half_width=q,coverage=coverage,n=len(r)),ewma_hourly_vol=float(np.sqrt(var.iloc[-1])),arena=arena,unavailable=errors,note='Exploratory fixed holdout; no tuning on test or automatic promotion. Conformal coverage not guaranteed under dependence or drift. Price-only replay, no historical news or actual spread.')
