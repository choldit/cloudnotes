const API_BASE = "http://127.0.0.1:8000/api";
const tokenKey = "cloudnotes-token";

const state = {
  mode: "login",
  token: localStorage.getItem(tokenKey),
  user: null,
  recordings: [],
  stats: null,
  selectedRecordingId: null,
};

const elements = {
  authPanel: document.getElementById("auth-panel"),
  authForm: document.getElementById("auth-form"),
  authName: document.getElementById("auth-name"),
  authEmail: document.getElementById("auth-email"),
  authPassword: document.getElementById("auth-password"),
  dashboard: document.getElementById("dashboard"),
  logoutBtn: document.getElementById("logout-btn"),
  welcomeMessage: document.getElementById("welcome-message"),
  userName: document.getElementById("user-name"),
  userEmail: document.getElementById("user-email"),
  recordingCount: document.getElementById("recording-count"),
  statRecordings: document.getElementById("stat-recordings"),
  statNotes: document.getElementById("stat-notes"),
  statsScope: document.getElementById("stats-scope"),
  adminStatCard: document.getElementById("admin-stat-card"),
  statTotalUsers: document.getElementById("stat-total-users"),
  adminOverview: document.getElementById("admin-overview"),
  adminOverviewList: document.getElementById("admin-overview-list"),
  recordingList: document.getElementById("recording-list"),
  uploadForm: document.getElementById("upload-form"),
  meetingTitle: document.getElementById("meeting-title"),
  meetingAudio: document.getElementById("meeting-audio"),
  meetingNotes: document.getElementById("meeting-notes"),
  detailEmpty: document.getElementById("detail-empty"),
  detailContent: document.getElementById("detail-content"),
  detailTitle: document.getElementById("detail-title"),
  detailTranscript: document.getElementById("detail-transcript"),
  detailSummary: document.getElementById("detail-summary"),
  detailTakeaways: document.getElementById("detail-takeaways"),
  detailDuration: document.getElementById("recording-duration"),
  recordingTemplate: document.getElementById("recording-template"),
};

renderAuthMode();
bootstrap();

document.querySelectorAll(".toggle-btn").forEach((button) => {
  button.addEventListener("click", () => {
    state.mode = button.dataset.mode;
    renderAuthMode();
  });
});

elements.authForm.addEventListener("submit", (event) => {
  event.preventDefault();

  const email = elements.authEmail.value.trim().toLowerCase();
  const password = elements.authPassword.value.trim();
  const name = elements.authName.value.trim() || email.split("@")[0] || "Guest";

  if (!email || !password) {
    return alert("Enter an email and password to continue.");
  }

  if (state.mode === "register") {
    apiRequest('/auth/register/', {
      method: 'POST',
      body: JSON.stringify({ name, email, password }),
      headers: { 'Content-Type': 'application/json' },
    })
      .then((data) => setSession(data))
      .catch(handleAuthError);
    return;
  }

  apiRequest('/auth/login/', {
    method: 'POST',
    body: JSON.stringify({ email, password }),
    headers: { 'Content-Type': 'application/json' },
  })
    .then((data) => setSession(data))
    .catch(handleAuthError);
});

elements.logoutBtn.addEventListener("click", () => {
  if (state.token) {
    apiRequest('/auth/logout/', { method: 'POST' }).catch(() => undefined);
  }
  clearSession();
});

elements.uploadForm.addEventListener("submit", async (event) => {
  event.preventDefault();

  const user = state.user;
  const file = elements.meetingAudio.files[0];
  const title = elements.meetingTitle.value.trim();
  const notes = elements.meetingNotes.value.trim();

  if (!user) {
    return alert("Please log in first.");
  }

  if (!title || !file) {
    return alert("Add a title and an audio file.");
  }

  const formData = new FormData();
  formData.append('title', title);
  formData.append('notes', notes);
  formData.append('audio', file);

  apiRequest('/recordings/', {
    method: 'POST',
    body: formData,
  })
    .then((recording) => {
      state.recordings.unshift(mapRecording(recording));
      state.selectedRecordingId = recording.id;
      elements.uploadForm.reset();
      render();
    })
    .catch((error) => alert(error.message));
});

function renderAuthMode() {
  document.querySelectorAll(".toggle-btn").forEach((button) => {
    button.classList.toggle("active", button.dataset.mode === state.mode);
  });

  elements.authName.closest("label").classList.toggle("hidden", state.mode === "login");
  elements.authForm.querySelector(".primary-btn").textContent = state.mode === "login" ? "Login" : "Create account";
}

function render() {
  const hasUser = Boolean(state.user);

  elements.authPanel.classList.toggle("hidden", hasUser);
  elements.dashboard.classList.toggle("hidden", !hasUser);

  if (!hasUser) {
    return;
  }

  const recordings = [...state.recordings].sort((left, right) => right.createdAt.localeCompare(left.createdAt));

  elements.userName.textContent = state.user.name;
  elements.userEmail.textContent = state.user.email;
  elements.welcomeMessage.textContent = `Welcome back, ${state.user.name}`;
  elements.recordingCount.textContent = `${recordings.length} item${recordings.length === 1 ? "" : "s"}`;

  if (!state.selectedRecordingId && recordings.length > 0) {
    state.selectedRecordingId = recordings[0].id;
  }

  renderRecordings(recordings);
  renderDetail(recordings);
  renderStats();
}

