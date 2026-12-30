function analyze(rows, threshold = 85) {
  const sites = new Map();
  let hits=0, total=0;
  for (const {site, correct, cases} of rows) {
    if (correct > cases) throw Error('Correct count exceeds cases for '+site);
    if (!sites.has(site)) sites.set(site, {site,correct:0,cases:0});
    sites.get(site).correct += correct;
    sites.get(site).cases += cases;
    hits += correct;
    total += cases;
  }
  const results = [...sites.values()].map(site => {
    const accuracy=100*site.correct/site.cases;
    return {...site, accuracy, belowThreshold:accuracy < threshold};
  }).sort((a,b)=>a.accuracy-b.accuracy);
  return {overall:100*hits/total, threshold, results};
}

const schema = {"site": "text", "correct": "count", "cases": "positive"};
const sample = [
  {
    "site": "North",
    "correct": 90,
    "cases": 100
  },
  {
    "site": "West",
    "correct": 6,
    "cases": 10
  },
  {
    "site": "North",
    "correct": 98,
    "cases": 100
  }
];

function review(rows, option = 85) {
  if (!Array.isArray(rows) || !rows.length || rows.length>5000)
    throw Error('Use a JSON array with 1 to 5,000 records.');
  if (!Number.isInteger(option) || option < 0 || option > 100)
    throw Error('Value outside the range 0 to 100.');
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
