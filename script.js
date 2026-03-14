/* NourishBridge – shared JS utilities */

const API = "http://localhost:8000";

async function apiFetch(path, options = {}) {
  try {
    const res = await fetch(API + path, {
      headers: { "Content-Type": "application/json" },
      ...options
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || "Request failed");
    }
    return await res.json();
  } catch (e) {
    console.error("API error:", e);
    throw e;
  }
}

function showAlert(containerId, message, type = "success") {
  const icons = { success: "✅", info: "ℹ️", warning: "⚠️", error: "❌" };
  const el = document.getElementById(containerId);
  if (!el) return;
  el.innerHTML = `<div class="alert alert-${type}">${icons[type]} ${message}</div>`;
  setTimeout(() => { el.innerHTML = ""; }, 5000);
}

function statusBadge(status) {
  const map = {
    available: "badge-green",
    picked: "badge-orange",
    delivered: "badge-blue"
  };
  return `<span class="badge ${map[status] || "badge-gray"}">${status}</span>`;
}

function formatTime(iso) {
  try {
    return new Date(iso).toLocaleString("en-IN", { dateStyle: "short", timeStyle: "short" });
  } catch { return iso || "—"; }
}

// Session helpers
function setSession(key, val) { localStorage.setItem("nb_" + key, JSON.stringify(val)); }
function getSession(key) {
  try { return JSON.parse(localStorage.getItem("nb_" + key)); } catch { return null; }
}
function clearSession() {
  ["role", "user"].forEach(k => localStorage.removeItem("nb_" + k));
}
