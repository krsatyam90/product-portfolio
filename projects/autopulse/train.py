import numpy as np,json
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score,average_precision_score,brier_score_loss
from pathlib import Path
rng=np.random.default_rng(42); n=6000
X=np.column_stack([rng.normal(38,9,n),rng.uniform(15,100,n),rng.poisson(2,n),rng.gamma(2,1,n),rng.integers(0,2,n)])
p=1/(1+np.exp(-(-4+.065*(X[:,0]-30)+.55*X[:,2]+.38*X[:,3]+.65*X[:,4]-.012*X[:,1])))
y=rng.binomial(1,p); a,b,c,d=train_test_split(X,y,test_size=.25,random_state=42,stratify=y)
m=RandomForestClassifier(n_estimators=120,min_samples_leaf=20,random_state=42).fit(a,c); pred=m.predict_proba(b)[:,1]
rows=[]
for i,(x,r,t) in enumerate(zip(b[:360],pred[:360],d[:360])):
 rows.append(dict(id=f'AP-{i+1001}',segment=['EV scooter','Passenger EV','Commercial EV'][i%3],version=['2.3.0','2.4.0','2.4.1'][int(x[4])+i%2],temp=round(x[0],1),soc=round(x[1]),errors=int(x[2]),latency=round(x[3],2),risk=round(float(r),4),actual=int(t),day=i%30+1))
out=dict(rows=rows,metrics=dict(auc=round(roc_auc_score(d,pred),3),ap=round(average_precision_score(d,pred),3),brier=round(brier_score_loss(d,pred),3),base=round(float(d.mean()),3),test=len(d)),importance=[round(float(v),3) for v in m.feature_importances_]); Path(__file__).with_name('data.json').write_text(json.dumps(out))
