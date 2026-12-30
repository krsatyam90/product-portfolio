function words(s) {
  return s.normalize('NFC').replace(/[।.?!,]/gu,' ').trim().split(/\s+/u).filter(Boolean);
}
function distance(reference, typed) {
  let prev=Array.from({length:typed.length+1},(_,j)=>j);
  for(const word of reference){
    const next=[prev[0]+1];
    for(let j=0;j<typed.length;j++)
      next.push(Math.min(prev[j+1]+1,next[j]+1,prev[j]+Number(word!==typed[j])));
    prev=next;
  }
  return prev.at(-1);
}
function analyze(rows) {
  let edits=0, count=0;
  const attempts=rows.map(({id,reference,typed})=>{
    const target=words(reference);
    if(!target.length) throw Error('Missing reference words for '+id);
    const errors=distance(target,words(typed));
    edits+=errors;
    count+=target.length;
    return {id,errors,words:target.length};
  });
  return {attempts,wordErrorRate:edits/count};
}

const schema = {"id": "text", "reference": "text", "typed": "optional"};
const sample = [
  {
    "id": "A",
    "reference": "ଆଜି ବର୍ଷା ହେଉଛି",
    "typed": "ଆଜି ବର୍ଷା ହେଉଛି।"
  },
  {
    "id": "B",
    "reference": "ମୋ ନାମ ରୀନା",
    "typed": "ମୋ ନାମ"
  }
];

function review(rows, option = 0) {
  if (!Array.isArray(rows) || !rows.length || rows.length>5000)
    throw Error('Use a JSON array with 1 to 5,000 records.');
  if (!Number.isInteger(option) || option < 0 || option > 0)
    throw Error('Value outside the range 0 to 0.');
  const ids = new Set();
  for (const [i,row] of rows.entries()) {
    for (const [key,type] of Object.entries(schema)) {
      const x=row?.[key];
      const valid = ['text','optional'].includes(type)
        ? typeof x==='string' && x.length<=500 && (type==='optional' || x.trim())
        : Number.isSafeInteger(x) && x>=(type==='positive'?1:0) && x<=(type==='percent'?100:100000000);
      if (!valid) throw Error('Row '+(i+1)+': check '+key);
    }
    if (schema.id) {
      if (ids.has(row.id.trim())) throw Error('Duplicate ID on row '+(i+1));
      ids.add(row.id.trim());
    }
  }
  return analyze(rows,option);
}

if (typeof module !== 'undefined') {
  module.exports={review,sample};
  if (require.main===module) {
    try {
      const [file,value] = process.argv.slice(2);
      const rows = file ? JSON.parse(require('node:fs').readFileSync(file,'utf8')) : sample;
      console.log(JSON.stringify(review(rows,value===undefined?undefined:Number(value)),null,2));
    } catch (error) {
      console.error(error.message);
      process.exitCode=2;
    }
  }
}
