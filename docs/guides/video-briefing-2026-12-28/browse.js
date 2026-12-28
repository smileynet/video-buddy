(() => {
  'use strict';

  const READ_KEY = 'vb-briefing-2026-12-28:read';
  const QUEUE_KEY = 'vb-briefing-2026-12-28:queue';
  const HIDE_KEY = 'vb-briefing-2026-12-28:hide-read';

  const body = document.body;
  const themeButtons = Array.from(document.querySelectorAll('[data-hub-filter]'));
  const verdictButtons = Array.from(document.querySelectorAll('[data-verdict-filter]'));
  const densityButtons = Array.from(document.querySelectorAll('[data-density-btn]'));
  const searchInput = document.getElementById('briefing-search');
  const hideReadBtn = document.getElementById('hide-read-toggle');
  const resetReadBtn = document.getElementById('reset-read-btn');
  const reviewedCountEl = document.getElementById('reviewed-count');
  const statusEl = document.getElementById('filter-status');
  const emptyState = document.getElementById('bf-empty');
  const emptyMsg = document.getElementById('bf-empty-msg');
  const resetBtn = document.getElementById('bf-reset-filters');
  const emptyShowReadBtn = document.getElementById('bf-show-reviewed');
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

  function loadStoredSet(key) {
    try {
      const raw = window.localStorage.getItem(key);
      if (!raw) return new Set();
      const arr = JSON.parse(raw);
      return Array.isArray(arr) ? new Set(arr.filter((v) => typeof v === 'string')) : new Set();
    } catch {
      return new Set();
    }
  }

  function saveStoredSet(key, setObj) {
    try {
      window.localStorage.setItem(key, JSON.stringify(Array.from(setObj)));
    } catch {
      // Strict sandbox CSP blocks storage; fall back silently to in-memory state.
    }
  }

  function loadStoredBool(key, fallback) {
    try {
      const raw = window.localStorage.getItem(key);
      if (raw === null) return fallback;
      return raw === 'true';
    } catch {
      return fallback;
    }
  }

  function saveStoredBool(key, val) {
    try {
      window.localStorage.setItem(key, val ? 'true' : 'false');
    } catch {
      // Ignore under strict sandbox CSP.
    }
  }

  const state = {
    theme: 'all',
    verdict: 'all',
    query: '',
    hideRead: loadStoredBool(HIDE_KEY, true),
    queue: loadStoredSet(QUEUE_KEY),
    read: loadStoredSet(READ_KEY),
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
    let hiddenByRead = 0;

    cards.forEach((card) => {
      const theme = card.dataset.group || '';
      const verdict = card.dataset.verdict || '';
      const id = card.dataset.videoId || '';
      const hay = (card.dataset.search || '').toLowerCase();
      const isRead = state.read.has(id);

      card.classList.toggle('is-read', isRead);

      const themeOk = state.theme === 'all' || theme === state.theme;
      const searchOk = !q || hay.includes(q);
      let verdictOk = true;
      if (state.verdict === 'queued') {
        verdictOk = state.queue.has(id);
      } else if (state.verdict === 'read') {
        verdictOk = isRead;
      } else if (state.verdict !== 'all') {
        verdictOk = verdict === state.verdict;
      }

      const hideOk = state.verdict === 'read' || !state.hideRead || !isRead;
      if (themeOk && searchOk && verdictOk && !hideOk) {
        hiddenByRead += 1;
      }

      const show = themeOk && searchOk && verdictOk && hideOk;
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
      const id = li.dataset.railId || '';
      li.hidden = !visibleIds.has(id);
      const a = li.querySelector('.bf-rail-link');
      if (a) a.classList.toggle('is-read', state.read.has(id));
    });

    if (emptyState) {
      emptyState.hidden = visibleIds.size > 0;
      if (emptyMsg && visibleIds.size === 0) {
        if (state.read.size === cards.length && state.verdict !== 'read' && !q) {
          emptyMsg.textContent = 'All caught up. You have marked every video as read.';
        } else if (state.verdict === 'read' && state.read.size === 0) {
          emptyMsg.textContent = 'No videos marked as read yet.';
        } else {
          emptyMsg.textContent = 'No videos match your current filters.';
        }
      }
      if (emptyShowReadBtn) {
        emptyShowReadBtn.hidden = state.read.size === 0 || state.verdict === 'read';
      }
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

    if (hideReadBtn) {
      hideReadBtn.classList.toggle('active', state.hideRead);
      hideReadBtn.setAttribute('aria-pressed', state.hideRead ? 'true' : 'false');
      hideReadBtn.textContent = `Hide read (${state.read.size})`;
    }

    if (reviewedCountEl) {
      reviewedCountEl.textContent = String(state.read.size);
    }

    if (resetReadBtn) {
      resetReadBtn.hidden = state.read.size === 0;
    }

    if (statusEl) {
      const readNote = hiddenByRead
        ? ` · ${hiddenByRead} read hidden`
        : state.read.size
          ? ` · ${state.read.size} read`
          : '';
      statusEl.textContent = `Showing ${visibleIds.size} of ${cards.length} videos${readNote}`;
    }
  }

  function updateReadUI() {
    document.querySelectorAll('[data-read-id]').forEach((btn) => {
      const id = btn.dataset.readId || '';
      const marked = state.read.has(id);
      btn.setAttribute('aria-pressed', marked ? 'true' : 'false');
      btn.textContent = marked ? '✓ Read' : 'Mark read';
    });
    saveStoredSet(READ_KEY, state.read);
    applyFilters();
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
    saveStoredSet(QUEUE_KEY, state.queue);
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

  if (hideReadBtn) {
    hideReadBtn.addEventListener('click', () => {
      state.hideRead = !state.hideRead;
      saveStoredBool(HIDE_KEY, state.hideRead);
      applyFilters();
    });
  }

  if (resetReadBtn) {
    resetReadBtn.addEventListener('click', () => {
      state.read.clear();
      if (state.verdict === 'read') state.verdict = 'all';
      updateReadUI();
    });
  }

  if (emptyShowReadBtn) {
    emptyShowReadBtn.addEventListener('click', () => {
      state.verdict = 'read';
      applyFilters();
    });
  }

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

  document.querySelectorAll('[data-read-id]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const id = btn.dataset.readId || '';
      if (!id) return;
      if (state.read.has(id)) state.read.delete(id);
      else state.read.add(id);
      updateReadUI();
    });
  });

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
      lbJump.href = btn.dataset.lightboxUrl || '#top';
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

  document.querySelectorAll('dialog.bf-dialog').forEach((dlg) => {
    dlg.addEventListener('click', (ev) => {
      if (ev.target === dlg && typeof dlg.close === 'function') dlg.close();
    });
  });

  updateQueueUI();
  updateReadUI();
})();
