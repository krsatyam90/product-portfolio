const test = require('node:test');
const assert = require('node:assert/strict');
const {compare, header} = require('./analysis.js');
const run = body => compare(header + '\n' + body);
const close = (a,b) => assert.ok(Math.abs(a-b) < 1e-12);

test('more invited users mask a drop in both groups', () => {
  const out = run('Invited,200,160,700,525\nOther,800,240,300,75');
  assert.equal(out.reversal, true);
  close(out.start,.4);
  close(out.end,.6);
  close(out.within,-.05);
  close(out.mix,.25);
  close(out.rows[0].contribution,-.04);
});
test('changing only shares leaves fixed rate alone', () => {
  const out = run('A,10,10,90,90\r\nB,90,0,10,0');
  close(out.mix,.8);
  close(out.within,0);
  assert.equal(out.reversal,false);
});
test('one cohort with changing size', () => {
  const out = run('ಬೆಂಗಳೂರು,4,1,10,8');
  close(out.mix,0);
  close(out.within,.55);
});
test('contributions reconcile with independently weighted mix across 500 cases', () => {
  for (let n=1; n<=500; n++) {
    const a = n % 11, b = n % 21;
    const out = run('A,10,5,20,'+b+'\nB,30,3,10,'+a);
    close(out.mix,(20/30 - .25)*b/20 + (10/30 - .75)*a/10);
    close(out.delta,out.mix + out.rows.reduce((s,r) => s+r.contribution,0));
  }
});
for (const body of ['', 'A,0,0,1,1','A,2,1,0,0','A,1,2,2,2','A,1,1,3,4',
  'A,1,,2,2','A,1,-1,2,1','A,2,1.1,3,1','A,1,1,2,1\na,1,1,2,1',
  '<img>,1,1,2,1','A,1,2','A,1e9,1,2,1','"A,B",2,1,2,1']) {
  test('reject invalid input ' + JSON.stringify(body), () => assert.throws(() => run(body)));
}
test('reject oversized tables and wrong headers', () => {
  assert.throws(() => run('x'.repeat(64001)), /64,000/);
  assert.throws(() => run(Array(201).fill('A,1,1,1,1').join('\n')), /200/);
  assert.throws(() => compare('segment,after,before'), /header/);
});
