function analyze(rows, capacity = 8) {
  const gaps=rows.filter(r=>!r.evidence.trim());
  // 0/1 knapsack. Each task can be selected once.
  const options=Array.from({length:capacity+1},()=>({points:0,hours:0,tasks:[]}));
  for(const {id,hours,priority} of gaps){
    for(let h=capacity;h>=hours;h--){
      const prev=options[h-hours];
      if(prev.points+priority>options[h].points)
        options[h]={points:prev.points+priority,hours:prev.hours+hours,tasks:[...prev.tasks,id]};
    }
  }
  const selected=options[capacity];
  return {...selected,deferred:gaps.map(g=>g.id).filter(id=>!selected.tasks.includes(id))};
}

const schema = {"id": "text", "hours": "positive", "priority": "count", "evidence": "optional"};
const sample = [
  {
    "id": "SQL",
    "hours": 6,
    "priority": 9,
    "evidence": ""
  },
  {
    "id": "Interview",
    "hours": 4,
    "priority": 6,
    "evidence": ""
  },
  {
    "id": "Pricing",
    "hours": 4,
    "priority": 5,
    "evidence": ""
  },
  {
    "id": "Python",
    "hours": 1,
    "priority": 9,
    "evidence": "Notebook"
  }
];

function review(rows, option = 8) {
  if (!Array.isArray(rows) || !rows.length || rows.length>5000)
    throw Error('Use a JSON array with 1 to 5,000 records.');
  if (!Number.isInteger(option) || option < 1 || option > 168)
    throw Error('Value outside the range 1 to 168.');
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
