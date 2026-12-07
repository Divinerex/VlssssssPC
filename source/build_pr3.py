# -*- coding: utf-8 -*-
"""Сборка ПР 3: сервер FastAPI + SQLite, фронтенд получает данные из API."""
import json, os, re, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "pr2-js")
OUT_APP = os.path.join(ROOT, "pr3-server", "app")
OUT_STATIC = os.path.join(OUT_APP, "static")
DATA = json.load(open(os.path.join(ROOT, "source", "components.json"), encoding="utf-8"))

SCRIPTS = {
    "index.html": ["api.js", "common.js"],
    "catalog.html": ["api.js", "common.js", "catalog.js"],
    "configurator.html": ["api.js", "common.js", "configurator.js"],
    "contacts.html": ["api.js", "common.js", "forms.js"],
    "product.html": ["api.js", "common.js", "product.js"],
    "auth.html": ["api.js", "common.js", "auth.js"],
    "account.html": ["api.js", "common.js", "account.js"],
    "404.html": ["api.js", "common.js"],
}

PAGE_TEMPLATE = """<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="description" content="{description}">
  <title>{title} — VlssssssPc</title>
  <link rel="icon" type="image/svg+xml" href="img/logo.svg">
  <link rel="stylesheet" href="css/style.css">
</head>
<body>
  <header class="site-header">
    <div class="container header-inner">
      <a class="logo" href="index.html">{logo}<span>VlssssssPc</span></a>
      <button class="nav-toggle" id="nav-toggle" type="button" aria-label="Меню" aria-expanded="false">☰</button>
      {nav}
      <div class="user-chip" id="user-chip"></div>
    </div>
  </header>
  <main class="container">
{body}
  </main>
  <footer class="site-footer">
    <div class="container footer-inner">
      <p>© 2026 VlssssssPc. Учебный проект по дисциплине «Введение в интернет-технологии», вариант № 1.</p>
      <p>Собери машину мечты — без переплат и случайных деталей</p>
    </div>
  </footer>
  {scripts}
</body>
</html>
"""

NAV = ('<nav class="main-nav" aria-label="Основная навигация"><ul>'
       '<li><a href="index.html">Главная</a></li>'
       '<li><a href="catalog.html">Каталог</a></li>'
       '<li><a href="configurator.html">Конфигуратор</a></li>'
       '<li><a href="account.html">Кабинет</a></li>'
       '<li><a href="contacts.html">Контакты</a></li>'
       '</ul></nav>')

LOGO = ('<svg width="34" height="34" viewBox="0 0 48 48" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Логотип VlssssssPc">'
        '<rect x="2" y="2" width="44" height="44" rx="12" fill="url(#g)"/>'
        '<path d="M26 8 L14 27 h8 L20 40 L34 20 h-9 L26 8 Z" fill="#0b0f16"/>'
        '<defs><linearGradient id="g" x1="2" y1="2" x2="46" y2="46">'
        '<stop stop-color="#22d3ee"/><stop offset="1" stop-color="#a78bfa"/></linearGradient></defs></svg>')

PRODUCT_BODY = '    <div id="product-root"></div>'
AUTH_BODY = """    <section style-tbd>
      <div class="form-card" style-tbd2>
"""
ACCOUNT_BODY = '    <div id="account-root"></div>'


def tags_for(filename):
    scripts = SCRIPTS.get(filename, ["api.js", "common.js"])
    return "\n  ".join(f'<script src="js/{s}" defer></script>' for s in scripts)


def simple_page(title, description, body, filename=""):
    return PAGE_TEMPLATE.format(title=title, description=description, logo=LOGO,
                                nav=NAV, body=body, scripts=tags_for(filename or (title + ".html")))


