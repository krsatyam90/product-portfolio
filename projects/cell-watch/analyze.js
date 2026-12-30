function analyze(rows, threshold = 80) {
  const histories = new Map();
  for (const {pack, day, capacity} of rows) {
    if (!histories.has(pack)) histories.set(pack, new Map());
    if (histories.get(pack).has(day)) throw Error('Repeated day for '+pack);
    histories.get(pack).set(day,capacity);
  }
  return [...histories].map(([pack, history]) => {
    const recent=[...history].sort((a,b)=>b[0]-a[0]).slice(0,3).map(x=>x[1]);
    if (recent.length<3) return {pack,status:'insufficient data'};
    const latest=recent[0], median=recent.sort((a,b)=>a-b)[1];
    const status=median<threshold?'review':latest<threshold?'isolated low reading':'within range';
    return {pack, latest, median, status};
  });
}

const schema = {"pack": "text", "day": "count", "capacity": "percent"};
const sample = [
  {
    "pack": "A",
    "day": 2,
    "capacity": 91
  },
  {
    "pack": "A",
    "day": 3,
    "capacity": 71
  },
  {
    "pack": "A",
    "day": 1,
    "capacity": 93
  },
  {
    "pack": "B",
    "day": 1,
    "capacity": 88
  }
];

function review(rows, option = 80) {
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
