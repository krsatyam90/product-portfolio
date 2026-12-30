const html=require("node:fs").readFileSync(__dirname+"/index.html","utf8")
const run=new Function(html.split("<script>")[1].split("const m=")[0]+"return run")()

const assert=require('node:assert/strict')
const controls=[["Themes to investigate",1,4,2],["Extra contacts from one account",0,20,10]]
assert.deepEqual(run(controls.map(c=>c[3]))[0],[8,10])
let count=0
for(let a=controls[0][1];a<=controls[0][2];a++)
for(let b=controls[1][1];b<=controls[1][2];b++){
 const [v,h,rows]=run([a,b])
 assert(v.length===2&&v.every(n=>Number.isFinite(n)&&n>=0))
 assert(rows.length&&rows.every(r=>r.length===h.length))
 count++
}
console.log('voice-map',count,'scenarios checked')

{
 const assert=require('node:assert/strict');
 const {review,sample}=require('./analyze.js');
 const result=review(sample);
 assert.equal(result.distinctAccounts,3); assert.equal(result.plan[0].messages,3);
 assert.throws(()=>review([]));
 assert.throws(()=>review([{}]));
 assert.throws(()=>review(sample,-1));
}
