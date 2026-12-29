'use strict';

const sample = header + '\nInvited teammates,200,160,700,525\nSelf-serve signups,800,240,300,75';
const get = id => document.getElementById(id);
const put = (id, value) => { get(id).textContent = value; };
const pct = n => n > 0 && n < 0.00005 ? '<0.005%' : n < 1 && n > 0.99995 ? '>99.995%' : (n * 100).toFixed(2).replace(/\.?0+$/, '') + '%';
const pp = n => Math.abs(n) < 1e-12 ? '0 pp' :
  (n > 0 ? '+' : '−') + (Math.abs(n) < 0.00005 ? '<0.005' : pct(Math.abs(n)).slice(0,-1)) + ' pp';
const count = n => n.toLocaleString('en-US');
let current = sample;
let brief;

function add(parent, tag, text, cls) {
  const el = document.createElement(tag);
  el.textContent = text;
  if (cls) el.className = cls;
  parent.append(el);
  return el;
}

function render(csv) {
  const result = compare(csv);
  const {start, end, fixed, delta, within, mix, rows, reversal} = result;
  const example = csv.trim() === sample;
  const source = example ? 'Example · Synthetic counts' : 'Custom counts';
  const context = example ? 'A workspace app changed onboarding. Did more signups create a first project within seven days?' :
    count(result.before) + ' eligible users before · ' + count(result.after) + ' after';
  put('source', source);
  put('context', context);
  put('delta', pp(delta));
  put('observed', pct(start) + ' → ' + pct(end));
  put('within', pp(within));
  put('fixed', pct(start) + ' → ' + pct(fixed));
  put('mix', pp(mix));
  const headline = reversal ? 'The trend reverses when you hold the mix steady.' :
    Math.abs(within) < 1e-12 ? 'Activation is flat at the original mix.' :
    'At the original mix, activation ' + (within > 0 ? 'rose.' : 'fell.');
  const focus = rows.reduce((a,b) => Math.abs(a.contribution) >= Math.abs(b.contribution) ? a : b);
  const reason = example ?
    'Invited teammates grew from 20% to 70% of signups. Both groups fell 5 points. I’d pause the rollout and check where self-serve users drop out before expanding it.' :
    (Math.abs(focus.contribution) > 1e-12 ? 'Largest contribution at the original mix: ' + focus.name + ' (' + pp(focus.contribution) + '). ' : '') +
    'Check tracking and follow-up time before attributing any change to the release.';
  put('headline', headline);
  put('reason', reason);
  const notes = ['Activation review | ' + source, context, headline, reason,
    'Observed: ' + pct(start) + ' → ' + pct(end) + ' (' + pp(delta) + ')',
    'At original shares: ' + pct(fixed) + ' (' + pp(within) + ')',
    'Mix shift at new rates: ' + pp(mix), ''];
  const list = get('rows');
  list.replaceChildren();
  for (const row of rows) {
    const item = add(list, 'div', '', 'entry');
    const label = add(item, 'div', '');
    add(label, 'b', row.name);
    const share = 'Share ' + pct(row.oldShare) + ' → ' + pct(row.newShare);
    add(label, 'p', share);
    const bars = add(item, 'div', '');
    notes.push(row.name + ' | ' + share);
    for (const [period, rate, active, total] of [
      ['Before',row.oldRate,row.activeBefore,row.before],
      ['After',row.newRate,row.activeAfter,row.after]
    ]) {
      const bar = add(bars, 'div', '', 'bar');
      const track = add(bar, 'div', '', 'track');
      add(track, 'div', '').style.width = rate * 100 + '%';
      const value = count(active) + '/' + count(total) + ' · ' + pct(rate);
      const caption = add(bar, "span", "");
      add(caption, "span", period + " ", "reader");
      caption.append(value);
      notes.push(period + ': ' + value);
    }
    const contribution = add(item, 'div', '', 'effect');
    add(contribution, 'b', pp(row.contribution));
    add(contribution, 'p', 'Contribution');
    notes.push('Contribution: ' + pp(row.contribution), '');
  }
  notes.push('pp = percentage points. Descriptive comparison only. Check cohort definitions, sample size and observation windows.', '', 'Input CSV', csv);
  brief = notes.join('\n');
  current = csv;
}

function editing(open) {
  get('editor').hidden = !open;
  get('report').hidden = open;
  get('edit').hidden = open;
  get('save').hidden = open;
  put('error', '');
  get('file').value = '';
  get('counts').value = current;
  get(open ? 'counts' : 'headline').focus();
}
get('edit').onclick = () => editing(true);
get('cancel').onclick = () => editing(false);
get('example').onclick = () => {
  get('counts').value = sample;
  get('file').value = '';
  put('error', '');
};
get('file').onchange = async event => {
  const file = event.target.files[0];
  if (!file) return;
  get('run').disabled = true;
  try {
    if (file.size > 64000) throw Error('File exceeds 64 KB.');
    const csv = await file.text();
    if (get('file').files[0] !== file) return;
    get('counts').value = csv;
    put('error', '');
  } catch (err) {
    get('counts').value = '';
    put('error', err.message);
  } finally {
    get('run').disabled = false;
  }
};
get('run').onclick = () => {
  try {
    render(get('counts').value);
    editing(false);
  } catch (err) {
    put('error', err.message);
  }
};
get('save').onclick = () => {
  const link = document.createElement('a');
  link.href = URL.createObjectURL(new Blob([brief], {type:'text/plain;charset=utf-8'}));
  link.download = 'activation-review.txt';
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 30000);
};
render(sample);
