"""Evaluate licensed hourly OHLC files offline, without touching the paper ledger."""
import argparse, json
from pathlib import Path
import pandas as pd
from fx.data import validate, FeedError
from fx.model import research
from fx.intelligence import research_lab, digest, VERSION
from fx.execution import Policy

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('csv'); p.add_argument('--output',default='historical_report.json'); args=p.parse_args()
    d=pd.read_csv(args.csv); d=validate(d.set_index('time_utc')); x,oos,m=research(d); lab=research_lab(d,x,oos,Policy()); result=dict(version=VERSION,source='User-supplied historical CSV; provenance not independently verified',first=d.index[0].isoformat(),last=d.index[-1].isoformat(),bars=len(d),input_sha256=digest(d.reset_index().assign(time_utc=lambda x:x.time_utc.astype(str)).to_dict('records')),model=m,lab=lab); Path(args.output).write_text(json.dumps(result,indent=2,allow_nan=False),encoding='utf8'); print(json.dumps({k:v for k,v in result.items() if k not in ('model','lab')},indent=2))
if __name__=='__main__': main()
