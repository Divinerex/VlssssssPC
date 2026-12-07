/* Страница одного товара: данные с сервера по ?id= (ПР 3). */
"use strict";

(function initProductPage() {
  const root = document.getElementById("product-root");
  if (!root) return;

  const id = Number(new URLSearchParams(location.search).get("id"));

  function render(component) {
    document.title = component.name + " — VlssssssPc";
    const specRows = Object.entries(component.specs)
      .map(([k, v]) => `<tr><th>${k}</th><td>${v}</td></tr>`)
      .join("");
    const thumbs = (component.gallery || [])
      .map((g) => `<img class="photo-thumb" src="${g}" alt="Дополнительное фото: ${component.name}" loading="lazy">`)
      .join("");
    const thumbsBlock = thumbs ? `<div class="gallery-thumbs">${thumbs}</div>` : "";
    root.innerHTML = `
      <nav class="breadcrumbs" aria-label="Хлебные крошки"><a href="index.html">Главная</a> / <a href="catalog.html">Каталог</a> / ${component.name}</nav>
      <div class="product-layout">
        <div class="product-gallery">
          <img id="product-photo" src="${component.image}" alt="${component.name} — фото ${CATEGORIES[component.category].toLowerCase()}">
          ${thumbsBlock}
        </div>
        <article>
          <span class="cat badge">${CATEGORIES[component.category]} · ${component.brand}</span>
          <h1>${component.name}</h1>
          <p class="price price-lg">${formatPrice(component.price)}</p>
          <p>${component.description}</p>
          <div class="actions-row actions">
            <button class="btn" data-add-to-build="${component.id}" data-category="${component.category}">Добавить в сборку</button>
            <a class="btn btn-secondary" href="configurator.html">Перейти в конфигуратор</a>
          </div>
          <h2>Характеристики</h2>
          <div class="table-wrap"><table class="spec-table">${specRows}</table></div>
        </article>
      </div>`;
  }

  loadComponent(id)
    .then((c) => { render(c); syncBuildButtons(); })
    .catch((error) => {
      root.innerHTML = `<div class="empty-state state-offset">
        <h1>Товар не найден</h1>
        <p>${error.message}</p>
        <p><a class="btn" href="catalog.html">Вернуться в каталог</a></p></div>`;
    });
})();
