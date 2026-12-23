(() => {
  'use strict';

  for (const block of document.querySelectorAll('pre[data-copy]')) {
    const box = block.closest('.prompt-box');
    const button = document.createElement('button');
    button.type = 'button';
    button.textContent = block.dataset.copy || 'Copy';
    const status = document.createElement('span');
    status.setAttribute('role', 'status');
    status.className = 'copy-status';

    if (box) {
      const summary = box.querySelector('summary');
      const label = summary ? summary.textContent.trim() : 'snippet';
      button.setAttribute('aria-label', `${button.textContent} - ${label}`);
      box.append(button, status);
    } else {
      block.after(button, status);
    }

    button.addEventListener('click', () => {
      // Closed <details> cannot be selected and sandboxed previews restrict Clipboard API.
      const buffer = document.createElement('textarea');
      buffer.className = 'copy-buffer';
      buffer.readOnly = true;
      buffer.value = block.textContent || '';
      document.body.append(buffer);
      buffer.focus({ preventScroll: true });
      buffer.select();
      let copied = false;
      try {
        copied = document.execCommand('copy');
      } catch (_err) {
        copied = false;
      } finally {
        buffer.remove();
        button.focus({ preventScroll: true });
      }
      if (!copied) {
        const details = box ? box.querySelector('details') : null;
        if (details) details.open = true;
        const selection = window.getSelection();
        if (selection) selection.selectAllChildren(block);
      }
      document.querySelectorAll('.copy-status:not(:empty)').forEach((el) => {
        el.textContent = '';
      });
      status.textContent = copied ? 'Copied' : 'Text selected. Use Copy, Ctrl+C or Cmd+C.';
    });
  }
})();
