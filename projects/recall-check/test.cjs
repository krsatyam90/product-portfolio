const html=require("node:fs").readFileSync(__dirname+"/index.html","utf8")
const run=new Function(html.split("<script>")[1].split("const m=")[0]+"return run")()

const assert=require('node:assert/strict')
const controls=[["Tutor slots",1,6,3],["Later pass mark (%)",50,90,70]]
assert.deepEqual(run(controls.map(c=>c[3]))[0],[0,3])
let count=0
for(let a=controls[0][1];a<=controls[0][2];a++)
for(let b=controls[1][1];b<=controls[1][2];b++){
 const [v,h,rows]=run([a,b])
 assert(v.length===2&&v.every(n=>Number.isFinite(n)&&n>=0))
 assert(rows.length&&rows.every(r=>r.length===h.length))
 count++
}
console.log('recall-check',count,'scenarios checked')

{
 const assert=require('node:assert/strict');
 const {review,sample}=require('./analyze.js');
 const result=review(sample);
 assert.equal(result.byQuiz.laterBelow70,1); assert.equal(result.byCompletion.laterBelow70,0);
 assert.throws(()=>review([]));
 assert.throws(()=>review([{}]));
 assert.throws(()=>review(sample,-1));
}
