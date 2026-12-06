// ===== ADD / EDIT INTERNSHIP FORM PAGE =====

const FormPage = {
  _editId: null,

  template(editId = null) {
    this._editId = editId;
    if (editId) {
      // The record must be fetched first, so show a spinner for now.
      return `<div class="page-enter"><div class="loading-spinner"><div class="spinner"></div></div></div>`;
    }
    return this.formHtml(null);
  },

  formHtml(existing) {
    const editId = this._editId;
    const isEdit = !!editId;
    const v = (field) => existing ? escHtml(existing[field] || '') : '';
    const sel = (status) => existing && existing.status === status ? 'selected' : '';

    return `
      <div class="page-enter">
        <div class="page-header">
          <div class="page-header-left">
            <h2>${isEdit ? 'Edit Application' : 'Add New Internship'}</h2>
            <p>${isEdit ? `Updating: ${v('company')} — ${v('role')}` : 'Fill in the details below to track a new application'}</p>
          </div>
        </div>

        <div class="form-card">
          <div class="form-header">
            <h2>${isEdit ? '✏️ Edit Application' : '➕ New Application'}</h2>
            <p>${isEdit ? 'Update the details for this internship.' : 'Add a new internship to start tracking it.'}</p>
          </div>

          <form id="internship-form" onsubmit="FormPage.handleSubmit(event)" novalidate>
            <div class="form-body">
              <div class="form-grid">

                <div class="form-group">
                  <label class="form-label" for="f-company">Company Name <span class="req">*</span></label>
                  <input class="form-input" type="text" id="f-company" value="${v('company')}"
                    placeholder="e.g. Google, Microsoft…" maxlength="100" />
                  <span class="form-error" id="f-company-err">Company name is required.</span>
                </div>

                <div class="form-group">
                  <label class="form-label" for="f-role">Role Title <span class="req">*</span></label>
                  <input class="form-input" type="text" id="f-role" value="${v('role')}"
                    placeholder="e.g. Software Engineering Intern…" maxlength="100" />
                  <span class="form-error" id="f-role-err">Role title is required.</span>
                </div>

                <div class="form-group">
                  <label class="form-label" for="f-status">Application Status <span class="req">*</span></label>
                  <select class="form-select" id="f-status">
                    <option value="" disabled ${!existing ? 'selected' : ''}>Select a status…</option>
                    <option value="Applied"   ${sel('Applied')}>📤 Applied</option>
                    <option value="Interview" ${sel('Interview')}>🎙️ Interview</option>
                    <option value="Offer"     ${sel('Offer')}>✅ Offer</option>
                    <option value="Rejected"  ${sel('Rejected')}>❌ Rejected</option>
                  </select>
                  <span class="form-error" id="f-status-err">Please select a status.</span>
                </div>

                <div class="form-group">
                  <label class="form-label" for="f-date-applied">Date Applied <span class="req">*</span></label>
                  <input class="form-input" type="date" id="f-date-applied"
                    value="${existing ? formatDateInput(existing.dateApplied) : ''}" />
                  <span class="form-error" id="f-date-applied-err">Date applied is required.</span>
                </div>

                <div class="form-group">
                  <label class="form-label" for="f-interview-date">Interview Date <span style="color:var(--text-muted);font-weight:400;">(optional)</span></label>
                  <input class="form-input" type="date" id="f-interview-date"
                    value="${existing ? formatDateInput(existing.interviewDate) : ''}" />
                </div>

                <div class="form-group full-width">
                  <label class="form-label" for="f-notes">Notes <span style="color:var(--text-muted);font-weight:400;">(optional)</span></label>
                  <textarea class="form-textarea" id="f-notes"
                    placeholder="Recruiter name, referral, salary range, interview stages, anything relevant…"
                    maxlength="1000">${v('notes')}</textarea>
                </div>

              </div>
            </div>

            <div class="form-footer">
              <button type="button" class="btn btn-secondary" onclick="App.navigate('applications')">Cancel</button>
              <button type="submit" class="btn btn-primary" id="form-submit-btn">
                ${isEdit ? '💾 Save Changes' : '➕ Add Application'}
              </button>
            </div>
          </form>
        </div>
      </div>`;
  },

  async init(editId = null) {
    this._editId = editId;
    if (!editId) return;
    try {
      const existing = await InternshipApi.get(editId);
      const el = document.getElementById('page-content');
      // Draw it only if the user is still on this edit page.
      if (el && App._currentPage === 'add-internship' && this._editId === editId) {
        el.innerHTML = this.formHtml(existing);
      }
    } catch (err) {
      showToast(escHtml(err.message), 'error');
      App.navigate('applications');
    }
  },

  async handleSubmit(e) {
    const button = document.getElementById('form-submit-btn');
    if (button) button.disabled = true;
    try {
      await this._submit(e);
    } catch (err) {
      showToast(escHtml(err.message), 'error');
    } finally {
      if (button) button.disabled = false;
    }
  },

  async _submit(e) {
    e.preventDefault();
    if (!this.validate()) return;

    const data = {
      company:       document.getElementById('f-company').value.trim(),
      role:          document.getElementById('f-role').value.trim(),
      status:        document.getElementById('f-status').value,
      dateApplied:   document.getElementById('f-date-applied').value,
      interviewDate: document.getElementById('f-interview-date').value || null,
      notes:         document.getElementById('f-notes').value.trim(),
    };

    if (this._editId) {
      await InternshipApi.update(this._editId, data);
      showToast('Application updated successfully! ✅', 'success');
    } else {
      await InternshipApi.create(data);
      showToast('Application added! Keep tracking! 🚀', 'success');
    }

    App.navigate('applications');
  },

  validate() {
    let valid = true;
    const fields = [
      { id: 'f-company',      errId: 'f-company-err',      check: v => v.trim().length > 0, msg: 'Company name is required.' },
      { id: 'f-role',         errId: 'f-role-err',         check: v => v.trim().length > 0, msg: 'Role title is required.' },
      { id: 'f-status',       errId: 'f-status-err',       check: v => v !== '',            msg: 'Please select a status.' },
      { id: 'f-date-applied', errId: 'f-date-applied-err', check: v => v !== '',            msg: 'Date applied is required.' },
    ];

    fields.forEach(({ id, errId, check, msg }) => {
      const el  = document.getElementById(id);
      const err = document.getElementById(errId);
      if (!check(el.value)) {
        el.classList.add('error');
        err.textContent = msg;
        err.classList.add('visible');
        valid = false;
      } else {
        el.classList.remove('error');
        err.classList.remove('visible');
      }
    });

    // Clear error on input
    fields.forEach(({ id, errId }) => {
      const el = document.getElementById(id);
      if (el) {
        el.addEventListener('input', () => {
          el.classList.remove('error');
          document.getElementById(errId)?.classList.remove('visible');
        }, { once: true });
      }
    });

    return valid;
  },
};
