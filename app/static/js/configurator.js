/* Конфигуратор ПР 3: данные с сервера, сборки сохраняются в базу.
   Доработано: несколько SSD в одной сборке, списки отсеивают несовместимые
   позиции (сокет платы/процессора, тип памяти, форм-фактор). */
"use strict";

(function initConfigurator() {
  const tbody = document.getElementById("build-slots");
  const totalCell = document.getElementById("build-total");
  if (!tbody || !totalCell) return;

  let components = [];
  const build = getBuild(); // { category: id } или { ssd: [id, ...] }
  const warningsBox = document.getElementById("build-warnings");

  /* миграция старого формата: ssd могло храниться одним числом */
  if (build.ssd && !Array.isArray(build.ssd)) build.ssd = [Number(build.ssd)];

  /* первая выбранная позиция категории (для фильтров совместимости) */
  function firstChosen(category) {
    const v = build[category];
    const id = Array.isArray(v) ? v[0] : v;
    return id ? components.find((c) => c.id === Number(id)) || null : null;
  }

  /* позиция совместима с уже выбранными деталями? */
  function isCompatible(category, comp) {
    const cpu = firstChosen("cpu");
    const mb = firstChosen("motherboard");
    const ram = firstChosen("ram");
    const caseComp = firstChosen("case");
    switch (category) {
      case "cpu":
        return !mb || comp.meta.socket === mb.meta.socket;
      case "motherboard":
        if (cpu && comp.meta.socket !== cpu.meta.socket) return false;
        if (ram && comp.meta.ram_type !== ram.meta.ram_type) return false;
        if (caseComp && caseComp.meta.form_factor === "mATX" && comp.meta.form_factor === "ATX") return false;
        return true;
      case "ram":
        return !mb || comp.meta.ram_type === mb.meta.ram_type;
      case "case":
        /* корпус формата mATX не вмещает полноразмерную ATX-плату */
        return !(mb && mb.meta.form_factor === "ATX" && comp.meta.form_factor === "mATX");
      default:
        return true;
    }
  }

  /* Варианты <option> для категории; несовместимые прячем,
     но выбранную позицию всегда показываем. */
  function optionsHtml(category, selectedId) {
    return components
      .filter((c) => c.category === category)
      .filter((c) => c.id === selectedId || isCompatible(category, c))
      .map(
        (c) =>
          `<option value="${c.id}" ${c.id === selectedId ? "selected" : ""}>${c.name} — ${formatPrice(c.price)}</option>`
      )
      .join("");
  }

  /* Проверка сборки: незаполненные слоты и несовместимость деталей */
  function collectWarnings() {
    const errors = [];
    const compat = [];
    const chosen = {};
    for (const category of CATEGORY_ORDER) {
      const v = build[category];
      if (Array.isArray(v)) {
        chosen[category] = v.map((id) => components.find((c) => c.id === Number(id))).filter(Boolean);
      } else {
        chosen[category] = v ? components.find((c) => c.id === Number(v)) || null : null;
      }
    }
    const missing = CATEGORY_ORDER.filter((c) => {
      const v = chosen[c];
      return Array.isArray(v) ? v.length === 0 : !v;
    }).map((c) => CATEGORIES[c]);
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
    if (caseComp && motherboard && caseComp.meta.form_factor === "mATX" && motherboard.meta.form_factor === "ATX") {
      compat.push("Корпус формата mATX не вмещает полноразмерную ATX-плату «" + motherboard.name + "». Выберите Micro-ATX или Mini-ITX плату, либо корпус формата ATX.");
    }
    return { errors, compat };
  }

  function renderWarnings() {
    if (!warningsBox) return;
    const { errors, compat } = collectWarnings();
    const filterNote =
      '<div class="warn-item" style="background:rgba(34,211,238,.08);color:var(--muted);border:1px solid var(--border)">ℹ Несовместимые с выбранными деталями позиции скрыты из списков.</div>';
    warningsBox.innerHTML =
      errors.map((t) => '<div class="warn-item warn-error">⚠ ' + t + "</div>").join("") +
      compat.map((t) => '<div class="warn-item warn-compat">⚡ ' + t + "</div>").join("") +
      filterNote;
  }

  function rowHtml(category, selectHtml, qty, priceText, extra) {
    return `<tr data-slot="${category}">
      <td>${CATEGORIES[category]}${extra || ""}</td>
      <td>${selectHtml}</td>
      <td>${qty}</td>
      <td>${priceText}</td>
    </tr>`;
  }

  function renderSlots() {
    const rows = CATEGORY_ORDER.map((category) => {
      if (category === "ssd") {
        /* накопителей может быть несколько: строка на каждый + строка добавления */
        const ids = Array.isArray(build.ssd) ? build.ssd.map(Number) : [];
        const itemRows = ids.map((id, i) => {
          const chosen = components.find((c) => c.id === id);
          const select = `<select data-slot-select="ssd" data-ssd-idx="${i}" aria-label="Накопитель ${i + 1}">
            <option value="">— убрать —</option>${optionsHtml("ssd", id)}
          </select>
          <button class="btn btn-small btn-danger" type="button" data-ssd-remove="${i}" title="Убрать накопитель">✕</button>`;
          return rowHtml("ssd", select, 1, chosen ? formatPrice(chosen.price) : "—",
            i > 0 ? ` <span class="muted">(${i + 1}-й)</span>` : "");
        });
        const addSelect = `<select data-slot-select="ssd" data-ssd-idx="add" aria-label="Добавить накопитель">
          <option value="">— добавить накопитель —</option>${optionsHtml("ssd", 0)}
        </select>`;
        itemRows.push(rowHtml("ssd", addSelect, "—", "—", ' <span class="muted">(можно несколько)</span>'));
        return itemRows.join("");
      }
      const chosenId = Number(build[category]) || 0;
      const chosen = components.find((c) => c.id === chosenId);
      const select = `<select data-slot-select="${category}" aria-label="${CATEGORIES[category]}">
        <option value="">— не выбрано —</option>${optionsHtml(category, chosenId)}
      </select>`;
      return rowHtml(category, select, 1, chosen ? formatPrice(chosen.price) : "—");
    }).join("");
    tbody.innerHTML = rows;
    totalCell.textContent = formatPrice(buildTotal(components));
    renderWarnings();
    document.dispatchEvent(new CustomEvent("build:changed"));
  }

  tbody.addEventListener("change", (event) => {
    const select = event.target.closest("[data-slot-select]");
    if (!select) return;
    const category = select.dataset.slotSelect;
    if (category === "ssd") {
      const idx = select.dataset.ssdIdx;
      if (!Array.isArray(build.ssd)) build.ssd = [];
      if (idx === "add") {
        if (select.value) build.ssd.push(Number(select.value));
      } else if (select.value) {
        build.ssd[Number(idx)] = Number(select.value);
      } else {
        build.ssd.splice(Number(idx), 1);
        if (build.ssd.length === 0) delete build.ssd;
      }
    } else if (select.value) {
      build[category] = Number(select.value);
    } else {
      delete build[category];
    }
    setBuild(build);
    renderSlots();
    syncBuildButtons();
  });

  tbody.addEventListener("click", (event) => {
    const btn = event.target.closest("[data-ssd-remove]");
    if (!btn || !Array.isArray(build.ssd)) return;
    build.ssd.splice(Number(btn.dataset.ssdRemove), 1);
    if (build.ssd.length === 0) delete build.ssd;
    setBuild(build);
    renderSlots();
    syncBuildButtons();
  });

  /* Сохранение сборки на сервере */
  const saveBtn = document.getElementById("save-build");
  const saveStatus = document.getElementById("save-status");
  if (saveBtn) {
    saveBtn.addEventListener("click", async () => {
      const items = buildIds(build);
      saveStatus.className = "form-status";
      if (items.length === 0) {
        saveStatus.className = "form-status err";
        saveStatus.textContent = "Сборка пуста — выберите хотя бы одну позицию.";
        return;
      }
      if (!localStorage.getItem("forgepc-token")) {
        saveStatus.className = "form-status err";
        saveStatus.innerHTML = 'Чтобы сохранять сборки, нужно <a href="auth.html">войти или зарегистрироваться</a>.';
        return;
      }
      saveBtn.disabled = true;
      saveStatus.className = "form-status";
      saveStatus.textContent = "Сохраняем сборку на сервере…";
      try {
        const result = await apiRequest("/builds", {
          method: "POST",
          body: JSON.stringify({ items }),
        });
        saveStatus.className = "form-status ok";
        saveStatus.innerHTML = `Сборка № ${result.id} сохранена — итог ${formatPrice(result.total_price)}. Смотрите её в <a href="account.html">личном кабинете</a>.`;
      } catch (error) {
        saveStatus.className = "form-status err";
        saveStatus.textContent = "Не удалось сохранить: " + error.message;
      } finally {
        saveBtn.disabled = false;
      }
    });
  }

  /* Очистка сборки: сбрасывает все выбранные позиции */
  const clearBtn = document.getElementById("clear-build");
  if (clearBtn) {
    clearBtn.addEventListener("click", () => {
      if (!confirm("Очистить сборку? Все выбранные позиции будут сброшены.")) return;
      for (const key of Object.keys(build)) delete build[key];
      setBuild(build);
      renderSlots();
      syncBuildButtons();
      saveStatus.className = "form-status";
      saveStatus.textContent = "Сборка очищена.";
    });
  }

  loadComponents()
    .then((list) => {
      components = list;
      renderSlots();
    })
    .catch((error) => {
      tbody.innerHTML = `<tr><td colspan="4" class="slot-empty">Не удалось загрузить комплектующие: ${error.message}</td></tr>`;
    });
})();

