# Internship Tracker

A **clean, modern, resume-worthy internship tracker web app** built for students — track every application from the first click to the final offer.

## Features

- **🔐 User Accounts** — Sign up / log in; each user sees only their own data
- **📊 Dashboard** — Summary stats (Total, Applied, Interview, Offer, Rejected) + recent activity
- **➕ Add Applications** — Company, role, status, dates, and notes
- **✏️ Edit & Delete** — Update or remove any application with confirmation
- **🔍 Search & Filter** — Search by company or role; filter by status and date range
- **🔔 Reminders** — Set follow-up reminders linked to internships; mark as done
- **📱 Responsive** — Works on mobile, tablet, and desktop

## Tech Stack

| Technology | Purpose |
|---|---|
| HTML5 | Structure / SPA shell |
| CSS3 (Vanilla) | Styling, responsive layout, animations |
| Vanilla JavaScript | Logic, routing, data management |
| localStorage | Client-side data persistence |

## How to Run

1. Clone or download this repository
2. Open `index.html` in any modern browser (Chrome, Firefox, Edge, Safari)
3. No build step, no server, no dependencies required

## Project Structure

```
internship-tracker/
├── index.html          ← SPA shell
├── css/
│   ├── main.css        ← Design system, layout, tokens
│   └── components.css  ← Cards, table, forms, badges, buttons
├── js/
│   ├── utils.js        ← Shared helpers
│   ├── storage.js      ← localStorage CRUD layer
│   ├── auth.js         ← Authentication module
│   ├── app.js          ← Router + app bootstrap
│   └── pages/
│       ├── auth-page.js    ← Login / signup
│       ├── dashboard.js    ← Dashboard page
│       ├── applications.js ← Applications list
│       ├── form.js         ← Add / edit form
│       ├── reminders.js    ← Reminders page
│       └── about.js        ← About page
└── README.md
```

## Status Labels

| Status | Meaning |
|---|---|
| 📤 Applied | Application submitted |
| 🎙️ Interview | Interview scheduled or completed |
| ✅ Offer | Offer received |
| ❌ Rejected | Application rejected |

---

*Built to help students manage internship applications better.*
