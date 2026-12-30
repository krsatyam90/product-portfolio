function analyze(rows, weight = 100) {
  const ranking=rows.map(({id,units,fitReturns,plannedUnits})=>{
    if (fitReturns>units) throw Error('More fit returns than units for '+id);
    // Prior equivalent to weight units sold at a 10 percent return rate.
    const adjustedRate=(fitReturns+0.1*weight)/(units+weight);
    return {id, observedRate:fitReturns/units, adjustedRate, expectedFitReturns:plannedUnits*adjustedRate};
  });
  return ranking.sort((a,b)=>b.expectedFitReturns-a.expectedFitReturns);
}

const schema = {"id": "text", "units": "positive", "fitReturns": "count", "plannedUnits": "count"};
const sample = [
  {
    "id": "Coat",
    "units": 900,
    "fitReturns": 99,
    "plannedUnits": 1000
  },
  {
    "id": "Boots",
    "units": 20,
    "fitReturns": 8,
    "plannedUnits": 40
  }
];

function review(rows, option = 100) {
  if (!Array.isArray(rows) || !rows.length || rows.length>5000)
    throw Error('Use a JSON array with 1 to 5,000 records.');
  if (!Number.isInteger(option) || option < 0 || option > 100000)
    throw Error('Value outside the range 0 to 100000.');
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
