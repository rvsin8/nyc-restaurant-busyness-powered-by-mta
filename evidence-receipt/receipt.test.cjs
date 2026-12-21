const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

const archived = fs.readFileSync('rows.tsv', 'utf8').trim().split('\n').slice(1).map(x=>x.split('\t'));
const page = fs.readFileSync('index.html', 'utf8');
const attrs = [...page.matchAll(/<tr data-id="[^"]+" data-count="([^"]+)" data-distance="([^"]+)" data-archived="([^"]+)">/g)];
test('generated page matches every row in the archived TSV', () => {
  assert.equal(attrs.length, 10);
  assert.deepEqual(attrs.map(m => m.slice(1).map(Number)), archived.map(f => f.slice(3).map(Number)));
  assert.equal((page.match(/<th scope="row">/g) ?? []).length, archived.length);
  assert.match(page, /No ground-truth restaurant busyness is shown/);
});

test('entry script reorders the same records and announces each state', () => {
  const rows = attrs.map((row, i) => ({index:i, dataset:{count:row[1], distance:row[2], archived:row[3]}}));
  const body = {rows, append(row){ this.rows.splice(this.rows.indexOf(row), 1); this.rows.push(row); }};
  const order = {value:'proxy', selectedOptions:[{textContent:'Archived proxy, high first'}], addEventListener(type, action){ assert.equal(type, 'change'); this.change = action; }};
  const ids = {rows:{tBodies:[body]}, order, controls:{hidden:true}, change:{}};
  vm.runInNewContext(page.match(/<script>([\s\S]*?)<\/script>/)[1], {document:{getElementById:id=>ids[id]}});
  assert.equal(ids.controls.hidden, false);
  const check = (value, label, key, dir) => {
    order.value = value;
    order.selectedOptions[0].textContent = label;
    order.change();
    assert.equal(body.rows.length, 10);
    assert.equal(new Set(body.rows.map(r=>r.index)).size, 10);
    assert.equal(ids.change.textContent, 'Sample ordered by ' + label + '.');
    for (let i = 1; i < body.rows.length; i++) {
      assert.ok(dir*(Number(body.rows[i-1].dataset[key]) - Number(body.rows[i].dataset[key])) <= 0);
    }
  };
  check('count','Station sum, high first','count',-1);
  assert.equal(body.rows[0].index, 8);
  check('distance','Distance, near first','distance',1);
  assert.equal(body.rows[0].index, 4);
  check('proxy','Archived proxy, high first','archived',-1);
  assert.equal(body.rows[0].index, 0);
});
