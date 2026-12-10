/* =====================================================================
   InternMetric · Academic City University Student Portal
   Interactive Multi-Page Controller (Horizontal Top Nav · 2-Column Pages)
   ===================================================================== */

const ICONS = {
  "upload-cloud": `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polyline points="16 16 12 12 8 16"/><line x1="12" y1="12" x2="12" y2="21"/><path d="M20.39 18.39A5 5 0 0 0 18 9h-1.26A8 8 0 1 0 3 16.3"/></svg>`,
  file: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>`,
  lock: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>`,
  edit: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>`,
  save: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><polyline points="17 21 17 13 7 13 7 21"/><polyline points="7 3 7 8 15 8"/></svg>`,
  search: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>`,
  download: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>`,
  refresh: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="23 4 23 10 17 10"/><path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"/></svg>`,
  print: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="6 9 6 2 18 2 18 9"/><path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><rect x="6" y="14" width="12" height="8"/></svg>`,
  external: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/><polyline points="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/></svg>`,
};

const LEVEL_NAMES = ["No evidence", "Novice", "Developing", "Proficient", "Advanced"];
const PAGE_HINTS = {
  upload: "Step 1 of 5 · Upload CV",
  review: "Step 2 of 5 · Review Profile",
  readiness: "Step 3 of 5 · Employability Readiness",
  advisor: "Step 4 of 5 · Course Guide",
  matches: "Step 5 of 5 · Ranked Internships",
  catalog: "Explore · Internship Catalogue",
  method: "Guide · How InternMetric Works",
  settings: "Settings · Account & Preferences",
};

const state = {
  user: null,
  token: localStorage.getItem("cm_token") || "",
  prefs: JSON.parse(localStorage.getItem("cm_prefs") || '{"theme":"light","largeText":false,"eligOnly":false,"defaultMode":"Any","defaultScope":"ALL"}'),
  page: "upload",
  compTab: "TECHNICAL",
  taxonomy: null,
  profiles: [],
  internships: [],
  samples: [],
  aiStatus: null,
  draft: null,
  cvMeta: null,
  editedCodes: new Set(),
  results: null,
  selectedRecId: null,
  recFilter: { q: "", elig: "ALL", scope: "ALL", source: "LIVE" },
};

document.addEventListener("DOMContentLoaded", async () => {
  injectIcons(document);
  applySavedPrefs();
  bindAuth();
  bindNav();
  bindUpload();
  bindReview();
  bindCatalog();
  bindSettings();
  await initAuthSession();
  await bootstrap();
});

function injectIcons(root) {
  root.querySelectorAll("[data-icon]").forEach((el) => {
    if (ICONS[el.dataset.icon]) el.innerHTML = ICONS[el.dataset.icon];
  });
}

function esc(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function debounce(fn, delay = 140) {
  let timer = null;
  return (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), delay);
  };
}

function toast(msg, kind = "info") {
  const root = document.getElementById("toast-root");
  const el = document.createElement("div");
  el.className = `toast ${kind}`;
  el.textContent = msg;
  root.appendChild(el);
  setTimeout(() => el.remove(), 3500);
}

/* ============================ AUTH & GOOGLE SIGN-IN ============================ */
function switchAuthTab(mode) {
  document.querySelectorAll("#auth-tabs button").forEach((b) => b.classList.toggle("active", b.dataset.authTab === mode));
  document.getElementById("login-form").hidden = mode !== "login";
  document.getElementById("signup-form").hidden = mode !== "signup";
}

function bindAuth() {
  document.querySelectorAll("#auth-tabs button").forEach((btn) => {
    btn.addEventListener("click", () => switchAuthTab(btn.dataset.authTab));
  });
  document.getElementById("link-to-signup").addEventListener("click", (e) => { e.preventDefault(); switchAuthTab("signup"); });
  document.getElementById("link-to-login").addEventListener("click", (e) => { e.preventDefault(); switchAuthTab("login"); });

  document.getElementById("login-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const err = document.getElementById("login-error");
    err.hidden = true;
    const resp = await fetch("/api/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        email: document.getElementById("l-email").value.trim(),
        password: document.getElementById("l-password").value,
      }),
    });
    const data = await resp.json();
    if (!resp.ok) { err.textContent = data.error || "Sign in failed."; err.hidden = false; return; }
    completeAuth(data.token, data.user);
    toast(`Welcome back, ${data.user.full_name}!`, "success");
  });

  document.getElementById("signup-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const err = document.getElementById("signup-error");
    err.hidden = true;
    const resp = await fetch("/api/auth/signup", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        full_name: document.getElementById("s-name").value.trim(),
        email: document.getElementById("s-email").value.trim(),
        program: document.getElementById("s-program").value,
        year_of_study: parseInt(document.getElementById("s-year").value, 10),
        password: document.getElementById("s-password").value,
      }),
    });
    const data = await resp.json();
    if (!resp.ok) { err.textContent = data.error || "Sign up failed."; err.hidden = false; return; }
    completeAuth(data.token, data.user);
    toast(`Account created! Welcome, ${data.user.full_name}.`, "success");
  });

  // Google Sign-In Modal
  const gModal = document.getElementById("google-modal");
  document.getElementById("btn-google-signin").addEventListener("click", () => { gModal.hidden = false; });
  document.getElementById("btn-close-google").addEventListener("click", () => { gModal.hidden = true; });
  gModal.addEventListener("click", (e) => { if (e.target === gModal) gModal.hidden = true; });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      if (!gModal.hidden) gModal.hidden = true;
      const dd = document.getElementById("user-dropdown");
      if (dd && !dd.hidden) dd.hidden = true;
    }
  });

  document.querySelectorAll(".g-acct").forEach((btn) => {
    btn.addEventListener("click", () => runGoogleSignIn(btn.dataset.gEmail, btn.dataset.gName));
  });
  document.getElementById("google-custom-form").addEventListener("submit", (e) => {
    e.preventDefault();
    const email = document.getElementById("g-custom-email").value.trim();
    if (email) runGoogleSignIn(email, "");
  });
}

async function runGoogleSignIn(email, fullName) {
  const resp = await fetch("/api/auth/google", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, full_name: fullName }),
  });
  const data = await resp.json();
  if (!resp.ok) { toast(data.error || "Google Sign-In failed.", "error"); return; }
  document.getElementById("google-modal").hidden = true;
  completeAuth(data.token, data.user);
  toast(`Signed in with Google as ${data.user.full_name}.`, "success");
}

