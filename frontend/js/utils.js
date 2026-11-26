// ===== UTILITIES =====

/** Generate a short unique ID */
function generateId() {
  return Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
}

/** Format ISO date string to readable: "Apr 7, 2025" */
function formatDate(dateStr) {
  if (!dateStr) return '—';
  const d = new Date(dateStr + 'T00:00:00');
  return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
}

/** Format ISO date for <input type="date"> (YYYY-MM-DD) */
function formatDateInput(dateStr) {
  if (!dateStr) return '';
  return dateStr.slice(0, 10);
}

/** Return relative time string like "2 days ago" */
function timeAgo(dateStr) {
  if (!dateStr) return '';
  const diff = Date.now() - new Date(dateStr).getTime();
  const secs = Math.floor(diff / 1000);
  if (secs < 60) return 'just now';
  const mins = Math.floor(secs / 60);
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.floor(mins / 60);
  if (hrs < 24) return `${hrs}h ago`;
  const days = Math.floor(hrs / 24);
  if (days < 30) return `${days}d ago`;
  return formatDate(dateStr);
}

/** Return badge HTML for a given status */
function getStatusBadge(status) {
  const map = {
    'Applied':   ['badge-applied',   '📤'],
    'Interview': ['badge-interview', '🎙️'],
    'Offer':     ['badge-offer',     '✅'],
    'Rejected':  ['badge-rejected',  '❌'],
  };
  const [cls, icon] = map[status] || ['badge-applied', '📋'];
  return `<span class="badge ${cls}">${status}</span>`;
}

/** Show a toast notification */
function showToast(message, type = 'default') {
  const container = document.getElementById('toast-container');
  if (!container) return;
  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  const icons = { success: '✅', error: '❌', warning: '⚠️', default: 'ℹ️' };
  toast.innerHTML = `<span>${icons[type] || icons.default}</span><span>${message}</span>`;
  container.appendChild(toast);
  setTimeout(() => {
    toast.style.animation = 'slideInRight 0.3s ease reverse';
    setTimeout(() => toast.remove(), 280);
  }, 3000);
}

/** Show a confirmation dialog, returns a Promise<boolean> */
function showConfirm(message, title = 'Confirm Action', okLabel = 'Delete', okClass = 'btn-danger') {
  return new Promise((resolve) => {
    const dialog = document.getElementById('confirm-dialog');
    document.getElementById('confirm-title').textContent = title;
    document.getElementById('confirm-message').textContent = message;
    const okBtn = document.getElementById('confirm-ok');
    okBtn.textContent = okLabel;
    okBtn.className = `btn ${okClass}`;
    dialog.classList.remove('hidden');
    const close = (result) => {
      dialog.classList.add('hidden');
      resolve(result);
    };
    okBtn.onclick = () => close(true);
    document.getElementById('confirm-cancel').onclick = () => close(false);
    document.querySelector('.confirm-backdrop').onclick = () => close(false);
  });
}

/** Escape HTML to prevent XSS */
function escHtml(str) {
  if (!str) return '';
  return str.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}

/** Get reminder due label */
function getReminderDueLabel(dueDateStr, done) {
  if (done) return `<span class="reminder-due done-label">Done</span>`;
  const today = new Date(); today.setHours(0,0,0,0);
  const due   = new Date(dueDateStr + 'T00:00:00');
  const diff  = Math.floor((due - today) / 86400000);
  if (diff < 0)  return `<span class="reminder-due overdue">Overdue (${formatDate(dueDateStr)})</span>`;
  if (diff === 0) return `<span class="reminder-due today">Due Today</span>`;
  if (diff <= 7)  return `<span class="reminder-due upcoming">In ${diff} day${diff===1?'':'s'}</span>`;
  return `<span class="reminder-due upcoming">${formatDate(dueDateStr)}</span>`;
}
