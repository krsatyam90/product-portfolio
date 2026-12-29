'use strict';

const header = 'segment,before_users,before_activated,after_users,after_activated';

function parseCounts(csv) {
  if (csv.length > 64000) throw Error('Keep the file under 64,000 characters.');
  const lines = csv.trim().split(/\r\n?|\n/);
  if (lines.shift().trim() !== header) throw Error('Use this header exactly: ' + header);
  if (!lines.length || lines.length > 200) throw Error('Include 1 to 200 segment rows.');
  const names = new Set();
  return lines.map((line, i) => {
    const fail = message => { throw Error('Row ' + (i + 2) + ': ' + message); };
    const [name, ...fields] = line.split(',').map(value => value.trim());
    if (fields.length !== 4) fail('Expected a segment and four counts. Use plain CSV without embedded commas.');
    if (!/^[\p{L}\p{N}][\p{L}\p{M}\p{N} .&()/+_-]{0,59}$/u.test(name))
      fail('Start the segment with a letter or number. Use a short plain label without quotes.');
    const key = name.normalize('NFKC').toLowerCase();
    if (names.has(key)) fail('Duplicate segment. Combine its counts first.');
    names.add(key);
    if (fields.some(x => !/^\d{1,9}$/.test(x))) fail('Counts must be whole numbers of up to nine digits.');
    const [before, activeBefore, after, activeAfter] = fields.map(Number);
    if (!before || !after) fail('Each segment needs users in both periods. Review new or missing segments separately.');
    if (activeBefore > before || activeAfter > after) fail('Activated users cannot exceed eligible users.');
    return {name, before, activeBefore, after, activeAfter};
  });
}

function compare(csv) {
  const data = parseCounts(csv);
  const sum = key => data.reduce((total, row) => total + row[key], 0);
  const before = sum('before'), after = sum('after');
  const start = sum('activeBefore') / before;
  const end = sum('activeAfter') / after;
  const rows = data.map(row => {
    const oldRate = row.activeBefore / row.before;
    const newRate = row.activeAfter / row.after;
    const oldShare = row.before / before;
    const newShare = row.after / after;
    return {...row, oldRate, newRate, oldShare, newShare,
      contribution: oldShare * (newRate - oldRate)};
  }).sort((a,b) => a.contribution - b.contribution);
  // Apply the new rates to the original population first, then change shares.
  const fixed = rows.reduce((total, r) => total + r.oldShare * r.newRate, 0);
  const delta = end - start, within = fixed - start, mix = end - fixed;
  const reversal = Math.abs(delta) > 1e-12 && Math.abs(within) > 1e-12 && delta * within < 0;
  return {before, after, start, end, fixed, delta, within, mix, reversal, rows};
}

if (typeof module !== 'undefined') module.exports = {compare, header};