async function initAuthSession() {
  if (state.token) {
    try {
      const res = await fetch("/api/auth/me", { headers: { Authorization: `Bearer ${state.token}` } }).then((r) => r.json());
      if (res.authenticated && res.user) { state.user = res.user; showAppShell(); return; }
    } catch {}
    localStorage.removeItem("cm_token");
    state.token = "";
  }
  document.getElementById("auth-screen").hidden = false;
  document.getElementById("app-shell").hidden = true;
}

function completeAuth(token, user) {
  state.token = token; state.user = user;
  localStorage.setItem("cm_token", token);
  showAppShell();
}

function showAppShell() {
  document.getElementById("auth-screen").hidden = true;
  document.getElementById("app-shell").hidden = false;
  renderTopUser();
  populateSettingsForm();
  if (!state.samples.length || !state.profiles.length || !state.internships.length) {
    bootstrap();
  }
}

async function performSignOut() {
  if (state.token) await fetch("/api/auth/logout", { method: "POST", headers: { Authorization: `Bearer ${state.token}` } }).catch(() => {});
  localStorage.removeItem("cm_token");
  state.token = ""; state.user = null;
  document.getElementById("auth-screen").hidden = false;
  document.getElementById("app-shell").hidden = true;
  toast("Signed out.");
}

function getUserAvatarUrl() {
  if (!state.user?.email) return "";
  return localStorage.getItem(`cm_avatar_${state.user.email}`) || "";
}

function getUserInitials() {
  return (state.user?.full_name || "ST")
    .split(" ")
    .filter(Boolean)
    .map((w) => w[0])
    .join("")
    .slice(0, 2)
    .toUpperCase();
}

function renderTopUser() {
  const wrap = document.getElementById("top-user");
  if (!state.user) return;
  const avatarUrl = getUserAvatarUrl();
  const avatarInner = avatarUrl ? `<img src="${avatarUrl}" alt="Profile photo" />` : esc(getUserInitials());
  const isDark = state.prefs.theme === "dark";

  wrap.innerHTML = `
    <button type="button" class="avatar-trigger" id="btn-avatar-menu" aria-label="Account menu">
      <span class="avatar-circle">${avatarInner}</span>
      <span class="avatar-caret">▾</span>
    </button>
    <div class="user-dropdown" id="user-dropdown" hidden>
      <div class="ud-head">
        <b>${esc(state.user.full_name)}</b>
        <small>${esc(state.user.email)}</small>
        <small>${esc(state.user.program)} · Year ${state.user.year_of_study}</small>
      </div>
      <button type="button" class="ud-item" id="ud-theme">
        <span>Theme</span>
        <span class="muted small">${isDark ? "Soft Dark" : "Light"}</span>
      </button>
      <button type="button" class="ud-item" id="ud-settings">Settings &amp; Profile Photo</button>
      <button type="button" class="ud-item danger" id="btn-logout">Sign out</button>
    </div>
  `;

  const dd = document.getElementById("user-dropdown");
  document.getElementById("btn-avatar-menu").addEventListener("click", (e) => {
    e.stopPropagation();
    dd.hidden = !dd.hidden;
  });
  document.addEventListener("click", () => { if (dd) dd.hidden = true; }, { once: false });
  dd.addEventListener("click", (e) => e.stopPropagation());

  document.getElementById("ud-theme").addEventListener("click", () => {
    state.prefs.theme = state.prefs.theme === "dark" ? "light" : "dark";
    localStorage.setItem("cm_prefs", JSON.stringify(state.prefs));
    applySavedPrefs();
    renderTopUser();
    populateSettingsForm();
  });
  document.getElementById("ud-settings").addEventListener("click", () => {
    dd.hidden = true;
    goToPage("settings");
  });
  document.getElementById("btn-logout").addEventListener("click", performSignOut);
}

/* ============================ SETTINGS PAGE ============================ */
function applySavedPrefs() {
  document.body.classList.toggle("theme-dark", state.prefs.theme === "dark");
  document.body.classList.toggle("large-text", !!state.prefs.largeText);
  state.recFilter.elig = state.prefs.eligOnly ? "Eligible" : "ALL";
  state.recFilter.scope = state.prefs.defaultScope || "ALL";
}

function renderAvatarPreview() {
  const box = document.getElementById("set-avatar-preview");
  if (!box) return;
  const url = getUserAvatarUrl();
  box.innerHTML = url ? `<img src="${url}" alt="Profile photo" />` : esc(getUserInitials());
}

function populateSettingsForm() {
  if (!state.user) return;
  document.getElementById("set-email-display").textContent = `Signed in as ${state.user.email}`;
  document.getElementById("set-name").value = state.user.full_name || "";
  document.getElementById("set-program").value = state.user.program || "BSc Computer Science";
  document.getElementById("set-year").value = String(state.user.year_of_study || 3);
  document.getElementById("set-mode").value = state.prefs.defaultMode || "Any";
  document.getElementById("set-scope").value = state.prefs.defaultScope || "ALL";
  document.getElementById("set-large-text").checked = !!state.prefs.largeText;
  document.getElementById("set-elig-only").checked = !!state.prefs.eligOnly;
  const theme = state.prefs.theme || "light";
  document.querySelectorAll("#theme-switcher button").forEach((b) =>
    b.classList.toggle("active", b.dataset.themeVal === theme)
  );
  renderAvatarPreview();
}

