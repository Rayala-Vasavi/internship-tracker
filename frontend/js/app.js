// ===== APP ROUTER & MAIN CONTROLLER =====

const App = {
  _currentPage: null,

  pages: {
    'login':          { module: null,             requiresAuth: false },
    'add-internship': { module: FormPage,         requiresAuth: true  },
    'dashboard':      { module: DashboardPage,    requiresAuth: true  },
    'applications':   { module: ApplicationsPage, requiresAuth: true  },
    'reminders':      { module: RemindersPage,    requiresAuth: true  },
    'about':          { module: AboutPage,        requiresAuth: true  },
  },

  navigate(page, param = null) {
    const hash = param ? `#${page}?id=${param}` : `#${page}`;
    window.location.hash = hash;
  },

  onLoginSuccess() {
    this.showAppShell();
    this.navigate('dashboard');
  },

  // ── Sidebar ─────────────────────────────────────────────────────────────
  openSidebar() {
    document.getElementById('sidebar').classList.add('open');
    document.getElementById('sidebar-backdrop').classList.add('open');
    document.getElementById('hamburger-btn').setAttribute('aria-expanded', 'true');
  },

  closeSidebar() {
    document.getElementById('sidebar').classList.remove('open');
    document.getElementById('sidebar-backdrop').classList.remove('open');
    document.getElementById('hamburger-btn').setAttribute('aria-expanded', 'false');
  },

  toggleSidebar() {
    const isOpen = document.getElementById('sidebar').classList.contains('open');
    isOpen ? this.closeSidebar() : this.openSidebar();
  },

  // ── Shell ────────────────────────────────────────────────────────────────
  showAppShell() {
    document.getElementById('auth-overlay').classList.add('hidden');
    document.getElementById('app-shell').classList.remove('hidden');
    const user = AuthModule.getCurrentUser();
    if (user) {
      const display = `👤 ${user.name}`;
      const nameEl  = document.getElementById('user-name-display');
      const sideEl  = document.getElementById('sidebar-user-display');
      if (nameEl) nameEl.textContent = display;
      if (sideEl) sideEl.textContent = display;
    }
  },

  showAuthOverlay() {
    document.getElementById('app-shell').classList.add('hidden');
    document.getElementById('auth-overlay').classList.remove('hidden');
  },

  // ── Page loading ─────────────────────────────────────────────────────────
  loadPage(page, param = null) {
    this._currentPage = page;
    const pageConfig = this.pages[page];
    if (!pageConfig) { this.navigate('dashboard'); return; }

    if (pageConfig.requiresAuth && !AuthModule.isLoggedIn()) {
      this.showAuthOverlay();
      AuthPage.showLogin();
      return;
    }

    if (!pageConfig.requiresAuth) {
      this.showAuthOverlay();
      if (page === 'login') AuthPage.showLogin();
      return;
    }

    this.showAppShell();
    this.setActiveNavLink(page);
    this.closeSidebar(); // auto-close sidebar on nav

    const contentEl = document.getElementById('page-content');
    contentEl.innerHTML = pageConfig.module.template(param);
    pageConfig.module.init(param);
  },

  setActiveNavLink(page) {
    document.querySelectorAll('.nav-link[data-page]').forEach(el => {
      el.classList.toggle('active', el.dataset.page === page);
    });
  },

  // ── Router ───────────────────────────────────────────────────────────────
  parseHash() {
    const hash = window.location.hash.replace('#', '') || '';
    const [pagePart, queryPart] = hash.split('?');
    const page = pagePart || 'dashboard';
    let param = null;
    if (queryPart) {
      const params = new URLSearchParams(queryPart);
      param = params.get('id') || null;
    }
    return { page, param };
  },

  handleRouteChange() {
    const { page, param } = this.parseHash();
    if (!AuthModule.isLoggedIn()) {
      this.showAuthOverlay();
      AuthPage.showLogin();
      return;
    }
    this.loadPage(page, param);
  },

  // ── Init ─────────────────────────────────────────────────────────────────
  initHamburger() {
    const btn = document.getElementById('hamburger-btn');
    if (btn) btn.addEventListener('click', () => this.toggleSidebar());

    // Close on Escape key
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') this.closeSidebar();
    });
  },

  initNavLinks() {
    document.querySelectorAll('.nav-link[data-page]').forEach(link => {
      link.addEventListener('click', (e) => {
        e.preventDefault();
        this.navigate(link.dataset.page);
      });
    });
  },

  async init() {
    this.initHamburger();
    this.initNavLinks();

    // If the server rejects the saved token, show the login screen.
    Api.onSessionExpired = () => {
      showToast('Your session expired. Please sign in again.', 'error');
      this.showAuthOverlay();
      AuthPage.showLogin();
    };

    window.addEventListener('hashchange', () => this.handleRouteChange());
    await AuthModule.restoreSession();
    this.handleRouteChange();
  },
};

document.addEventListener('DOMContentLoaded', () => App.init());
