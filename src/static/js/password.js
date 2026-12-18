document.querySelectorAll('.password-entry button').forEach(button => {
  const input = document.getElementById(button.getAttribute('aria-controls'));
  function updateLabel() {
    button.textContent = input.type === 'password' ? 'Hiện' : 'Ẩn';
    button.setAttribute('aria-label', button.textContent + ' ' + input.labels[0].textContent.toLowerCase());
  }
  button.hidden = false;
  updateLabel();
  button.addEventListener('click', () => {
    input.type = input.type === 'password' ? 'text' : 'password';
    updateLabel();
  });
});
