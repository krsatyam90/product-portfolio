import argparse,json
from pathlib import Path
import pandas as pd
from fx.data import validate
from fx.quant import benchmark
if __name__=='__main__':
    p=argparse.ArgumentParser(description='Fixed holdout research; no paper book changes.'); p.add_argument('csv'); p.add_argument('--deep',action='store_true'); p.add_argument('--boosters',action='store_true'); p.add_argument('--output',default='ultimate_report.json'); a=p.parse_args(); d=validate(pd.read_csv(a.csv).set_index('time_utc')); r=benchmark(d,a.deep,a.boosters); r.update(source='User supplied CSV; provenance unverified',bars=len(d)); Path(a.output).write_text(json.dumps(r,indent=2,allow_nan=False),encoding='utf-8'); print('Saved',a.output)
