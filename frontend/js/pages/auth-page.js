// ===== AUTH PAGE (Login + Signup) =====

const AuthPage = {
  // ── Login ──────────────────────────────────────────────────────────────
  loginTemplate() {
    return `
      <div class="auth-card">
        <div class="auth-logo">
          <span class="logo-emoji">📋</span>
          <h2>Welcome Back</h2>
          <p>Sign in to manage your internship applications</p>
        </div>
        <form class="auth-form" id="login-form" onsubmit="AuthPage.handleLogin(event)" novalidate>
          <div class="form-group">
            <label class="form-label" for="login-email">Email Address</label>
            <input class="form-input" type="email" id="login-email" placeholder="you@example.com" autocomplete="email" required />
            <span class="form-error" id="login-email-err"></span>
          </div>
          <div class="form-group">
            <label class="form-label" for="login-password">Password</label>
            <input class="form-input" type="password" id="login-password" placeholder="Your password" autocomplete="current-password" required />
            <span class="form-error" id="login-password-err"></span>
          </div>
          <span class="form-error" id="login-global-err" style="display:block;margin-bottom:0.75rem;"></span>
          <button type="submit" class="btn btn-primary btn-full btn-lg" id="login-submit-btn">
            Sign In →
          </button>
        </form>
        <div class="auth-toggle">
          Don't have an account? <a onclick="AuthPage.showSignup()">Create one free</a>
        </div>
      </div>`;
  },

  signupTemplate() {
    return `
      <div class="auth-card">
        <div class="auth-logo">
          <span class="logo-emoji">🚀</span>
          <h2>Get Started</h2>
          <p>Create your free internship tracker account</p>
        </div>
        <form class="auth-form" id="signup-form" onsubmit="AuthPage.handleSignup(event)" novalidate>
          <div class="form-group">
            <label class="form-label" for="signup-name">Full Name</label>
            <input class="form-input" type="text" id="signup-name" placeholder="Alex Johnson" autocomplete="name" required />
            <span class="form-error" id="signup-name-err"></span>
          </div>
          <div class="form-group">
            <label class="form-label" for="signup-email">Email Address</label>
            <input class="form-input" type="email" id="signup-email" placeholder="you@example.com" autocomplete="email" required />
            <span class="form-error" id="signup-email-err"></span>
          </div>
          <div class="form-group">
            <label class="form-label" for="signup-password">Password</label>
            <input class="form-input" type="password" id="signup-password" placeholder="Min 8 characters" autocomplete="new-password" required />
            <span class="form-error" id="signup-password-err"></span>
          </div>
          <span class="form-error" id="signup-global-err" style="display:block;margin-bottom:0.75rem;"></span>
          <button type="submit" class="btn btn-primary btn-full btn-lg" id="signup-submit-btn">
            Create Account →
          </button>
        </form>
        <div class="auth-toggle">
          Already have an account? <a onclick="AuthPage.showLogin()">Sign in</a>
        </div>
      </div>`;
  },

  showLogin() {
    const c = document.getElementById('auth-content');
    if (c) c.innerHTML = this.loginTemplate();
  },

  showSignup() {
    const c = document.getElementById('auth-content');
    if (c) c.innerHTML = this.signupTemplate();
  },

    async handleLogin(e) {
    e.preventDefault();
    const email    = document.getElementById('login-email').value.trim();
    const password = document.getElementById('login-password').value;
    this._clearErrors('login');
    const button = document.getElementById('login-submit-btn');
    button.disabled = true;
    try {
      const result = await AuthModule.login(email, password);
      if (result.error) {
        const err = document.getElementById('login-global-err');
        err.textContent = result.error;
        err.style.display = 'block';
        return;
      }
      showToast(`Welcome back, ${escHtml(result.user.name)}! 👋`, 'success');
      App.onLoginSuccess();
    } finally {
      button.disabled = false;
    }
  },

  async handleSignup(e) {
    e.preventDefault();
    const name     = document.getElementById('signup-name').value.trim();
    const email    = document.getElementById('signup-email').value.trim();
    const password = document.getElementById('signup-password').value;
    this._clearErrors('signup');
    const button = document.getElementById('signup-submit-btn');
    button.disabled = true;
    try {
      const result = await AuthModule.signUp(name, email, password);
      if (result.error) {
        const err = document.getElementById('signup-global-err');
        err.textContent = result.error;
        err.style.display = 'block';
        return;
      }
      showToast(`Account created! Welcome, ${escHtml(result.user.name)}! 🎉`, 'success');
      App.onLoginSuccess();
    } finally {
      button.disabled = false;
    }
  },

  _clearErrors(prefix) {
    document.querySelectorAll(`[id^="${prefix}-"][id$="-err"]`).forEach(el => {
      el.textContent = '';
      el.style.display = 'none';
    });
  },
};
