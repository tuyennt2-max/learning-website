const search = document.querySelector('#roster-search');
const normalize = value => value.trim().toLowerCase().normalize('NFD').replace(/\p{M}/gu, '').replaceAll('đ', 'd');
const room = document.querySelector('#filter-room');
const rows = Array.from(document.querySelectorAll('#roster li'), row => ({
  row, text: normalize(row.querySelector('div').textContent + ' ' + row.dataset.phone)
}));
function filterStudents() {
  const term = normalize(search.value);
  let matches = 0;
  for (const {row, text} of rows) {
    const target = room?.value ? row.querySelector('[data-class="' + room.value + '"]') : row.querySelector('[data-class]');
    row.hidden = !text.includes(term) || Boolean(room?.value && !target);
    const name = row.querySelector('.student-name');
    if (name && target) name.href = target.href;
    if (!row.hidden) matches++;
  }
  document.querySelector('#no-student').hidden = matches > 0;
}
room?.addEventListener('change', filterStudents);
search.addEventListener('input', filterStudents);
window.addEventListener("pageshow", filterStudents);
filterStudents();
