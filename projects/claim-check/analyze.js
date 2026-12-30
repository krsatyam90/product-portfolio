function analyze(rows, maxAge = 30) {
  const decisions = rows.map(({id,claim,source,ageDays,score}) => {
    const reasons=[];
    if (!source.trim()) reasons.push('missing source');
    else if (claim.normalize().trim()!==source.normalize().trim()) reasons.push('value mismatch');
    if (ageDays>maxAge) reasons.push('stale source');
    if (score<80) reasons.push('below retrieval threshold');
    return {id,reasons,decision:reasons.length?'review':'exact match'};
  });
  return {needsReview:decisions.filter(r=>r.reasons.length).length,decisions};
}

const schema = {"id": "text", "claim": "text", "source": "optional", "ageDays": "count", "score": "percent"};
const sample = [
  {
    "id": "A",
    "claim": "7 days",
    "source": "7 days",
    "ageDays": 3,
    "score": 88
  },
  {
    "id": "B",
    "claim": "21 days",
    "source": "7 days",
    "ageDays": 5,
    "score": 99
  },
  {
    "id": "C",
    "claim": "5 GB",
    "source": "",
    "ageDays": 80,
    "score": 66
  }
];

function review(rows, option = 30) {
  if (!Array.isArray(rows) || !rows.length || rows.length>5000)
    throw Error('Use a JSON array with 1 to 5,000 records.');
  if (!Number.isInteger(option) || option < 0 || option > 3650)
    throw Error('Value outside the range 0 to 3650.');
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
