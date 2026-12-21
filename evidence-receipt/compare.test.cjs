const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const archived = fs.readFileSync('rows.tsv','utf8').trim().split('\n').slice(1).map(x=>x.split('\t'));
const script = fs.readFileSync('compare.js','utf8');
function setup(hash='') {
  function el() {
    return { hidden:true, value:'', textContent:'', events:{},
      addEventListener(k,fn){this.events[k]=fn;}, focus(){this.focused=true;} };
  }
  const rows=archived.map(([id,name,station,count,distance,score])=>({
    dataset:{id,count,distance,archived:score},
    querySelector:q=>q==='th'?{firstChild:{textContent:name}}:{textContent:station},
  }));
  const ids = new Map();
  const get = k => { if (!ids.has(k)) ids.set(k,el()); return ids.get(k); };
  get('rows').tBodies=[{rows}];
  const win = el();
  win.location = new URL('http://127.0.0.1/index.html'+hash);
  win.history={replaceState(_a,_b,u){win.location=new URL(u);}};
  win.print=()=>{win.printed=true;};
  const classes=new Set();
  const body={classList:{add:k=>classes.add(k),remove:k=>classes.delete(k)}};
  vm.runInNewContext(script,{document:{getElementById:get,body},window:win,URL,Intl});
  return {get,win,classes};
}

test('archived presets distinguish reversal from same-station matched arithmetic',()=>{
  const {get,win,classes}=setup();
  assert.equal(get('comparison-result').hidden,true);
  get('opposing').events.click();
  assert.match(get('comparison-headline').textContent,/Chelsea.*7\.274 higher/);
  assert.match(get('pair-explain').textContent,/Guantanamera has the larger station sum/);
  assert.equal(get('a-count').textContent,'961');
  assert.equal(get('b-count').textContent,'1,750');
  assert.equal(win.location.hash,'#compare/89/38');
  assert.ok(classes.has('print-complete'));
  get('print-comparison').events.click();
  assert.equal(win.printed,true);
  get('matched').events.click();
  assert.match(get('pair-context').textContent,/Matched station/);
  assert.match(get('pair-explain').textContent,/identical/);
  assert.equal(get('b-distance').textContent,'115.21');
  assert.equal(win.location.hash,'#compare/89/254');
});

test('links reproduce valid pairs and stale receipts disappear on changes',()=>{
  const {get,win,classes}=setup('#compare/38/89');
  assert.equal(get('a-name').textContent,'Guantanamera');
  assert.equal(get('comparison-result').hidden,false);
  get('restaurant-b').value='38';
  get('restaurant-b').events.change();
  assert.equal(win.location.hash,'');
  assert.equal(get('comparison-result').hidden,true);
  assert.ok(!classes.has('print-complete'));
  get('comparison-form').events.submit({preventDefault(){}});
  assert.match(get('compare-error').textContent,/two different/);
  assert.equal(get('comparison-result').hidden,true);
});

test('all 90 ordered pairs replay exact archived counts and rankings',()=>{
  const {get}=setup('#compare/999/89');
  assert.equal(get('comparison-result').hidden,true);
  for(const a of archived) for(const b of archived) {
    if(a[0]===b[0])continue;
    get('restaurant-a').value=a[0];
    get('restaurant-b').value=b[0];
    get('comparison-form').events.submit({preventDefault(){}});
    assert.equal(get('a-name').textContent,a[1]);
    assert.equal(get('a-proxy').textContent,Number(a[5]).toFixed(3));
    assert.equal(get('b-proxy').textContent,Number(b[5]).toFixed(3));
    assert.ok(get('comparison-headline').textContent.startsWith(Number(a[5])>Number(b[5])?a[1]:b[1]));
  }
});
