# -*- coding: utf-8 -*-
"""Генератор статической части сайта (ПР 1). Создаёт pr1-static/."""
import json, os, shutil, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "pr1-static")
DATA = json.load(open(os.path.join(ROOT, "source", "components.json"), encoding="utf-8"))

CAT_RU = {
    "cpu": "Процессор", "motherboard": "Материнская плата", "ram": "Оперативная память",
    "gpu": "Видеокарта", "ssd": "Накопитель", "psu": "Блок питания",
    "case": "Корпус", "cooler": "Кулер",
}
CAT_ORDER = ["cpu", "motherboard", "ram", "gpu", "ssd", "psu", "case", "cooler"]
SITE = "VlssssssPc"
SLOGAN = "Собери машину мечты — без переплат и случайных деталей"


def price_fmt(n):
    return f"{n:,}".replace(",", " ") + " ₽"


def esc(s):
    return html.escape(str(s), quote=True)


CSS = """
/* VlssssssPc — общий файл стилей (ПР 1) */
:root {
  --bg: #0b0f16;
  --bg-2: #101724;
  --card: #141c2b;
  --card-2: #182234;
  --border: #243044;
  --text: #e8eef7;
  --muted: #93a1b5;
  --accent: #22d3ee;
  --accent-2: #a78bfa;
  --good: #34d399;
  --danger: #f87171;
  --radius: 14px;
  --shadow: 0 10px 30px rgba(0, 0, 0, .35);
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  font-family: "Segoe UI", system-ui, -apple-system, Roboto, sans-serif;
  background: radial-gradient(1100px 500px at 80% -10%, rgba(167, 139, 250, .12), transparent 60%),
              radial-gradient(900px 500px at -10% 0%, rgba(34, 211, 238, .10), transparent 55%),
              var(--bg);
  color: var(--text);
  line-height: 1.6;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}
img { max-width: 100%; height: auto; display: block; }
[hidden] { display: none !important; }
a { color: var(--accent); text-decoration: none; }
a:hover { text-decoration: underline; }
h1, h2, h3 { line-height: 1.25; margin: 0 0 .5em; }
h1 { font-size: 2rem; }
h2 { font-size: 1.5rem; }
.container { width: min(1120px, 100% - 32px); margin-inline: auto; }
main { flex: 1; padding-bottom: 48px; }

/* Шапка */
.site-header {
  position: sticky; top: 0; z-index: 50;
  background: rgba(11, 15, 22, .82);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--border);
}
.header-inner { display: flex; align-items: center; gap: 24px; padding: 12px 0; flex-wrap: wrap; }
.logo { display: flex; align-items: center; gap: 10px; font-weight: 800; font-size: 1.25rem; color: var(--text); }
.logo:hover { text-decoration: none; }
.logo span { background: linear-gradient(90deg, var(--accent), var(--accent-2)); -webkit-background-clip: text; background-clip: text; color: transparent; }
.main-nav ul { display: flex; gap: 6px; list-style: none; margin: 0; padding: 0; flex-wrap: wrap; }
.main-nav a {
  display: block; padding: 8px 14px; border-radius: 10px;
  color: var(--muted); font-weight: 600; font-size: .95rem;
}
.main-nav a:hover, .main-nav a[aria-current="page"] { color: var(--text); background: var(--card-2); text-decoration: none; }

/* Кнопки */
.btn {
  display: inline-block; border: 0; cursor: pointer;
  padding: 10px 20px; border-radius: 12px;
  font: inherit; font-weight: 700; color: #06202a;
  background: linear-gradient(90deg, var(--accent), #67e8f9);
  transition: transform .15s ease, box-shadow .15s ease;
}
.btn:hover { text-decoration: none; transform: translateY(-1px); box-shadow: 0 8px 24px rgba(34, 211, 238, .25); }
.btn-secondary { background: var(--card-2); color: var(--text); border: 1px solid var(--border); }
.btn-small { padding: 7px 14px; font-size: .88rem; }
.btn-danger { background: transparent; border: 1px solid var(--danger); color: var(--danger); }
.btn[disabled] { opacity: .5; cursor: not-allowed; transform: none; box-shadow: none; }

/* Герой */
.hero { padding: 64px 0 40px; display: grid; grid-template-columns: 1.2fr .8fr; gap: 32px; align-items: center; }
.hero p.lead { color: var(--muted); font-size: 1.15rem; max-width: 46ch; }
.hero .actions { display: flex; gap: 12px; flex-wrap: wrap; margin-top: 20px; }
.hero-art { background: linear-gradient(145deg, var(--card), var(--bg-2)); border: 1px solid var(--border); border-radius: var(--radius); padding: 24px; box-shadow: var(--shadow); }

/* Карточки */
.grid-cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 20px; }
.card {
  background: var(--card); border: 1px solid var(--border);
  border-radius: var(--radius); padding: 18px;
  display: flex; flex-direction: column; gap: 10px;
  transition: transform .15s ease, border-color .15s ease;
}
.card:hover { transform: translateY(-3px); border-color: var(--accent); }
.card .thumb { background: var(--bg-2); border-radius: 10px; padding: 14px; }
.card .cat { font-size: .8rem; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; color: var(--accent-2); }
.card h3 { font-size: 1.05rem; margin: 0; }
.card h3 a { color: var(--text); }
.card .short { color: var(--muted); font-size: .9rem; flex: 1; }
.card .row { display: flex; align-items: center; justify-content: space-between; gap: 10px; }
.price { font-weight: 800; font-size: 1.15rem; color: var(--good); white-space: nowrap; }

/* Секции */
section { padding: 28px 0; }
.section-head { display: flex; align-items: baseline; justify-content: space-between; gap: 16px; flex-wrap: wrap; margin-bottom: 18px; }
.section-head p { color: var(--muted); margin: 0; }

/* Панель фильтров (в ПР 1 — только разметка) */
.toolbar { background: var(--card); border: 1px solid var(--border); border-radius: var(--radius); padding: 16px; margin-bottom: 22px; display: flex; gap: 16px; flex-wrap: wrap; align-items: end; }
.field { display: flex; flex-direction: column; gap: 6px; min-width: 160px; flex: 1; }
.field label { font-size: .85rem; font-weight: 600; color: var(--muted); }
input, select, textarea {
  font: inherit; color: var(--text);
  background: var(--bg-2); border: 1px solid var(--border);
  border-radius: 10px; padding: 10px 12px; width: 100%;
}
input:focus, select:focus, textarea:focus { outline: 2px solid var(--accent); outline-offset: 1px; border-color: transparent; }
.hint { font-size: .82rem; color: var(--muted); }

/* Таблицы */
.table-wrap { overflow-x: auto; border: 1px solid var(--border); border-radius: var(--radius); }
table { width: 100%; border-collapse: collapse; background: var(--card); }
th, td { text-align: left; padding: 12px 16px; border-bottom: 1px solid var(--border); }
th { color: var(--muted); font-size: .85rem; text-transform: uppercase; letter-spacing: .05em; }
tr:last-child td { border-bottom: 0; }
tfoot td { font-weight: 800; color: var(--good); font-size: 1.1rem; }

/* Страница товара */
.product-layout { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.2fr); gap: 32px; padding-top: 28px; }
.product-gallery { background: var(--card); border: 1px solid var(--border); border-radius: var(--radius); padding: 28px; }
.breadcrumbs { color: var(--muted); font-size: .9rem; padding-top: 24px; }
.spec-table th { width: 40%; }

/* Формы */
.form-card { background: var(--card); border: 1px solid var(--border); border-radius: var(--radius); padding: 24px; max-width: 620px; display: flex; flex-direction: column; gap: 16px; }
.form-status { border-radius: 10px; padding: 12px 14px; font-weight: 600; display: none; }
.form-status.ok { display: block; background: rgba(52, 211, 153, .12); color: var(--good); border: 1px solid rgba(52, 211, 153, .4); }
.form-status.err { display: block; background: rgba(248, 113, 113, .12); color: var(--danger); border: 1px solid rgba(248, 113, 113, .4); }

/* Контакты */
.contacts-grid { display: grid; grid-template-columns: 1fr 1.2fr; gap: 28px; padding-top: 24px; }
.contact-list { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 14px; }
.contact-list li { background: var(--card); border: 1px solid var(--border); border-radius: var(--radius); padding: 16px 18px; }
.contact-list strong { display: block; color: var(--muted); font-size: .85rem; text-transform: uppercase; letter-spacing: .05em; margin-bottom: 4px; }
.slogan { font-size: 1.2rem; font-weight: 700; background: linear-gradient(90deg, var(--accent), var(--accent-2)); -webkit-background-clip: text; background-clip: text; color: transparent; }

/* Фичи на главной */
.features { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 18px; }
.feature { background: var(--card); border: 1px solid var(--border); border-radius: var(--radius); padding: 20px; }
.feature h3 { font-size: 1rem; }
.feature p { color: var(--muted); font-size: .92rem; margin: 0; }

/* Футер */
.site-footer { border-top: 1px solid var(--border); background: var(--bg-2); margin-top: 40px; }
.footer-inner { display: flex; justify-content: space-between; gap: 20px; flex-wrap: wrap; padding: 24px 0; color: var(--muted); font-size: .9rem; }

/* Утилиты */
.muted { color: var(--muted); }
.empty-state { text-align: center; color: var(--muted); padding: 48px 16px; border: 1px dashed var(--border); border-radius: var(--radius); }
.currency-line { display: flex; gap: 18px; flex-wrap: wrap; align-items: center; padding: 14px 18px; background: var(--card); border: 1px solid var(--border); border-radius: var(--radius); margin-top: 16px; }
.currency-line .val { font-weight: 800; color: var(--accent); }
.loading::after { content: ""; display: inline-block; width: 14px; height: 14px; margin-left: 8px; border: 2px solid var(--accent); border-top-color: transparent; border-radius: 50%; animation: spin .8s linear infinite; vertical-align: -2px; }
@keyframes spin { to { transform: rotate(360deg); } }
.badge { display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: .78rem; font-weight: 700; background: rgba(167, 139, 250, .15); color: var(--accent-2); border: 1px solid rgba(167, 139, 250, .35); }
.actions-row { display: flex; gap: 12px; margin: 16px 0 24px; flex-wrap: wrap; }
.price-lg { font-size: 1.6rem; }
.pager-nav { display: flex; justify-content: space-between; gap: 12px; padding-bottom: 24px; flex-wrap: wrap; }
.hero-single { grid-template-columns: 1fr; text-align: center; }
.hero-single .actions { justify-content: center; }
.warnings { display: flex; flex-direction: column; gap: 8px; margin-bottom: 16px; }
.warnings:empty { display: none; }
.warn-item { border-radius: 10px; padding: 10px 14px; font-weight: 600; font-size: .92rem; }
.warn-error { background: rgba(248, 113, 113, .12); color: var(--danger); border: 1px solid rgba(248, 113, 113, .45); }
.warn-compat { background: rgba(250, 204, 21, .10); color: #fbbf24; border: 1px solid rgba(250, 204, 21, .4); }
.gallery-thumbs { display: flex; gap: 10px; margin-top: 12px; flex-wrap: wrap; }
.photo-thumb { width: 76px; border-radius: 8px; border: 2px solid transparent; cursor: pointer; transition: border-color .15s ease; }
.photo-thumb:hover, .photo-thumb.active { border-color: var(--accent); }
.user-chip { display: flex; gap: 10px; align-items: center; margin-left: auto; color: var(--muted); font-size: .92rem; flex-wrap: wrap; }
.slot-empty { color: var(--muted); font-style: italic; }

@media (max-width: 720px) {
  .hero { grid-template-columns: 1fr; padding-top: 36px; }
  .product-layout, .contacts-grid { grid-template-columns: 1fr; }
  .header-inner { gap: 10px; }
  .main-nav a { padding: 8px 10px; }
  h1 { font-size: 1.6rem; }
}
"""

