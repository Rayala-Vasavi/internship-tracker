// ===== REMINDERS PAGE =====

const RemindersPage = {
  template() {
    const internships = Storage.getAllInternships();
    const internshipOptions = internships.length
      ? internships.map(i => `<option value="${i.id}">${escHtml(i.company)} — ${escHtml(i.role)}</option>`).join('')
      : '<option value="">No internships yet</option>';

    return `
      <div class="page-enter">
        <div class="page-header">
          <div class="page-header-left">
            <h2>Reminders & Notes</h2>
            <p>Stay on top of follow-ups and interview prep</p>
          </div>
        </div>

        <!-- Add Reminder Form -->
        <div class="card" style="margin-bottom:1.5rem;">
          <div class="card-header">
            <span class="card-title">🔔 Add a Reminder</span>
          </div>
          <div class="card-body">
            <form id="reminder-form" onsubmit="RemindersPage.handleAdd(event)" novalidate>
              <div class="form-grid" style="margin-bottom:1rem;">
                <div class="form-group full-width">
                  <label class="form-label" for="r-title">Reminder Title <span class="req">*</span></label>
                  <input class="form-input" type="text" id="r-title"
                    placeholder="e.g. Follow up with Google recruiter…" maxlength="120" />
                  <span class="form-error" id="r-title-err">Title is required.</span>
                </div>
                <div class="form-group">
                  <label class="form-label" for="r-due">Due Date <span class="req">*</span></label>
                  <input class="form-input" type="date" id="r-due" />
                  <span class="form-error" id="r-due-err">Due date is required.</span>
                </div>
                <div class="form-group">
                  <label class="form-label" for="r-internship">Linked Internship <span style="color:var(--text-muted);font-weight:400;">(optional)</span></label>
                  <select class="form-select" id="r-internship">
                    <option value="">None</option>
                    ${internshipOptions}
                  </select>
                </div>
              </div>
              <div style="display:flex;justify-content:flex-end;">
                <button type="submit" class="btn btn-primary">➕ Add Reminder</button>
              </div>
            </form>
          </div>
        </div>

        <!-- Reminders List -->
        <div class="card">
          <div class="card-header">
            <span class="card-title">📋 All Reminders</span>
            <div style="display:flex;gap:0.5rem;align-items:center;">
              <select class="filter-select" id="reminder-filter" onchange="RemindersPage.renderList()" style="font-size:0.8125rem;padding:4px 1.75rem 4px 8px;">
                <option value="all">All</option>
                <option value="pending">Pending</option>
                <option value="done">Done</option>
              </select>
            </div>
          </div>
          <div class="card-body" id="reminders-list-container">
            <div class="loading-spinner"><div class="spinner"></div></div>
          </div>
        </div>
      </div>`;
  },

  init() {
    this.renderList();
    // Set today as min date for due date input
    const dueDateInput = document.getElementById('r-due');
    if (dueDateInput) {
      const today = new Date().toISOString().split('T')[0];
      dueDateInput.min = today;
    }
  },

  handleAdd(e) {
    e.preventDefault();
    const title  = document.getElementById('r-title').value.trim();
    const due    = document.getElementById('r-due').value;
    const intId  = document.getElementById('r-internship').value;

    // Clear errors
    ['r-title-err','r-due-err'].forEach(id => {
      const el = document.getElementById(id);
      if (el) el.classList.remove('visible');
    });
    ['r-title','r-due'].forEach(id => {
      document.getElementById(id)?.classList.remove('error');
    });

    let valid = true;
    if (!title) {
      document.getElementById('r-title').classList.add('error');
      document.getElementById('r-title-err').classList.add('visible');
      valid = false;
    }
    if (!due) {
      document.getElementById('r-due').classList.add('error');
      document.getElementById('r-due-err').classList.add('visible');
      valid = false;
    }
    if (!valid) return;

    Storage.addReminder({ title, dueDate: due, internshipId: intId || null });
    showToast('Reminder added! 🔔', 'success');

    // Reset form
    document.getElementById('r-title').value = '';
    document.getElementById('r-due').value   = '';
    document.getElementById('r-internship').value = '';
    this.renderList();
  },

  renderList() {
    const container = document.getElementById('reminders-list-container');
    if (!container) return;

    const filter = document.getElementById('reminder-filter')?.value || 'all';
    let list = Storage.getAllReminders()
      .sort((a, b) => {
        if (a.done !== b.done) return a.done ? 1 : -1;
        return new Date(a.dueDate) - new Date(b.dueDate);
      });

    if (filter === 'pending') list = list.filter(r => !r.done);
    if (filter === 'done')    list = list.filter(r => r.done);

    if (!list.length) {
      container.innerHTML = `
        <div class="empty-state">
          <div class="empty-icon">🔔</div>
          <h3>${filter === 'done' ? 'No completed reminders' : 'No reminders yet'}</h3>
          <p>${filter === 'pending' || filter === 'all' ? 'Add a reminder above to stay on track.' : ''}</p>
        </div>`;
      return;
    }

    // Get internship map for quick lookup
    const internships = {};
    Storage.getAllInternships().forEach(i => { internships[i.id] = i; });

    container.innerHTML = `
      <div class="reminder-list">
        ${list.map(r => {
          const linked = r.internshipId && internships[r.internshipId];
          return `
          <div class="reminder-item ${r.done ? 'done' : ''}" id="rem-${r.id}">
            <button class="reminder-check ${r.done ? 'checked' : ''}"
              onclick="RemindersPage.toggleDone('${r.id}')"
              title="${r.done ? 'Mark as pending' : 'Mark as done'}">
              ${r.done ? '✓' : ''}
            </button>
            <div class="reminder-info">
              <div class="reminder-title">${escHtml(r.title)}</div>
              <div class="reminder-meta">
                ${linked ? `📂 ${escHtml(linked.company)} — ${escHtml(linked.role)} · ` : ''}
                ${formatDate(r.dueDate)}
              </div>
            </div>
            ${getReminderDueLabel(r.dueDate, r.done)}
            <button class="btn btn-danger btn-sm btn-icon" title="Delete"
              onclick="RemindersPage.handleDelete('${r.id}')">🗑️</button>
          </div>`;
        }).join('')}
      </div>`;
  },

  toggleDone(id) {
    Storage.toggleReminderDone(id);
    this.renderList();
  },

  async handleDelete(id) {
    const ok = await showConfirm('Delete this reminder?', 'Delete Reminder', 'Delete', 'btn-danger');
    if (!ok) return;
    Storage.deleteReminder(id);
    showToast('Reminder deleted.', 'success');
    this.renderList();
  },
};
