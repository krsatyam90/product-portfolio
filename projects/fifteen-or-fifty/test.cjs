const fs=require('node:fs'), vm=require('node:vm'),assert=require('node:assert/strict')
const js=fs.readFileSync(__dirname+'/index.html','utf8').split('<script>')[1].split('</script>')[0]
const el={rule:{value:'combined'},cutoff:{value:5000},result:{},limit:{},detail:{}}
const context={document:{getElementById:k=>el[k]}}
vm.runInNewContext(js,context)
for (const [rule,cut,n,h,v] of [['score',5000,3,1,29100],['combined',5000,6,3,3200],['combined',3000,7,4,0],['all',0,12,4,0],['none',0,0,0,30500]]){
 const r=context.evaluate(rule,cut)
 assert.deepEqual([r.asks,r.hits,r.value],[n,h,v])
}
