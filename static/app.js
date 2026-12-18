/** Lightweight browser interactions. Validation and all sensitive rules remain on Django. */
(() => {
  const boxes = [...document.querySelectorAll('.meal-check')];
  const totalLabel = document.querySelector('.selection-count');

  function updateSelection() {
    if (!totalLabel) return;
    const selected = boxes.filter((box) => box.checked);
    const total = selected.reduce((sum, box) => {
      const price = box.closest('.meal-card')?.querySelector('.meal-top strong')?.textContent ?? '0';
      return sum + (Number(price.replace(',', '.').replace(/[^0-9.]/g, '')) || 0);
    }, 0);
    totalLabel.textContent = `${selected.length} repas sélectionné${selected.length === 1 ? '' : 's'} · ${total.toFixed(2).replace('.', ',')} Dhs`;
  }

  boxes.forEach((box) => box.addEventListener('change', updateSelection));
  document.querySelectorAll('[data-select-meals]').forEach((button) => {
    button.addEventListener('click', () => {
      boxes.filter((box) => button.dataset.selectMeals === 'none' || !box.disabled)
        .forEach((box) => { box.checked = button.dataset.selectMeals === 'all'; });
      updateSelection();
    });
  });
  document.querySelectorAll('[data-confirm]').forEach((button) => {
    button.addEventListener('click', (event) => {
      if (!window.confirm(button.dataset.confirm)) event.preventDefault();
    });
  });
})();
