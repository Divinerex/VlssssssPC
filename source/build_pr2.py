# -*- coding: utf-8 -*-
"""Сборка ПР 2: копия ПР 1 + работающий JavaScript."""
import json, os, re, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "pr1-static")
OUT = os.path.join(ROOT, "pr2-js")
DATA = json.load(open(os.path.join(ROOT, "source", "components.json"), encoding="utf-8"))


def gen_data_js():
    payload = json.dumps(DATA, ensure_ascii=False, indent=2)
    return (
        "/* Данные каталога для клиентской логики (ПР 2). В ПР 3 заменяются запросами к серверу. */\n"
        '"use strict";\n\n'
        "const CATEGORIES = {\n"
        '  cpu: "Процессор",\n  motherboard: "Материнская плата",\n  ram: "Оперативная память",\n'
        '  gpu: "Видеокарта",\n  ssd: "Накопитель",\n  psu: "Блок питания",\n'
        '  case: "Корпус",\n  cooler: "Кулер",\n};\n\n'
        "const CATEGORY_ORDER = ["
        '"cpu", "motherboard", "ram", "gpu", "ssd", "psu", "case", "cooler"];\n\n'
        f"const COMPONENTS = {payload};\n"
    )

CSS_EXTRA = """
/* Дополнения ПР 2 */
.field-error { color: var(--danger); font-size: .85rem; font-weight: 600; }
.field input[aria-invalid="true"], .field textarea[aria-invalid="true"] { border-color: var(--danger); }
"""

SCRIPTS = {
    "catalog.html": ["data.js", "common.js", "catalog.js"],
    "configurator.html": ["data.js", "common.js", "configurator.js"],
    "contacts.html": ["data.js", "common.js", "forms.js"],
}

DEFAULT_SCRIPTS = ["data.js", "common.js"]


def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    shutil.copytree(SRC, OUT)

    with open(os.path.join(OUT, "css", "style.css"), "a", encoding="utf-8") as f:
        f.write(CSS_EXTRA)

    os.makedirs(os.path.join(OUT, "js"), exist_ok=True)
    for name in ["common.js", "catalog.js", "configurator.js", "forms.js"]:
        shutil.copy(os.path.join(ROOT, "source", "js", name), os.path.join(OUT, "js", name))
    with open(os.path.join(OUT, "js", "data.js"), "w", encoding="utf-8") as f:
        f.write(gen_data_js())

    for filename in os.listdir(OUT):
        if not filename.endswith(".html"):
            continue
        path = os.path.join(OUT, filename)
        with open(path, encoding="utf-8") as f:
            html = f.read()
        scripts = SCRIPTS.get(filename, DEFAULT_SCRIPTS)
        tags = "\n  ".join(f'<script src="js/{s}" defer></script>' for s in scripts)
        html = html.replace("<!-- EXTRA_SCRIPTS -->", tags)

        if filename == "catalog.html":
            # включаем фильтр: снимаем disabled и обновляем подпись
            html = html.replace(' disabled', "")
            html = re.sub(
                r"Все \d+ позиций магазина\. Фильтры и сортировка заработают в практической работе № 2\.",
                "Полный каталог магазина. Фильтры, сортировка и кнопки «В сборку» работают без перезагрузки страницы.",
                html,
            )
        if filename == "configurator.html":
            html = html.replace(
                "Соберите комплект из восьми обязательных позиций. Итоговая стоимость появится здесь — в этой версии страница пока статичная.",
                "Выбирайте позиции прямо в таблице — итоговая стоимость и пересчёт в валюту по курсу ЦБ РФ обновляются мгновенно. Сборка сохраняется в браузере.",
            )
        if filename == "contacts.html":
            html = html.replace(
                "Форма заработает в практической работе № 2: появится проверка введённых данных.",
                "Данные проверяются прямо в браузере: ошибки показываются рядом с полем.",
            )
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)

    readme = """# Практическая работа № 2 — поведение страницы и внешние данные

**Проект:** VlssssssPc — подбор комплектующих для компьютера (вариант № 1).

## Что добавлено относительно ПР 1

### Интерактивные формы (2 шт.)
1. **Форма фильтра каталога** (`catalog.html` + `js/catalog.js`): категория, бренд, максимальная цена, сортировка — результат меняется без перезагрузки страницы.
2. **Форма обратной связи** (`contacts.html` + `js/forms.js`): проверка имени, e-mail и сообщения до отправки, сообщения об ошибках выводятся рядом с полями.

### Элементы, меняющие страницу без перезагрузки
- Кнопка **«В сборку»** на карточках товара — выбор сохраняется в `localStorage`.
- **Конфигуратор** (`configurator.html` + `js/configurator.js`): выбор позиций по слотам, итоговая сумма пересчитывается мгновенно, слоты можно очищать.
- **Предупреждения о несовместимости** прямо в конфигураторе: незаполненные слоты,
  несовпадение сокетов процессор/плата, несовместимость DDR4/DDR5, нехватка
  мощности блока питания, длина видеокарты и высота кулера относительно корпуса.

### Внешний источник данных
- **Курсы валют ЦБ РФ** (`https://www.cbr-xml-daily.ru/daily_json.js`) через `fetch`: итоговая сумма сборки показывается в долларах и евро.
- Пока данные грузятся — виден индикатор загрузки.
- При ошибке сети страница не ломается: показывается понятное сообщение, цены в рублях остаются. Проверить можно вкладкой Network → Offline в DevTools.

## Как запустить

Из этой папки поднимите локальный сервер (нужен для fetch):

```bash
python -m http.server 8000
# открыть http://localhost:8000
```

Открытие через `file://` тоже работает, но запрос курсов ЦБ РФ может быть заблокирован браузером — для демонстрации внешних данных используйте локальный сервер.

## Проверка устойчивости к отключению сети
DevTools (F12) → вкладка Network → режим Offline → обновить страницу конфигуратора: сумма в рублях останется, появится сообщение о недоступности курсов.
"""
    with open(os.path.join(OUT, "README.md"), "w", encoding="utf-8") as f:
        f.write(readme)
    print(f"ПР 2 создано в {OUT}")


if __name__ == "__main__":
    main()
