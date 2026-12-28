(() => {
  'use strict';

  const body = document.body;
  const themeButtons = Array.from(document.querySelectorAll('[data-hub-filter]'));
  const verdictButtons = Array.from(document.querySelectorAll('[data-verdict-filter]'));
  const densityButtons = Array.from(document.querySelectorAll('[data-density-btn]'));
  const searchInput = document.getElementById('briefing-search');
  const statusEl = document.getElementById('filter-status');
  const emptyState = document.getElementById('bf-empty');
  const resetBtn = document.getElementById('bf-reset-filters');
  const cards = Array.from(document.querySelectorAll('.bf-card[data-group]'));
  const sections = Array.from(document.querySelectorAll('.bf-section[data-section-theme]'));
  const railGroups = Array.from(document.querySelectorAll('.bf-rail-group[data-rail-theme]'));
  const railItems = Array.from(document.querySelectorAll('.bf-rail-item[data-rail-id]'));

  const queueOpenBtn = document.getElementById('queue-open-btn');
  const queueCountEl = document.getElementById('queue-count');
  const queueDialog = document.getElementById('queue-dialog');
  const queueListEl = document.getElementById('queue-list');
  const queueSummaryEl = document.getElementById('queue-summary');

  const lightbox = document.getElementById('frame-lightbox');
  const lbImg = document.getElementById('lb-img');
  const lbTitle = document.getElementById('lb-title');
  const lbCap = document.getElementById('lb-cap');
  const lbJump = document.getElementById('lb-jump');

  const state = {
    theme: 'all',
    verdict: 'all',
    query: '',
    queue: new Set(),
  };

  function formatDuration(totalSec) {
    const mins = Math.round(totalSec / 60);
    if (mins < 60) return `${mins} min`;
    const hrs = Math.floor(mins / 60);
    const rem = mins % 60;
    return rem ? `${hrs}h ${rem}m` : `${hrs}h`;
  }

  function applyFilters() {
    const q = state.query.trim().toLowerCase();
    const visibleIds = new Set();
    const visibleThemes = new Set();

    cards.forEach((card) => {
      const theme = card.dataset.group || '';
      const verdict = card.dataset.verdict || '';
      const id = card.dataset.videoId || '';
      const hay = (card.dataset.search || '').toLowerCase();

      const themeOk = state.theme === 'all' || theme === state.theme;
      const verdictOk =
        state.verdict === 'all' ||
        (state.verdict === 'queued' ? state.queue.has(id) : verdict === state.verdict);
      const searchOk = !q || hay.includes(q);

      const show = themeOk && verdictOk && searchOk;
      card.hidden = !show;
      if (show) {
        visibleIds.add(id);
        visibleThemes.add(theme);
      }
    });

    sections.forEach((sec) => {
      sec.hidden = !visibleThemes.has(sec.dataset.sectionTheme || '');
    });

    railGroups.forEach((grp) => {
      grp.hidden = !visibleThemes.has(grp.dataset.railTheme || '');
    });

    railItems.forEach((li) => {
      li.hidden = !visibleIds.has(li.dataset.railId || '');
    });

    if (emptyState) {
      emptyState.hidden = visibleIds.size > 0;
    }

    themeButtons.forEach((btn) => {
      const active = (btn.dataset.hubFilter || 'all') === state.theme;
      btn.classList.toggle('active', active);
      btn.setAttribute('aria-pressed', active ? 'true' : 'false');
    });

    verdictButtons.forEach((btn) => {
      const active = (btn.dataset.verdictFilter || 'all') === state.verdict;
      btn.classList.toggle('active', active);
      btn.setAttribute('aria-pressed', active ? 'true' : 'false');
    });

    if (statusEl) {
      const parts = [];
      if (state.theme !== 'all') parts.push('theme filter');
      if (state.verdict === 'queued') parts.push('saved queue');
      else if (state.verdict !== 'all') parts.push(`${state.verdict} filter`);
      if (q) parts.push(`search "${state.query.trim()}"`);
      const suffix = parts.length ? ` (${parts.join(', ')})` : '';
      statusEl.textContent = `Showing ${visibleIds.size} of ${cards.length} videos${suffix}`;
    }
  }

  function updateQueueUI() {
    if (queueCountEl) {
      queueCountEl.textContent = String(state.queue.size);
    }
    document.querySelectorAll('[data-queue-id]').forEach((btn) => {
      const id = btn.dataset.queueId || '';
      const saved = state.queue.has(id);
      btn.setAttribute('aria-pressed', saved ? 'true' : 'false');
      btn.textContent = saved ? '✓ Saved' : '+ Watch later';
    });
    if (state.verdict === 'queued') {
      applyFilters();
    }
  }

  function renderQueueDialog() {
    if (!queueListEl || !queueSummaryEl) return;
    queueListEl.textContent = '';
    const queuedCards = cards.filter((c) => state.queue.has(c.dataset.videoId || ''));
    if (!queuedCards.length) {
      queueSummaryEl.textContent = 'No videos saved yet. Tap "+ Watch later" on any card to build your viewing list.';
      return;
    }
    let totalSec = 0;
    queuedCards.forEach((card) => {
      const id = card.dataset.videoId || '';
      const title = card.dataset.title || '';
      const url = card.dataset.url || '#';
      const dur = Number(card.dataset.durationSec || '0');
      totalSec += dur;

      const li = document.createElement('li');
      li.className = 'bf-queue-item';

      const left = document.createElement('div');
      left.className = 'bf-queue-item-left';

      const dot = document.createElement('span');
      dot.className = `bf-vdot v-${card.dataset.verdict || 'skim'}`;
      dot.setAttribute('aria-hidden', 'true');

      const link = document.createElement('a');
      link.href = url;
      link.target = '_blank';
      link.rel = 'noopener noreferrer';
      link.textContent = title;

      left.appendChild(dot);
      left.appendChild(link);

      const rm = document.createElement('button');
      rm.type = 'button';
      rm.className = 'bf-dlg-close';
      rm.textContent = 'Remove';
      rm.addEventListener('click', () => {
        state.queue.delete(id);
        updateQueueUI();
        renderQueueDialog();
      });

      li.appendChild(left);
      li.appendChild(rm);
      queueListEl.appendChild(li);
    });
    queueSummaryEl.textContent = `${queuedCards.length} video(s) saved · approx. ${formatDuration(totalSec)} total watch time`;
  }

  themeButtons.forEach((btn) => {
    btn.addEventListener('click', () => {
      state.theme = btn.dataset.hubFilter || 'all';
      applyFilters();
    });
  });

  verdictButtons.forEach((btn) => {
    btn.addEventListener('click', () => {
      state.verdict = btn.dataset.verdictFilter || 'all';
      applyFilters();
    });
  });

  densityButtons.forEach((btn) => {
    btn.addEventListener('click', () => {
      const mode = btn.dataset.densityBtn || 'read';
      body.dataset.density = mode;
      densityButtons.forEach((b) => {
        const active = b.dataset.densityBtn === mode;
        b.classList.toggle('active', active);
        b.setAttribute('aria-pressed', active ? 'true' : 'false');
      });
    });
  });

  if (searchInput) {
    searchInput.addEventListener('input', () => {
      state.query = searchInput.value;
      applyFilters();
    });
  }

  if (resetBtn) {
    resetBtn.addEventListener('click', () => {
      state.theme = 'all';
      state.verdict = 'all';
      state.query = '';
      if (searchInput) searchInput.value = '';
      applyFilters();
    });
  }

  document.querySelectorAll('[data-queue-id]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const id = btn.dataset.queueId || '';
      if (!id) return;
      if (state.queue.has(id)) state.queue.delete(id);
      else state.queue.add(id);
      updateQueueUI();
    });
  });

  if (queueOpenBtn && queueDialog) {
    queueOpenBtn.addEventListener('click', () => {
      renderQueueDialog();
      if (typeof queueDialog.showModal === 'function') queueDialog.showModal();
    });
  }

  document.querySelectorAll('[data-lightbox-src]').forEach((btn) => {
    btn.addEventListener('click', () => {
      if (!lightbox || !lbImg || !lbTitle || !lbCap || !lbJump) return;
      lbImg.src = btn.dataset.lightboxSrc || '';
      lbImg.alt = btn.dataset.lightboxAlt || '';
      lbImg.hidden = !lbImg.src;
      lbTitle.textContent = btn.dataset.lightboxTitle || '';
      lbCap.textContent = btn.dataset.lightboxCap || '';
      lbJump.href = btn.dataset.lightboxUrl || '#';
      lbJump.textContent = `Jump to ${btn.dataset.lightboxTs || 'moment'} on YouTube ↗`;
      if (typeof lightbox.showModal === 'function') lightbox.showModal();
    });
  });

  document.querySelectorAll('[data-dialog-close]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const dlg = btn.closest('dialog');
      if (dlg && typeof dlg.close === 'function') dlg.close();
    });
  });

  // Close native dialog on backdrop click
  document.querySelectorAll('dialog.bf-dialog').forEach((dlg) => {
    dlg.addEventListener('click', (ev) => {
      if (ev.target === dlg && typeof dlg.close === 'function') dlg.close();
    });
  });

  applyFilters();
  updateQueueUI();
})();