LOGO_SVG = """<svg width="34" height="34" viewBox="0 0 48 48" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Логотип VlssssssPc">
<rect x="2" y="2" width="44" height="44" rx="12" fill="url(#g)"/>
<path d="M26 8 L14 27 h8 L20 40 L34 20 h-9 L26 8 Z" fill="#0b0f16"/>
<defs><linearGradient id="g" x1="2" y1="2" x2="46" y2="46"><stop stop-color="#22d3ee"/><stop offset="1" stop-color="#a78bfa"/></linearGradient></defs>
</svg>"""

def img_svg(title, body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200" role="img" aria-label="{title}">
<defs>
<linearGradient id="acc" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#22d3ee"/><stop offset="1" stop-color="#a78bfa"/></linearGradient>
</defs>
<rect width="320" height="200" rx="14" fill="#101724"/>
<g stroke="#243044" stroke-width="1">{''.join(f'<line x1="{x}" y1="0" x2="{x}" y2="200"/>' for x in range(40, 320, 40))}{''.join(f'<line x1="0" y1="{y}" x2="320" y2="{y}"/>' for y in range(40, 200, 40))}</g>
{body}
<text x="160" y="186" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="15" font-weight="700" fill="#93a1b5">{title}</text>
</svg>'''

IMAGES = {
    "cpu": img_svg("Процессор", '<rect x="110" y="40" width="100" height="100" rx="10" fill="#182234" stroke="url(#acc)" stroke-width="3"/><rect x="140" y="70" width="40" height="40" rx="6" fill="url(#acc)"/><g stroke="#22d3ee" stroke-width="4" stroke-linecap="round">' + ''.join(f'<line x1="{118 + i * 12}" y1="28" x2="{118 + i * 12}" y2="40"/>' for i in range(8)) + ''.join(f'<line x1="{118 + i * 12}" y1="140" x2="{118 + i * 12}" y2="152"/>' for i in range(8)) + ''.join(f'<line x1="98" y1="{48 + i * 12}" x2="110" y2="{48 + i * 12}"/>' for i in range(8)) + ''.join(f'<line x1="210" y1="{48 + i * 12}" x2="222" y2="{48 + i * 12}"/>' for i in range(8)) + '</g>'),
    "motherboard": img_svg("Материнская плата", '<rect x="60" y="35" width="200" height="115" rx="10" fill="#182234" stroke="url(#acc)" stroke-width="3"/><rect x="80" y="55" width="55" height="55" rx="6" fill="none" stroke="#22d3ee" stroke-width="2"/><rect x="92" y="67" width="31" height="31" rx="4" fill="url(#acc)"/><rect x="150" y="55" width="90" height="12" rx="4" fill="#243044" stroke="#a78bfa" stroke-width="2"/><rect x="150" y="78" width="90" height="12" rx="4" fill="#243044" stroke="#a78bfa" stroke-width="2"/><rect x="80" y="122" width="70" height="16" rx="4" fill="none" stroke="#22d3ee" stroke-width="2"/><circle cx="240" cy="130" r="10" fill="none" stroke="#22d3ee" stroke-width="2"/>'),
    "ram": img_svg("Оперативная память", '<rect x="70" y="60" width="180" height="45" rx="8" fill="#182234" stroke="url(#acc)" stroke-width="3"/>' + ''.join(f'<rect x="{82 + i * 16}" y="70" width="10" height="25" rx="2" fill="url(#acc)" opacity="{0.5 + 0.5 * (i % 2)}"/>' for i in range(10)) + '<rect x="70" y="105" width="180" height="10" rx="4" fill="#243044"/><g stroke="#22d3ee" stroke-width="3" stroke-linecap="round"><line x1="82" y1="115" x2="82" y2="132"/><line x1="100" y1="115" x2="100" y2="132"/><line x1="136" y1="115" x2="136" y2="132"/><line x1="154" y1="115" x2="154" y2="132"/><line x1="190" y1="115" x2="190" y2="132"/><line x1="226" y1="115" x2="226" y2="132"/></g>'),
    "gpu": img_svg("Видеокарта", '<rect x="45" y="65" width="230" height="60" rx="10" fill="#182234" stroke="url(#acc)" stroke-width="3"/><circle cx="110" cy="95" r="22" fill="none" stroke="#22d3ee" stroke-width="3"/><path d="M110 73 v44 M88 95 h44 M95 80 l30 30 M125 80 l-30 30" stroke="#22d3ee" stroke-width="2"/><circle cx="180" cy="95" r="22" fill="none" stroke="#a78bfa" stroke-width="3"/><path d="M180 73 v44 M158 95 h44 M165 80 l30 30 M195 80 l-30 30" stroke="#a78bfa" stroke-width="2"/><rect x="235" y="78" width="28" height="34" rx="4" fill="url(#acc)"/>'),
    "ssd": img_svg("Накопитель", '<rect x="80" y="55" width="160" height="80" rx="10" fill="#182234" stroke="url(#acc)" stroke-width="3"/><rect x="95" y="72" width="70" height="46" rx="6" fill="url(#acc)" opacity="0.85"/><g stroke="#22d3ee" stroke-width="4" stroke-linecap="round"><line x1="180" y1="75" x2="225" y2="75"/><line x1="180" y1="92" x2="225" y2="92"/><line x1="180" y1="109" x2="210" y2="109"/></g>'),
    "psu": img_svg("Блок питания", '<rect x="85" y="45" width="150" height="100" rx="10" fill="#182234" stroke="url(#acc)" stroke-width="3"/><circle cx="130" cy="95" r="26" fill="none" stroke="#22d3ee" stroke-width="3"/><path d="M130 69 v52 M104 95 h52 M112 77 l36 36 M148 77 l-36 36" stroke="#22d3ee" stroke-width="2"/><rect x="172" y="70" width="45" height="14" rx="4" fill="#243044" stroke="#a78bfa" stroke-width="2"/><rect x="172" y="92" width="45" height="14" rx="4" fill="#243044" stroke="#a78bfa" stroke-width="2"/><rect x="172" y="114" width="30" height="14" rx="4" fill="url(#acc)"/>'),
    "case": img_svg("Корпус", '<rect x="105" y="30" width="110" height="120" rx="10" fill="#182234" stroke="url(#acc)" stroke-width="3"/><rect x="118" y="45" width="60" height="55" rx="6" fill="#0b0f16" stroke="#22d3ee" stroke-width="2"/><circle cx="175" cy="115" r="14" fill="none" stroke="#a78bfa" stroke-width="3"/><path d="M175 101 v28 M161 115 h28" stroke="#a78bfa" stroke-width="2"/><rect x="118" y="112" width="34" height="6" rx="3" fill="url(#acc)"/><rect x="118" y="128" width="34" height="6" rx="3" fill="#243044"/>'),
    "cooler": img_svg("Кулер", '<rect x="95" y="45" width="90" height="90" rx="10" fill="#182234" stroke="url(#acc)" stroke-width="3"/>' + ''.join(f'<line x1="{107 + i * 10}" y1="55" x2="{107 + i * 10}" y2="125" stroke="#243044" stroke-width="4"/>' for i in range(8)) + '<circle cx="212" cy="90" r="32" fill="none" stroke="#22d3ee" stroke-width="3"/><path d="M212 58 c14 8 14 22 0 32 c-14 -10 -14 -24 0 -32 Z M244 90 c-8 14 -22 14 -32 0 c10 -14 24 -14 32 0 Z M212 122 c-14 -8 -14 -22 0 -32 c14 10 14 24 0 32 Z M180 90 c8 -14 22 -14 32 0 c-10 14 -24 14 -32 0 Z" fill="#a78bfa" opacity="0.8"/>'),
}

NAV = [
    ("index.html", "Главная", "index"),
    ("catalog.html", "Каталог", "catalog"),
    ("configurator.html", "Конфигуратор", "configurator"),
    ("contacts.html", "Контакты", "contacts"),
]


def nav_html(current):
    items = []
    for href, label, key in NAV:
        cur = ' aria-current="page"' if key == current else ""
        items.append(f'<li><a href="{href}"{cur}>{label}</a></li>')
    return f'''<nav class="main-nav" aria-label="Основная навигация"><ul>{''.join(items)}</ul></nav>'''


def page(title, current, body, description=""):
    return f'''<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="description" content="{esc(description or title)}">
  <title>{esc(title)} — {SITE}</title>
  <link rel="icon" type="image/svg+xml" href="img/logo.svg">
  <link rel="stylesheet" href="css/style.css">
</head>
<body>
  <header class="site-header">
    <div class="container header-inner">
      <a class="logo" href="index.html">{LOGO_SVG}<span>{SITE}</span></a>
      {nav_html(current)}
    </div>
  </header>
  <main class="container">
{body}
  </main>
  <footer class="site-footer">
    <div class="container footer-inner">
      <p>© 2026 {SITE}. Учебный проект по дисциплине «Введение в интернет-технологии», вариант № 1.</p>
      <p>{esc(SLOGAN)}</p>
    </div>
  </footer>
  <!-- EXTRA_SCRIPTS -->
</body>
</html>
'''


def card(c, with_button=False):
    btn = f'<button class="btn btn-small" data-add-to-build="{c["id"]}">В сборку</button>' if with_button else f'<a class="btn btn-small btn-secondary" href="product-{c["id"]}.html">Подробнее</a>'
    return f'''<article class="card">
  <div class="thumb"><img src="{c["image"]}" alt="{esc(c["name"])} — {esc(CAT_RU[c["category"]])}" loading="lazy"></div>
  <span class="cat">{CAT_RU[c["category"]]}</span>
  <h3><a href="product-{c["id"]}.html">{esc(c["name"])}</a></h3>
  <p class="short">{esc(c["short"])}</p>
  <div class="row"><span class="price">{price_fmt(c["price"])}</span>{btn}</div>
</article>'''


def write(path, content):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)


def build():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)

    write("css/style.css", CSS.strip() + "\n")
    write("img/logo.svg", LOGO_SVG.replace('width="34" height="34"', 'width="48" height="48"'))
    for key, svg in IMAGES.items():
        write(f"img/{key}.svg", svg)

    # реальные фотографии корпусов + атрибуция
    cases_dir = os.path.join(ROOT, "source", "img-cases")
    os.makedirs(os.path.join(OUT, "img", "cases"), exist_ok=True)
    for name in os.listdir(os.path.join(cases_dir, "processed")):
        shutil.copy(os.path.join(cases_dir, "processed", name), os.path.join(OUT, "img", "cases", name))
    shutil.copy(os.path.join(cases_dir, "CREDITS.md"), os.path.join(OUT, "img", "cases", "CREDITS.md"))

    by_id = {c["id"]: c for c in DATA}
    featured = [by_id[i] for i in (2, 9, 6, 12, 29, 13) if i in by_id]
    index_body = f'''
    <section class="hero">
      <div>
        <h1>Собери свой идеальный ПК из {len(DATA)} проверенных комплектующих</h1>
        <p class="lead">{esc(SLOGAN)}. Выбирай детали по категориям, следи за итоговой суммой в реальном времени и сохраняй сборки в личном кабинете.</p>
        <div class="actions">
          <a class="btn" href="configurator.html">Начать сборку</a>
          <a class="btn btn-secondary" href="catalog.html">Смотреть каталог</a>
        </div>
      </div>
      <div class="hero-art">{IMAGES["gpu"]}</div>
    </section>

    <section>
      <div class="section-head"><h2>Рекомендуемые позиции</h2><a href="catalog.html">Весь каталог →</a></div>
      <div class="grid-cards">
        {''.join(card(c) for c in featured)}
      </div>
    </section>

    <section>
      <h2>Почему собирать у нас удобно</h2>
      <div class="features">
        <div class="feature"><h3>Совместимость</h3><p>Конфигуратор не даст выбрать процессор и плату с разными сокетами — ошибок при сборке не будет.</p></div>
        <div class="feature"><h3>Честная цена</h3><p>Итоговая стоимость пересчитывается сразу, а курсы валют подтягиваются с сайта ЦБ РФ.</p></div>
        <div class="feature"><h3>Сохранение сборок</h3><p>Зарегистрируйтесь — и ваши конфигурации будут ждать вас в личном кабинете.</p></div>
      </div>
    </section>
'''
    write("index.html", page("Главная", "index", index_body, "Подбор комплектующих для компьютера"))

    cat_options = "".join(f'<option value="{k}">{v}</option>' for k, v in CAT_RU.items())
    brands = sorted({c["brand"] for c in DATA})
    brand_options = "".join(f'<option value="{esc(b)}">{esc(b)}</option>' for b in brands)
    catalog_body = f'''
    <section>
      <h1>Каталог комплектующих</h1>
      <p class="muted">Все {len(DATA)} позиций магазина. Фильтры и сортировка заработают в практической работе № 2.</p>
      <form class="toolbar" id="catalog-filter" action="#" aria-label="Фильтр каталога">
        <div class="field">
          <label for="f-category">Категория</label>
          <select id="f-category" name="category" disabled>
            <option value="">Все категории</option>{cat_options}
          </select>
        </div>
        <div class="field">
          <label for="f-brand">Бренд</label>
          <select id="f-brand" name="brand" disabled>
            <option value="">Все бренды</option>{brand_options}
          </select>
        </div>
        <div class="field">
          <label for="f-maxprice">Максимальная цена, ₽</label>
          <input id="f-maxprice" name="maxprice" type="number" min="0" step="500" placeholder="любая" disabled>
        </div>
        <div class="field">
          <label for="f-sort">Сортировка</label>
          <select id="f-sort" name="sort" disabled>
            <option value="popular">Сначала популярные</option>
            <option value="price-asc">Сначала дешёвые</option>
            <option value="price-desc">Сначала дорогие</option>
            <option value="name">По названию</option>
          </select>
        </div>
        <button class="btn btn-secondary" type="submit" disabled>Применить</button>
      </form>
      <div class="grid-cards" id="catalog-grid">
        {''.join(card(c, with_button=True) for c in DATA)}
      </div>
      <p class="empty-state" id="catalog-empty" hidden>Ничего не найдено. Попробуйте смягчить условия фильтра.</p>
    </section>
'''
    write("catalog.html", page("Каталог", "catalog", catalog_body, "Каталог комплектующих для ПК"))

    # Страницы товаров
    for i, c in enumerate(DATA):
        prev_link = f'<a href="product-{DATA[i-1]["id"]}.html">← {esc(DATA[i-1]["name"])}</a>' if i > 0 else "<span></span>"
        next_link = f'<a href="product-{DATA[i+1]["id"]}.html">{esc(DATA[i+1]["name"])} →</a>' if i < len(DATA) - 1 else "<span></span>"
        spec_rows = "".join(f"<tr><th>{esc(k)}</th><td>{esc(v)}</td></tr>" for k, v in c["specs"].items())
        main_alt = f'{esc(c["name"])} — фото {esc(CAT_RU[c["category"]]).lower()}'
        thumbs = "".join(
            f'<img class="photo-thumb" src="{esc(g)}" alt="Дополнительное фото: {esc(c["name"])}" loading="lazy">'
            for g in c.get("gallery", [])
        )
        gallery = f'''<div class="product-gallery">
        <img id="product-photo" src="{c["image"]}" alt="{main_alt}">
        {f'<div class="gallery-thumbs">{thumbs}</div>' if thumbs else ""}
      </div>'''
        body = f'''
    <nav class="breadcrumbs" aria-label="Хлебные крошки"><a href="index.html">Главная</a> / <a href="catalog.html">Каталог</a> / {esc(c["name"])}</nav>
    <div class="product-layout">
      {gallery}
      <article>
        <span class="cat badge">{CAT_RU[c["category"]]} · {esc(c["brand"])}</span>
        <h1>{esc(c["name"])}</h1>
        <p class="price price-lg">{price_fmt(c["price"])}</p>
        <p>{esc(c["description"])}</p>
        <div class="actions-row actions">
          <button class="btn" data-add-to-build="{c["id"]}">Добавить в сборку</button>
          <a class="btn btn-secondary" href="configurator.html">Перейти в конфигуратор</a>
        </div>
        <h2>Характеристики</h2>
        <div class="table-wrap"><table class="spec-table">{spec_rows}</table></div>
      </article>
    </div>
    <nav class="breadcrumbs pager-nav">{prev_link}{next_link}</nav>
'''
        write(f"product-{c['id']}.html", page(c["name"], "catalog", body, f"{c['name']} — характеристики и цена"))

    # Конфигуратор (ПР 1 — статичная разметка с примерными данными)
    example = {c["id"]: c for c in DATA}
    example_ids = [2, 4, 6, 9, 12, 13, 29, 16]
    total = sum(example[i]["price"] for i in example_ids)
    slot_rows = []
    for cid in example_ids:
        c = example[cid]
        slot_rows.append(f'''<tr data-slot="{c['category']}">
  <td>{CAT_RU[c['category']]}</td>
  <td><a href="product-{c['id']}.html">{esc(c['name'])}</a></td>
  <td>1</td>
  <td>{price_fmt(c['price'])}</td>
</tr>''')
    config_body = f'''
    <section>
      <h1>Конфигуратор ПК</h1>
      <p class="muted">Соберите комплект из восьми обязательных позиций. Конфигуратор проверит совместимость деталей и предупредит, если что-то не так.</p>
      <div class="warnings" id="build-warnings" aria-live="polite"></div>
      <div class="table-wrap"><table id="build-table">
        <thead><tr><th>Компонент</th><th>Выбранная позиция</th><th>Кол-во</th><th>Цена</th></tr></thead>
        <tbody id="build-slots">{''.join(slot_rows)}</tbody>
        <tfoot><tr><td colspan="3">Итого</td><td id="build-total">{price_fmt(total)}</td></tr></tfoot>
      </table></div>
      <div class="currency-line" id="currency-box">
        <span class="muted">Курсы ЦБ РФ:</span>
        <span class="loading" id="currency-status">загрузка курсов…</span>
        <span class="val" id="currency-usd" hidden></span>
        <span class="val" id="currency-eur" hidden></span>
      </div>
      <p class="actions-row"><a class="btn" href="catalog.html">Добавить комплектующие из каталога</a></p>
    </section>
'''
    write("configurator.html", page("Конфигуратор", "configurator", config_body, "Конфигуратор ПК — расчёт стоимости сборки"))

    contacts_body = f'''
    <section>
      <h1>Контакты</h1>
      <p class="slogan">«{esc(SLOGAN)}»</p>
      <div class="contacts-grid">
        <ul class="contact-list">
          <li><strong>Адрес</strong>г. Москва, пр-т Вернадского, 78, ТЦ «Киберплаза», 2 этаж</li>
          <li><strong>Телефон</strong><a href="tel:+74951234567">+7 (495) 123-45-67</a></li>
          <li><strong>Режим работы</strong>пн–сб: 10:00–20:00, вс: 11:00–18:00</li>
          <li><strong>Электронная почта</strong><a href="mailto:hello@forgepc.example">hello@forgepc.example</a></li>
        </ul>
        <div>
          <h2>Форма обратной связи</h2>
          <form class="form-card" id="feedback-form" action="#" novalidate>
            <div class="field">
              <label for="fb-name">Ваше имя</label>
              <input id="fb-name" name="name" type="text" autocomplete="name" placeholder="Иван Петров">
            </div>
            <div class="field">
              <label for="fb-email">Электронная почта</label>
              <input id="fb-email" name="email" type="email" autocomplete="email" placeholder="ivan@example.com">
            </div>
            <div class="field">
              <label for="fb-message">Сообщение</label>
              <textarea id="fb-message" name="message" rows="5" placeholder="Расскажите, какую сборку ищете…"></textarea>
            </div>
            <button class="btn" type="submit">Отправить сообщение</button>
            <p class="hint">Форма заработает в практической работе № 2: появится проверка введённых данных.</p>
          </form>
        </div>
      </div>
    </section>
'''
    write("contacts.html", page("Контакты", "contacts", contacts_body, "Контакты магазина VlssssssPc"))

    notfound_body = '''
    <section class="hero hero-single">
      <div>
        <h1>Ошибка 404 — страница не найдена</h1>
        <p class="lead">Похоже, эта деталь выпала из корпуса. Вернитесь в каталог — там всё на месте.</p>
        <div class="actions"><a class="btn" href="index.html">На главную</a><a class="btn btn-secondary" href="catalog.html">В каталог</a></div>
      </div>
    </section>
'''
    write("404.html", page("Страница не найдена", "", notfound_body))

    readme = f'''# Практическая работа № 1 — статическая часть сайта

**Проект:** {SITE} — подбор комплектующих для компьютера (вариант № 1, группа А «Каталог и подбор»).

## Состав работы

Статический сайт из {5} связанных страниц:

1. `index.html` — главная: назначение сайта, навигация, 6 рекомендуемых позиций.
2. `catalog.html` — каталог: {len(DATA)} позиций, разметка фильтра и сортировки (заработают в ПР 2).
3. `product-1.html` … `product-{len(DATA)}.html` — страницы элементов: изображение, описание, характеристики, цена.
4. `configurator.html` — страница действия (корзина/сборка): выбранные позиции, итоговая сумма (пока статично, заработает в ПР 2–3).
5. `contacts.html` — адрес, телефон, режим работы, слоган, форма обратной связи (заработает в ПР 2).

Дополнительно: `404.html`.

## Техническое задание (кратко)

Пользователь просматривает каталог комплектующих, открывает карточки товаров и собирает конфигурацию ПК из восьми слотов (процессор, плата, память, видеокарта, накопитель, БП, корпус, кулер), видя итоговую стоимость. На этом этапе всё статично; поведение добавляется в ПР 2, сервер и база — в ПР 3.

## Как запустить

Откройте `index.html` в браузере (двойной клик) или поднимите локальный сервер:

```bash
python -m http.server 8000
# затем открыть http://localhost:8000
```

## Что проверено

- Семантическая разметка (`header`, `nav`, `main`, `article`, `footer`), один `h1` на страницу.
- `alt` у всех изображений, `lang="ru"`, `charset="UTF-8"`, `viewport`.
- Стили только во внешнем файле `css/style.css`, макет на Grid и Flexbox.
- Адаптивность до 360 px без горизонтальной прокрутки.
'''
    write("README.md", readme)
    print(f"ПР 1 создано в {OUT}: {len(DATA)} товаров, страниц товаров {len(DATA)}")


if __name__ == "__main__":
    build()
