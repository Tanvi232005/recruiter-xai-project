// Theme toggle + utilities
(function () {
  var docEl = document.documentElement;
  var toggle = document.getElementById('themeToggle');
  var yearEl = document.getElementById('year');

  if (yearEl) {
    try { yearEl.textContent = String(new Date().getFullYear()); } catch (e) {}
  }

  function setTheme(mode) {
    try {
      docEl.setAttribute('data-theme', mode);
      localStorage.setItem('theme', mode);
    } catch (e) {}
  }

  function getTheme() {
    try {
      var t = localStorage.getItem('theme');
      if (t === 'light' || t === 'dark') return t;
    } catch (e) {}
    return 'dark';
  }

  if (toggle) {
    toggle.addEventListener('click', function () {
      var current = getTheme();
      setTheme(current === 'dark' ? 'light' : 'dark');
    });
  }
})();

// Basic login redirect based on role for demo wiring
(function () {
  function base64UrlDecode(input) {
    try {
      var base64 = input.replace(/-/g, '+').replace(/_/g, '/');
      var pad = base64.length % 4;
      if (pad) base64 += '='.repeat(4 - pad);
      return decodeURIComponent(escape(atob(base64)));
    } catch (e) {
      try { return atob(input); } catch (_) { return ''; }
    }
  }

  function decodeJwt(token) {
    try {
      var parts = token.split('.');
      if (parts.length !== 3) return null;
      var payload = JSON.parse(base64UrlDecode(parts[1]));
      return payload || null;
    } catch (e) { return null; }
  }

  function getValidPayload() {
    try {
      var t = localStorage.getItem('authToken');
      if (!t) return null;
      var payload = decodeJwt(t);
      if (!payload) return null;
      if (typeof payload.exp === 'number' && Date.now() / 1000 > payload.exp) return null;
      return payload;
    } catch (e) { return null; }
  }

  function storeToken(token) {
    try { localStorage.setItem('authToken', token); } catch (e) {}
  }

  function authHeaders() {
    var t = null;
    try { t = localStorage.getItem('authToken'); } catch (e) {}
    return t ? { 'Authorization': 'Bearer ' + t, 'Content-Type': 'application/json' } : { 'Content-Type': 'application/json' };
  }

  // Guard dashboards (presence of logoutBtn implies dashboard page)
  (function guardDashboards() {
    var onDashboard = !!document.getElementById('logoutBtn');
    if (!onDashboard) return;
    var payload = getValidPayload();
    if (!payload) {
      window.location.href = 'login.html';
      return;
    }
  })();

  // Login submit using backend
  var form = document.getElementById('loginForm');
  if (!form) return;
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var emailEl = document.getElementById('email');
    var passwordEl = document.getElementById('password');
    if (!emailEl || !passwordEl) return;
    var body = { email: emailEl.value, password: passwordEl.value };

    fetch('/auth/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body)
    })
      .then(function (res) { if (!res.ok) throw new Error('Invalid credentials'); return res.json(); })
      .then(function (json) {
        if (!json || !json.token) throw new Error('No token received');
        storeToken(json.token);
        var payload = decodeJwt(json.token) || {};
        var role = payload.role || 'student';
        if (role === 'college_admin') { window.location.href = 'college_dashboard.html'; return; }
        if (role === 'recruiter') { window.location.href = 'recruiter_dashboard.html'; return; }
        window.location.href = 'student_dashboard.html';
      })
      .catch(function () {
        alert('Login failed. Check your email and password.');
      });
  });
})();

// Signup handler: create user, then auto-login and route by role
(function () {
  var form = document.getElementById('signupForm');
  if (!form) return;
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var nameEl = document.getElementById('name');
    var emailEl = document.getElementById('email');
    var passwordEl = document.getElementById('password');
    var roleEl = document.getElementById('role');
    if (!nameEl || !emailEl || !passwordEl || !roleEl) return;

    var payload = {
      name: nameEl.value,
      email: emailEl.value,
      password: passwordEl.value,
      role: roleEl.value
    };

    fetch('/auth/signup', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    })
      .then(function (res) { if (!res.ok) throw new Error('Signup failed'); return res.json(); })
      .then(function () {
        // Auto-login after successful signup
        return fetch('/auth/login', {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ email: payload.email, password: payload.password })
        });
      })
      .then(function (res) { if (!res.ok) throw new Error('Login failed'); return res.json(); })
      .then(function (json) {
        if (!json || !json.token) throw new Error('No token received');
        try { localStorage.setItem('authToken', json.token); } catch (e) {}
        // Route by role selected on signup for immediate UX; backend token will also contain role
        var role = payload.role || 'student';
        if (role === 'college_admin') { window.location.href = 'college_dashboard.html'; return; }
        if (role === 'recruiter') { window.location.href = 'recruiter_dashboard.html'; return; }
        window.location.href = 'student_dashboard.html';
      })
      .catch(function () {
        alert('Signup or auto-login failed. Try again.');
      });
  });
})();

