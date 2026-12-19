"""Reproducible offline benchmark; no vehicle-control integration."""
import json
from pathlib import Path
import numpy as np
from sklearn.datasets import make_classification
from sklearn.ensemble import RandomForestClassifier, IsolationForest, HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss
from sklearn.model_selection import train_test_split
from sklearn.inspection import permutation_importance
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ROOT = Path(__file__).parent
FEATURES = ['Temperature', 'Charge', 'Error count', 'Latency', 'Release flag']

def run():
    rng = np.random.default_rng(42)
    n = 6000
    x = np.column_stack([rng.normal(38,9,n),rng.uniform(15,100,n),rng.poisson(2,n),rng.gamma(2,1,n),rng.integers(0,2,n)])
    p = 1/(1+np.exp(-(-4+.065*(x[:,0]-30)+.55*x[:,2]+.38*x[:,3]+.65*x[:,4]-.012*x[:,1])))
    y = rng.binomial(1,p)
    a,b,c,d = train_test_split(x,y,test_size=.25,random_state=42,stratify=y)
    models = {'Logistic baseline':make_pipeline(StandardScaler(),LogisticRegression()),'Random forest':RandomForestClassifier(n_estimators=120,min_samples_leaf=20,random_state=42,n_jobs=2),'Histogram boosting':HistGradientBoostingClassifier(max_iter=100,max_leaf_nodes=15,random_state=42)}
    results=[]
    for name, model in models.items():
        model.fit(a,c); pred=model.predict_proba(b)[:,1]
        results.append(dict(name=name,auc=round(roc_auc_score(d,pred),4),ap=round(average_precision_score(d,pred),4),brier=round(brier_score_loss(d,pred),4)))
    model=models['Random forest']; pred=model.predict_proba(b)[:,1]
    importance=permutation_importance(model,b,d,scoring='roc_auc',n_repeats=5,random_state=42,n_jobs=2)
    detector=IsolationForest(contamination=.05,random_state=42,n_jobs=2).fit(a)
    anomaly=-detector.decision_function(b)
    sample=[]
    for i in np.argsort(anomaly)[-20:][::-1]:
        reference=np.median(a,axis=0); changes=[]
        for j,name in enumerate(FEATURES):
            altered=b[i].copy(); altered[j]=reference[j]
            changes.append([name,round(float(pred[i]-model.predict_proba(altered.reshape(1,-1))[0,1]),4)])
        sample.append(dict(id=f'TEST-{i}',risk=round(float(pred[i]),4),anomaly=round(float(anomaly[i]),4),values=b[i].round(2).tolist(),changes=changes))
    thresholds=[]
    for t in np.arange(.05,.96,.05):
        flagged=pred>=t; tp=int((flagged & (d==1)).sum()); fp=int((flagged & (d==0)).sum())
        thresholds.append(dict(t=round(float(t),2),tp=tp,fp=fp,fn=int(d.sum())-tp))
    out=dict(models=results,importance=[[f,round(float(m),4),round(float(s),4)] for f,m,s in zip(FEATURES,importance.importances_mean,importance.importances_std)],anomalies=sample,thresholds=thresholds,test=len(d),prevalence=float(d.mean()))
    (ROOT/'advanced.json').write_text(json.dumps(out,indent=2)); return out

if __name__=='__main__':
    print(json.dumps(run()['models'],indent=2))