function bindSettings() {
  // Profile Picture Upload (client-side 160x160 center-cropped JPEG stored per user)
  document.getElementById("set-avatar-input").addEventListener("change", (e) => {
    const file = e.target.files?.[0];
    if (!file || !state.user?.email) return;
    const reader = new FileReader();
    reader.onload = () => {
      const img = new Image();
      img.onload = () => {
        const size = 160;
        const canvas = document.createElement("canvas");
        canvas.width = size; canvas.height = size;
        const ctx = canvas.getContext("2d");
        const minDim = Math.min(img.width, img.height);
        const sx = (img.width - minDim) / 2;
        const sy = (img.height - minDim) / 2;
        ctx.drawImage(img, sx, sy, minDim, minDim, 0, 0, size, size);
        const dataUrl = canvas.toDataURL("image/jpeg", 0.85);
        localStorage.setItem(`cm_avatar_${state.user.email}`, dataUrl);
        renderAvatarPreview();
        renderTopUser();
        toast("Profile photo updated!", "success");
      };
      img.src = String(reader.result || "");
    };
    reader.readAsDataURL(file);
    e.target.value = "";
  });

  document.getElementById("btn-remove-avatar").addEventListener("click", () => {
    if (!state.user?.email) return;
    localStorage.removeItem(`cm_avatar_${state.user.email}`);
    renderAvatarPreview();
    renderTopUser();
    toast("Profile photo removed.");
  });

  // Light / Soft Dark Theme Switcher
  document.querySelectorAll("#theme-switcher button").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.prefs.theme = btn.dataset.themeVal;
      localStorage.setItem("cm_prefs", JSON.stringify(state.prefs));
      applySavedPrefs();
      populateSettingsForm();
      renderTopUser();
      toast(`Switched to ${state.prefs.theme === "dark" ? "Soft Dark" : "Light"} theme.`);
    });
  });

  document.getElementById("settings-profile-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const payload = {
      full_name: document.getElementById("set-name").value.trim(),
      program: document.getElementById("set-program").value,
      year_of_study: parseInt(document.getElementById("set-year").value, 10),
    };
    const resp = await fetch("/api/auth/settings", {
      method: "POST",
      headers: { "Content-Type": "application/json", Authorization: `Bearer ${state.token}` },
      body: JSON.stringify(payload),
    });
    const data = await resp.json();
    if (!resp.ok) { toast(data.error || "Could not save settings.", "error"); return; }
    state.user = data.user;
    state.prefs.defaultMode = document.getElementById("set-mode").value;
    state.prefs.defaultScope = document.getElementById("set-scope").value;
    localStorage.setItem("cm_prefs", JSON.stringify(state.prefs));
    applySavedPrefs();
    renderTopUser();
    toast("Account & internship preferences saved.", "success");
  });

  document.getElementById("set-large-text").addEventListener("change", (e) => {
    state.prefs.largeText = e.target.checked;
    localStorage.setItem("cm_prefs", JSON.stringify(state.prefs));
    applySavedPrefs();
  });

  document.getElementById("set-elig-only").addEventListener("change", (e) => {
    state.prefs.eligOnly = e.target.checked;
    localStorage.setItem("cm_prefs", JSON.stringify(state.prefs));
    applySavedPrefs();
  });

  document.getElementById("settings-password-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const pw = document.getElementById("set-new-pw").value;
    const resp = await fetch("/api/auth/password", {
      method: "POST",
      headers: { "Content-Type": "application/json", Authorization: `Bearer ${state.token}` },
      body: JSON.stringify({ new_password: pw }),
    });
    const data = await resp.json();
    if (!resp.ok) { toast(data.error || "Could not update password.", "error"); return; }
    document.getElementById("set-new-pw").value = "";
    toast("Password updated successfully.", "success");
  });

  document.getElementById("btn-settings-signout").addEventListener("click", performSignOut);
}

/* ============================ NAVIGATION ============================ */
function bindNav() {
  document.querySelectorAll(".top-link[data-page]").forEach((btn) => {
    btn.addEventListener("click", () => goToPage(btn.dataset.page));
  });
  document.getElementById("brand-home").addEventListener("click", () => goToPage("upload"));
  document.addEventListener("click", (e) => {
    const goto = e.target.closest("[data-goto]");
    if (goto) goToPage(goto.dataset.goto);
  });
}

function goToPage(pageId) {
  state.page = pageId;
  document.querySelectorAll(".top-link").forEach((b) => b.classList.toggle("active", b.dataset.page === pageId));
  document.querySelectorAll(".page").forEach((p) => p.classList.toggle("active", p.id === `page-${pageId}`));
  const bannerHint = document.getElementById("banner-step-hint");
  if (bannerHint) bannerHint.textContent = PAGE_HINTS[pageId] || "";
  if (pageId === "review") renderReviewPage();
  window.scrollTo({ top: 0, behavior: "smooth" });
}

/* ============================ BOOTSTRAP ============================ */
async function bootstrap() {
  const safeJson = (url) => fetch(url).then((r) => (r.ok ? r.json() : null)).catch(() => null);

  // Render each section the instant its own endpoint responds (never block on /api/ai/status!)
  safeJson("/api/cv/samples").then((samp) => {
    if (samp?.samples) {
      state.samples = samp.samples;
      renderSamples();
    }
  });

  safeJson("/api/profiles").then((prof) => {
    if (prof?.profiles) {
      state.profiles = prof.profiles;
      renderDemoProfiles();
    }
  });

  safeJson("/api/taxonomy").then((tax) => {
    if (tax) state.taxonomy = tax;
  });

  safeJson("/api/internships").then((ints) => {
    if (ints?.internships) {
      state.internships = ints.internships;
      renderCatalog();
    }
  });

  safeJson("/api/ai/status").then((ai) => {
    if (ai) {
      state.aiStatus = ai;
      renderAiMethodMetrics();
    }
  });
}

/* ============================ PAGE 1: UPLOAD ============================ */
function bindUpload() {
  const dz = document.getElementById("dropzone");
  const input = document.getElementById("cv-input");
  dz.addEventListener("dragover", (e) => { e.preventDefault(); dz.classList.add("drag"); });
  dz.addEventListener("dragleave", () => dz.classList.remove("drag"));
  dz.addEventListener("drop", (e) => { e.preventDefault(); dz.classList.remove("drag"); if (e.dataTransfer?.files?.[0]) handleFileUpload(e.dataTransfer.files[0]); });
  input.addEventListener("change", () => { if (input.files?.[0]) handleFileUpload(input.files[0]); input.value = ""; });

  document.getElementById("btn-manual").addEventListener("click", () => {
    state.cvMeta = null; state.editedCodes.clear();
    state.draft = {
      name: state.user?.full_name || "", program: state.user?.program || "BSc Computer Science",
      year_of_study: state.user?.year_of_study || 3, gpa: null, preferred_work_mode: "Any",
      career_interests: "", coursework: "", projects_summary: "", extra_skills: [], competencies: {},
    };
    goToPage("review");
  });

  document.getElementById("demo-select").addEventListener("change", (e) => {
    const found = state.profiles.find((p) => p.id === e.target.value);
    if (!found) return;
    state.cvMeta = null; state.editedCodes.clear();
    state.draft = JSON.parse(JSON.stringify(found));
    e.target.value = "";
    goToPage("review");
    toast(`Loaded ${found.name}`, "success");
  });
}

