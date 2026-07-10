/* ═══════════════════════════════════════════════════════════════
   Library AI Agent — Global App JavaScript
   Handles: Dark Mode, Toast Notifications, Profile Loading
═══════════════════════════════════════════════════════════════ */

// ── Dark Mode ────────────────────────────────────────────────────
const THEME_KEY = 'lib-ai-theme';

function getStoredTheme() {
  return localStorage.getItem(THEME_KEY) || 'light';
}

function applyTheme(theme) {
  document.documentElement.setAttribute('data-bs-theme', theme);
  const icon = document.getElementById('themeIcon');
  if (icon) {
    icon.className = theme === 'dark' ? 'bi bi-sun' : 'bi bi-moon-stars';
  }
}

function toggleTheme() {
  const current = document.documentElement.getAttribute('data-bs-theme') || 'light';
  const next = current === 'dark' ? 'light' : 'dark';
  localStorage.setItem(THEME_KEY, next);
  applyTheme(next);
}

// ── Toast Notifications ──────────────────────────────────────────
function showToast(message, type = 'info') {
  let container = document.querySelector('.toast-container');
  if (!container) {
    container = document.createElement('div');
    container.className = 'toast-container';
    document.body.appendChild(container);
  }

  const icons = {
    success: 'bi-check-circle-fill text-success',
    warning: 'bi-exclamation-triangle-fill text-warning',
    error:   'bi-x-circle-fill text-danger',
    info:    'bi-info-circle-fill text-accent',
  };

  const toast = document.createElement('div');
  toast.className = `app-toast ${type}`;
  toast.innerHTML = `
    <i class="bi ${icons[type] || icons.info} flex-shrink-0"></i>
    <span>${message}</span>
    <button onclick="this.closest('.app-toast').remove()" class="btn-close btn-close-sm ms-auto" style="font-size:10px"></button>
  `;
  container.appendChild(toast);
  setTimeout(() => toast.remove(), 4500);
}

// ── Profile name in navbar ───────────────────────────────────────
function loadNavProfile() {
  const el = document.getElementById('nav-profile-name');
  if (!el) return;
  fetch('/api/profile')
    .then(r => r.json())
    .then(p => { if (p.name) el.textContent = p.name; })
    .catch(() => {});
}

// ── Auto-resize textarea ─────────────────────────────────────────
function autoResize(el) {
  el.style.height = 'auto';
  el.style.height = Math.min(el.scrollHeight, 160) + 'px';
}

// ── DOMContentLoaded init ────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  // Apply saved theme
  applyTheme(getStoredTheme());

  // Hook theme toggle button
  const btn = document.getElementById('themeToggle');
  if (btn) btn.addEventListener('click', toggleTheme);

  // Load profile name
  loadNavProfile();

  // Hook all textareas with auto-resize
  document.querySelectorAll('textarea').forEach(ta => {
    ta.addEventListener('input', () => autoResize(ta));
  });
});
