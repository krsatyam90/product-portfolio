// Dependency-free logic test. This tiny DOM stub does not assess layout.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const html = fs.readFileSync(__dirname + '/index.html', 'utf8');
const elements = {};
for (const [,id] of html.matchAll(/id="([^"]+)"/g)) {
  elements[id] = {id, setAttribute(k,v){this[k]=v}};
}
const flags = ['offline','access','closed','missing'];
const document = {getElementById:id=>elements[id],
  querySelectorAll:()=>flags.map(id=>elements[id])};
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0], {document});
for (let mask=0;mask<16;mask++) {
  flags.forEach((id,i)=>elements[id].checked=Boolean(mask & (1<<i)));
  for (const age of [10,11]) {
    elements.age.value=age;
    document.oninput();
    const show = mask<2 && age<=10;
    assert.equal(elements.gate.textContent==='Exit B',show);
    assert.equal(Boolean(elements.trail.d),show);
    assert.equal(elements.sync.disabled,Boolean(mask&1));
    if(mask&2) assert.match(elements.cue.textContent,/step-free/);
    if(mask&4) assert.match(elements.cue.textContent,/closure/);
  }
}
elements.reset.onclick();
assert.equal(elements.offline.checked,true);
assert.equal(elements.gate.textContent,'Exit B');
elements.offline.checked=false;
elements.age.value=30;
document.oninput();
elements.sync.onclick();
assert.equal(elements.age.value,0);
assert.equal(elements.gate.textContent,'Exit B');
console.log('Passed 32 states plus reset and refresh.');

const note = require('./trip.js');
const trip = {label:'Library', savedAt:1};
assert.match(note(trip,600000),/Library/);
assert.doesNotMatch(note(trip,600001),/Library/);
assert.doesNotMatch(note(trip,0),/Library/);
