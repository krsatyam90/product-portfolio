import json
from pathlib import Path
root=Path(__file__).parent
base=(root/'index.html').read_text()
a=json.loads((root/'advanced.json').read_text()); c=json.loads((root/'complaints.json').read_text())
base=base.replace("'Product strategy'];","'Product strategy','Model benchmark','Anomaly review','Complaint intelligence'];")
js=(root/'workspace.js').read_text()
base=base.replace("$('content').innerHTML=h;", "if(page===pages[8])h=benchmark();if(page===pages[9])h=anomalyReview();if(page===pages[10])h=complaintReview();$('content').innerHTML=h;")
base=base.replace("$('segment').onchange=render;",'const ADV='+json.dumps(a).replace('<','\\u003c')+';const VOC='+json.dumps(c).replace('<','\\u003c')+';'+js+"\n$('segment').onchange=render;")
(root/'phase2.html').write_text(base)
