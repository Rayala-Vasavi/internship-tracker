// ===== AUTHENTICATION MODULE =====
// Login, signup and logout now go through the backend API.

const AuthModule = {
  isLoggedIn() {
    return !!TokenStore.getToken();
  },

  getCurrentUser() {
    return TokenStore.getUser();
  },

  isAdmin() {
    const user = TokenStore.getUser();
    return !!user && user.role === 'admin';
  },

  /** On page load, check the saved token with the server and refresh the user. */
  async restoreSession() {
    if (!TokenStore.getToken()) return;
    try {
      const user = await Api.request('/auth/me');
      TokenStore.save(TokenStore.getToken(), user);
    } catch (err) {
      // A 401 is already handled inside Api. For network errors we keep the
      // saved session, and the pages show their own errors.
    }
  },

  async login(email, password) {
    if (!email || !password) return { error: 'Please fill in all fields.' };
    try {
      const data = await Api.request('/auth/login', {
        method: 'POST',
        body: { email, password },
        auth: false,
      });
      TokenStore.save(data.access_token, data.user);
      return { user: data.user };
    } catch (err) {
      return { error: err.message };
    }
  },

  async signUp(name, email, password) {
    if (!name || !email || !password) return { error: 'Please fill in all fields.' };
    if (name.trim().length < 2) return { error: 'Name must be at least 2 characters.' };
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(email)) return { error: 'Please enter a valid email address.' };
    if (password.length < 8) return { error: 'Password must be at least 8 characters.' };
    if (new TextEncoder().encode(password).length > 72) {
      return { error: 'Password is too long (maximum 72 characters).' };
    }

    try {
      await Api.request('/auth/signup', {
        method: 'POST',
        body: { name: name.trim(), email: email.trim(), password },
        auth: false,
      });
    } catch (err) {
      return { error: err.message };
    }
    // Signup does not return a token, so log in straight afterwards.
    return this.login(email.trim(), password);
  },

  logout() {
    TokenStore.clear();
    showToast('Signed out successfully.', 'success');
    setTimeout(() => App.navigate('login'), 200);
  },
};
