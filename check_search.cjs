const assert = require('node:assert/strict')
const {index,retrieve}=require('./retrieval.js')
const notes=require('./knowledge.json')
const corpus=index(notes)
for(const [q,expected] of [
 ['Queue Sense','queue-sense'],['Forecast Bench','forecast-bench'],
 ['metro exit directions','metro-exit'],['voice ordering milk cartons','voice-orders'],
 ['ClearTrace','cleartrace'],['EvalOps','evalops']
])assert.equal(retrieve(corpus,q,null)[0]?.record.id,expected,q)
const html=require('node:fs').readFileSync(__dirname+'/index.html','utf8')
for(const item of notes){
 if(item.link.startsWith('#'))assert(html.includes('id="'+item.link.slice(1)+'"'),item.link)
}
console.log('Six queries and all internal evidence links passed')