function renderSamples() {
  const ul = document.getElementById("sample-list");
  ul.innerHTML = state.samples.map((s) => {
    const ini = s.name.split(" ").map((w) => w[0]).join("").slice(0, 2);
    return `
      <li class="sample">
        <div class="avatar">${esc(ini)}</div>
        <div class="sample-text"><b>${esc(s.name)}</b><small>${esc(s.summary)}</small></div>
        <div class="sample-actions">
          <a class="icon-btn" href="${esc(s.url)}" download title="Download"><span data-icon="download"></span></a>
          <button class="btn btn-primary btn-sm" data-sample="${esc(s.id)}">Try CV →</button>
        </div>
      </li>`;
  }).join("");
  injectIcons(ul);
  ul.querySelectorAll("[data-sample]").forEach((btn) => btn.addEventListener("click", () => parseSampleCv(btn.dataset.sample)));
}

function renderDemoProfiles() {
  const sel = document.getElementById("demo-select");
  sel.innerHTML = `<option value="">Choose a synthetic test profile…</option>` +
    state.profiles.map((p) => `<option value="${esc(p.id)}">${esc(p.id)} · ${esc(p.name)}</option>`).join("");
}

function setParseProgress(filename, filesize, idx, errMsg = null) {
  document.getElementById("parse-panel").hidden = false;
  document.getElementById("parse-filename").textContent = filename;
  document.getElementById("parse-filesize").textContent = filesize;
  document.querySelectorAll("#parse-steps li").forEach((li, i) => {
    li.classList.remove("run", "ok");
    if (errMsg) { if (i < idx) li.classList.add("ok"); }
    else if (i < idx) li.classList.add("ok");
    else if (i === idx) li.classList.add("run");
  });
  const errEl = document.getElementById("parse-error");
  errEl.hidden = !errMsg;
  if (errMsg) errEl.textContent = errMsg;
}

async function handleFileUpload(file) {
  const kb = `${Math.max(1, Math.round(file.size / 1024))} KB`;
  setParseProgress(file.name, kb, 0);
  try {
    const b64 = await new Promise((res, rej) => {
      const r = new FileReader();
      r.onload = () => res(String(r.result || "").split(",", 2)[1] || "");
      r.onerror = () => rej(r.error);
      r.readAsDataURL(file);
    });
    setParseProgress(file.name, kb, 1);
    const resp = await fetch("/api/cv/parse", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ filename: file.name, content_base64: b64 }),
    });
    const data = await resp.json();
    if (!resp.ok) { setParseProgress(file.name, kb, 1, data.error || "Could not read CV."); return; }
    setParseProgress(file.name, kb, 4);
    state.cvMeta = data; state.editedCodes.clear(); state.draft = JSON.parse(JSON.stringify(data.profile));
    setTimeout(() => { goToPage("review"); toast(`Extracted ${data.stats.competencies_with_evidence}/19 competencies from your CV.`, "success"); }, 220);
  } catch { setParseProgress(file.name, kb, 1, "Network error while uploading CV."); }
}

async function parseSampleCv(id) {
  setParseProgress(`${id}`, "Sample CV", 1);
  const resp = await fetch("/api/cv/sample", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ id }) });
  const data = await resp.json();
  if (!resp.ok) { setParseProgress(id, "Sample CV", 1, data.error || "Failed."); return; }
  setParseProgress(data.source.filename, "Sample CV", 4);
  state.cvMeta = data; state.editedCodes.clear(); state.draft = JSON.parse(JSON.stringify(data.profile));
  setTimeout(() => { goToPage("review"); toast(`Loaded ${data.profile.name}'s CV.`, "success"); }, 220);
}

/* ============================ PAGE 2: REVIEW ============================ */
function bindReview() {
  document.querySelectorAll("#comp-tabs button").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.compTab = btn.dataset.tab;
      document.querySelectorAll("#comp-tabs button").forEach((b) => b.classList.toggle("active", b.dataset.tab === state.compTab));
      renderCompEditor();
    });
  });

  document.getElementById("btn-save-profile").addEventListener("click", async () => {
    syncFormToDraft();
    const res = await fetch("/api/profiles", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(state.draft) }).then((r) => r.json());
    if (res.saved) {
      state.draft.id = res.profile.id;
      const list = await fetch("/api/profiles").then((r) => r.json());
      state.profiles = list.profiles || [];
      renderDemoProfiles();
      toast(`Profile saved (${res.profile.id}).`, "success");
    }
  });

  document.getElementById("btn-generate")?.addEventListener("click", async () => {
    if (!state.draft) {
      state.draft = { name: "", program: "", year_of_study: 2, gpa: null, preferred_work_mode: "Any", career_interests: "", coursework: "", projects_summary: "", competencies: {} };
    }
    syncFormToDraft();
    await runAssessment();
  });
}

function renderReviewPage() {
  const empty = document.getElementById("review-empty");
  const body = document.getElementById("review-body");
  if (!state.draft) { empty.hidden = false; body.hidden = true; return; }
  empty.hidden = true; body.hidden = false;

  const d = state.draft;
  document.getElementById("review-source-note").textContent = state.cvMeta
    ? `Auto-filled from ${state.cvMeta.source.filename} (${state.cvMeta.source.extraction_method})`
    : "Manual or synthetic profile - edit any field below.";

  document.getElementById("f-name").value = d.name || "";
  document.getElementById("f-program").value = d.program || "";
  document.getElementById("f-year").value = d.year_of_study != null ? String(d.year_of_study) : "";
  document.getElementById("f-gpa").value = d.gpa != null ? String(d.gpa) : "";
  document.getElementById("f-work-mode").value = d.preferred_work_mode || "Any";
  document.getElementById("f-interests").value = d.career_interests || "";
  document.getElementById("f-coursework").value = d.coursework || "";
  document.getElementById("f-projects").value = d.projects_summary || "";

  renderCvInsights();
  renderCompEditor();
}

function syncFormToDraft() {
  const d = state.draft;
  const yr = document.getElementById("f-year").value;
  const gpa = document.getElementById("f-gpa").value.trim();
  d.name = document.getElementById("f-name").value.trim() || "Student Profile";
  d.program = document.getElementById("f-program").value;
  d.year_of_study = yr ? parseInt(yr, 10) : null;
  d.gpa = gpa ? parseFloat(gpa) : null;
  d.preferred_work_mode = document.getElementById("f-work-mode").value || "Any";
  d.career_interests = document.getElementById("f-interests").value.trim();
  d.coursework = document.getElementById("f-coursework").value.trim();
  d.projects_summary = document.getElementById("f-projects").value.trim();
}

