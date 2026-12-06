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