/* Курсы валют ЦБ РФ — внешний источник данных (наследие ПР 2, работает и здесь) */
(function initCurrency() {
  const statusEl = document.getElementById("currency-status");
  const usdEl = document.getElementById("currency-usd");
  const eurEl = document.getElementById("currency-eur");
  if (!statusEl) return;
  let rates = null;

  async function loadRates() {
    statusEl.textContent = "загрузка курсов…";
    statusEl.classList.add("loading");
    try {
      const response = await fetch("https://www.cbr-xml-daily.ru/daily_json.js");
      if (!response.ok) throw new Error("HTTP " + response.status);
      const data = await response.json();
      rates = { USD: data.Valute.USD.Value, EUR: data.Valute.EUR.Value };
      statusEl.classList.remove("loading");
      statusEl.textContent = "Курсы на " + new Date(data.Date).toLocaleDateString("ru-RU") + ":";
      update();
    } catch {
      statusEl.classList.remove("loading");
      statusEl.textContent = "Курсы валют недоступны (нет сети). Цены в рублях актуальны.";
    }
  }

  function update() {
    if (!rates) return;
    const totalCell = document.getElementById("build-total");
    if (!totalCell) return;
    const total = Number(totalCell.textContent.replace(/[^\d]/g, "")) || 0;
    usdEl.hidden = false;
    eurEl.hidden = false;
    usdEl.textContent = "≈ " + Math.round(total / rates.USD).toLocaleString("ru-RU") + " $";
    eurEl.textContent = "≈ " + Math.round(total / rates.EUR).toLocaleString("ru-RU") + " €";
  }

  document.addEventListener("build:changed", update);
  document.addEventListener("DOMContentLoaded", () => setTimeout(loadRates, 600));
})();
