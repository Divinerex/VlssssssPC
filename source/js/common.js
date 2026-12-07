/* Общие helpers и «Добавить в сборку» (ПР 2). */
"use strict";

function formatPrice(value) {
  return value.toLocaleString("ru-RU") + " ₽";
}

function findComponent(id) {
  return COMPONENTS.find((c) => c.id === Number(id));
}

function renderCard(component) {
  const article = document.createElement("article");
  article.className = "card";
  article.dataset.category = component.category;
  article.dataset.brand = component.brand;
  article.dataset.price = component.price;
  article.innerHTML = `
    <div class="thumb"><img src="${component.image}" alt="${component.name} — ${CATEGORIES[component.category]}" loading="lazy"></div>
    <span class="cat">${CATEGORIES[component.category]}</span>
    <h3><a href="product-${component.id}.html">${component.name}</a></h3>
    <p class="short">${component.short}</p>
    <div class="row"><span class="price">${formatPrice(component.price)}</span>
      <button class="btn btn-small" data-add-to-build="${component.id}">В сборку</button></div>`;
  return article;
}

/* Состояние сборки в localStorage: { cpu: id, gpu: id, ... } */
const BUILD_KEY = "forgepc-build";

function getBuild() {
  try {
    return JSON.parse(localStorage.getItem(BUILD_KEY)) || {};
  } catch {
    return {};
  }
}

function setBuild(build) {
  localStorage.setItem(BUILD_KEY, JSON.stringify(build));
}

function buildTotal() {
  const build = getBuild();
  return Object.values(build).reduce((sum, id) => sum + (findComponent(id)?.price || 0), 0);
}

/* Кнопки «В сборку» на любой странице (делегирование событий) */
document.addEventListener("click", (event) => {
  const button = event.target.closest("[data-add-to-build]");
  if (!button) return;
  const component = findComponent(button.dataset.addToBuild);
  if (!component) return;
  const build = getBuild();
  build[component.category] = component.id;
  setBuild(build);
  button.textContent = "✓ В сборке";
  setTimeout(() => (button.textContent = "В сборку"), 1500);
});

/* Галерея товара: клик по миниатюре меняет главное фото */
document.addEventListener("click", (event) => {
  const thumb = event.target.closest(".photo-thumb");
  if (!thumb) return;
  const main = document.getElementById("product-photo");
  if (!main) return;
  main.src = thumb.src;
  main.alt = thumb.alt;
  document.querySelectorAll(".photo-thumb").forEach((t) => t.classList.toggle("active", t === thumb));
});
