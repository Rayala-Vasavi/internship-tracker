// ===== LOCAL STORAGE DATA LAYER =====

const ADMIN_EMAIL    = 'admin@tracker.com';
const ADMIN_PASSWORD = 'Admin@123';

const KEYS = {
  USERS:       'it_users',
  SESSION:     'it_session',
  INTERNSHIPS: 'it_internships',
  REMINDERS:   'it_reminders',
};

// ─── Helpers ───────────────────────────────────────────────
function _get(key) {
  try { return JSON.parse(localStorage.getItem(key)) || []; } catch { return []; }
}
function _set(key, data) {
  localStorage.setItem(key, JSON.stringify(data));
}
function _getObj(key) {
  try { return JSON.parse(localStorage.getItem(key)) || null; } catch { return null; }
}

// ─── Session ───────────────────────────────────────────────
const Storage = {
  getCurrentUserId() {
    const s = _getObj(KEYS.SESSION);
    return s ? s.userId : null;
  },

  // ─── Users ─────────────────────────────────────────────
  getUsers() { return _get(KEYS.USERS); },
  saveUsers(users) { _set(KEYS.USERS, users); },

  getUserByEmail(email) {
    return this.getUsers().find(u => u.email.toLowerCase() === email.toLowerCase()) || null;
  },

  createUser(name, email, password) {
    const users = this.getUsers();
    if (this.getUserByEmail(email)) return { error: 'An account with this email already exists.' };
    const user = { id: generateId(), name, email, password, createdAt: new Date().toISOString() };
    users.push(user);
    this.saveUsers(users);
    return { user };
  },

  setSession(userId) { _set(KEYS.SESSION, { userId }); },
  clearSession() { localStorage.removeItem(KEYS.SESSION); },

  // ─── Admin Bootstrap ───────────────────────────────────
  initAdmin() {
    const existing = this.getUserByEmail(ADMIN_EMAIL);
    if (!existing) {
      const users = this.getUsers();
      users.push({
        id:         '__admin__',
        name:       'Admin',
        email:      ADMIN_EMAIL,
        password:   ADMIN_PASSWORD,
        isAdmin:    true,
        loginCount: 0,
        lastLogin:  null,
        createdAt:  new Date().toISOString(),
      });
      this.saveUsers(users);
    }
  },

  isAdmin(userId) {
    return userId === '__admin__';
  },

  isCurrentUserAdmin() {
    return this.isAdmin(this.getCurrentUserId());
  },

  // ─── Login Tracking ────────────────────────────────────
  recordLogin(userId) {
    const all = this.getUsers();
    const idx = all.findIndex(u => u.id === userId);
    if (idx === -1) return;
    all[idx].lastLogin  = new Date().toISOString();
    all[idx].loginCount = (all[idx].loginCount || 0) + 1;
    this.saveUsers(all);
  },

  // ─── Admin Queries ─────────────────────────────────────
  getAllUsersForAdmin() {
    return this.getUsers().filter(u => !u.isAdmin);
  },

  getAllInternshipsForAdmin() {
    return _get(KEYS.INTERNSHIPS);
  },

  // ─── Internships ───────────────────────────────────────
  getAllInternships() {
    const uid = this.getCurrentUserId();
    if (!uid) return [];
    return _get(KEYS.INTERNSHIPS).filter(i => i.userId === uid);
  },

  getInternshipById(id) {
    return _get(KEYS.INTERNSHIPS).find(i => i.id === id) || null;
  },

  addInternship(data) {
    const uid = this.getCurrentUserId();
    const all = _get(KEYS.INTERNSHIPS);
    const record = {
      id: generateId(),
      userId: uid,
      company:       data.company.trim(),
      role:          data.role.trim(),
      status:        data.status,
      dateApplied:   data.dateApplied,
      interviewDate: data.interviewDate || null,
      notes:         (data.notes || '').trim(),
      createdAt:     new Date().toISOString(),
      updatedAt:     new Date().toISOString(),
    };
    all.push(record);
    _set(KEYS.INTERNSHIPS, all);
    return record;
  },

  updateInternship(id, data) {
    const all = _get(KEYS.INTERNSHIPS);
    const idx = all.findIndex(i => i.id === id);
    if (idx === -1) return null;
    all[idx] = {
      ...all[idx],
      company:       data.company.trim(),
      role:          data.role.trim(),
      status:        data.status,
      dateApplied:   data.dateApplied,
      interviewDate: data.interviewDate || null,
      notes:         (data.notes || '').trim(),
      updatedAt:     new Date().toISOString(),
    };
    _set(KEYS.INTERNSHIPS, all);
    return all[idx];
  },

  deleteInternship(id) {
    const all = _get(KEYS.INTERNSHIPS).filter(i => i.id !== id);
    _set(KEYS.INTERNSHIPS, all);
    // also remove related reminders
    const reminders = _get(KEYS.REMINDERS).filter(r => r.internshipId !== id);
    _set(KEYS.REMINDERS, reminders);
  },

  getStats() {
    const list = this.getAllInternships();
    return {
      total:     list.length,
      applied:   list.filter(i => i.status === 'Applied').length,
      interview: list.filter(i => i.status === 'Interview').length,
      offer:     list.filter(i => i.status === 'Offer').length,
      rejected:  list.filter(i => i.status === 'Rejected').length,
    };
  },

  // ─── Reminders ─────────────────────────────────────────
  getAllReminders() {
    const uid = this.getCurrentUserId();
    if (!uid) return [];
    return _get(KEYS.REMINDERS).filter(r => r.userId === uid);
  },

  addReminder(data) {
    const uid = this.getCurrentUserId();
    const all = _get(KEYS.REMINDERS);
    const record = {
      id:           generateId(),
      userId:       uid,
      internshipId: data.internshipId || null,
      title:        data.title.trim(),
      dueDate:      data.dueDate,
      done:         false,
      createdAt:    new Date().toISOString(),
    };
    all.push(record);
    _set(KEYS.REMINDERS, all);
    return record;
  },

  toggleReminderDone(id) {
    const all = _get(KEYS.REMINDERS);
    const idx = all.findIndex(r => r.id === id);
    if (idx === -1) return;
    all[idx].done = !all[idx].done;
    _set(KEYS.REMINDERS, all);
    return all[idx];
  },

  deleteReminder(id) {
    _set(KEYS.REMINDERS, _get(KEYS.REMINDERS).filter(r => r.id !== id));
  },

  getUpcomingReminders(days = 7) {
    const today = new Date(); today.setHours(0,0,0,0);
    const limit = new Date(today); limit.setDate(limit.getDate() + days);
    return this.getAllReminders()
      .filter(r => !r.done && new Date(r.dueDate + 'T00:00:00') <= limit)
      .sort((a, b) => new Date(a.dueDate) - new Date(b.dueDate));
  },
};
