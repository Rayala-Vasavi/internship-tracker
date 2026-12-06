// ===== DASHBOARD PAGE =====

const DashboardPage = {
  template() {
    return `
      <div class="page-enter">
        <div class="page-header">
          <div class="page-header-left">
            <h2>Dashboard</h2>
            <p>Here's a snapshot of your internship journey</p>
          </div>
          <button class="btn btn-primary" onclick="App.navigate('add-internship')">
            ➕ Add Internship
          </button>
        </div>

        <!-- Stats Grid -->
        <div class="stats-grid" id="stats-grid"></div>

        <!-- Main Grid: Recent Activity + Upcoming Reminders -->
        <div class="dashboard-grid">
          <div class="card">
            <div class="card-header">
              <span class="card-title">📂 Recent Applications</span>
              <a href="#" onclick="App.navigate('applications');return false;" style="font-size:0.8125rem;color:var(--primary);font-weight:600;">View All</a>
            </div>
            <div class="card-body" id="recent-activity-list">
              <div class="loading-spinner"><div class="spinner"></div></div>
            </div>
          </div>

          <div class="card">
            <div class="card-header">
              <span class="card-title">🔔 Upcoming Reminders</span>
              <a href="#" onclick="App.navigate('reminders');return false;" style="font-size:0.8125rem;color:var(--primary);font-weight:600;">View All</a>
            </div>
            <div class="card-body" id="upcoming-reminders-list">
              <div class="loading-spinner"><div class="spinner"></div></div>
            </div>
          </div>
        </div>
      </div>`;
  },

  init() {
    this.renderStats();
    this.renderRecentActivity();
    this.renderUpcomingReminders();
  },

  async renderStats() {
    let s;
    try {
      s = await InternshipApi.stats();
    } catch (err) {
      const box = document.getElementById('stats-grid');
      if (box) box.textContent = err.message;
      return;
    }
    const grid = document.getElementById('stats-grid');
    if (!grid) return;
    grid.innerHTML = `
        <div class="stat-icon">📋</div>
        <div class="stat-info">
          <div class="stat-value">${s.total}</div>
          <div class="stat-label">Total Applications</div>
        </div>
      </div>
      <div class="stat-card applied">
        <div class="stat-icon">📤</div>
        <div class="stat-info">
          <div class="stat-value">${s.applied}</div>
          <div class="stat-label">Applied</div>
        </div>
      </div>
      <div class="stat-card interview">
        <div class="stat-icon">🎙️</div>
        <div class="stat-info">
          <div class="stat-value">${s.interview}</div>
          <div class="stat-label">Interview</div>
        </div>
      </div>
      <div class="stat-card offer">
        <div class="stat-icon">✅</div>
        <div class="stat-info">
          <div class="stat-value">${s.offer}</div>
          <div class="stat-label">Offer</div>
        </div>
      </div>
      <div class="stat-card rejected">
        <div class="stat-icon">❌</div>
        <div class="stat-info">
          <div class="stat-value">${s.rejected}</div>
          <div class="stat-label">Rejected</div>
        </div>
      </div>`;
  },

  async renderRecentActivity() {
    let list;
    try {
      list = (await InternshipApi.list())
        .sort((a, b) => new Date(b.updatedAt) - new Date(a.updatedAt))
        .slice(0, 6);
    } catch (err) {
      const box = document.getElementById('recent-activity-list');
      if (box) box.textContent = err.message;
      return;
    }
    const container = document.getElementById('recent-activity-list');
    if (!container) return;
    if (!list.length) {
      container.innerHTML = `
        <div class="empty-state">
          <div class="empty-icon">📭</div>
          <h3>No applications yet</h3>
          <p>Start tracking your internship journey!</p>
          <button class="btn btn-primary btn-sm" onclick="App.navigate('add-internship')">Add Your First</button>
        </div>`;
      return;
    }
    container.innerHTML = `<div class="activity-list">
      ${list.map(i => `
        <div class="activity-item" onclick="App.navigate('applications')">
          <div class="activity-dot ${i.status.toLowerCase()}"></div>
          <div class="activity-info">
            <strong>${escHtml(i.company)}</strong>
            <span>${escHtml(i.role)} · ${getStatusBadge(i.status).replace(/<[^>]+>/g, i.status)}</span>
          </div>
          <div class="activity-time">${timeAgo(i.updatedAt)}</div>
        </div>`).join('')}
    </div>`;
  },

  async renderUpcomingReminders() {
    let list;
    try {
      list = await ReminderApi.upcoming(7);
    } catch (err) {
      const box = document.getElementById('upcoming-reminders-list');
      if (box) box.textContent = err.message;
      return;
    }
    const container = document.getElementById('upcoming-reminders-list');
    if (!container) return;
    if (!list.length) {
      container.innerHTML = `
        <div class="empty-state">
          <div class="empty-icon">📅</div>
          <h3>No upcoming reminders</h3>
          <p>Add reminders for follow-ups and interviews.</p>
          <button class="btn btn-primary btn-sm" onclick="App.navigate('reminders')">Add Reminder</button>
        </div>`;
      return;
    }
    container.innerHTML = `<div class="reminder-list">
      ${list.map(r => `
        <div class="reminder-item">
          <div class="reminder-info">
            <div class="reminder-title">${escHtml(r.title)}</div>
            <div class="reminder-meta">${formatDate(r.dueDate)}</div>
          </div>
          ${getReminderDueLabel(r.dueDate, r.done)}
        </div>`).join('')}
    </div>`;
  },
};

