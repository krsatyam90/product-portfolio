import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score, brier_score_loss, accuracy_score

FEATURES=['ret1','ret6','ret24','trend','atr_pct','vol','rsi','range_pos']

def features(d):
    c=d.close; r=c.pct_change(); diff=c.diff()
    tr=pd.concat([d.high-d.low,(d.high-c.shift()).abs(),(d.low-c.shift()).abs()],axis=1).max(axis=1)
    atr=tr.rolling(14).mean(); fast=c.ewm(span=12,adjust=False).mean(); slow=c.ewm(span=48,adjust=False).mean()
    up=diff.clip(lower=0).rolling(14).mean(); down=-diff.clip(upper=0).rolling(14).mean()
    rsi=100*up/(up+down).replace(0,np.nan)
    lo=d.low.rolling(24).min(); hi=d.high.rolling(24).max()
    x=pd.DataFrame(dict(ret1=r,ret6=c.pct_change(6),ret24=c.pct_change(24),trend=fast/slow-1,atr_pct=atr/c,vol=r.rolling(24).std(),rsi=rsi.fillna(50)/100,range_pos=(c-lo)/(hi-lo).replace(0,np.nan),atr=atr),index=d.index)
    x['target']=(c.shift(-1)>c).astype(float).where(c.shift(-1).notna())
    return x.dropna(subset=FEATURES+['atr'])

def models():
    return {'Logistic':make_pipeline(StandardScaler(),LogisticRegression(C=.5,max_iter=500)), 'Gradient boosting':HistGradientBoostingClassifier(max_iter=65,max_leaf_nodes=9,l2_regularization=2,random_state=19)}

def research(d):
    x=features(d); labeled=x.dropna(subset=['target']); n=len(labeled); start=max(200,int(n*.55)); blocks=np.array_split(np.arange(start,n),3)
    scores={k:[] for k in models()}; actual=[]; oos={}; folds=[]
    for test in blocks:
        if not len(test): continue
        # Embargo one row: the preceding label depends on first test close.
        train=labeled.iloc[:test[0]-1]; val=labeled.iloc[test]
        if train.target.nunique()<2: raise ValueError('Training window contains one class.')
        actual.extend(val.target.tolist()); folds.append({'train':len(train),'test':len(val),'start':val.index[0].isoformat(),'end':val.index[-1].isoformat()})
        for name,model in models().items():
            model.fit(train[FEATURES],train.target); p=model.predict_proba(val[FEATURES])[:,1]; scores[name].extend(p.tolist())
            if name=='Logistic': oos.update(zip(val.index,p.tolist()))
    metrics=[]
    for name,p in scores.items():
        metrics.append(dict(model=name,auc=float(roc_auc_score(actual,p)) if len(set(actual))>1 else None,brier=float(brier_score_loss(actual,p)),accuracy=float(accuracy_score(actual,np.array(p)>=.5)),samples=len(p)))
    # Fixed production candidate; benchmark is not used for selection.
    train=labeled; model=models()['Logistic']; model.fit(train[FEATURES],train.target)
    challenger=models()['Gradient boosting']; challenger.fit(train[FEATURES],train.target)
    cp=float(challenger.predict_proba(x[FEATURES].iloc[[-1]])[0,1])
    last=x.iloc[-1]; prob=float(model.predict_proba(x[FEATURES].iloc[[-1]])[0,1]); weights=model[-1].coef_[0]*model[0].transform(x[FEATURES].iloc[[-1]])[0]
    explanation=[dict(feature=k,log_odds=float(v)) for k,v in sorted(zip(FEATURES,weights),key=lambda kv:abs(kv[1]),reverse=True)]
    return x,oos,dict(metrics=metrics,folds=folds,probability_up=prob,challenger_probability=cp,explanation=explanation,signal=signal(last,prob),atr=float(last.atr),regime='trend' if abs(last.trend)>last.atr_pct else 'range',rsi=float(last.rsi*100))

def signal(row,p):
    if p>=.57 and row.trend>0 and row.rsi<.75: return 1
    if p<=.43 and row.trend<0 and row.rsi>.25: return -1
    return 0
