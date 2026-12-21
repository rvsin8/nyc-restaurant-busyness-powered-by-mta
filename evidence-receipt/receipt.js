(() => {
  const table = document.getElementById('rows');
  const order = document.getElementById('order');
  const body = table.tBodies[0];
  const original = [...body.rows];
  const keys = {proxy:['archived', -1], count:['count', -1], distance:['distance', 1]};
  order.addEventListener('change', () => {
    const [key, direction] = keys[order.value];
    const rows = [...original].sort((a, b) => direction * (Number(a.dataset[key]) - Number(b.dataset[key])));
    for (const row of rows) body.append(row);
    document.getElementById('change').textContent = 'Sample ordered by ' + order.selectedOptions[0].textContent + '.';
  });
  document.getElementById('controls').hidden = false;
})();
