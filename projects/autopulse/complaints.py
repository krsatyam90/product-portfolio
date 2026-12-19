"""Import public NHTSA complaints on demand; offline examples are synthetic."""
import argparse, json, urllib.request, urllib.parse
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
ROOT=Path(__file__).parent

def build(records, source):
    records=[r for r in records if r['text'].strip()]
    if not records: raise ValueError('No complaint text returned')
    vec=TfidfVectorizer(stop_words='english',ngram_range=(1,2),max_features=3000)
    x=vec.fit_transform([r['text'] for r in records]); k=min(5,len(records))
    model=KMeans(n_clusters=k,n_init=10,random_state=42).fit(x)
    terms=vec.get_feature_names_out(); clusters=[]
    for i in range(k):
        members=[r for r,l in zip(records,model.labels_) if l==i]
        clusters.append(dict(terms=terms[model.cluster_centers_[i].argsort()[-5:][::-1]].tolist(),count=len(members),examples=members[:3]))
    (ROOT/'complaints.json').write_text(json.dumps(dict(source=source,count=len(records),clusters=clusters),indent=2))

def main():
    p=argparse.ArgumentParser(); p.add_argument('--make'); p.add_argument('--model'); p.add_argument('--year',type=int); args=p.parse_args()
    if args.make and args.model and args.year:
        url='https://api.nhtsa.gov/complaints/complaintsByVehicle?'+urllib.parse.urlencode(dict(make=args.make,model=args.model,modelYear=args.year))
        with urllib.request.urlopen(url,timeout=30) as response: data=json.load(response)
        records=[dict(id=str(r.get('odiNumber','unknown')),text=r.get('summary') or '') for r in data.get('results',[])]
        build(records,url)
    else:
        themes=['Bluetooth disconnects during calls','Charging app fails to synchronize battery status','Navigation route freezes after software update','Range estimate drops unexpectedly in cold weather','Media playback stops when phone reconnects']
        build([dict(id=f'DEMO-{i}-{j}',text=f'{t}. {s}') for i,t in enumerate(themes) for j,s in enumerate(['Repeated issue during commute','Reported after recent update','Issue resolved after restart','Service visit requested','Customer reports recurring problem'])],'Synthetic examples; not actual customer reports')
if __name__=='__main__': main()
