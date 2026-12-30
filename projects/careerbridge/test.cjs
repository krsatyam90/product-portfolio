
{
 const assert=require('node:assert/strict');
 const {review,sample}=require('./analyze.js');
 const result=review(sample);
 assert.deepEqual(result.tasks, ["Interview","Pricing"]);
 assert.throws(()=>review([]));
 assert.throws(()=>review([{}]));
 assert.throws(()=>review(sample,-1));
}
