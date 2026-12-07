/* Каталог: данные приходят с сервера /api/components (ПР 3). */
"use strict";

(function initCatalog() {
  const form = document.getElementById("catalog-filter");
  const grid = document.getElementById("catalog-grid");
  const empty = document.getElementById("catalog-empty");
  if (!form || !grid) return;

  async function applyFilter() {
    grid.setAttribute("aria-busy", "true");
    try {
      const list = await loadComponents({
        category: form.category.value,
        brand: form.brand.value,
        max_price: Number(form.maxprice.value) || 0,
        sort: form.sort.value,
      });
      grid.replaceChildren(...list.map(renderCard));
      syncBuildButtons();
      empty.hidden = list.length > 0;
    } catch (error) {
      empty.hidden = false;
      empty.textContent = "Не удалось загрузить каталог: " + error.message;
    } finally {
      grid.removeAttribute("aria-busy");
    }
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    applyFilter();
  });
  form.addEventListener("input", applyFilter);

  applyFilter();
})();
