/* Фильтрация и сортировка каталога без перезагрузки страницы (ПР 2). */
"use strict";

(function initCatalog() {
  const form = document.getElementById("catalog-filter");
  const grid = document.getElementById("catalog-grid");
  const empty = document.getElementById("catalog-empty");
  if (!form || !grid) return;

  function applyFilter() {
    const category = form.category.value;
    const brand = form.brand.value;
    const maxPrice = Number(form.maxprice.value) || Infinity;
    const sort = form.sort.value;

    let list = COMPONENTS.filter(
      (c) =>
        (!category || c.category === category) &&
        (!brand || c.brand === brand) &&
        c.price <= maxPrice
    );

    const sorters = {
      "price-asc": (a, b) => a.price - b.price,
      "price-desc": (a, b) => b.price - a.price,
      name: (a, b) => a.name.localeCompare(b.name, "ru"),
      popular: (a, b) => a.id - b.id,
    };
    list.sort(sorters[sort] || sorters.popular);

    grid.replaceChildren(...list.map(renderCard));
    empty.hidden = list.length > 0;
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    applyFilter();
  });
  form.addEventListener("input", applyFilter);

  applyFilter(); // первичная отрисовка из JS-массива
})();
