function analyze(rows, seats = 3) {
  // A later exercise is used for evaluation only, never for selection.
  function shortlist(field) {
    const chosen=[...rows].sort((a,b)=>a[field]-b[field] || a.id.localeCompare(b.id)).slice(0,seats);
    return {ids:chosen.map(r=>r.id), laterBelow70:chosen.filter(r=>r.later<70).length};
  }
  return {byQuiz:shortlist('quiz'),byCompletion:shortlist('completion')};
}

const schema = {"id": "text", "completion": "percent", "quiz": "percent", "later": "percent"};
const sample = [
  {
    "id": "A",
    "completion": 99,
    "quiz": 41,
    "later": 49
  },
  {
    "id": "B",
    "completion": 70,
    "quiz": 94,
    "later": 91
  },
  {
    "id": "C",
    "completion": 85,
    "quiz": 78,
    "later": 80
  }
];

function review(rows, option = 1) {
  if (!Array.isArray(rows) || !rows.length || rows.length>5000)
    throw Error('Use a JSON array with 1 to 5,000 records.');
  if (!Number.isInteger(option) || option < 1 || option > 5000)
    throw Error('Value outside the range 1 to 5000.');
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
