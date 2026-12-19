import argparse,os
from fx.ticks import collect
from fx.data import FeedError
from pathlib import Path
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--seconds',type=int,default=3600); a=p.parse_args(); path=Path(os.getenv('FX_TICK_DB','runtime/ticks.sqlite')); path.parent.mkdir(parents=True,exist_ok=True)
    try: collect(path,max(1,a.seconds))
    except FeedError as e: raise SystemExit(str(e))
