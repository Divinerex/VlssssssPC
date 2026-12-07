/* Вход и регистрация (ПР 3, доработано). Токен хранится в localStorage. */
"use strict";

(function initAuth() {
  const form = document.getElementById("auth-form");
  if (!form) return;
  const status = document.getElementById("auth-status");
  const tabs = document.querySelectorAll("[data-auth-mode]");
  const title = document.getElementById("auth-title");
  const submitBtn = document.getElementById("auth-submit");
  const emailField = document.getElementById("auth-email-field");
  const password2Field = document.getElementById("auth-password2-field");
  const usernameLabel = document.getElementById("auth-username-label");
  const usernameInput = document.getElementById("auth-username");
  let mode = "login";

  /* показать/скрыть пароль по кнопке-глазу */
  document.querySelectorAll(".password-toggle").forEach((btn) => {
    btn.addEventListener("click", () => {
      const input = document.getElementById(btn.dataset.target);
      const show = input.type === "password";
      input.type = show ? "text" : "password";
      btn.textContent = show ? "🙈" : "👁";
      btn.setAttribute("aria-label", show ? "Скрыть пароль" : "Показать пароль");
    });
  });

  function setFieldError(id, text) {
    const el = document.getElementById(id);
    if (!el) return;
    el.hidden = !text;
    el.textContent = text || "";
    const input = el.closest(".field") && el.closest(".field").querySelector("input");
    if (input) input.setAttribute("aria-invalid", text ? "true" : "false");
  }

  function clearErrors() {
    ["auth-username-error", "auth-email-error", "auth-password-error", "auth-password2-error"]
      .forEach((id) => setFieldError(id, ""));
  }

  function setMode(next) {
    mode = next;
    tabs.forEach((t) => {
      const active = t.dataset.authMode === mode;
      t.classList.toggle("btn-secondary", !active);
      t.classList.toggle("btn-tab-active", active);
      t.setAttribute("aria-pressed", active ? "true" : "false");
    });
    form.classList.toggle("mode-register", mode === "register");
    form.classList.toggle("mode-login", mode === "login");
    if (mode === "login") {
      title.textContent = "Вход";
      submitBtn.textContent = "Войти";
      emailField.hidden = true;
      password2Field.hidden = true;
      usernameLabel.textContent = "Имя пользователя или e-mail";
      usernameInput.placeholder = "ivan или ivan@example.com";
    } else {
      title.textContent = "Регистрация";
      submitBtn.textContent = "Создать аккаунт";
      emailField.hidden = false;
      password2Field.hidden = false;
      usernameLabel.textContent = "Имя пользователя";
      usernameInput.placeholder = "";
    }
    clearErrors();
    status.className = "form-status";
    status.textContent = "";
  }
  tabs.forEach((t) => t.addEventListener("click", () => setMode(t.dataset.authMode)));
  setMode("login");

  function showError(text) {
    status.className = "form-status err";
    status.textContent = text;
  }

  /* клиентская валидация: возвращает true, если всё в порядке */
  function validate() {
    clearErrors();
    let ok = true;
    const username = form.username.value.trim();
    const password = form.password.value;

    if (mode === "login") {
      /* вход: допускаем имя пользователя или e-mail */
      const isEmail = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(username);
      if (!isEmail && !/^[A-Za-z0-9_-]{3,32}$/.test(username)) {
        setFieldError("auth-username-error", "Введите имя пользователя (3–32 символа) или e-mail.");
        ok = false;
      }
    } else if (!/^[A-Za-z0-9_-]{3,32}$/.test(username)) {
      setFieldError("auth-username-error", "3–32 символа: латиница, цифры, дефис или подчёркивание.");
      ok = false;
    }
    if (password.length < 6) {
      setFieldError("auth-password-error", "Пароль должен быть не короче 6 символов.");
      ok = false;
    } else if (mode === "register" && !/[A-Za-zА-Яа-я]/.test(password)) {
      setFieldError("auth-password-error", "В пароле должна быть хотя бы одна буква.");
      ok = false;
    }
    if (mode === "register") {
      const email = form.email.value.trim();
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) {
        setFieldError("auth-email-error", "Введите корректный e-mail, например ivan@example.com.");
        ok = false;
      }
      if (form.password2.value !== password) {
        setFieldError("auth-password2-error", "Пароли не совпадают.");
        ok = false;
      }
    }
    return ok;
  }

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (!validate()) {
      status.className = "form-status err";
      status.textContent = "Проверьте выделенные поля.";
      return;
    }
    const username = form.username.value.trim();
    const password = form.password.value;
    submitBtn.disabled = true;
    status.className = "form-status";
    status.textContent = "Отправляем данные на сервер…";

    try {
      let result;
      if (mode === "login") {
        result = await apiRequest("/login", {
          method: "POST",
          body: JSON.stringify({ username, password }),
        });
      } else {
        const email = form.email.value.trim();
        result = await apiRequest("/register", {
          method: "POST",
          body: JSON.stringify({ username, email, password }),
        });
      }
      localStorage.setItem("forgepc-token", result.token);
      status.className = "form-status ok";
      status.textContent = "Успешно! Переходим в конфигуратор…";
      setTimeout(() => (location.href = "configurator.html"), 700);
    } catch (error) {
      const msg = error.message || "";
      /* подсвечиваем поле, к которому относится ошибка сервера */
      if (msg.includes("e-mail") || msg.includes("email")) {
        setFieldError("auth-email-error", msg);
      } else if (msg.includes("именем") || msg.includes("Пользователь")) {
        setFieldError("auth-username-error", msg);
      } else if (msg.includes("парол")) {
        setFieldError("auth-password-error", msg);
      }
      showError(msg);
    } finally {
      submitBtn.disabled = false;
    }
  });
})();
