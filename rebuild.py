"""Rebuild the offline portfolio without needing a private copy of the résumé."""
from pathlib import Path
import base64
import json

root = Path(__file__).resolve().parent
def read(name):
    return (root / name).read_text(encoding='utf-8')

html = read('index.html')
start = html.rindex('<script>')
end = html.rindex('</script>')
old = html[start:end].split('const EMBEDDED=',1)[1]
assets = json.JSONDecoder().raw_decode(old)[0]
assets.pop("artifacts/INTERVIEW_GUIDE.md",None)
for f in sorted((root/'artifacts').iterdir()):
    if f.suffix not in ['.md','.csv']:
        continue
    assets['artifacts/'+f.name] = {'name':f.name,'data':base64.b64encode(f.read_bytes()).decode(),
                                   'type':'text/csv' if f.suffix=='.csv' else 'text/markdown'}
kb = json.dumps(json.loads(read('knowledge.json')),ensure_ascii=False).replace('</','<\\/')
script = read('retrieval.js')+'\nconst KB='+kb+';\nconst EMBEDDED='+json.dumps(assets)+';\n'+read('interactive.js')
(root/'index.html').write_text(html[:start]+'<script>'+script+html[end:],encoding='utf-8')