function renderCvInsights() {
  const wrap = document.getElementById("cv-insights");
  if (!state.cvMeta) {
    wrap.innerHTML = `<h3>Profile Guidance</h3><p class="small muted">Add your Academic City coursework and projects to boost NLP semantic matching. Unassessed skills stay at 0.</p>`;
    return;
  }
  const m = state.cvMeta;
  wrap.innerHTML = `
    <h3>CV Extraction Notes</h3>
    <p class="small muted">${m.stats.words} words analyzed · ${m.stats.competencies_with_evidence} of ${m.stats.total_competencies} competencies found with evidence.</p>
    <div class="chips">${(m.sections_detected || []).map((s) => `<span class="chip ok">${esc(s)}</span>`).join("")}</div>
    ${m.warnings?.length ? `<ul class="bullets" style="margin-top:12px;color:var(--amber)">${m.warnings.map((w) => `<li>${esc(w)}</li>`).join("")}</ul>` : ""}
  `;
}

function renderCompEditor() {
  if (!state.taxonomy || !state.draft) return;
  const comps = state.draft.competencies || {};
  const evidence = state.cvMeta?.evidence || {};
  const list = state.compTab === "TECHNICAL" ? state.taxonomy.technical_competencies : state.taxonomy.nace_competencies;

  const wrap = document.getElementById("comp-list");
  wrap.innerHTML = list.map((c) => {
    const val = comps[c.code] || 0;
    const ev = evidence[c.code] || [];
    const tag = ev.length && val > 0 ? `<span class="from-cv">From CV</span>` : "";
    const btns = [0, 1, 2, 3, 4].map((n) =>
      `<button type="button" class="${val === n ? (n === 0 ? "sel zero" : "sel") : ""}" data-code="${esc(c.code)}" data-val="${n}">${n}</button>`
    ).join("");
    const evHtml = ev.length
      ? `<button type="button" class="ev-toggle" data-ev="${esc(c.code)}">Show CV evidence (${ev.length})</button>
         <ul class="ev-list" id="ev-${esc(c.code)}" hidden>${ev.map((e) => `<li><b>${esc(e.section)}:</b> ${esc(e.text)}</li>`).join("")}</ul>`
      : "";
    return `
      <div class="comp-row">
        <div class="comp-top">
          <div class="comp-name">${esc(c.name)} ${tag}</div>
          <div class="levels">${btns}</div>
        </div>
        <div class="small muted">${LEVEL_NAMES[val]} - ${esc(c.description)}</div>
        ${evHtml}
      </div>`;
  }).join("");

  wrap.querySelectorAll(".levels button").forEach((btn) => {
    btn.addEventListener("click", () => {
      const code = btn.dataset.code;
      const v = parseInt(btn.dataset.val, 10);
      if (v === 0) delete state.draft.competencies[code];
      else state.draft.competencies[code] = v;
      renderCompEditor();
    });
  });
  wrap.querySelectorAll(".ev-toggle").forEach((btn) => {
    btn.addEventListener("click", () => {
      const ul = document.getElementById(`ev-${btn.dataset.ev}`);
      if (ul) ul.hidden = !ul.hidden;
    });
  });
}

/* ============================ RUN ASSESSMENT ============================ */
async function runAssessment() {
  const btn = document.getElementById("btn-generate");
  const origText = btn ? btn.textContent : "";
  if (btn) {
    btn.disabled = true;
    btn.textContent = "Running AI Assessment…";
  }
  toast("Running AI assessment…", "info");
  try {
    const resp = await fetch("/api/assess-and-recommend", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify(state.draft || {}),
    });
    const data = await resp.json();
    if (!resp.ok) throw new Error(data.error || `Server error (${resp.status})`);
    state.results = data;
    state.selectedRecId = data.recommendations?.[0]?.internship_id || null;

    const elig = (data.recommendations || []).filter((r) => r.eligibility_status === "Eligible").length;
    const badge = document.getElementById("nav-match-badge");
    if (badge) {
      badge.textContent = String(elig);
      badge.hidden = false;
    }

    renderReadinessPage();
    renderAdvisorPage();
    renderMatchesPage();
    goToPage("readiness");
    toast("AI assessment complete!", "success");
  } catch (err) {
    console.error("runAssessment error:", err);
    toast(err?.message || "Failed to run AI assessment.", "error");
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.textContent = origText || "Run AI Assessment & View Readiness →";
    }
  }
}

/* ============================ PAGE 3: READINESS ============================ */
function renderReadinessPage() {
  const a = state.results?.assessment;
  const recs = state.results?.recommendations || [];
  if (!a) return;
  document.getElementById("readiness-empty").hidden = true;
  const root = document.getElementById("readiness-body");
  root.hidden = false;

  const elig = recs.filter((r) => r.eligibility_status === "Eligible").length;
  const techItems = a.technical_breakdown || [];

  root.innerHTML = `
    <div class="split-2">
      <div class="card">
        <div class="kpi-strip">
          <div class="kpi-tile">
            <div class="lbl">Readiness Index</div>
            <div class="val">${a.readiness_index}%</div>
            <div class="sub">NACE ${a.nace_average}/4 · Tech ${a.technical_average}/4</div>
          </div>
          <div class="kpi-tile">
            <div class="lbl">Profile Completeness</div>
            <div class="val">${a.profile_completeness}%</div>
            <div class="sub">${elig} of ${recs.length} internships eligible</div>
          </div>
        </div>
        <h2>NACE 8-Competency Profile</h2>
        <p class="small muted">Your career-readiness indicators on a 0-4 academic scale.</p>
        <div class="radar-wrap">${buildNaceRadar(a.nace_breakdown)}</div>
      </div>

      <div class="card">
        <h2>Technical Skill Depth (11 Domains)</h2>
        <p class="small muted">Striped bars mean <em>No evidence recorded yet</em> - never treated as a failure.</p>
        <div class="tech-bars">
          ${techItems.map((t) => `
            <div class="tech-bar-row ${t.level === 0 ? "none" : ""}">
              <span>${esc(t.name)}</span>
              <div class="seg-bar ${t.level === 0 ? "none" : ""}">
                ${[1, 2, 3, 4].map((i) => `<span class="${t.level >= i ? "on" : ""}"></span>`).join("")}
              </div>
              <span style="text-align:right;font-weight:700">${t.level === 0 ? "-" : `${t.level}/4`}</span>
            </div>`).join("")}
        </div>
      </div>
    </div>

    <div class="page-footer-nav">
      <button class="btn btn-secondary" data-goto="review">← Edit Profile</button>
      <button class="btn btn-primary btn-lg" data-goto="advisor">Next: Course Guide →</button>
    </div>
  `;
}

