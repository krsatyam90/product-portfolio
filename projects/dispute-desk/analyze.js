function analyze(rows, staff = 2) {
  const free=Array(staff).fill(0);
  const plan=[...rows].sort((a,b)=>a.dueMinutes-b.dueMinutes || a.minutes-b.minutes);
  return plan.map(({id,dueMinutes,minutes}) => {
    const start=Math.min(...free);
    const person=free.indexOf(start);
    free[person]+=minutes;
    return {id,reviewer:person+1,start,finish:free[person],lateBy:Math.max(0,free[person]-dueMinutes)};
  });
}

const schema = {"id": "text", "dueMinutes": "count", "minutes": "positive"};
const sample = [
  {
    "id": "C",
    "dueMinutes": 90,
    "minutes": 70
  },
  {
    "id": "A",
    "dueMinutes": 25,
    "minutes": 50
  },
  {
    "id": "B",
    "dueMinutes": 45,
    "minutes": 30
  }
];

function review(rows, option = 2) {
  if (!Array.isArray(rows) || !rows.length || rows.length>5000)
    throw Error('Use a JSON array with 1 to 5,000 records.');
  if (!Number.isInteger(option) || option < 1 || option > 100)
    throw Error('Value outside the range 1 to 100.');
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
