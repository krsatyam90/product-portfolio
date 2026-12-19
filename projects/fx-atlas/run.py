import argparse, json, time
from fx.agent import Agent
from fx.data import PAIRS,FeedError

def main():
    p=argparse.ArgumentParser(description='Local forex research and paper simulation')
    p.add_argument('--all',action='store_true',help='Scan each supported pair; check provider quotas.'); p.add_argument('--mode',choices=['demo','connected'],default='demo'); p.add_argument('--pair',choices=list(PAIRS),default='EUR/USD'); p.add_argument('--paper',action='store_true'); p.add_argument('--watch',action='store_true'); p.add_argument('--seconds',type=int,default=900); p.add_argument('--output'); a=p.parse_args()
    agent=Agent()
    while True:
        for pair in (PAIRS if a.all else [a.pair]):
          try:
            r=agent.scan(pair,a.mode,a.paper); print(json.dumps({k:r[k] for k in ['pair','mode','asof','decision','reasons','notes']},indent=2),flush=True)
            if a.output:
                from pathlib import Path
                Path(a.output if not a.all else f'{a.output}.{pair.replace(chr(47),chr(45))}.json').write_text(json.dumps(r,indent=2),encoding='utf8')
          except (FeedError,ValueError) as exc: print(f'{pair}: scan refused: {exc}',flush=True)
        if not a.watch: break
        time.sleep(max(300,a.seconds))
if __name__=='__main__': main()
