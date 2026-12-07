/* Личный кабинет: профиль и сохранённые сборки (ПР 3). */
"use strict";

(function initAccount() {
  const root = document.getElementById("account-root");
  if (!root) return;

  if (!localStorage.getItem("forgepc-token")) {
    root.innerHTML = `<div class="empty-state state-offset">
      <h1>Личный кабинет</h1>
      <p>Содержимое доступно только после входа.</p>
      <p><a class="btn" href="auth.html">Войти или зарегистрироваться</a></p></div>`;
    return;
  }

  function render(me, builds) {
    const buildsHtml = builds.length
      ? builds
          .map(
            (b) => `<div class="card">
        <div class="row"><h3>Сборка № ${b.id}</h3><span class="price">${formatPrice(b.total_price)}</span></div>
        <p class="muted">${new Date(b.created_at.replace(" ", "T")).toLocaleString("ru-RU")}</p>
        <ul>${b.items.map((i) => `<li>${CATEGORIES[i.category]}: <a href="product.html?id=${i.id}">${i.name}</a></li>`).join("")}</ul>
      </div>`
          )
          .join("")
      : `<p class="empty-state">Пока нет сохранённых сборок. Соберите конфигурацию на странице <a href="configurator.html">конфигуратора</a>.</p>`;

    root.innerHTML = `
      <section>
        <h1>Личный кабинет</h1>
        <div class="profile-card card">
          <h3>${me.username}</h3>
          <p class="muted">${me.email} · зарегистрирован ${new Date(me.registered_at.replace(" ", "T")).toLocaleDateString("ru-RU")}</p>
        </div>
      </section>
      <section>
        <h2>Мои сборки</h2>
        <div class="grid-cards">${buildsHtml}</div>
      </section>`;
  }

  Promise.all([apiRequest("/me"), apiRequest("/builds")])
    .then(([me, builds]) => render(me, builds))
    .catch((error) => {
      root.innerHTML = `<div class="empty-state state-offset"><h1>Ошибка</h1><p>${error.message}</p></div>`;
    });
})();
