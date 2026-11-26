// ===== ADMIN PANEL PAGE =====

const AdminPage = {
  template() {
    return `
      <div class="page-enter">
        <div class="page-header">
          <div class="page-header-left">
            <h2>🛡️ Admin Panel</h2>
            <p>Monitor all registered users and their activity</p>
          </div>
          <span class="admin-badge">Admin Access</span>
        </div>

        <!-- Admin Stat Cards -->
        <div class="stats-grid" id="admin-stats-grid"></div>

        <!-- Users Table -->
        <div class="card" style="margin-top:0;">
          <div class="card-header">
            <span class="card-title">👥 Registered Users</span>
            <div class="search-wrapper" style="max-width:260px;">
              <span class="search-icon">🔍</span>
              <input
                type="text"
                id="admin-search"
                class="search-input"
                placeholder="Search by name or email…"
                oninput="AdminPage.filterTable(this.value)"
              />
            </div>
          </div>
          <div class="table-wrapper" id="admin-table-wrapper">
            <table id="admin-users-table">
              <thead>
                <tr>
                  <th>#</th>
                  <th>Name</th>
                  <th>Email</th>
                  <th>Joined</th>
                  <th>Last Login</th>
                  <th>Login Count</th>
                  <th>Applications</th>
                </tr>
              </thead>
              <tbody id="admin-users-tbody"></tbody>
            </table>
          </div>
        </div>
      </div>`;
  },

  _allRows: [],

  init() {
    this.renderStats();
    this.renderTable();
  },

  renderStats() {
    const users = Storage.getAllUsersForAdmin();
    const internships = Storage.getAllInternshipsForAdmin();

    const today = new Date().toDateString();
    const activeToday = users.filter(u => {
      if (!u.lastLogin) return false;
      return new Date(u.lastLogin).toDateString() === today;
    }).length;

    const totalLogins = users.reduce((sum, u) => sum + (u.loginCount || 0), 0);

    document.getElementById('admin-stats-grid').innerHTML = `
      <div class="stat-card total">
        <div class="stat-icon">👥</div>
        <div class="stat-info">
          <div class="stat-value">${users.length}</div>
          <div class="stat-label">Total Users</div>
        </div>
      </div>
      <div class="stat-card applied">
        <div class="stat-icon">🟢</div>
        <div class="stat-info">
          <div class="stat-value">${activeToday}</div>
          <div class="stat-label">Active Today</div>
        </div>
      </div>
      <div class="stat-card interview">
        <div class="stat-icon">🔐</div>
        <div class="stat-info">
          <div class="stat-value">${totalLogins}</div>
          <div class="stat-label">Total Logins</div>
        </div>
      </div>
      <div class="stat-card offer">
        <div class="stat-icon">📋</div>
        <div class="stat-info">
          <div class="stat-value">${internships.length}</div>
          <div class="stat-label">Total Applications</div>
        </div>
      </div>`;
  },

  renderTable() {
    const users = Storage.getAllUsersForAdmin();
    const internships = Storage.getAllInternshipsForAdmin();

    this._allRows = users.map((u, i) => {
      const appCount = internships.filter(a => a.userId === u.id).length;
      return {
        index: i + 1,
        name: u.name,
        email: u.email,
        joined: u.createdAt ? formatDate(u.createdAt.split('T')[0]) : '—',
        lastLogin: u.lastLogin ? this._timeAgoFull(u.lastLogin) : 'Never',
        loginCount: u.loginCount || 0,
        appCount,
        searchText: `${u.name} ${u.email}`.toLowerCase(),
      };
    });

    this._renderRows(this._allRows);
  },

  _renderRows(rows) {
    const tbody = document.getElementById('admin-users-tbody');
    if (!tbody) return;

    if (!rows.length) {
      tbody.innerHTML = `<tr><td colspan="7" style="text-align:center;padding:2rem;color:var(--text-muted);">No users found.</td></tr>`;
      return;
    }

    tbody.innerHTML = rows.map(r => `
      <tr>
        <td data-label="#">${r.index}</td>
        <td data-label="Name"><strong>${escHtml(r.name)}</strong></td>
        <td data-label="Email"><span class="admin-email">${escHtml(r.email)}</span></td>
        <td data-label="Joined">${r.joined}</td>
        <td data-label="Last Login"><span class="admin-last-login">${r.lastLogin}</span></td>
        <td data-label="Logins"><span class="admin-login-count">${r.loginCount}</span></td>
        <td data-label="Applications"><span class="badge badge-applied">${r.appCount} apps</span></td>
      </tr>`).join('');
  },

  filterTable(query) {
    const q = query.toLowerCase().trim();
    const filtered = q
      ? this._allRows.filter(r => r.searchText.includes(q))
      : this._allRows;
    this._renderRows(filtered);
  },

  _timeAgoFull(iso) {
    const diff = Date.now() - new Date(iso).getTime();
    const mins = Math.floor(diff / 60000);
    if (mins < 1)  return 'Just now';
    if (mins < 60) return `${mins}m ago`;
    const hrs = Math.floor(mins / 60);
    if (hrs < 24)  return `${hrs}h ago`;
    const days = Math.floor(hrs / 24);
    if (days < 7)  return `${days}d ago`;
    return formatDate(new Date(iso).toISOString().split('T')[0]);
  },
};