def main():
    if os.path.exists(OUT_STATIC):
        shutil.rmtree(OUT_STATIC)
    os.makedirs(OUT_STATIC, exist_ok=True)

    # копируем статику из ПР 2 (без страниц товаров и старого README)
    for name in os.listdir(SRC):
        if name.startswith("product-") or name == "README.md":
            continue
        src, dst = os.path.join(SRC, name), os.path.join(OUT_STATIC, name)
        if os.path.isdir(src):
            shutil.copytree(src, dst)
        else:
            shutil.copy(src, dst)

    # заменяем JS на API-версии
    for name in ["api.js", "common.js", "catalog.js", "configurator.js", "product.js", "auth.js", "account.js"]:
        shutil.copy(os.path.join(ROOT, "source", "js3", name), os.path.join(OUT_STATIC, "js", name))
    os.remove(os.path.join(OUT_STATIC, "js", "data.js"))

    # правим HTML
    for filename in os.listdir(OUT_STATIC):
        if not filename.endswith(".html"):
            continue
        path = os.path.join(OUT_STATIC, filename)
        with open(path, encoding="utf-8") as f:
            html = f.read()
        # ссылки на товары -> единая динамическая страница
        html = re.sub(r'product-(\d+)\.html', r'product.html?id=\1', html)
        # добавляем «Кабинет» в меню
        html = html.replace('<li><a href="contacts.html">Контакты</a></li>',
                            '<li><a href="account.html">Кабинет</a></li><li><a href="contacts.html">Контакты</a></li>')
        # чип пользователя в шапку
        html = html.replace('</nav>\n    </div>', '</nav>\n      <div class="user-chip" id="user-chip"></div>\n    </div>')
        # кнопка-бургер для мобильной версии
        html = html.replace('</a>\n      <nav', '</a>\n      <button class="nav-toggle" id="nav-toggle" type="button" aria-label="Меню" aria-expanded="false">☰</button>\n      <nav', 1)
        # переписываем подключённые скрипты
        html = re.sub(r'(?:<script src="js/[^"]+" defer></script>\s*)+', tags_for(filename) + "\n  ", html)
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)

    # страница товара
    with open(os.path.join(OUT_STATIC, "product.html"), "w", encoding="utf-8") as f:
        f.write(simple_page("Товар", "Карточка комплектующего", PRODUCT_BODY, "product.html"))

    # страница входа/регистрации
    auth_body = """    <section class="hero hero-single">
      <div>
        <h1 id="auth-title">Вход</h1>
        <p class="lead">Войдите, чтобы сохранять сборки в личном кабинете.</p>
        <p class="actions-row" style-tbd>
          <button class="btn" type="button" data-auth-mode="login">Вход</button>
          <button class="btn btn-secondary" type="button" data-auth-mode="register">Регистрация</button>
        </p>
        <form class="form-card" id="auth-form" style-tbd2 novalidate>
          <div class="field">
            <label for="auth-username" id="auth-username-label">Имя пользователя</label>
            <input id="auth-username" name="username" type="text" autocomplete="username" minlength="3" maxlength="120" required>
            <p class="field-error" id="auth-username-error" hidden></p>
          </div>
          <div class="field" id="auth-email-field" hidden>
            <label for="auth-email">Электронная почта</label>
            <input id="auth-email" name="email" type="email" autocomplete="email" placeholder="ivan@example.com">
            <p class="field-error" id="auth-email-error" hidden></p>
          </div>
          <div class="field">
            <label for="auth-password">Пароль</label>
            <div class="password-wrap">
              <input id="auth-password" name="password" type="password" autocomplete="current-password" minlength="6" required>
              <button class="btn btn-secondary btn-small password-toggle" type="button" data-target="auth-password" aria-label="Показать пароль">👁</button>
            </div>
            <p class="field-error" id="auth-password-error" hidden></p>
          </div>
          <div class="field" id="auth-password2-field" hidden>
            <label for="auth-password2">Повторите пароль</label>
            <div class="password-wrap">
              <input id="auth-password2" name="password2" type="password" autocomplete="new-password">
              <button class="btn btn-secondary btn-small password-toggle" type="button" data-target="auth-password2" aria-label="Показать пароль">👁</button>
            </div>
            <p class="field-error" id="auth-password2-error" hidden></p>
          </div>
          <button class="btn" id="auth-submit" type="submit">Войти</button>
          <p class="hint">Пароль хранится на сервере только в виде хеша (bcrypt). Тестовый аккаунт: demo / demo1234.</p>
          <p class="form-status" id="auth-status" role="status"></p>
        </form>
      </div>
    </section>
"""
    auth_body = auth_body.replace(' style-tbd2', '').replace(' style-tbd', ' actions-row')
    with open(os.path.join(OUT_STATIC, "auth.html"), "w", encoding="utf-8") as f:
        f.write(simple_page("Вход", "Вход и регистрация", auth_body, "auth.html"))

    # страница кабинета
    with open(os.path.join(OUT_STATIC, "account.html"), "w", encoding="utf-8") as f:
        f.write(simple_page("Личный кабинет", "Профиль и сохранённые сборки", ACCOUNT_BODY, "account.html"))

    # конфигуратор: убираем статический пример сборки из ПР 1 (заменяет JS)
    cfg_path = os.path.join(OUT_STATIC, "configurator.html")
    with open(cfg_path, encoding="utf-8") as f:
        html = f.read()
    # статические строки примера сборки -> плейсхолдер загрузки
    html = re.sub(
        r'(<tbody id="build-slots">).*?(</tbody>)',
        r'\1<tr><td colspan="4" class="slot-empty">Загружаем комплектующие…</td></tr>\2',
        html, flags=re.S)
    html = re.sub(r'(<td id="build-total">).*?(</td>)', r'\1—\2', html, flags=re.S)
    html = html.replace(
        '<p class="actions-row"><a class="btn" href="catalog.html">Добавить комплектующие из каталога</a></p>',
        '''<p class="actions-row">
        <button class="btn" id="save-build" type="button">Сохранить сборку</button>
        <button class="btn btn-danger" id="clear-build" type="button">Очистить сборку</button>
        <a class="btn btn-secondary" href="catalog.html">Добавить комплектующие из каталога</a>
      </p>
      <p class="form-status" id="save-status" role="status"></p>''')
    html = html.replace(
        "Выбирайте позиции прямо в таблице — итоговая стоимость и пересчёт в валюту по курсу ЦБ РФ обновляются мгновенно. Сборка сохраняется в браузере.",
        "Выбирайте позиции прямо в таблице, а затем сохраняйте сборку на сервере — она появится в личном кабинете. Данные каталога приходят из базы SQLite.")
    with open(cfg_path, "w", encoding="utf-8") as f:
        f.write(html)

    # CSS-дополнение
    with open(os.path.join(OUT_STATIC, "css", "style.css"), "a", encoding="utf-8") as f:
        f.write("""
/* Дополнения ПР 3 */
.state-offset { margin-top: 32px; }
.profile-card { margin-bottom: 8px; }
.card ul { margin: 0; padding-left: 20px; color: var(--muted); }
.password-wrap { display: flex; gap: 8px; align-items: center; }
.password-wrap input { flex: 1; }
.password-toggle { flex-shrink: 0; padding: 9px 12px; line-height: 1; }

/* Вход / регистрация: визуальное различие режимов */
.btn-tab-active { box-shadow: 0 0 0 2px var(--bg), 0 0 0 4px var(--accent); }
.form-card.mode-register { border-color: rgba(167, 139, 250, .55); }
.form-card.mode-register #auth-submit { background: linear-gradient(90deg, var(--accent-2), #c4b5fd); color: #17102e; }
.form-card.mode-register h1, #auth-title { transition: color .2s ease; }
.form-card.mode-register #auth-title { color: var(--accent-2); }
.btn-in-build { background: linear-gradient(90deg, var(--good), #6ee7b7); color: #062018; }
.card[data-href] { cursor: pointer; }
.card[data-href]:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }

/* === Мобильная версия === */
.nav-toggle {
  display: none;
  background: var(--card-2); border: 1px solid var(--border); border-radius: 10px;
  color: var(--text); font-size: 1.3rem; padding: 6px 12px; cursor: pointer;
  margin-left: auto;
}
@media (max-width: 720px) {
  .header-inner { flex-wrap: nowrap; gap: 10px; }
  .nav-toggle { display: block; order: 2; }
  .main-nav {
    display: none; order: 4;
    position: absolute; top: 100%; left: 0; right: 0;
    background: rgba(11, 15, 22, .98); border-bottom: 1px solid var(--border);
    padding: 8px 16px 16px;
  }
  .main-nav.nav-open { display: block; }
  .main-nav ul { flex-direction: column; gap: 2px; }
  .main-nav a { padding: 12px 14px; font-size: 1.05rem; }
  .site-header { position: sticky; }
  .user-chip { order: 3; margin-left: 0; font-size: .85rem; }
  .user-chip .btn-small { padding: 6px 10px; }
}
@media (max-width: 560px) {
  h1 { font-size: 1.4rem; }
  h2 { font-size: 1.25rem; }
  .hero { padding: 32px 0 24px; gap: 20px; }
  .hero p.lead { font-size: 1rem; }
  .grid-cards { grid-template-columns: repeat(auto-fill, minmax(160px, 1fr)); gap: 12px; }
  .card { padding: 12px; }
  .card .thumb { padding: 8px; }
  .card h3 { font-size: .95rem; }
  .card .row { flex-direction: column; align-items: stretch; gap: 8px; }
  .btn-small { width: 100%; text-align: center; }
  .password-wrap { flex-wrap: nowrap; }
  .password-wrap input { flex: 1 1 auto; min-width: 0; width: 100%; }
  .password-wrap .password-toggle { width: auto; flex: none; }
  .toolbar { flex-direction: column; align-items: stretch; }
  .field { min-width: 0; }
  .form-card { padding: 16px; }
  .product-gallery { padding: 14px; }
  .product-layout { gap: 16px; }
  .photo-thumb { width: 60px; }
  th, td { padding: 8px 10px; font-size: .88rem; }
  .currency-line { flex-direction: column; align-items: flex-start; gap: 6px; }
  .footer-inner { flex-direction: column; gap: 6px; }
  .actions-row .btn { flex: 1 1 auto; text-align: center; }
}
@media (max-width: 380px) {
  .container { width: calc(100% - 20px); }
  .grid-cards { grid-template-columns: 1fr 1fr; gap: 10px; }
  .card .short { font-size: .82rem; }
}
""")

    # данные для сидера
    shutil.copy(os.path.join(ROOT, "source", "components.json"), os.path.join(ROOT, "pr3-server", "components.json"))

    # requirements.txt, .dockerignore/.gitignore
    with open(os.path.join(ROOT, "pr3-server", "requirements.txt"), "w", encoding="utf-8") as f:
        f.write("fastapi==0.115.6\nuvicorn[standard]==0.32.1\nbcrypt==4.2.1\npydantic==2.10.3\n")
    with open(os.path.join(ROOT, "pr3-server", ".gitignore"), "w", encoding="utf-8") as f:
        f.write("__pycache__/\n*.pyc\nforgepc.db\n.env\nvenv/\n")

    readme = """# Практическая работа № 3 — сервер и база данных

**Проект:** VlssssssPc — подбор комплектующих для компьютера (вариант № 1).

## Стек
- **Python 3.11+**, **FastAPI**, **SQLite** (файл `forgepc.db` создаётся автоматически при первом запуске).
- Хеширование паролей — библиотека **bcrypt** (открытый пароль в базе не хранится).
- Все SQL-запросы **параметризованные** — значения передаются отдельно от текста запроса.

## Структура базы данных

| Таблица | Назначение | Связи |
|---|---|---|
| `users` | Учётные записи: `id, username, email, password_hash, created_at` | 1 → много `builds`, `sessions` |
| `components` | Каталог: `id, name, category, brand, price, image, short, description, specs(JSON)` | 1 → много `build_items` |
| `builds` | Сборки пользователей: `id, user_id, total_price, created_at` | много → 1 `users`, 1 → много `build_items` |
| `build_items` | Позиции сборки: `id, build_id, component_id` | много → 1 `builds`, много → 1 `components` |
| `sessions` | Токены входа: `token, user_id, created_at` | много → 1 `users` |

В таблице `components` при первом запуске создаётся __COUNT__ осмысленных записей с подробными характеристиками (у процессоров — ядра, потоки, кэш L1/L2/L3, техпроцесс, TDP; у корпусов — габариты и реальные фотографии).

## Обработчики API

| Метод | Путь | Что делает | Доступ |
|---|---|---|---|
| GET | `/api/health` | Проверка живости сервера | все |
| GET | `/api/components` | Список элементов (фильтры: `category`, `brand`, `max_price`, `sort`) | все |
| GET | `/api/components/{id}` | Один элемент по идентификатору | все |
| POST | `/api/register` | Регистрация (хеш пароля → в базу) | все |
| POST | `/api/login` | Вход, выдача токена | все |
| GET | `/api/me` | Профиль текущего пользователя | авторизованные |
| POST | `/api/builds` | Сохранить сборку `{items: [id, ...]}` | авторизованные |
| GET | `/api/builds` | Список своих сборок с позициями | авторизованные |

Интерактивная документация: `/api/docs` (Swagger UI).

## Фронтенд
Страницы (`app/static/`) получают данные из API через `fetch`, а не из жёстко прописанных значений:
- каталог и фильтры → `/api/components`,
- карточка товара → `/api/components/{id}`,
- конфигуратор → сохранение сборки через `/api/builds`,
- «Кабинет» → профиль и свои сборки (недоступны без входа).

Конфигуратор проверяет сборку и показывает предупреждения: незаполненные слоты,
несовпадение сокетов процессор/плата, несовместимость типа памяти, нехватка
мощности БП (расчёт TDP процессора + видеокарты + 100 Вт), превышение длины
видеокарты или высоты кулера относительно корпуса. Проверки опираются на
поле `meta` каждой позиции, которое отдаёт API.

## Как запустить

```bash
cd pr3-server
python -m venv venv
venv\\Scripts\\activate        # Windows
# source venv/bin/activate     # Linux/macOS
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Открыть http://localhost:8000

**Тестовая учётная запись:** `demo` / `demo1234` (создаётся автоматически).

## Как убедиться, что пароль хранится хешем

```bash
sqlite3 forgepc.db "SELECT username, password_hash FROM users;"
# значение в столбце password_hash начинается с $2b$... — это bcrypt-хеш
```
"""
    with open(os.path.join(ROOT, "pr3-server", "README.md"), "w", encoding="utf-8") as f:
        f.write(readme.replace("__COUNT__", f"**{len(DATA)}**"))
    print(f"ПР 3 создано в {os.path.join(ROOT, 'pr3-server')}")


if __name__ == "__main__":
    main()
