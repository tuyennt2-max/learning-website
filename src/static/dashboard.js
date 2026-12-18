const all = selector => [...document.querySelectorAll(selector)];

function filterRows(rows, field, value, message) {
  rows.forEach(row => { row.hidden = Boolean(value && row.dataset[field] !== value); });
  document.querySelector(message).hidden = !rows.length || rows.some(row => !row.hidden);
}

const modes = document.querySelector('#classes select');
const rooms = all('[data-mode]');
modes.hidden = rooms.length === 0;
modes.onchange = () => filterRows(rooms, 'mode', modes.value, '#no-match');

function highlight() {
  if (location.hash === "#archived") document.querySelector("#archived")?.setAttribute("open", "");
  all('nav a').forEach(link => {
    if (link.hash === (location.hash || '#overview')) link.setAttribute('aria-current', 'location');
    else link.removeAttribute('aria-current');
  });
}
window.addEventListener('hashchange', highlight);
highlight();

const compact = window.matchMedia('(max-width: 760px)');
const info = document.querySelector('.event-info');
all('.event[href="#classes"]').forEach(event => {
  event.addEventListener('click', click => {
    if (!compact.matches) return;
    click.preventDefault();
    const link = document.createElement('a');
    link.href = event.href;
    link.textContent = event.title + ' →';
    info.replaceChildren(link);
    info.hidden = false;
  });
});
compact.addEventListener('change', () => { info.hidden = true; });

const accountMenu = document.querySelector('.account-menu');
if (accountMenu) {
  document.addEventListener('click', event => {
    if (!accountMenu.contains(event.target)) accountMenu.open = false;
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && accountMenu.open) {
      accountMenu.open = false;
      accountMenu.querySelector('summary').focus();
    }
  });
}