function buildNaceRadar(items) {
  const width = 440, height = 305, cx = width / 2, cy = height / 2, radius = 92, n = items.length;
  let rings = "", axes = "", labels = "";
  for (let r = 1; r <= 4; r++) {
    const rad = (radius * r) / 4;
    const pts = items.map((_, i) => {
      const a = (Math.PI * 2 * i) / n - Math.PI / 2;
      return `${cx + rad * Math.cos(a)},${cy + rad * Math.sin(a)}`;
    }).join(" ");
    rings += `<polygon points="${pts}" fill="none" stroke="#e5e5e5" stroke-width="1"/>`;
  }
  const dataPts = items.map((it, i) => {
    const a = (Math.PI * 2 * i) / n - Math.PI / 2;
    const cosA = Math.cos(a), sinA = Math.sin(a);
    axes += `<line x1="${cx}" y1="${cy}" x2="${cx + radius * cosA}" y2="${cy + radius * sinA}" stroke="#efefef" stroke-width="1"/>`;
    const lx = cx + (radius + 18) * cosA;
    const ly = cy + (radius + 18) * sinA + (Math.abs(sinA) < 0.2 ? 4 : sinA > 0 ? 11 : -4);
    const anchor = Math.abs(cosA) < 0.2 ? "middle" : cosA > 0 ? "start" : "end";
    const labelColor = state.prefs.theme === "dark" ? "#eef0f3" : "#111111";
    labels += `<text x="${lx}" y="${ly}" font-family="Inter,Segoe UI,system-ui,sans-serif" font-size="11.5" font-weight="600" text-anchor="${anchor}" fill="${labelColor}">${esc(it.name.split(" ")[0])} (${it.level})</text>`;
    const vRad = (radius * it.level) / 4;
    return `${cx + vRad * cosA},${cy + vRad * sinA}`;
  }).join(" ");
  return `<svg width="100%" style="max-width:440px;overflow:visible" viewBox="0 0 ${width} ${height}">${rings}${axes}<polygon points="${dataPts}" fill="rgba(200,16,46,0.20)" stroke="#c8102e" stroke-width="2.2"/>${labels}</svg>`;
}

/* ============================ PAGE 4: AI ADVISOR ============================ */
function renderAdvisorPage() {
  const adv = state.results?.advisor;
  if (!adv) return;
  document.getElementById("advisor-empty").hidden = true;
  const root = document.getElementById("advisor-body");
  root.hidden = false;

  root.innerHTML = `
    <div class="card" style="margin-bottom:22px;border-left:5px solid var(--brand)">
      <h2>Summary &amp; Recommended Focus</h2>
      <p style="margin-top:6px">${esc(adv.headline)}</p>
    </div>

    <div class="split-2">
      <div class="card">
        <h2>Priority Skills &amp; Academic City Courses</h2>
        <p class="small muted">Improving these skills opens up the largest number of new internship matches.</p>
        ${adv.priority_upgrades.length
          ? adv.priority_upgrades.map((u) => `
              <div class="advisor-item">
                <div class="advisor-item-head">
                  <b>${esc(u.name)}</b>
                  <span class="pill pill-gap">L${u.current_level} → L${u.target_level} (+${u.roles_impacted} roles)</span>
                </div>
                <p class="small muted" style="margin:0">${esc(u.advice)}</p>
                ${u.acity_courses?.length ? `<div class="course-tags">${u.acity_courses.map((c) => `<span class="course-tag">ACity Course: ${esc(c)}</span>`).join("")}</div>` : ""}
              </div>`).join("")
          : `<p class="small muted" style="margin-top:12px">No critical skill gaps detected across your top matches - you are ready to focus on tailored applications!</p>`}
      </div>

      <div class="card">
        <h2>CV Quick-Wins &amp; Strategy</h2>
        <p class="small muted">Skills frequently requested by employers that are currently unassessed on your profile.</p>
        ${adv.cv_quick_wins.slice(0, 4).map((q) => `
          <div class="advisor-item">
            <div class="advisor-item-head">
              <b>${esc(q.name)}</b>
              <span class="pill pill-none">Unassessed (${q.roles_impacted} roles)</span>
            </div>
            <p class="small muted" style="margin:0">${esc(q.advice)}</p>
          </div>`).join("")}
        <div class="divider"></div>
        <h3>Strategic Recommendations</h3>
        <ul class="bullets">${(adv.strategic_tips || []).map((t) => `<li>${esc(t)}</li>`).join("")}</ul>
      </div>
    </div>

    <div class="page-footer-nav">
      <button class="btn btn-secondary" data-goto="readiness">← Back to Readiness</button>
      <button class="btn btn-primary btn-lg" data-goto="matches">Next: Explore Ranked Internships →</button>
    </div>
  `;
}

