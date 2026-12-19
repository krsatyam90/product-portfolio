"""Update the embedded data and script in the existing single-file website."""
from pathlib import Path
import json,base64,re
p=Path(__file__).resolve().parent
assets={}
for f in (p/'artifacts').iterdir():
    if f.is_file():assets['artifacts/'+f.name]={'name':f.name,'data':base64.b64encode(f.read_bytes()).decode(),'type':'text/csv' if f.suffix=='.csv' else 'text/markdown'}
f=p/'Kumar_Satyam_Tanti_Resume_Public.pdf';assets['resume']={'name':f.name,'data':base64.b64encode(f.read_bytes()).decode(),'type':'application/pdf'}
script=(p/'retrieval.js').read_text()+'\nconst KB='+json.dumps(json.loads((p/'knowledge.json').read_text()),ensure_ascii=False).replace('</','<\\/')+';\nconst EMBEDDED='+json.dumps(assets)+';\n'+(p/'interactive.js').read_text()
html=(p/'index.html').read_text();start=html.rfind('<script>');end=html.rfind('</script>');assert start>=0 and end>start and 'const EMBEDDED=' in html[start:end]
(p/'index.html').write_text(html[:start]+'<script>'+script+html[end:],encoding='utf-8')
print('Rebuilt index.html')
