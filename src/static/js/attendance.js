const roll = document.querySelector('#roll');
const selects = [...roll.querySelectorAll('select')];
const bulk = document.querySelector('#present');
const search = document.querySelector('#find-row');
const rows = [...roll.querySelectorAll('.roll-row')];
const folded = text => text.toLowerCase().normalize('NFD').replace(/\p{M}/gu, '').replaceAll('đ','d').trim();
let dirty = false;
function summarize(){
  const counts = new Map();
  for (const select of selects) {
    select.dataset.state = select.value;
    const label = select.selectedOptions[0].text;
    counts.set(label, (counts.get(label) || 0) + 1);
  }
  document.querySelector('#totals').textContent = [...counts].map(([k,n])=>k+' · '+n).join('    /    ');
  bulk.disabled = !selects.some(s => !s.value);
}
function markDirty(){
  dirty = true;
  document.querySelector('#dirty').textContent = 'Có thay đổi chưa lưu';
}
bulk.hidden = false;
bulk.onclick = () => {
  for (const select of selects) if (!select.value) select.value = 'present';
  markDirty();
  summarize();
};
search.oninput = () => {
  for (const row of rows) row.hidden = !folded(row.querySelector('legend').textContent).includes(folded(search.value));
  bulk.hidden = !!search.value;
  document.querySelector('#empty-roll').hidden = rows.some(row => !row.hidden);
};
roll.addEventListener('input', e => {
  if (e.target !== search) markDirty();
  if (e.target.tagName === 'SELECT') summarize();
});
roll.addEventListener('invalid', () => {search.value=''; search.oninput();}, true);
window.addEventListener('beforeunload', e => {
  if (dirty) { e.preventDefault(); e.returnValue = true; }
});
roll.onsubmit = () => { dirty = false; };
summarize();
