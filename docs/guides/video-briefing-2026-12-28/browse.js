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
  const wlPillCountEl = document.getElementById('wl-pill-count');
  const statusEl = document.getElementById('filter-status');
  const emptyState = document.getElementById('bf-empty');
  const emptyMsg = document.getElementById('bf-empty-msg');
  const resetBtn = document.getElementById('bf-reset-filters');
  const emptyShowReadBtn = document.getElementById('bf-show-reviewed');

  const cards = Array.from(document.querySelectorAll('.bf-card[data-group]'));
  const sections = Array.from(document.querySelectorAll('.bf-section[data-section-theme]'));
  const railGroups = Array.from(document.querySelectorAll('.bf-rail-group[data-rail-theme]'));
  const railItems = Array.from(document.querySelectorAll('.bf-rail-item[data-rail-id]'));

  const wlSection = document.getElementById('watch-later-section');
  const wlList = document.getElementById('watch-later-list');
  const wlMeta = document.getElementById('wl-meta');
  const wlRailGroup = document.getElementById('rail-watch-later');
  const wlRailList = document.getElementById('rail-watch-later-list');

  const queueOpenBtn = document.getElementById('queue-open-btn');
  const queueCountEl = document.getElementById('queue-count');
  const queueDialog = document.getElementById('queue-dialog');
  const queueListEl = document.getElementById('queue-list');
  const queueSummaryEl = document.getElementById('queue-summary');
  const queueJumpBtn = document.getElementById('queue-jump-btn');

  const syncOpenBtn = document.getElementById('sync-open-btn');
  const syncDialog = document.getElementById('sync-dialog');
  const syncModeLabel = document.getElementById('sync-mode-label');
  const syncLinkInput = document.getElementById('sync-link-input');
  const syncCopyBtn = document.getElementById('sync-copy-btn');
  const syncJsonBox = document.getElementById('sync-json-box');
  const syncExportBtn = document.getElementById('sync-export-btn');
  const syncImportBtn = document.getElementById('sync-import-btn');
  const syncFeedback = document.getElementById('sync-feedback');

  const lightbox = document.getElementById('frame-lightbox');
  const lbImg = document.getElementById('lb-img');
  const lbTitle = document.getElementById('lb-title');
  const lbCap = document.getElementById('lb-cap');
  const lbJump = document.getElementById('lb-jump');

  // Remember each card's home theme container and order so removing from Watch later restores it cleanly.
  const cardOrigin = new Map();
  const listOrder = new Map();
  cards.forEach((card) => {
    const parent = card.parentElement;
    if (!parent) return;
    const idx = listOrder.get(parent) || 0;
    cardOrigin.set(card, { list: parent, order: idx });
    listOrder.set(parent, idx + 1);
  });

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

  // Ensure any persisted read video is cleared from watch-later on load.
  state.read.forEach((id) => state.queue.delete(id));

  let suppressBroadcast = false;
  const knownIds = new Set(cards.map((c) => c.dataset.videoId || '').filter(Boolean));

  function getSnapshot() {
    return {
      read: Array.from(state.read).sort(),
      queue: Array.from(state.queue).filter((id) => !state.read.has(id)).sort(),
      hideRead: state.hideRead,
    };
  }

  function broadcastState() {
    if (suppressBroadcast) return;
    window.dispatchEvent(new CustomEvent('vb:state-change', { detail: getSnapshot() }));
  }

  function buildSyncLink() {
    const snap = getSnapshot();
    const base = window.location.href.split('#')[0];
    if (!snap.read.length && !snap.queue.length) return base;
    return `${base}#s=2.${snap.read.join(',')}.${snap.queue.join(',')}`;
  }

  function applyHashSyncOnLoad() {
    const rawHash = window.location.hash || '';
    if (!rawHash.startsWith('#s=2.')) return false;
    const payload = rawHash.slice(5);
    const parts = payload.split('.');
    if (parts.length < 2) return false;
    const incomingRead = (parts[0] || '').split(',').filter((id) => knownIds.has(id));
    const incomingQueue = (parts[1] || '').split(',').filter((id) => knownIds.has(id));
    incomingRead.forEach((id) => {
      state.read.add(id);
      state.queue.delete(id);
    });
    incomingQueue.forEach((id) => {
      if (!state.read.has(id)) state.queue.add(id);
    });
    try {
      window.history.replaceState(null, '', window.location.pathname + window.location.search);
    } catch {
      // Ignore under strict sandbox CSP.
    }
    return incomingRead.length > 0 || incomingQueue.length > 0;
  }

  function refreshSyncDialog() {
    if (syncLinkInput) syncLinkInput.value = buildSyncLink();
    if (syncJsonBox) syncJsonBox.value = JSON.stringify(getSnapshot(), null, 2);
  }

  function copyTextFallback(text) {
    const ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.className = 'vb-sr-copy';
    document.body.appendChild(ta);
    ta.select();
    let ok = false;
    try { ok = document.execCommand('copy'); } catch { ok = false; }
    document.body.removeChild(ta);
    return ok;
  }

  function syncButtonsAndSave() {
    document.querySelectorAll('[data-read-id]').forEach((btn) => {
      const id = btn.dataset.readId || '';
      const marked = state.read.has(id);
      btn.setAttribute('aria-pressed', marked ? 'true' : 'false');
      btn.textContent = marked ? '✓ Read' : 'Mark read';
    });
    document.querySelectorAll('[data-queue-id]').forEach((btn) => {
      const id = btn.dataset.queueId || '';
      const saved = state.queue.has(id) && !state.read.has(id);
      btn.setAttribute('aria-pressed', saved ? 'true' : 'false');
      btn.textContent = saved ? 'In Watch later' : '+ Watch later';
    });
    saveStoredSet(READ_KEY, state.read);
    saveStoredSet(QUEUE_KEY, state.queue);
    saveStoredBool(HIDE_KEY, state.hideRead);
    applyFilters();
    if (syncDialog && syncDialog.open) refreshSyncDialog();
    broadcastState();
  }

  function formatDuration(totalSec) {
    const mins = Math.round(totalSec / 60);
    if (mins < 60) return `${mins} min`;
    const hrs = Math.floor(mins / 60);
    const rem = mins % 60;
    return rem ? `${hrs}h ${rem}m` : `${hrs}h`;
  }

  function relocateCards() {
    if (!wlList) return;
    const toRestore = new Map();

    cards.forEach((card) => {
      const id = card.dataset.videoId || '';
      const inWatchLater = state.queue.has(id) && !state.read.has(id);
      if (inWatchLater) {
        if (card.parentElement !== wlList) wlList.appendChild(card);
      } else {
        const origin = cardOrigin.get(card);
        if (origin && card.parentElement !== origin.list) {
          if (!toRestore.has(origin.list)) toRestore.set(origin.list, []);
          toRestore.get(origin.list).push({ card, order: origin.order });
        }
      }
    });

    // Re-insert restored cards into their original theme position in order.
    toRestore.forEach((entries, listEl) => {
      entries.sort((a, b) => a.order - b.order);
      entries.forEach(({ card, order }) => {
        const siblings = Array.from(listEl.children);
        const before = siblings.find((sib) => {
          const sibOrigin = cardOrigin.get(sib);
          return sibOrigin && sibOrigin.order > order;
        });
        listEl.insertBefore(card, before || null);
      });
    });
  }

  function renderWatchLaterRail(visibleWlCards) {
    if (!wlRailGroup || !wlRailList) return;
    wlRailList.textContent = '';
    wlRailGroup.hidden = visibleWlCards.length === 0;
    const titleEl = wlRailGroup.querySelector('.bf-rail-wl-count');
    if (titleEl) titleEl.textContent = String(visibleWlCards.length);
    visibleWlCards.forEach((card) => {
      const id = card.dataset.videoId || '';
      const li = document.createElement('li');
      li.className = 'bf-rail-item';
      const a = document.createElement('a');
      a.className = 'bf-rail-link';
      a.href = `#vid-${id}`;
      const dot = document.createElement('span');
      dot.className = `bf-vdot v-${card.dataset.verdict || 'skim'}`;
      dot.setAttribute('aria-hidden', 'true');
      const txt = document.createElement('span');
      txt.textContent = card.dataset.title || '';
      a.appendChild(dot);
      a.appendChild(txt);
      li.appendChild(a);
      wlRailList.appendChild(li);
    });
  }

  function applyFilters() {
    relocateCards();

    const q = state.query.trim().toLowerCase();
    const visibleUnreviewedIds = new Set();
    const visibleThemes = new Set();
    const visibleWlCards = [];
    let hiddenByRead = 0;
    let totalWlSec = 0;
    let totalWlCount = 0;

    cards.forEach((card) => {
      const theme = card.dataset.group || '';
      const verdict = card.dataset.verdict || '';
      const id = card.dataset.videoId || '';
      const hay = (card.dataset.search || '').toLowerCase();
      const isRead = state.read.has(id);
      const inWatchLater = state.queue.has(id) && !isRead;

      card.classList.toggle('is-read', isRead);
      if (inWatchLater) {
        totalWlCount += 1;
        totalWlSec += Number(card.dataset.durationSec || '0');
      }

      const themeOk = state.theme === 'all' || theme === state.theme;
      const searchOk = !q || hay.includes(q);

      if (inWatchLater) {
        const showWl = state.verdict !== 'read' && themeOk && searchOk;
        card.hidden = !showWl;
        if (showWl) visibleWlCards.push(card);
        return;
      }

      let verdictOk = true;
      if (state.verdict === 'queued') {
        verdictOk = false;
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
        visibleUnreviewedIds.add(id);
        visibleThemes.add(theme);
      }
    });

    sections.forEach((sec) => {
      sec.hidden = !visibleThemes.has(sec.dataset.sectionTheme || '');
    });

    if (wlSection) {
      wlSection.hidden = state.verdict === 'read' || visibleWlCards.length === 0;
    }

    if (wlMeta) {
      const label = totalWlCount === 1 ? '1 video' : `${totalWlCount} videos`;
      wlMeta.textContent = totalWlCount ? `${label} · ${formatDuration(totalWlSec)} to watch` : '0 videos';
    }

    railGroups.forEach((grp) => {
      grp.hidden = !visibleThemes.has(grp.dataset.railTheme || '');
    });

    railItems.forEach((li) => {
      const id = li.dataset.railId || '';
      li.hidden = !visibleUnreviewedIds.has(id);
      const a = li.querySelector('.bf-rail-link');
      if (a) a.classList.toggle('is-read', state.read.has(id));
    });

    renderWatchLaterRail(visibleWlCards);

    const totalVisible = visibleUnreviewedIds.size + visibleWlCards.length;
    if (emptyState) {
      emptyState.hidden = totalVisible > 0;
      if (emptyMsg && totalVisible === 0) {
        if (state.verdict === 'queued') {
          emptyMsg.textContent = 'No videos in Watch later yet. Tap "+ Watch later" on any card to move it here.';
        } else if (state.read.size === cards.length && state.verdict !== 'read' && !q) {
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

    if (reviewedCountEl) reviewedCountEl.textContent = String(state.read.size);
    if (wlPillCountEl) wlPillCountEl.textContent = String(totalWlCount);
    if (queueCountEl) queueCountEl.textContent = String(totalWlCount);
    if (resetReadBtn) resetReadBtn.hidden = state.read.size === 0;

    if (statusEl) {
      const extras = [];
      if (totalWlCount && state.verdict !== 'queued') extras.push(`${totalWlCount} watch later`);
      if (hiddenByRead) extras.push(`${hiddenByRead} read hidden`);
      else if (state.read.size && state.verdict !== 'read') extras.push(`${state.read.size} read`);
      const suffix = extras.length ? ` · ${extras.join(' · ')}` : '';
      statusEl.textContent = `Showing ${visibleUnreviewedIds.size} unreviewed${state.verdict === 'queued' ? ` (${visibleWlCards.length} in Watch later)` : ''}${suffix}`;
    }
  }

  function updateReadUI() {
    syncButtonsAndSave();
  }

  function updateQueueUI() {
    syncButtonsAndSave();
  }

  function renderQueueDialog() {
    if (!queueListEl || !queueSummaryEl) return;
    queueListEl.textContent = '';
    const queuedCards = cards.filter((c) => {
      const id = c.dataset.videoId || '';
      return state.queue.has(id) && !state.read.has(id);
    });
    if (queueJumpBtn) queueJumpBtn.hidden = queuedCards.length === 0;
    if (!queuedCards.length) {
      queueSummaryEl.textContent = 'No videos in Watch later yet. Tap "+ Watch later" on any card to move it into your Watch later section.';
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
    queueSummaryEl.textContent = `${queuedCards.length} video(s) in Watch later · approx. ${formatDuration(totalSec)} total watch time`;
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
      if (state.read.has(id)) {
        state.read.delete(id);
      } else {
        state.read.add(id);
        state.queue.delete(id);
      }
      updateQueueUI();
      updateReadUI();
    });
  });

  document.querySelectorAll('[data-queue-id]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const id = btn.dataset.queueId || '';
      if (!id) return;
      if (state.queue.has(id)) {
        state.queue.delete(id);
      } else {
        state.read.delete(id);
        state.queue.add(id);
      }
      updateReadUI();
      updateQueueUI();
    });
  });

  if (queueOpenBtn && queueDialog) {
    queueOpenBtn.addEventListener('click', () => {
      renderQueueDialog();
      if (typeof queueDialog.showModal === 'function') queueDialog.showModal();
    });
  }

  if (queueJumpBtn && queueDialog && wlSection) {
    queueJumpBtn.addEventListener('click', () => {
      queueDialog.close();
      state.verdict = 'queued';
      applyFilters();
      wlSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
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

  if (syncOpenBtn && syncDialog) {
    syncOpenBtn.addEventListener('click', () => {
      if (syncFeedback) syncFeedback.textContent = '';
      refreshSyncDialog();
      if (typeof syncDialog.showModal === 'function') syncDialog.showModal();
    });
  }

  if (syncCopyBtn && syncLinkInput) {
    syncCopyBtn.addEventListener('click', () => {
      refreshSyncDialog();
      const val = syncLinkInput.value;
      const done = (ok) => {
        if (syncFeedback) {
          syncFeedback.textContent = ok
            ? 'Sync link copied. Open it on another device to import your picks.'
            : 'Select the link field above and copy it manually.';
        }
      };
      if (navigator.clipboard && typeof navigator.clipboard.writeText === 'function') {
        navigator.clipboard.writeText(val).then(() => done(true), () => done(copyTextFallback(val)));
      } else {
        done(copyTextFallback(val));
      }
    });
  }

  if (syncExportBtn) {
    syncExportBtn.addEventListener('click', () => {
      refreshSyncDialog();
      const jsonText = JSON.stringify(getSnapshot(), null, 2);
      try {
        const blob = new Blob([jsonText], { type: 'application/json' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'video-briefing-picks.json';
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
        if (syncFeedback) syncFeedback.textContent = 'Downloaded video-briefing-picks.json.';
      } catch {
        if (syncFeedback) syncFeedback.textContent = 'Copy the JSON from the box above to back up your picks.';
      }
    });
  }

  if (syncImportBtn && syncJsonBox) {
    syncImportBtn.addEventListener('click', () => {
      try {
        const parsed = JSON.parse(syncJsonBox.value || '{}');
        const nextRead = Array.isArray(parsed.read) ? parsed.read.filter((id) => knownIds.has(id)) : [];
        const nextQueue = Array.isArray(parsed.queue) ? parsed.queue.filter((id) => knownIds.has(id)) : [];
        state.read = new Set(nextRead);
        state.queue = new Set(nextQueue.filter((id) => !state.read.has(id)));
        if (typeof parsed.hideRead === 'boolean') state.hideRead = parsed.hideRead;
        syncButtonsAndSave();
        if (syncFeedback) {
          syncFeedback.textContent = `Imported ${state.read.size} read and ${state.queue.size} Watch later picks.`;
        }
      } catch {
        if (syncFeedback) syncFeedback.textContent = 'Could not parse JSON. Paste a valid backup object.';
      }
    });
  }

  // Event bridge for optional live sync server (zero fetch() calls inside static bundle).
  window.addEventListener('vb:apply-state', (ev) => {
    const d = ev.detail;
    if (!d || typeof d !== 'object') return;
    suppressBroadcast = true;
    try {
      const rList = Array.isArray(d.read) ? d.read.filter((id) => knownIds.has(id)) : [];
      const qList = Array.isArray(d.queue) ? d.queue.filter((id) => knownIds.has(id)) : [];
      if (d.mode === 'replace') {
        state.read = new Set(rList);
        state.queue = new Set(qList.filter((id) => !state.read.has(id)));
      } else {
        rList.forEach((id) => {
          state.read.add(id);
          state.queue.delete(id);
        });
        qList.forEach((id) => {
          if (!state.read.has(id)) state.queue.add(id);
        });
      }
      if (typeof d.hideRead === 'boolean') state.hideRead = d.hideRead;
      syncButtonsAndSave();
    } finally {
      suppressBroadcast = false;
    }
  });

  window.addEventListener('vb:sync-status', (ev) => {
    if (!syncModeLabel || !ev.detail) return;
    syncModeLabel.textContent = ev.detail.text || 'Saved in this browser';
    syncModeLabel.classList.toggle('is-live', Boolean(ev.detail.synced));
  });

  const importedFromHash = applyHashSyncOnLoad();
  suppressBroadcast = !importedFromHash;
  syncButtonsAndSave();
  suppressBroadcast = false;
  if (importedFromHash && statusEl) {
    statusEl.textContent = `${statusEl.textContent} · picks synced from link`;
  }
})();