// Logout handler
(function () {
  var btn = document.getElementById('logoutBtn');
  if (!btn) return;
  btn.addEventListener('click', function () {
    try { localStorage.removeItem('authToken'); } catch (e) {}
    // Optionally notify backend (stateless JWT, no-op server side)
    try {
      fetch('/auth/logout', { method: 'POST' }).catch(function () {});
    } catch (e) {}
    window.location.href = 'login.html';
  });
})();

// Recruiter actions: request report, list reports, explanation
(function () {
  var btn = document.getElementById('requestReportBtn');
  if (btn) {
    btn.addEventListener('click', function () {
      var studentIdEl = document.getElementById('studentIdInput');
      var out = document.getElementById('requestResult');
      var studentId = (studentIdEl && studentIdEl.value) ? parseInt(studentIdEl.value, 10) : NaN;
      if (!studentId) { out.textContent = 'Enter a valid student id'; return; }
      fetch('/recruiter/students/' + studentId + '/request_report', {
        method: 'POST', headers: authHeaders(), body: JSON.stringify({})
      }).then(function (r) { return r.json(); }).then(function (j) {
        out.textContent = JSON.stringify(j, null, 2);
      }).catch(function (e) { out.textContent = 'Error requesting: ' + e; });
    });
  }

  var loadReportsBtn = document.getElementById('loadReportsBtn');
  if (loadReportsBtn) {
    loadReportsBtn.addEventListener('click', function () {
      var idEl = document.getElementById('reportStudentIdInput');
      var out = document.getElementById('reportsOut');
      var studentId = (idEl && idEl.value) ? parseInt(idEl.value, 10) : NaN;
      if (!studentId) { out.textContent = 'Enter a valid student id'; return; }
      fetch('/recruiter/students/' + studentId + '/reports', { headers: authHeaders() })
        .then(function (r) { return r.json(); })
        .then(function (j) { out.textContent = JSON.stringify(j, null, 2); })
        .catch(function (e) { out.textContent = 'Error: ' + e; });
    });
  }

  var explainBtn = document.getElementById('explainBtn');
  if (explainBtn) {
    explainBtn.addEventListener('click', function () {
      var jobId = parseInt((document.getElementById('exJobId') || {}).value || '0', 10);
      var studentId = parseInt((document.getElementById('exStudentId') || {}).value || '0', 10);
      var out = document.getElementById('explainOut');
      if (!jobId || !studentId) { out.textContent = 'Enter job and student id'; return; }
      fetch('/recruiter/jobs/' + jobId + '/students/' + studentId + '/match_explanation', { headers: authHeaders() })
        .then(function (r) { return r.json(); })
        .then(function (j) { out.textContent = JSON.stringify(j, null, 2); })
        .catch(function (e) { out.textContent = 'Error: ' + e; });
    });
  }
})();

// College actions: load inbox, submit report
(function () {
  var inboxBtn = document.getElementById('loadInboxBtn');
  if (inboxBtn) {
    inboxBtn.addEventListener('click', function () {
      var out = document.getElementById('inboxOut');
      fetch('/college/requests', { headers: authHeaders() })
        .then(function (r) { return r.json(); })
        .then(function (j) { out.textContent = JSON.stringify(j, null, 2); })
        .catch(function (e) { out.textContent = 'Error: ' + e; });
    });
  }

  var submitBtn = document.getElementById('submitReportBtn');
  if (submitBtn) {
    submitBtn.addEventListener('click', function () {
      var idEl = document.getElementById('reqIdInput');
      var txt = document.getElementById('reportText');
      var out = document.getElementById('submitOut');
      var rid = (idEl && idEl.value) ? parseInt(idEl.value, 10) : NaN;
      var body = { report: (txt && txt.value) || '' };
      if (!rid || !body.report) { out.textContent = 'Enter request id and report text'; return; }
      fetch('/college/requests/' + rid + '/report', { method: 'POST', headers: authHeaders(), body: JSON.stringify(body) })
        .then(function (r) { return r.json(); })
        .then(function (j) { out.textContent = JSON.stringify(j, null, 2); })
        .catch(function (e) { out.textContent = 'Error: ' + e; });
    });
  }
})();

// Student actions: upload resume (text), load profile
(function () {
  var uploadBtn = document.getElementById('uploadResumeBtn');
  if (uploadBtn) {
    uploadBtn.addEventListener('click', function () {
      var resume = prompt('Paste your resume text for the MVP:');
      if (!resume) return;
      fetch('/student/upload_resume', { method: 'POST', headers: authHeaders(), body: JSON.stringify({ resume_text: resume }) })
        .then(function (r) { return r.json(); })
        .then(function (j) { alert('Uploaded'); })
        .catch(function () { alert('Upload failed'); });
    });
  }

  var loadBtn = document.getElementById('loadStudentProfileBtn');
  if (loadBtn) {
    loadBtn.addEventListener('click', function () {
      var out = document.getElementById('studentProfileOut');
      fetch('/student/profile', { headers: authHeaders() })
        .then(function (r) { return r.json(); })
        .then(function (j) { out.textContent = JSON.stringify(j, null, 2); })
        .catch(function (e) { out.textContent = 'Error: ' + e; });
    });
  }
})();

