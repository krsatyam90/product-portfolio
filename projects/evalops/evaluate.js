'use strict';

const sample = [
  {id:'refund-1', task:'refund', baseline:true, candidate:true, critical:false, latencyMs:430},
  {id:'refund-2', task:'refund', baseline:false, candidate:true, critical:false, latencyMs:510},
  {id:'access-1', task:'access', baseline:false, candidate:true, critical:false, latencyMs:640},
  {id:'access-2', task:'access', baseline:true, candidate:false, critical:true, latencyMs:820}
];

function evaluate(rows, minRate=75, maxLatency=1000) {
  if (!Array.isArray(rows) || !rows.length || rows.length > 50000)
    throw Error('Supply a JSON array with 1 to 50,000 paired cases.');
  if (!Number.isFinite(minRate) || minRate < 0 || minRate > 100 ||
      !Number.isFinite(maxLatency) || maxLatency <= 0)
    throw Error('Enter a target from 0 to 100 and a positive latency budget.');
  const seen = new Set(), tasks = new Map(), failures = [], regressions = [];
  let before = 0, after = 0;
  for (const [i,row] of rows.entries()) {
    if (!row || !['id','task'].every(k => typeof row[k]==='string' && row[k].trim() && row[k].length<=120) ||
        !['baseline','candidate','critical'].every(k => typeof row[k]==='boolean') ||
        !Number.isFinite(row.latencyMs) || row.latencyMs < 0)
      throw Error('Invalid fields in case '+(i+1)+'. See the sample for the required types.');
    const id=row.id.trim(), task=row.task.trim();
    if (seen.has(id)) throw Error('Duplicate case: '+id);
    seen.add(id);
    if (!tasks.has(task)) tasks.set(task,{task, cases:0, before:0, after:0});
    const group = tasks.get(task);
    group.cases++;
    if (row.baseline) { group.before++; before++; }
    if (row.candidate) { group.after++; after++; }
    else {
      if (row.critical) failures.push(id);
      if (row.baseline) regressions.push(id);
    }
  }
  const p95 = rows.map(r=>r.latencyMs).sort((a,b)=>a-b)[Math.ceil(.95*rows.length)-1];
  const reasons = [];
  if (failures.length) reasons.push('Critical failures: '+failures.join(', '));
  if (100*after/rows.length < minRate) reasons.push('Below target pass rate');
  if (p95 > maxLatency) reasons.push('Latency above budget');
  for (const g of tasks.values())
    if (g.after < g.before) reasons.push('Fewer passes for '+g.task);
  return {decision:reasons.length?'Hold':'Ready for review', reasons, total:rows.length,
    before, after, p95, minRate, maxLatency, regressions, tasks:[...tasks.values()]};
}

if (typeof module !== 'undefined') {
  module.exports = {evaluate,sample};
  if (require.main === module) {
    try {
      const [path, target='75', limit='1000'] = process.argv.slice(2);
      const rows = path ? JSON.parse(require('node:fs').readFileSync(path,'utf8')) : sample;
      const report = evaluate(rows,Number(target),Number(limit));
      console.log(JSON.stringify(report,null,2));
      if (report.reasons.length) process.exitCode = 1;
    } catch (e) {
      console.error(e.message);
      process.exitCode = 2;
    }
  }
}
