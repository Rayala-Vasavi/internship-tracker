// ===== API CLIENT =====
// Every request to the backend goes through here.

const API_BASE = 'http://127.0.0.1:8000';
const API_TOKEN_KEY = 'it_token';
const API_USER_KEY = 'it_user';

class ApiError extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

// The token lives in localStorage. A script injected into the page could
// read it, which is why user text is always escaped (escHtml) before display.
const TokenStore = {
  getToken() {
    try { return localStorage.getItem(API_TOKEN_KEY); } catch { return null; }
  },
  getUser() {
    try { return JSON.parse(localStorage.getItem(API_USER_KEY)); } catch { return null; }
  },
  save(token, user) {
    localStorage.setItem(API_TOKEN_KEY, token);
    localStorage.setItem(API_USER_KEY, JSON.stringify(user));
  },
  clear() {
    localStorage.removeItem(API_TOKEN_KEY);
    localStorage.removeItem(API_USER_KEY);
  },
};

/** Turn the server's error detail into one readable sentence. */
function apiMessage(detail) {
  if (typeof detail === 'string') return detail;
  if (Array.isArray(detail) && detail.length) {
    const first = detail[0];
    const field = Array.isArray(first.loc) ? first.loc[first.loc.length - 1] : '';
    const msg = (first.msg || 'Invalid value').replace(/^Value error, /, '');
    return field ? `${field}: ${msg}` : msg;
  }
  return 'Something went wrong. Please try again.';
}

const Api = {
  // app.js sets this. It runs when the server rejects our saved token.
  onSessionExpired: null,

  /**
   * Send a request. Returns the parsed JSON (or null for 204 No Content).
   * Throws ApiError with a readable message when something goes wrong.
   * auth:false is for login and signup, where a 401 means 'wrong password',
   * not 'session expired'.
   */
  async request(path, { method = 'GET', body = null, auth = true } = {}) {
    const headers = {};
    if (body !== null) headers['Content-Type'] = 'application/json';
    if (auth) {
      const token = TokenStore.getToken();
      if (token) headers['Authorization'] = `Bearer ${token}`;
    }

    let response;
    try {
      response = await fetch(`${API_BASE}${path}`, {
        method,
        headers,
        body: body !== null ? JSON.stringify(body) : undefined,
      });
    } catch {
      throw new ApiError(0, 'Cannot reach the server. Please try again.');
    }

    if (response.status === 204) return null;

    let data = null;
    try { data = await response.json(); } catch { /* no JSON body */ }

    if (response.status === 401 && auth) {
      TokenStore.clear();
      if (typeof Api.onSessionExpired === 'function') Api.onSessionExpired();
    }
    if (!response.ok) {
      throw new ApiError(response.status, apiMessage(data && data.detail));
    }
    return data;
  },
};
// ===== DATA HELPERS =====
// The backend uses snake_case (date_applied). The pages use camelCase
// (dateApplied). These functions convert, so page templates stay the same.

/** The server sends UTC times without a 'Z'. Add it so the browser reads them as UTC. */
function asUtc(timestamp) {
  if (!timestamp) return timestamp;
  return /(Z|[+-]\d{2}:\d{2})$/i.test(timestamp) ? timestamp : `${timestamp}Z`;
}

function internshipFromApi(row) {
  return {
    id: row.id,
    userId: row.user_id,
    company: row.company,
    role: row.role,
    status: row.status,
    dateApplied: row.date_applied,
    interviewDate: row.interview_date,
    notes: row.notes,
    createdAt: asUtc(row.created_at),
    updatedAt: asUtc(row.updated_at),
  };
}


function internshipToApi(data) {
  return {
    company: data.company.trim(),
    role: data.role.trim(),
    status: data.status,
    date_applied: data.dateApplied,
    interview_date: data.interviewDate || null,
    notes: (data.notes || '').trim(),
  };
}

const InternshipApi = {
  /** Filters are applied by the server. All fields are optional. */
  async list({ q = '', status = '', from = '', to = '' } = {}) {
    const params = new URLSearchParams();
    if (q.trim()) params.set('q', q.trim());
    if (status) params.set('status', status);
    if (from) params.set('applied_from', from);
    if (to) params.set('applied_to', to);
    const query = params.toString();
    const rows = await Api.request(`/internships${query ? `?${query}` : ''}`);
    return rows.map(internshipFromApi);
  },

  async get(id) {
    const row = await Api.request(`/internships/${encodeURIComponent(id)}`);
    return internshipFromApi(row);
  },

  async create(data) {
    const row = await Api.request('/internships', {
      method: 'POST',
      body: internshipToApi(data),
    });
    return internshipFromApi(row);
  },

  async update(id, data) {
    const row = await Api.request(`/internships/${encodeURIComponent(id)}`, {
      method: 'PATCH',
      body: internshipToApi(data),
    });
    return internshipFromApi(row);
  },

  async remove(id) {
    await Api.request(`/internships/${encodeURIComponent(id)}`, { method: 'DELETE' });
  },

  /** Returns { total, applied, interview, offer, rejected }, as before. */
  async stats() {
    return Api.request('/internships/stats');
  },
};

function reminderFromApi(row) {
  return {
    id: row.id,
    userId: row.user_id,
    internshipId: row.internship_id,
    title: row.title,
    dueDate: row.due_date,
    done: row.done,
    createdAt: asUtc(row.created_at),
  };
}

const ReminderApi = {
  async list() {
    const rows = await Api.request('/reminders');
    return rows.map(reminderFromApi);
  },

  async upcoming(days = 7) {
    const rows = await Api.request(`/reminders/upcoming?days=${encodeURIComponent(days)}`);
    return rows.map(reminderFromApi);
  },

  async create({ title, dueDate, internshipId = null }) {
    const row = await Api.request('/reminders', {
      method: 'POST',
      body: { title: title.trim(), due_date: dueDate, internship_id: internshipId || null },
    });
    return reminderFromApi(row);
  },

  async setDone(id, done) {
    const row = await Api.request(`/reminders/${encodeURIComponent(id)}`, {
      method: 'PATCH',
      body: { done },
    });
    return reminderFromApi(row);
  },

  async remove(id) {
    await Api.request(`/reminders/${encodeURIComponent(id)}`, { method: 'DELETE' });
  },
};
