/* Проверка формы обратной связи до отправки (ПР 2). */
"use strict";

(function initFeedbackForm() {
  const form = document.getElementById("feedback-form");
  if (!form) return;

  const validators = {
    name: (value) => (value.trim().length >= 2 ? "" : "Введите имя — минимум 2 символа."),
    email: (value) =>
      /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(value.trim()) ? "" : "Введите корректный e-mail, например ivan@example.com.",
    message: (value) => (value.trim().length >= 10 ? "" : "Сообщение слишком короткое — минимум 10 символов."),
  };

  function validateField(input) {
    const check = validators[input.name];
    if (!check) return true;
    const error = check(input.value);
    const field = input.closest(".field");
    let errorEl = field.querySelector(".field-error");
    if (!errorEl) {
      errorEl = document.createElement("span");
      errorEl.className = "field-error";
      field.appendChild(errorEl);
    }
    errorEl.textContent = error;
    input.setAttribute("aria-invalid", error ? "true" : "false");
    return !error;
  }

  // проверка при уходе из поля и при вводе после первой ошибки
  form.addEventListener("blur", (event) => validateField(event.target), true);
  form.addEventListener("input", (event) => {
    if (event.target.getAttribute("aria-invalid") === "true") validateField(event.target);
  });

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const inputs = [...form.querySelectorAll("input, textarea")];
    const allValid = inputs.map(validateField).every(Boolean);
    const status = form.querySelector(".form-status") || (() => {
      const el = document.createElement("p");
      el.className = "form-status";
      el.setAttribute("role", "status");
      form.prepend(el);
      return el;
    })();
    if (allValid) {
      status.className = "form-status ok";
      status.textContent = "Сообщение проверено и готово к отправке. Отправка на сервер появится в ПР 3.";
      form.reset();
      inputs.forEach((i) => i.removeAttribute("aria-invalid"));
    } else {
      status.className = "form-status err";
      status.textContent = "Исправьте ошибки в полях, отмеченных красным.";
    }
  });
})();
