/* Общие helpers ПР 3: цены, сборка в localStorage, «В сборку», чип пользователя. */
"use strict";

const CATEGORIES = {
  cpu: "Процессор",
  motherboard: "Материнская плата",
  ram: "Оперативная память",
  gpu: "Видеокарта",
  ssd: "Накопитель",
  psu: "Блок питания",
  case: "Корпус",
  cooler: "Кулер",
};

const CATEGORY_ORDER = ["cpu", "motherboard", "ram", "gpu", "ssd", "psu", "case", "cooler"];

function formatPrice(value) {
  return Number(value).toLocaleString("ru-RU") + " ₽";
}

/* Все id в сборке плоским списком: {cpu: 1, ssd: [5, 6]} → [1, 5, 6].
   Старые сборки могли хранить ssd одним числом — это тоже учитываем. */
function buildIds(build) {
  return Object.values(build).flatMap((v) => (Array.isArray(v) ? v : [v])).map(Number).filter(Boolean);
}

function renderCard(component) {
  const inBuild = buildIds(getBuild()).includes(component.id);
  const article = document.createElement("article");
  article.className = "card";
  article.dataset.category = component.category;
  article.dataset.href = `product.html?id=${component.id}`;
  article.setAttribute("role", "link");
  article.setAttribute("tabindex", "0");
  article.setAttribute("aria-label", component.name + " — открыть карточку товара");
  article.innerHTML = `
    <div class="thumb"><img src="${component.image}" alt="${component.name} — ${CATEGORIES[component.category]}" loading="lazy"></div>
    <span class="cat">${CATEGORIES[component.category]}</span>
    <h3><a href="product.html?id=${component.id}">${component.name}</a></h3>
    <p class="short">${component.short}</p>
    <div class="row"><span class="price">${formatPrice(component.price)}</span>
      <button class="btn btn-small" data-add-to-build="${component.id}">${inBuild ? "✓ В сборке" : "В сборку"}</button></div>`;
  return article;
}

/* Подсветка всех кнопок «В сборку»: вызывать после любого изменения сборки
   и после динамического рендера карточек/страницы товара. */
function syncBuildButtons() {
  const ids = new Set(buildIds(getBuild()));
  document.querySelectorAll("[data-add-to-build]").forEach((btn) => {
    const active = ids.has(Number(btn.dataset.addToBuild));
    btn.textContent = active ? "✓ В сборке" : "В сборку";
    btn.classList.toggle("btn-in-build", active);
    btn.setAttribute("aria-pressed", active ? "true" : "false");
  });
}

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

function buildTotal(components) {
  return buildIds(getBuild()).reduce((sum, id) => {
    const c = components.find((x) => x.id === id);
    return sum + (c ? c.price : 0);
  }, 0);
}

/* Клик по карточке целиком открывает товар (кроме кликов по кнопкам и ссылкам) */
document.addEventListener("click", (event) => {
  const card = event.target.closest(".card[data-href]");
  if (!card || event.target.closest("a, button")) return;
  location.href = card.dataset.href;
});
document.addEventListener("keydown", (event) => {
  if (event.key !== "Enter" && event.key !== " ") return;
  const card = event.target.closest && event.target.closest(".card[data-href]");
  if (!card || event.target.closest("a, button")) return;
  event.preventDefault();
  location.href = card.dataset.href;
});

/* Кнопки «В сборку» на любой странице: добавить / убрать из сборки */
document.addEventListener("click", (event) => {
  const button = event.target.closest("[data-add-to-build]");
  if (!button) return;
  event.stopPropagation();
  const id = Number(button.dataset.addToBuild);
  const build = getBuild();
  const card = button.closest(".card");
  const category = button.dataset.category || (card ? card.dataset.category : null);
  if (!category) return;
  const already = buildIds(build).includes(id);
  if (already) {
    /* повторный клик убирает именно эту позицию (из массива SSD тоже) */
    for (const [k, v] of Object.entries(build)) {
      if (Array.isArray(v)) {
        build[k] = v.map(Number).filter((x) => x !== id);
        if (build[k].length === 0) delete build[k];
      } else if (Number(v) === id) {
        delete build[k];
      }
    }
  } else if (category === "ssd") {
    /* накопителей в сборке может быть несколько */
    build.ssd = [...(Array.isArray(build.ssd) ? build.ssd : []), id];
  } else {
    build[category] = id; // одна позиция на категорию
  }
  setBuild(build);
  syncBuildButtons();
  document.dispatchEvent(new CustomEvent("build:changed"));
});

/* Галерея товара обрабатывается в js/product.js (стрелки, миниатюры, свайп) */

/* Чип пользователя в шапке: вход/выход */
async function renderUserChip() {
  const chip = document.getElementById("user-chip");
  if (!chip) return;
  const token = localStorage.getItem("forgepc-token");
  if (!token) {
    chip.innerHTML = '<a class="btn btn-small btn-secondary" href="auth.html">Войти</a>';
    return;
  }
  try {
    const me = await apiRequest("/me");
    chip.innerHTML = `<span>Привет, <strong>${me.username}</strong></span>
      <a class="btn btn-small btn-secondary" href="account.html">Мои сборки</a>
      <button class="btn btn-small btn-danger" id="logout-btn" type="button">Выйти</button>`;
    document.getElementById("logout-btn").addEventListener("click", () => {
      localStorage.removeItem("forgepc-token");
      location.reload();
    });
  } catch {
    localStorage.removeItem("forgepc-token");
    chip.innerHTML = '<a class="btn btn-small btn-secondary" href="auth.html">Войти</a>';
  }
}

document.addEventListener("DOMContentLoaded", () => {
  renderUserChip();
  syncBuildButtons();
});

/* Мобильное меню: бургер открывает/закрывает навигацию */
document.addEventListener("DOMContentLoaded", () => {
  const toggle = document.getElementById("nav-toggle");
  const nav = document.querySelector(".main-nav");
  if (!toggle || !nav) return;
  toggle.addEventListener("click", () => {
    const open = nav.classList.toggle("nav-open");
    toggle.setAttribute("aria-expanded", open ? "true" : "false");
    toggle.textContent = open ? "✕" : "☰";
  });
  /* клик по пункту меню закрывает его на мобильных */
  nav.addEventListener("click", (event) => {
    if (event.target.closest("a")) {
      nav.classList.remove("nav-open");
      toggle.setAttribute("aria-expanded", "false");
      toggle.textContent = "☰";
    }
  });
});
