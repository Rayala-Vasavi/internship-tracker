// ===== APPLICATIONS PAGE =====

const ApplicationsPage = {
  _searchTerm: '',
  _statusFilter: '',
  _dateFrom: '',
  _dateTo: '',

  template() {
    return `
      <div class="page-enter">
        <div class="page-header">
          <div class="page-header-left">
            <h2>My Applications</h2>
            <p>All your internship applications in one place</p>
          </div>
          <button class="btn btn-primary" onclick="App.navigate('add-internship')">
            ➕ Add Internship
          </button>
        </div>

        <!-- Filter Bar -->
        <div class="filter-bar">
          <div class="search-wrapper">
            <span class="search-icon">🔍</span>
            <input class="search-input" type="search" id="app-search"
              placeholder="Search by company or role…" 
              oninput="ApplicationsPage.onSearch(this.value)" />
          </div>
          <select class="filter-select" id="app-status-filter" onchange="ApplicationsPage.onStatusFilter(this.value)">
            <option value="">All Statuses</option>
            <option value="Applied">Applied</option>
            <option value="Interview">Interview</option>
            <option value="Offer">Offer</option>
            <option value="Rejected">Rejected</option>
          </select>
          <input class="filter-date" type="date" id="app-date-from" title="From date" onchange="ApplicationsPage.onDateFilter()" />
          <input class="filter-date" type="date" id="app-date-to" title="To date" onchange="ApplicationsPage.onDateFilter()" />
          <button class="btn btn-secondary btn-sm" onclick="ApplicationsPage.clearFilters()">Clear</button>
        </div>

        <!-- Table -->
        <div id="app-table-container"></div>
      </div>`;
  },

  init() {
    this._searchTerm   = '';
    this._statusFilter = '';
    this._dateFrom     = '';
    this._dateTo       = '';
    this.renderTable();
  },

  onSearch(val) {
    this._searchTerm = val.toLowerCase();
    this.renderTable();
  },

  onStatusFilter(val) {
    this._statusFilter = val;
    this.renderTable();
  },

  onDateFilter() {
    this._dateFrom = document.getElementById('app-date-from')?.value || '';
    this._dateTo   = document.getElementById('app-date-to')?.value   || '';
    this.renderTable();
  },

  clearFilters() {
    this._searchTerm   = '';
    this._statusFilter = '';
    this._dateFrom     = '';
    this._dateTo       = '';
    const s = document.getElementById('app-search');       if (s) s.value = '';
    const f = document.getElementById('app-status-filter');if (f) f.value = '';
    const df= document.getElementById('app-date-from');    if (df) df.value = '';
    const dt= document.getElementById('app-date-to');      if (dt) dt.value = '';
    this.renderTable();
  },

  getFiltered() {
    let list = Storage.getAllInternships()
      .sort((a, b) => new Date(b.dateApplied) - new Date(a.dateApplied));

    if (this._searchTerm) {
      list = list.filter(i =>
        i.company.toLowerCase().includes(this._searchTerm) ||
        i.role.toLowerCase().includes(this._searchTerm)
      );
    }
    if (this._statusFilter) {
      list = list.filter(i => i.status === this._statusFilter);
    }
    if (this._dateFrom) {
      list = list.filter(i => i.dateApplied >= this._dateFrom);
    }
    if (this._dateTo) {
      list = list.filter(i => i.dateApplied <= this._dateTo);
    }
    return list;
  },

  renderTable() {
    const container = document.getElementById('app-table-container');
    if (!container) return;
    const list = this.getFiltered();

    if (!list.length) {
      const hasFilter = this._searchTerm || this._statusFilter || this._dateFrom || this._dateTo;
      container.innerHTML = `
        <div class="table-wrapper">
          <div class="empty-state">
            <div class="empty-icon">${hasFilter ? '🔍' : '📭'}</div>
            <h3>${hasFilter ? 'No results found' : 'No applications yet'}</h3>
            <p>${hasFilter ? 'Try adjusting your filters.' : 'Start tracking your internship journey!'}</p>
            ${!hasFilter ? `<button class="btn btn-primary" onclick="App.navigate('add-internship')">Add Your First ➕</button>` : ''}
          </div>
        </div>`;
      return;
    }

    container.innerHTML = `
      <div class="table-wrapper">
        <table>
          <thead>
            <tr>
              <th>Company</th>
              <th>Role</th>
              <th>Status</th>
              <th>Date Applied</th>
              <th>Interview Date</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            ${list.map(i => `
              <tr>
                <td data-label="Company"><span class="table-company">${escHtml(i.company)}</span></td>
                <td data-label="Role"><span class="table-role">${escHtml(i.role)}</span></td>
                <td data-label="Status">${getStatusBadge(i.status)}</td>
                <td data-label="Date Applied">${formatDate(i.dateApplied)}</td>
                <td data-label="Interview Date">${formatDate(i.interviewDate)}</td>
                <td data-label="Actions">
                  <div class="table-actions">
                    <button class="btn btn-secondary btn-sm btn-icon" title="Edit"
                      onclick="App.navigate('add-internship', '${i.id}')">✏️</button>
                    <button class="btn btn-danger btn-sm btn-icon" title="Delete"
                      onclick="ApplicationsPage.handleDelete('${i.id}', '${escHtml(i.company)}')">🗑️</button>
                  </div>
                </td>
              </tr>`).join('')}
          </tbody>
        </table>
      </div>
      <p style="text-align:right;color:var(--text-muted);font-size:0.8125rem;margin-top:0.5rem;">
        Showing ${list.length} application${list.length !== 1 ? 's' : ''}
      </p>`;
  },

  async handleDelete(id, company) {
    const ok = await showConfirm(
      `Are you sure you want to delete your application to "${company}"? This cannot be undone.`,
      'Delete Application'
    );
    if (!ok) return;
    Storage.deleteInternship(id);
    showToast('Application deleted.', 'success');
    this.renderTable();
  },
};