/* ============================ PAGE 5: INTERACTIVE 2-COL MATCHES ============================ */
function renderMatchesPage() {
  const recs = state.results?.recommendations || [];
  if (!recs.length) return;
  document.getElementById("matches-empty").hidden = true;
  const root = document.getElementById("matches-body");
  root.hidden = false;

  root.innerHTML = `
    <div class="toolbar">
      <div class="search"><span data-icon="search"></span><input id="rec-search" type="search" placeholder="Search role, company, NGO, university, or country…" value="${esc(state.recFilter.q)}" /></div>
      <select id="rec-elig">
        <option value="ALL">All eligibility tiers</option>
        <option value="Eligible">Eligible only</option>
        <option value="Conditional">Conditional only</option>
        <option value="Ineligible">Ineligible only</option>
      </select>
      <select id="rec-scope">
        <option value="ALL">All regions (Ghana &amp; Global)</option>
        <option value="Ghana">Ghana</option>
        <option value="Global Remote">Global Remote</option>
        <option value="Global Fully Sponsored">Global Fully Sponsored</option>
      </select>
      <select id="rec-source">
        <option value="LIVE">Live Verified Postings Only</option>
        <option value="ALL">All (Include 60 Phase I Benchmarks)</option>
        <option value="CURATED">Phase I Benchmarks Only</option>
      </select>
    </div>

    <div class="split-2">
      <div class="match-list" id="match-list"></div>
      <div class="card inspector-card" id="match-inspector"></div>
    </div>

    <div class="page-footer-nav">
      <button class="btn btn-secondary" data-goto="advisor">← Back to Course Guide</button>
      <button class="btn btn-secondary" data-goto="upload">Start a New Assessment</button>
    </div>
  `;

  injectIcons(root);
  const hasLive = recs.some((r) => (r.source || "").startsWith("Live"));
  if (!hasLive && state.recFilter.source === "LIVE") {
    state.recFilter.source = "ALL";
  }
  document.getElementById("rec-elig").value = state.recFilter.elig;
  document.getElementById("rec-scope").value = state.recFilter.scope;
  document.getElementById("rec-source").value = state.recFilter.source;

  const debouncedMatchRender = debounce(() => renderMatchSplit(), 140);
  document.getElementById("rec-search").addEventListener("input", (e) => { state.recFilter.q = e.target.value; debouncedMatchRender(); });
  document.getElementById("rec-elig").addEventListener("change", (e) => { state.recFilter.elig = e.target.value; renderMatchSplit(); });
  document.getElementById("rec-scope").addEventListener("change", (e) => { state.recFilter.scope = e.target.value; renderMatchSplit(); });
  document.getElementById("rec-source").addEventListener("change", (e) => { state.recFilter.source = e.target.value; renderMatchSplit(); });

  document.getElementById("btn-sync-live-res").onclick = syncLiveInternships;
  document.getElementById("btn-print-report").onclick = () => window.print();

  renderMatchSplit();
}

function renderMatchSplit() {
  const recs = state.results?.recommendations || [];
  const q = state.recFilter.q.trim().toLowerCase();
  const filtered = recs.filter((r) => {
    if (state.recFilter.elig !== "ALL" && r.eligibility_status !== state.recFilter.elig) return false;
    if (state.recFilter.scope !== "ALL" && r.geo_scope !== state.recFilter.scope) return false;
    const isLive = (r.source || "").startsWith("Live");
    if (state.recFilter.source === "LIVE" && !isLive) return false;
    if (state.recFilter.source === "CURATED" && isLive) return false;
    if (q && !`${r.title} ${r.company} ${r.org_type || ""} ${r.domain} ${r.location}`.toLowerCase().includes(q)) return false;
    return true;
  });

  if (filtered.length && !filtered.some((r) => r.internship_id === state.selectedRecId)) {
    state.selectedRecId = filtered[0].internship_id;
  }

  const listEl = document.getElementById("match-list");
  if (!filtered.length) {
    listEl.innerHTML = `<div class="card"><p class="muted small">No internships match your filters.</p></div>`;
    document.getElementById("match-inspector").innerHTML = `<p class="muted small">Select an internship to inspect details.</p>`;
    return;
  }

  listEl.innerHTML = filtered.map((r, idx) => {
    const sel = r.internship_id === state.selectedRecId ? "selected" : "";
    const eligCls = `pill-${r.eligibility_status.toLowerCase()}`;
    return `
      <div class="match-item ${sel}" data-rec="${esc(r.internship_id)}" tabindex="0" role="button" aria-pressed="${sel ? "true" : "false"}">
        <div class="match-item-top">
          <div>
            <h4>#${idx + 1} ${esc(r.title)}</h4>
            <div class="small muted">${esc(r.company)} · ${esc(r.location)} (${esc(r.work_mode)})</div>
          </div>
          <span class="match-score-pill">${r.overall_score}%</span>
        </div>
        <div class="chips">
          <span class="pill ${eligCls}">${esc(r.eligibility_status)}</span>
          ${r.org_type && r.org_type !== "Company" ? `<span class="chip">${esc(r.org_type)}</span>` : ""}
          ${r.geo_scope === "Global Fully Sponsored" ? `<span class="chip ok">Fully Sponsored Relocation</span>` : r.geo_scope === "Global Remote" ? `<span class="chip ok">Global Remote</span>` : ""}
          <span class="chip">${r.matched_criteria.length} matched · ${r.gap_criteria.length} gaps</span>
        </div>
      </div>`;
  }).join("");

  listEl.querySelectorAll(".match-item").forEach((el) => {
    const selectItem = () => {
      state.selectedRecId = el.dataset.rec;
      renderMatchSplit();
    };
    el.addEventListener("click", selectItem);
    el.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        selectItem();
      }
    });
  });

  const active = filtered.find((r) => r.internship_id === state.selectedRecId) || filtered[0];
  renderInspector(active);
}

function renderInspector(r) {
  const wrap = document.getElementById("match-inspector");
  const allCriteria = [...r.matched_criteria, ...r.gap_criteria, ...r.no_evidence_criteria, ...r.unavailable_criteria];
  const stPill = (st) =>
    st === "MATCHED" ? `<span class="pill pill-match">Matched</span>` :
    st === "GAP" ? `<span class="pill pill-gap">Gap</span>` :
    st === "NO_EVIDENCE" ? `<span class="pill pill-none">No evidence</span>` :
    `<span class="pill pill-na">Not stated</span>`;

  wrap.innerHTML = `
    <div class="card-head">
      <div>
        <h2>${esc(r.title)}</h2>
        <p class="small muted">${esc(r.company)} · ${esc(r.location)} · ${esc(r.work_mode)} · ${esc(r.duration)}</p>
        <p class="small"><b>Stipend / Package:</b> ${esc(r.stipend)}</p>
      </div>
      <span class="match-score-pill" style="font-size:22px">${r.overall_score}%</span>
    </div>

    ${r.geo_scope === "Global Fully Sponsored" && r.sponsorship_summary
      ? `<div class="chip ok" style="display:block;padding:8px 10px;border-radius:0px;margin-bottom:10px"><b>Relocation &amp; Incentives:</b> ${esc(r.sponsorship_summary)}</div>`
      : ""}

    <p class="small">${esc(r.justification_summary)}</p>

    <div class="score-rows">
      ${sBar("Competency Match (45%)", r.competency_score)}
      ${sBar("NACE Readiness (20%)", r.nace_score)}
      ${sBar("NLP Semantic Similarity (20%)", r.semantic_score)}
      ${sBar("Eligibility & Mobility (15%)", r.eligibility_score)}
      ${sBar("Trained ML Fit Estimate (25% blend)", r.ml_fit_score)}
    </div>

    <div class="divider"></div>
    <h5>Requirement-by-Requirement Evaluation</h5>
    <div class="table-wrap">
      <table class="table">
        <thead><tr><th>Criterion</th><th>Yours</th><th>Req</th><th>Status</th></tr></thead>
        <tbody>
          ${allCriteria.map((c) => `
            <tr>
              <td><b>${esc(c.name)}</b></td>
              <td>${c.student_level == null ? "-" : c.student_level === 0 ? "Unassessed" : `${c.student_level}/4`}</td>
              <td>${c.required_level == null ? "-" : `${c.required_level}/4`}</td>
              <td>${stPill(c.status)}</td>
            </tr>`).join("")}
        </tbody>
      </table>
    </div>

    <div class="divider"></div>
    <h5>Recommended Next Steps</h5>
    <ul class="bullets">${r.action_plan.map((s) => `<li>${esc(s)}</li>`).join("")}</ul>
    ${r.source_url ? `<div style="margin-top:14px"><a class="btn btn-primary btn-sm" href="${esc(r.source_url)}" target="_blank" rel="noopener">${(r.source || "").startsWith("Live") ? "Open Live Job Posting" : "Open Official Careers Portal"} <span data-icon="external"></span></a></div>` : ""}
  `;
  injectIcons(wrap);
}

