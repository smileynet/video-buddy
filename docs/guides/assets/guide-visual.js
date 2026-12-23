(() => {
  'use strict';

  function initVisualStage() {
    const stage = document.getElementById('sim-stage');
    const buttons = Array.from(document.querySelectorAll('[data-set-scene]'));
    const live = document.getElementById('sim-live');
    if (!stage || !buttons.length) return;

    function setScene(sceneId, statusText) {
      stage.dataset.scene = sceneId;
      buttons.forEach((btn) => {
        const active = btn.dataset.setScene === sceneId;
        btn.classList.toggle('active', active);
        btn.setAttribute('aria-pressed', active ? 'true' : 'false');
      });
      if (live && statusText) {
        live.textContent = statusText;
      }
    }

    buttons.forEach((btn) => {
      btn.addEventListener('click', () => {
        setScene(btn.dataset.setScene || 's1', btn.dataset.status || '');
      });
    });
  }

  function initHubFilter() {
    const buttons = Array.from(document.querySelectorAll('[data-hub-filter]'));
    const cards = Array.from(document.querySelectorAll('[data-group]'));
    const status = document.getElementById('filter-status');
    if (!buttons.length || !cards.length) return;

    function applyFilter(val) {
      let visible = 0;
      buttons.forEach((btn) => {
        const active = btn.dataset.hubFilter === val;
        btn.classList.toggle('active', active);
        btn.setAttribute('aria-pressed', active ? 'true' : 'false');
      });
      cards.forEach((card) => {
        const groups = (card.dataset.group || '').split(/\s+/).filter(Boolean);
        const match = val === 'all' || groups.includes(val);
        card.hidden = !match;
        if (match) visible += 1;
      });
      if (status) {
        status.textContent = `Showing ${visible} of ${cards.length} items`;
      }
    }

    buttons.forEach((btn) => {
      btn.addEventListener('click', () => {
        applyFilter(btn.dataset.hubFilter || 'all');
      });
    });
  }

  function initBeforeAfterToggle() {
    const viewButtons = Array.from(document.querySelectorAll('[data-ba-view]'));
    const grids = Array.from(document.querySelectorAll('.ba-grid'));
    if (!viewButtons.length || !grids.length) return;

    function setView(mode) {
      viewButtons.forEach((btn) => {
        const active = btn.dataset.baView === mode;
        btn.classList.toggle('active', active);
        btn.setAttribute('aria-pressed', active ? 'true' : 'false');
      });
      grids.forEach((grid) => {
        grid.dataset.view = mode;
      });
    }

    viewButtons.forEach((btn) => {
      btn.addEventListener('click', () => {
        setView(btn.dataset.baView || 'split');
      });
    });
  }

  function initNativeDialogs() {
    document.querySelectorAll('[data-dialog-open]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const targetId = btn.dataset.dialogOpen || '';
        const dlg = targetId ? document.getElementById(targetId) : null;
        if (dlg && typeof dlg.showModal === 'function') {
          dlg.showModal();
        }
      });
    });
    document.querySelectorAll('[data-dialog-close]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const dlg = btn.closest('dialog');
        if (dlg && typeof dlg.close === 'function') {
          dlg.close();
        }
      });
    });
  }

  initVisualStage();
  initHubFilter();
  initBeforeAfterToggle();
  initNativeDialogs();
})();
