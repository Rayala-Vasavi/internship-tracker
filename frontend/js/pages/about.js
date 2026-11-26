// ===== ABOUT PAGE =====

const AboutPage = {
  template() {
    return `
      <div class="page-enter">
        <div class="about-hero">
          <div style="font-size:3rem;margin-bottom:1rem;">📋</div>
          <h2>Internship Tracker</h2>
          <p>A clean, simple, and powerful tool built to help students land their dream internship — one application at a time.</p>
        </div>

        <div class="about-grid" style="margin-bottom:1.5rem;">
          <div class="about-card">
            <div class="about-icon">🎯</div>
            <h3>Track Applications</h3>
            <p>Add, edit, and manage all your internship applications in one organized place. Never lose track of where you applied.</p>
          </div>
          <div class="about-card">
            <div class="about-icon">📊</div>
            <h3>Visual Dashboard</h3>
            <p>Get a clear overview of your job search with live stats — see how many applications are pending, in interview, or resulted in offers.</p>
          </div>
          <div class="about-card">
            <div class="about-icon">🔔</div>
            <h3>Stay Reminded</h3>
            <p>Set follow-up reminders for applications so you never miss a deadline, an interview, or a chance to follow up with a recruiter.</p>
          </div>
          <div class="about-card">
            <div class="about-icon">🔍</div>
            <h3>Search & Filter</h3>
            <p>Quickly find any application by company or role. Filter by status or date range to focus on what matters most.</p>
          </div>
          <div class="about-card">
            <div class="about-icon">🔐</div>
            <h3>Private by Default</h3>
            <p>Each account sees only its own data. Your internship journey stays personal and private — no sharing, no clutter.</p>
          </div>
          <div class="about-card">
            <div class="about-icon">📱</div>
            <h3>Works Everywhere</h3>
            <p>Fully responsive design works beautifully on desktop, tablet, and mobile. Track applications from any device.</p>
          </div>
        </div>

        <div class="card">
          <div class="card-header">
            <span class="card-title">🛠️ Built With</span>
          </div>
          <div class="card-body" style="text-align:center;">
            <p style="color:var(--text-secondary);margin-bottom:1rem;">
              This project was built with clean, framework-free web technologies to demonstrate core front-end skills.
            </p>
            <div class="tech-chips">
              <span class="tech-chip">HTML5</span>
              <span class="tech-chip">CSS3</span>
              <span class="tech-chip">Vanilla JS</span>
              <span class="tech-chip">localStorage</span>
              <span class="tech-chip">Responsive Design</span>
              <span class="tech-chip">SPA Architecture</span>
            </div>
          </div>
        </div>

        <div class="card" style="margin-top:1.25rem;text-align:center;">
          <div class="card-body">
            <div style="font-size:2rem;margin-bottom:0.75rem;">🚀</div>
            <h3 style="font-size:1.125rem;font-weight:700;margin-bottom:0.5rem;">Ready to start tracking?</h3>
            <p style="color:var(--text-secondary);font-size:0.875rem;margin-bottom:1.25rem;">
              Add your first internship application and begin your journey to landing the perfect role.
            </p>
            <button class="btn btn-primary btn-lg" onclick="App.navigate('add-internship')">
              ➕ Add Your First Application
            </button>
          </div>
        </div>
      </div>`;
  },

  init() {
    // Nothing dynamic needed
  },
};