function sBar(label, val) {
  return `<div><div class="score-row-top"><span>${esc(label)}</span><b>${val}%</b></div><div class="bar"><span style="width:${Math.min(100, Math.max(0, val))}%"></span></div></div>`;
}

/* ============================ CATALOGUE & LIVE SYNC ============================ */
function bindCatalog() {
  const debouncedCatalog = debounce(renderCatalogCards, 140);
  document.getElementById("cat-search").addEventListener("input", debouncedCatalog);
  ["cat-domain", "cat-mode", "cat-source"].forEach((id) => {
    document.getElementById(id)?.addEventListener("change", renderCatalogCards);
  });
  document.getElementById("btn-sync-live-cat").addEventListener("click", syncLiveInternships);
}

function renderCatalog() {
  const domains = Array.from(new Set(state.internships.map((i) => i.domain))).sort();
  const sel = document.getElementById("cat-domain");
  sel.innerHTML = `<option value="">All domains</option>` + domains.map((d) => `<option>${esc(d)}</option>`).join("");
  renderCatalogCards();
}

function renderCatalogCards() {
  const q = document.getElementById("cat-search").value.trim().toLowerCase();
  const dom = document.getElementById("cat-domain").value;
  const mode = document.getElementById("cat-mode").value;
  const srcEl = document.getElementById("cat-source");
  const hasLive = state.internships.some((i) => (i.source || "").startsWith("Live"));
  if (!hasLive && srcEl && srcEl.value === "LIVE") {
    srcEl.value = "ALL";
  }
  const src = srcEl ? srcEl.value : "ALL";
  const rows = state.internships.filter((i) => {
    const isLive = (i.source || "").startsWith("Live");
    if (src === "LIVE" && !isLive) return false;
    if (src === "CURATED" && isLive) return false;
    if (dom && i.domain !== dom) return false;
    if (mode && i.work_mode !== mode) return false;
    if (q && !`${i.title} ${i.company} ${i.org_type || ""} ${i.location} ${i.domain} ${i.description}`.toLowerCase().includes(q)) return false;
    return true;
  });
  document.getElementById("cat-count").textContent = `${rows.length} of ${state.internships.length} postings`;
  document.getElementById("cat-cards").innerHTML = rows.map((i) => {
    const isLive = (i.source || "").startsWith("Live");
    return `
    <div class="cat-card">
      <h4>${esc(i.title)}</h4>
      <div class="small muted">${esc(i.company)} · ${esc(i.location)} (${esc(i.work_mode)})</div>
      <div class="chips">
        ${isLive ? `<span class="chip ok">Live Verified</span>` : `<span class="chip">Phase I Benchmark</span>`}
        ${i.org_type && i.org_type !== "Company" ? `<span class="chip">${esc(i.org_type)}</span>` : ""}
        <span class="chip">${esc(i.domain)}</span>
        <span class="chip">Year ${i.min_year ?? "Any"}+</span>
        ${i.sponsorship_package?.full_travel ? `<span class="chip ok">Fully Sponsored Relocation</span>` : ""}
      </div>
      <p class="small muted" style="margin-top:8px">${esc(i.description)}</p>
      ${i.source_url ? `<div style="margin-top:8px"><a class="small" style="font-weight:600;color:var(--accent)" href="${esc(i.source_url)}" target="_blank" rel="noopener">${isLive ? "Open Live Posting ↗" : "Official Careers Portal ↗"}</a></div>` : ""}
    </div>`;
  }).join("");
}

async function syncLiveInternships() {
  toast("Syncing live internship postings…");
  try {
    const data = await fetch("/api/internships/sync-live", { method: "POST", headers: { "Content-Type": "application/json" }, body: "{}" }).then((r) => r.json());
    const list = await fetch("/api/internships").then((r) => r.json());
    state.internships = list.internships || [];
    renderCatalog();
    if (data.synced > 0) {
      toast(`Synced ${data.synced} live postings (${data.sources_ok.join(", ")}).`, "success");
      if (state.draft && state.results) await runAssessment();
    } else {
      toast("No new live postings available right now (using curated catalogue).", "info");
    }
  } catch {
    toast("Could not reach live job feeds (offline mode).", "error");
  }
}

/* ============================ ABOUT AI METRICS ============================ */
function renderAiMethodMetrics() {
  const wrap = document.getElementById("ai-live-metrics");
  if (!wrap || !state.aiStatus) return;
  const m = state.aiStatus;
  wrap.innerHTML = `
    <h3>Trained ML Benchmark (${m.n_samples.toLocaleString()} Pairs, 5-Fold CV)</h3>
    <table class="table compact" style="margin-top:8px">
      <thead><tr><th>Model</th><th>R²</th><th>MAE</th><th>Status</th></tr></thead>
      <tbody>
        ${Object.entries(m.metrics || {}).map(([name, met]) => `
          <tr>
            <td><b>${esc(name)}</b></td>
            <td>${met.r2}</td>
            <td>${met.mae}</td>
            <td>${name === m.best_model_name ? `<span class="pill pill-match">Active</span>` : `<span class="pill pill-none">Benchmarked</span>`}</td>
          </tr>`).join("")}
      </tbody>
    </table>
  `;
}
