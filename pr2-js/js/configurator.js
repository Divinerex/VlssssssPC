/* Конфигуратор сборки + внешние данные: курсы валют ЦБ РФ (ПР 2). */
"use strict";

(function initConfigurator() {
  const tbody = document.getElementById("build-slots");
  const totalCell = document.getElementById("build-total");
  if (!tbody || !totalCell) return;

  const warningsBox = document.getElementById("build-warnings");

  /* Проверка сборки: незаполненные слоты и несовместимость деталей */
  function collectWarnings(build) {
    const errors = [];
    const compat = [];
    const chosen = {};
    for (const category of CATEGORY_ORDER) {
      chosen[category] = build[category] ? COMPONENTS.find((c) => c.id === Number(build[category])) : null;
    }
    const missing = CATEGORY_ORDER.filter((c) => !chosen[c]).map((c) => CATEGORIES[c]);
    if (missing.length) {
      errors.push("В сборке не хватает обязательных позиций: " + missing.join(", ") + ".");
    }
    const { cpu, motherboard, ram, gpu, psu, case: caseComp, cooler } = chosen;
    if (cpu && motherboard && cpu.meta.socket !== motherboard.meta.socket) {
      compat.push("Сокет процессора (" + cpu.meta.socket + ") не совпадает с сокетом материнской платы (" + motherboard.meta.socket + ").");
    }
    if (motherboard && ram && motherboard.meta.ram_type !== ram.meta.ram_type) {
      compat.push("Плата поддерживает память " + motherboard.meta.ram_type + ", а выбран модуль " + ram.meta.ram_type + ".");
    }
    if (cpu && gpu && psu) {
      const need = cpu.meta.tdp + gpu.meta.tdp + 150;
      if (psu.meta.watts < need) {
        compat.push("Блока питания " + psu.meta.watts + " Вт может не хватить: расчётное потребление ~" + need + " Вт. Берите от " + Math.ceil((need * 1.2) / 50) * 50 + " Вт.");
      }
    }
    if (caseComp && gpu && gpu.meta.length > caseComp.meta.gpu_max_length) {
      compat.push("Видеокарта (" + gpu.meta.length + " мм) длиннее допустимой для корпуса (" + caseComp.meta.gpu_max_length + " мм).");
    }
    if (caseComp && cooler && cooler.meta.height > caseComp.meta.cooler_max_height) {
      compat.push("Кулер (" + cooler.meta.height + " мм) выше допустимого для корпуса (" + caseComp.meta.cooler_max_height + " мм).");
    }
    return { errors, compat };
  }

  function renderWarnings(build) {
    if (!warningsBox) return;
    const { errors, compat } = collectWarnings(build);
    warningsBox.innerHTML =
      errors.map((t) => '<div class="warn-item warn-error">⚠ ' + t + "</div>").join("") +
      compat.map((t) => '<div class="warn-item warn-compat">⚡ ' + t + "</div>").join("");
  }

  function renderSlots() {
    const build = getBuild();
    const rows = CATEGORY_ORDER.map((category) => {
      const chosen = findComponent(build[category]);
      const options = COMPONENTS.filter((c) => c.category === category)
        .map(
          (c) =>
            `<option value="${c.id}" ${chosen && chosen.id === c.id ? "selected" : ""}>${c.name} — ${formatPrice(c.price)}</option>`
        )
        .join("");
      return `<tr data-slot="${category}">
        <td>${CATEGORIES[category]}</td>
        <td><select data-slot-select="${category}" aria-label="${CATEGORIES[category]}">
          <option value="">— не выбрано —</option>${options}
        </select></td>
        <td>1</td>
        <td>${chosen ? formatPrice(chosen.price) : "—"}</td>
      </tr>`;
    });
    tbody.innerHTML = rows.join("");
    totalCell.textContent = formatPrice(buildTotal());
    renderWarnings(build);
    updateCurrency(buildTotal());
  }

  tbody.addEventListener("change", (event) => {
    const select = event.target.closest("[data-slot-select]");
    if (!select) return;
    const build = getBuild();
    if (select.value) {
      build[select.dataset.slotSelect] = Number(select.value);
    } else {
      delete build[select.dataset.slotSelect];
    }
    setBuild(build);
    renderSlots();
  });

  /* --- Внешний источник данных: курсы валют ЦБ РФ --- */
  const statusEl = document.getElementById("currency-status");
  const usdEl = document.getElementById("currency-usd");
  const eurEl = document.getElementById("currency-eur");
  const CBR_URL = "https://www.cbr-xml-daily.ru/daily_json.js";

  async function loadRates() {
    if (!statusEl) return null;
    statusEl.hidden = false;
    statusEl.textContent = "загрузка курсов…";
    statusEl.classList.add("loading");
    try {
      const response = await fetch(CBR_URL);
      if (!response.ok) throw new Error("HTTP " + response.status);
      const data = await response.json();
      statusEl.textContent = "Курсы на " + new Date(data.Date).toLocaleDateString("ru-RU") + ":";
      return { USD: data.Valute.USD.Value, EUR: data.Valute.EUR.Value };
    } catch (error) {
      statusEl.classList.remove("loading");
      statusEl.textContent = "Не удалось загрузить курсы валют (проверьте сеть). Цены в рублях актуальны.";
      return null;
    }
  }

  let ratesPromise = loadRates();

  async function updateCurrency(totalRub) {
    if (!usdEl || !eurEl) return;
    const rates = await ratesPromise;
    if (!rates) { usdEl.hidden = true; eurEl.hidden = true; return; }
    statusEl.classList.remove("loading");
    usdEl.hidden = false;
    eurEl.hidden = false;
    usdEl.textContent = "≈ " + Math.round(totalRub / rates.USD).toLocaleString("ru-RU") + " $";
    eurEl.textContent = "≈ " + Math.round(totalRub / rates.EUR).toLocaleString("ru-RU") + " €";
  }

  renderSlots();
})();
