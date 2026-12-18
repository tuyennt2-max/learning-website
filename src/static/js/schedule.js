const rows = document.querySelector('#slots');
const count = document.querySelector('#id_slots-TOTAL_FORMS');
function setup(row) {
  const day = row.querySelector('select');
  const date = row.querySelector('input[type=date]');
  const remove = row.querySelector('input[type=checkbox]');
  function toggle() {
    date.parentElement.hidden = day.value !== 'date';
    date.disabled = date.parentElement.hidden || remove.checked;
  }
  day.onchange = toggle;
  row.querySelector('button').onclick = () => {
    remove.checked = true;
    row.hidden = true;
    toggle();
  };
  toggle();
}
rows.querySelectorAll('.slot').forEach(setup);
function addSlot() {
  const html = document.querySelector('#blank-slot').innerHTML.replaceAll('__prefix__', count.value);
  rows.insertAdjacentHTML('beforeend', html);
  count.value = Number(count.value) + 1;
  setup(rows.lastElementChild);
}
if (!rows.children.length) addSlot();
document.querySelector('#add-slot').onclick = () => {
  addSlot();
  rows.lastElementChild.querySelector('select').focus();
};
