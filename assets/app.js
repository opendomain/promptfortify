// Copy buttons for the install commands. The homepage has no other script.
for (const button of document.querySelectorAll('[data-copy]')) {
  button.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(document.getElementById(button.dataset.copy).textContent); button.textContent = 'Copied'; }
    catch { button.textContent = 'Select and copy manually'; }
    setTimeout(() => { button.textContent = 'Copy'; }, 1800);
  });
}
