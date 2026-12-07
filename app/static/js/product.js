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
    const photos = [component.image, ...(component.gallery || [])];
    const thumbs = (component.gallery || [])
      .map((g, i) => `<img class="photo-thumb" src="${g}" data-idx="${i + 1}" alt="Дополнительное фото: ${component.name}" loading="lazy">`)
      .join("");
    const thumbsBlock = thumbs ? `<div class="gallery-thumbs">${thumbs}</div>` : "";
    const navBlock = photos.length > 1 ? `
          <button class="gallery-nav gallery-prev" type="button" aria-label="Предыдущее фото">‹</button>
          <button class="gallery-nav gallery-next" type="button" aria-label="Следующее фото">›</button>
          <span class="gallery-counter" aria-hidden="true">1/${photos.length}</span>` : "";
    root.innerHTML = `
      <nav class="breadcrumbs" aria-label="Хлебные крошки"><a href="index.html">Главная</a> / <a href="catalog.html">Каталог</a> / ${component.name}</nav>
      <div class="product-layout">
        <div class="product-gallery">
          <div class="gallery-main" id="gallery-main">
            <img id="product-photo" src="${component.image}" alt="${component.name} — фото ${CATEGORIES[component.category].toLowerCase()}">
            ${navBlock}
          </div>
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

    initGallery(photos);
  }

  /* Галерея: стрелки, миниатюры, клавиши ← → и свайп на телефоне */
  function initGallery(photos) {
    if (photos.length < 2) return;
    let cur = 0;
    const main = document.getElementById("product-photo");
    const counter = root.querySelector(".gallery-counter");
    const box = document.getElementById("gallery-main");

    function showPhoto(i) {
      cur = (i + photos.length) % photos.length;
      main.src = photos[cur];
      main.alt = `Фото ${cur + 1} из ${photos.length}`;
      if (counter) counter.textContent = `${cur + 1}/${photos.length}`;
      root.querySelectorAll(".photo-thumb")
        .forEach((t) => t.classList.toggle("active", Number(t.dataset.idx) === cur));
    }

    const prev = root.querySelector(".gallery-prev");
    const next = root.querySelector(".gallery-next");
    if (prev) prev.addEventListener("click", () => showPhoto(cur - 1));
    if (next) next.addEventListener("click", () => showPhoto(cur + 1));
    root.querySelectorAll(".photo-thumb")
      .forEach((t) => t.addEventListener("click", () => showPhoto(Number(t.dataset.idx))));

    /* листание стрелками клавиатуры (когда курсор не в поле ввода) */
    document.addEventListener("keydown", (event) => {
      const tag = event.target && event.target.tagName;
      if (tag === "INPUT" || tag === "TEXTAREA") return;
      if (event.key === "ArrowLeft") showPhoto(cur - 1);
      if (event.key === "ArrowRight") showPhoto(cur + 1);
    });

    /* свайп влево/вправо на сенсорных экранах */
    let touchX = null;
    box.addEventListener("touchstart", (event) => {
      touchX = event.changedTouches[0].clientX;
    }, { passive: true });
    box.addEventListener("touchend", (event) => {
      if (touchX === null) return;
      const dx = event.changedTouches[0].clientX - touchX;
      if (Math.abs(dx) > 40) showPhoto(cur + (dx < 0 ? 1 : -1));
      touchX = null;
    }, { passive: true });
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
