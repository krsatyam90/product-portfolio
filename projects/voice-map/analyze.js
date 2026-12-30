function analyze(rows, slots = 2) {
  const themes = new Map();
  for (const {theme, account} of rows) {
    if (!themes.has(theme)) themes.set(theme, {messages:0, accounts:new Set()});
    const entry = themes.get(theme);
    entry.messages++;
    entry.accounts.add(account);
  }
  // Select for additional reach. Two large themes can have the same customers.
  const reached = new Set(), plan = [];
  while (themes.size && plan.length < slots) {
    const options = [...themes].map(([theme, {messages, accounts}]) => ({
      theme, messages, unique:accounts.size,
      added:[...accounts].filter(id => !reached.has(id)).length
    }));
    options.sort((a,b) => b.added-a.added || a.theme.localeCompare(b.theme));
    const best = options[0];
    if (!best.added) break;
    for (const id of themes.get(best.theme).accounts) reached.add(id);
    themes.delete(best.theme);
    plan.push(best);
  }
  return {distinctAccounts:reached.size, plan};
}

const schema = {"theme": "text", "account": "text"};
const sample = [
  {
    "theme": "Login",
    "account": "a"
  },
  {
    "theme": "Login",
    "account": "b"
  },
  {
    "theme": "Login",
    "account": "b"
  },
  {
    "theme": "Password",
    "account": "a"
  },
  {
    "theme": "Export",
    "account": "c"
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
