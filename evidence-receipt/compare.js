(() => {
  'use strict';
  const get = id => document.getElementById(id);
  const records = new Map([...get('rows').tBodies[0].rows].map(row => [
    row.dataset.id,
    {
      station: row.querySelector('small').textContent,
      name: row.querySelector('th').firstChild.textContent,
      count: +row.dataset.count,
      distance: +row.dataset.distance,
      score: +row.dataset.archived,
    },
  ]));
  const a = get('restaurant-a');
  const b = get('restaurant-b');
  const oppositePair = ['89', '38'];
  const sameStationPair = ['89', '254'];
  const result = get('comparison-result');
  const numeric = new Intl.NumberFormat('en-US',{maximumFractionDigits:2});
  const display = (tag, row) => {
    get(tag+'-name').textContent = row.name;
    get(tag+'-station').textContent = row.station;
    get(tag+'-count').textContent = numeric.format(row.count);
    get(tag+'-distance').textContent = numeric.format(row.distance);
    get(tag+'-proxy').textContent = row.score.toFixed(3);
    get(tag+'-math').textContent = numeric.format(row.count)+' ÷ ('+row.distance.toFixed(6)+' + 50)';
  };
  function readPair() {
    const p = window.location.hash.match(/^#compare\/(\d+)\/(\d+)$/);
    if (!p || !records.has(p[1]) || !records.has(p[2]) || p[1] === p[2]) return null;
    return p.slice(1);
  }
  function remember() {
    const url = new URL(window.location.href);
    url.hash = 'compare/'+a.value+'/'+b.value;
    if (url.href === window.location.href) return;
    try { window.history.replaceState(null, '', url); }
    catch { window.location.hash = url.hash; }
  }
  function hideResult() {
    result.hidden = true;
    document.body.classList.remove('print-complete');
    get('compare-error').textContent = '';
    if (readPair()) {
      const url = new URL(window.location.href);
      url.hash = '';
      try { window.history.replaceState(null, '', url); } catch { window.location.hash = ''; }
    }
  }
  function reveal(focus, save) {
    const left = records.get(a.value), right = records.get(b.value);
    if (!left || !right || left === right) {
      hideResult();
      get('compare-error').textContent = 'Choose two different restaurants before comparing.';
      return;
    }
    get('compare-error').textContent = '';
    const gap = Math.abs(left.score-right.score).toFixed(3);
    const scoreLeader = left.score > right.score ? left : right;
    const stationLeader = left.count > right.count ? left : right;
    const sameStation = left.station === right.station && left.count === right.count;
    const equalScore = left.score === right.score;
    get('comparison-headline').textContent = equalScore
      ? 'The two saved proxy scores tie.'
      : scoreLeader.name+' scores '+gap+' higher.';
    get('pair-context').textContent = sameStation
      ? 'Matched station: both rows use the same archived station label and ridership sum.'
      : 'Different station signals: this pair does not hold the station fixed.';
    let explain;
    if (equalScore) {
      explain = 'A tie in rounded archived scores says nothing about differences in actual customer demand.';
    } else if (sameStation) {
      explain = 'The numerator is identical. A shorter listed distance makes the denominator smaller, which raises the formula score. This is a property of the score, not evidence that either restaurant is busier.';
    } else if (left.count !== right.count && stationLeader !== scoreLeader) {
      explain = stationLeader.name+' has the larger station sum, but loses the formula comparison. A larger numerator does not always offset the distance penalty. No actual wait time was measured.';
    } else {
      explain = 'Both the station sum and the distance can affect the score. In a cross-station comparison, the notebook does not isolate either as a cause of restaurant demand.';
    }
    get('pair-explain').textContent = explain;
    display('a', left); display('b', right);
    result.hidden = false;
    document.body.classList.add('print-complete');
    if (save) remember();
    if (focus) result.focus();
  }
  function choose(values) { [a.value,b.value]=values; }
  get('opposing').addEventListener('click', () => { choose(oppositePair); reveal(true,true); });
  get('matched').addEventListener('click', () => { choose(sameStationPair); reveal(true,true); });
  for (const field of [a,b]) field.addEventListener('change',hideResult);
  get('comparison-form').addEventListener('submit', e=>{ e.preventDefault(); reveal(true,true); });
  get('print-comparison').addEventListener('click',()=>{ if (!result.hidden) window.print(); });
  window.addEventListener('hashchange',()=>{ const p=readPair(); if(p){choose(p);reveal(false,false);}else hideResult(); });
  const initial=readPair();
  choose(initial || oppositePair);
  get('compare').hidden = false;
  if(initial) reveal(false,false);
})();
