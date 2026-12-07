/* Запросы к серверу VlssssssPc (ПР 3). */
"use strict";

async function apiRequest(path, options = {}) {
  const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
  const token = localStorage.getItem("forgepc-token");
  if (token) headers["Authorization"] = "Bearer " + token;
  const response = await fetch("/api" + path, { ...options, headers });
  let body = null;
  try {
    body = await response.json();
  } catch {
    /* тело не JSON */
  }
  if (!response.ok) {
    const message = body && body.detail ? body.detail : "Ошибка сервера (HTTP " + response.status + ")";
    const clean = (m) => String(m).replace(/^Value error,\s*/, "");
    throw new Error(Array.isArray(message) ? message.map((m) => clean(m.msg)).join(" ") : clean(message));
  }
  return body;
}

function loadComponents(params = {}) {
  const query = new URLSearchParams(
    Object.entries(params).filter(([, v]) => v !== "" && v !== 0)
  ).toString();
  return apiRequest("/components" + (query ? "?" + query : ""));
}

function loadComponent(id) {
  return apiRequest("/components/" + id);
}
