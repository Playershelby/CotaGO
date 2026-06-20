// ==========================================
// ThemeToggle.js - Alterna modo escuro/claro
// Requisitos:
// - Escuro: mantém cor padrão atual
// - Claro: muda o fundo da página para offwhite
// - Persistência via localStorage
// ==========================================

(function () {
  const STORAGE_KEY = 'theme_mode';
  const DARK_VALUE = 'dark';
  const LIGHT_VALUE = 'light';

  const getStoredMode = function () {
    try {
      return localStorage.getItem(STORAGE_KEY);
    } catch (e) {
      return null;
    }
  };

  const saveMode = function (mode) {
    try {
      localStorage.setItem(STORAGE_KEY, mode);
    } catch (e) {
      // ignore
    }
  };

  const updateButtonIcon = function (mode) {
    const btn = document.getElementById('btn-theme-toggle');
    if (!btn) return;

    if (mode === LIGHT_VALUE) {
      btn.innerHTML = '<i class="fas fa-moon"></i>';
      btn.title = 'Modo Escuro';
    } else {
      btn.innerHTML = '<i class="fas fa-sun"></i>';
      btn.title = 'Modo Claro';
    }
  };

  const applyTheme = function (mode) {
    const { body } = document;
    if (!body) return;

    body.classList.remove('theme-light', 'theme-dark');
    if (mode === LIGHT_VALUE) {
      body.classList.add('theme-light');
    } else {
      body.classList.add('theme-dark');
    }

    const btn = document.getElementById('btn-theme-toggle');
    if (btn) {
      btn.setAttribute('aria-pressed', mode === LIGHT_VALUE ? 'true' : 'false');
      btn.dataset.mode = mode;
    }

    updateButtonIcon(mode);
  };

  const ensureToggleButton = function () {
    let btn = document.getElementById('btn-theme-toggle');
    if (!btn) {
      btn = document.createElement('button');
      btn.id = 'btn-theme-toggle';
      btn.className = 'theme-toggle-btn';
      btn.title = 'Alternar modo claro/escuro';
      btn.setAttribute('aria-label', 'Alternar modo claro/escuro');
      document.body.appendChild(btn);
    }
    return btn;
  };

  document.addEventListener('DOMContentLoaded', function () {
    const btn = ensureToggleButton();
    const initialMode = getStoredMode() === LIGHT_VALUE ? LIGHT_VALUE : DARK_VALUE;
    applyTheme(initialMode);

    btn.addEventListener('click', function () {
      const currentMode = btn.dataset.mode || getStoredMode() || DARK_VALUE;
      const nextMode = currentMode === LIGHT_VALUE ? DARK_VALUE : LIGHT_VALUE;
      saveMode(nextMode);
      applyTheme(nextMode);
    });
  });
})();
