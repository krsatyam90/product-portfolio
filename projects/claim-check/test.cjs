const html=require("node:fs").readFileSync(__dirname+"/index.html","utf8")
const run=new Function(html.split("<script>")[1].split("const m=")[0]+"return run")()

const assert=require('node:assert/strict')
const controls=[["Minimum retrieval score (%)",0,100,75],["Maximum source age (days)",1,180,60]]
assert.deepEqual(run(controls.map(c=>c[3]))[0],[3,1])
let count=0
for(let a=controls[0][1];a<=controls[0][2];a++)
for(let b=controls[1][1];b<=controls[1][2];b++){
 const [v,h,rows]=run([a,b])
 assert(v.length===2&&v.every(n=>Number.isFinite(n)&&n>=0))
 assert(rows.length&&rows.every(r=>r.length===h.length))
 count++
}
console.log('claim-check',count,'scenarios checked')

{
 const assert=require('node:assert/strict');
 const {review,sample}=require('./analyze.js');
 const result=review(sample);
 assert.equal(result.needsReview,2); assert.equal(result.decisions[2].reasons.length,3);
 assert.throws(()=>review([]));
 assert.throws(()=>review([{}]));
 assert.throws(()=>review(sample,-1));
}