function renderRecordings(recordings) {
  elements.recordingList.innerHTML = "";

  if (recordings.length === 0) {
    elements.recordingList.innerHTML = `
      <article class="empty-state" style="min-height: 220px;">
        <h4>No recordings yet</h4>
        <p>Upload your first audio file to create a private meeting record.</p>
      </article>
    `;
    return;
  }

  recordings.forEach((recording) => {
    const card = elements.recordingTemplate.content.firstElementChild.cloneNode(true);
    const title = card.querySelector('[data-field="title"]');
    const meta = card.querySelector('[data-field="meta"]');

    title.textContent = recording.title;
    meta.textContent = `${recording.fileName} • ${recording.durationLabel} • ${formatDate(recording.createdAt)}`;
    card.classList.toggle("is-selected", recording.id === state.selectedRecordingId);
    card.addEventListener("click", () => {
      state.selectedRecordingId = recording.id;
      render();
    });

    elements.recordingList.appendChild(card);
  });
}

function renderDetail(recordings) {
  const selected = recordings.find((recording) => recording.id === state.selectedRecordingId) || recordings[0];

  if (!selected) {
    elements.detailEmpty.classList.remove("hidden");
    elements.detailContent.classList.add("hidden");
    elements.detailDuration.textContent = "--:--";
    return;
  }

  elements.detailEmpty.classList.add("hidden");
  elements.detailContent.classList.remove("hidden");
  elements.detailTitle.textContent = selected.title;
  elements.detailTranscript.textContent = selected.transcript;
  elements.detailSummary.textContent = selected.summary;
  elements.detailTakeaways.innerHTML = selected.takeaways.map((item) => `<li>${item}</li>`).join("");
  elements.detailDuration.textContent = selected.durationLabel;
}

function currentUser() {
  return state.user;
}

function mapRecording(recording) {
  return {
    id: recording.id,
    title: recording.title,
    notes: recording.notes,
    fileName: recording.audio.split('/').pop(),
    mimeType: 'audio/mpeg',
    durationLabel: 'uploaded',
    createdAt: recording.created_at,
    audioUrl: recording.audio,
    transcript: recording.transcript,
    summary: recording.summary,
    takeaways: recording.takeaways || [],
  };
}

function renderStats() {
  if (!state.stats) {
    return;
  }

  const isAdmin = Boolean(state.user?.isStaff || state.user?.isSuperuser);

  elements.statRecordings.textContent = String(state.stats.owned_recordings ?? 0);
  elements.statNotes.textContent = String(state.stats.recordings_with_notes ?? 0);
  elements.statsScope.textContent = isAdmin ? 'Admin' : 'Personal';
  elements.adminStatCard.classList.toggle('hidden', !isAdmin);
  elements.adminOverview.classList.toggle('hidden', !isAdmin || !state.stats.admin_overview);

  if (isAdmin && state.stats.admin_overview) {
    elements.statTotalUsers.textContent = String(state.stats.admin_overview.total_users ?? 0);
    elements.adminOverviewList.innerHTML = (state.stats.user_recordings || [])
      .map((entry) => `<li>${entry.user} (${entry.email}): ${entry.recordings} recording(s)</li>`)
      .join('');
  }
}

async function bootstrap() {
  if (!state.token) {
    state.recordings = [];
    state.stats = null;
    render();
    return;
  }

  try {
    const me = await apiRequest('/auth/me/');
    state.user = {
      name: me.name || me.username,
      email: me.email,
      isStaff: me.is_staff,
      isSuperuser: me.is_superuser,
    };
    const recordings = await apiRequest('/recordings/');
    state.recordings = recordings.map(mapRecording);
    state.selectedRecordingId = state.recordings[0]?.id ?? null;
    await loadStats();
    render();
  } catch {
    clearSession();
  }
}

function setSession(data) {
  state.token = data.token;
  localStorage.setItem(tokenKey, data.token);
  state.user = {
    name: data.user.name || data.user.username,
    email: data.user.email,
    isStaff: data.user.is_staff,
    isSuperuser: data.user.is_superuser,
  };
  state.recordings = [];
  state.selectedRecordingId = null;
  state.stats = null;
  bootstrapAfterLogin();
}

async function bootstrapAfterLogin() {
  try {
    const recordings = await apiRequest('/recordings/');
    state.recordings = recordings.map(mapRecording);
    state.selectedRecordingId = state.recordings[0]?.id ?? null;
    await loadStats();
    render();
  } catch (error) {
    alert(error.message);
  }
}

async function loadStats() {
  state.stats = await apiRequest('/stats/');
}

function clearSession() {
  state.token = null;
  state.user = null;
  state.recordings = [];
  state.stats = null;
  state.selectedRecordingId = null;
  localStorage.removeItem(tokenKey);
  render();
}

function handleAuthError(error) {
  alert(error.message);
}

async function apiRequest(path, options = {}) {
  const headers = new Headers(options.headers || {});

  if (state.token) {
    headers.set('Authorization', `Token ${state.token}`);
  }

  if (options.body instanceof FormData === false && !headers.has('Content-Type') && options.body) {
    headers.set('Content-Type', 'application/json');
  }

  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    let message = `Request failed with status ${response.status}`;
    try {
      const payload = await response.json();
      message = payload.detail || payload.error || payload.non_field_errors?.[0] || message;
    } catch {
      // Use fallback message.
    }
    throw new Error(message);
  }

  if (response.status === 204) {
    return null;
  }

  return response.json();
}

function formatDate(isoDate) {
  return new Intl.DateTimeFormat("en", {
    month: "short",
    day: "numeric",
  }).format(new Date(isoDate));
}