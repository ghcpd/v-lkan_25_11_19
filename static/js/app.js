const grid = document.getElementById("eventsGrid");
const detailsPanel = document.getElementById("eventDetails");
const offlineHint = document.getElementById("offlineHint");
const lastUpdated = document.getElementById("lastUpdated");
const recentList = document.getElementById("recentEvents");
const notificationFeed = document.getElementById("notificationFeed");
const toastStack = document.getElementById("toastStack");

const KPI_ELEMENTS = {
  events: document.getElementById("liveEvents"),
  seats: document.getElementById("activeSeats"),
  registrations: document.getElementById("todayRegistrations"),
};

const RECENT_KEY = "pulse.events.recent";
const state = {
  events: [],
  selectedEvent: null,
  cache: new Map(),
};

const socket = window.io ? window.io() : null;
if (socket) {
  socket.on("registration_update", (payload) => {
    showToast(payload.title ?? "Event update", payload.message);
    prependNotification(payload);
    loadEvents(); // refresh list availability
    if (state.selectedEvent?.id === payload.eventId) {
      loadEventDetails(payload.eventId);
    }
  });
}

async function loadEvents(params = {}) {
  const query = new URLSearchParams();
  Object.entries(params).forEach(([key, value]) => {
    if (value) query.append(key, value);
  });
  try {
    const response = await fetch(`/api/events?${query.toString()}`);
    if (!response.ok) throw new Error("Failed to load events");
    const data = await response.json();
    state.events = data;
    renderEvents(data);
    updateLastUpdated();
    offlineHint.hidden = true;
  } catch (error) {
    console.error(error);
    offlineHint.hidden = false;
  }
}

async function loadMetrics() {
  try {
    const response = await fetch("/api/metrics");
    if (!response.ok) return;
    const data = await response.json();
    KPI_ELEMENTS.events.textContent = data.upcomingEvents ?? 0;
    KPI_ELEMENTS.seats.textContent = data.openSeats ?? 0;
    KPI_ELEMENTS.registrations.textContent = data.registrationsToday ?? 0;
  } catch (error) {
    console.warn("Metrics unavailable", error);
  }
}

function renderEvents(events) {
  grid.innerHTML = "";
  if (!events.length) {
    grid.innerHTML = `<p class="muted">No events match your filters.</p>`;
    return;
  }

  events.forEach((event) => {
    const card = document.createElement("button");
    card.type = "button";
    card.className = "event-card";
    card.style.borderColor = event.statusColor;
    card.innerHTML = `
      <span class="event-chip" style="background:${hexToRgba(
        event.statusColor,
        0.15
      )};color:${event.statusColor}">
        ${event.category}
      </span>
      <h3>${event.title}</h3>
      <div class="event-meta">
        <span>${formatDate(event.eventDate)} • ${event.startTime}</span>
        <span>${event.location}</span>
        <span>${event.eventType}</span>
      </div>
      <div class="availability">
        <span>${event.remainingSeats} seats</span>
        <span class="pill">${event.status}</span>
      </div>
    `;
    card.addEventListener("click", () => loadEventDetails(event.id));
    grid.appendChild(card);
  });
}

async function loadEventDetails(eventId) {
  if (state.cache.has(eventId)) {
    renderEventDetails(state.cache.get(eventId));
  }
  try {
    const response = await fetch(`/api/events/${eventId}`);
    if (!response.ok) throw new Error("Unable to load event");
    const event = await response.json();
    state.cache.set(eventId, event);
    renderEventDetails(event);
    persistRecent(event);
  } catch (error) {
    console.error(error);
    showToast("Offline copy", "Displaying cached event data where available.");
  }
}

function renderEventDetails(event) {
  state.selectedEvent = event;
  const statusClass = `status-${event.status}`;
  const buttonDisabled = event.isFull || event.status === "completed";
  detailsPanel.classList.remove("empty-state");
  detailsPanel.innerHTML = `
    <div class="detail-head">
      <div>
        <h3>${event.title}</h3>
        <p class="muted">${event.description}</p>
        <p>${formatDate(event.eventDate)} • ${event.startTime} • ${event.location}</p>
      </div>
      <span class="badge ${statusClass}">${event.status}</span>
    </div>
    <div class="detail-stats">
      <div>
        <strong>${event.remainingSeats}</strong>
        <span class="muted">Seats left</span>
      </div>
      <div>
        <strong>${event.registeredCount}</strong>
        <span class="muted">Registered</span>
      </div>
    </div>
    <form id="registerForm">
      <div class="double">
        <label>
          Name
          <input type="text" name="name" required />
        </label>
        <label>
          Email
          <input type="email" name="email" required />
        </label>
      </div>
      <button type="submit" ${buttonDisabled ? "disabled" : ""}>
        ${buttonDisabled ? "Registration closed" : "Register now"}
      </button>
    </form>
    <section class="detail-history">
      <h4>History</h4>
      <ul>
        ${event.history
          .map(
            (item) =>
              `<li>${item.action}<br/><span class="muted">${formatDateTime(
                item.createdAt
              )}</span></li>`
          )
          .join("")}
      </ul>
    </section>
  `;

  const registerForm = document.getElementById("registerForm");
  registerForm?.addEventListener("submit", (evt) => {
    evt.preventDefault();
    registerForEvent(event.id, new FormData(registerForm));
  });

  renderRecent();
}

async function registerForEvent(eventId, formData) {
  const payload = Object.fromEntries(formData.entries());
  const button = document.querySelector("#registerForm button");
  button.disabled = true;
  button.textContent = "Processing…";
  try {
    const response = await fetch(`/api/events/${eventId}/register`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || "Unable to register");
    }
    showToast("Registered", `You secured a seat for ${data.event.title}.`);
    loadEvents();
    loadEventDetails(eventId);
    loadMetrics();
  } catch (error) {
    showToast("Registration failed", error.message);
    button.disabled = false;
    button.textContent = "Register now";
  }
}

function persistRecent(event) {
  const stored = JSON.parse(localStorage.getItem(RECENT_KEY) || "[]");
  const filtered = stored.filter((item) => item.id !== event.id);
  filtered.unshift({ id: event.id, title: event.title, eventDate: event.eventDate });
  localStorage.setItem(RECENT_KEY, JSON.stringify(filtered.slice(0, 5)));
}

function renderRecent() {
  const stored = JSON.parse(localStorage.getItem(RECENT_KEY) || "[]");
  if (!stored.length) {
    recentList.innerHTML = `<li class="muted">No history yet.</li>`;
    return;
  }
  recentList.innerHTML = stored
    .map(
      (item) =>
        `<li><span>${item.title}</span><span>${formatDate(item.eventDate)}</span></li>`
    )
    .join("");
}

function prependNotification(payload) {
  const item = document.createElement("li");
  item.innerHTML = `<strong>${payload.title}</strong><p>${payload.message}</p><time>${new Date().toLocaleTimeString()}</time>`;
  notificationFeed.prepend(item);
  while (notificationFeed.children.length > 5) {
    notificationFeed.removeChild(notificationFeed.lastChild);
  }
}

function showToast(title, message) {
  const toast = document.createElement("div");
  toast.className = "toast";
  toast.innerHTML = `<strong>${title}</strong><span>${message}</span>`;
  toastStack.appendChild(toast);
  setTimeout(() => {
    toast.style.opacity = "0";
    setTimeout(() => toast.remove(), 500);
  }, 3500);
}

function updateLastUpdated() {
  lastUpdated.textContent = `Updated ${new Date().toLocaleTimeString()}`;
}

function hexToRgba(hex, alpha = 1) {
  const sanitized = hex.replace("#", "");
  const bigint = parseInt(sanitized, 16);
  const r = (bigint >> 16) & 255;
  const g = (bigint >> 8) & 255;
  const b = bigint & 255;
  return `rgba(${r}, ${g}, ${b}, ${alpha})`;
}

function formatDate(date) {
  return new Date(date).toLocaleDateString(undefined, {
    month: "short",
    day: "numeric",
  });
}

function formatDateTime(value) {
  return new Date(value).toLocaleString();
}

document.getElementById("filterForm").addEventListener("submit", (event) => {
  event.preventDefault();
  const formData = new FormData(event.target);
  const filters = Object.fromEntries(formData.entries());
  loadEvents(filters);
});

document.getElementById("resetFilters").addEventListener("click", () => {
  const form = document.getElementById("filterForm");
  form.reset();
  loadEvents();
});

document.getElementById("createEventForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = Object.fromEntries(new FormData(event.target).entries());
  const button = event.target.querySelector("button[type='submit']");
  button.disabled = true;
  button.textContent = "Publishing…";
  try {
    const response = await fetch("/api/events", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });
    const payload = await response.json();
    if (!response.ok) throw new Error(payload.error || "Creation failed");
    event.target.reset();
    showToast("Event published", `${payload.title} is now live.`);
    loadEvents();
    loadMetrics();
  } catch (error) {
    showToast("Creation failed", error.message);
  } finally {
    button.disabled = false;
    button.textContent = "Create event";
  }
});

window.addEventListener("online", () => {
  offlineHint.hidden = true;
  loadEvents();
  showToast("Connection restored", "Synced latest events.");
});

window.addEventListener("offline", () => {
  offlineHint.hidden = false;
  showToast("Offline mode", "Viewing cached experiences.");
});

if ("serviceWorker" in navigator) {
  window.addEventListener("load", () => {
    navigator.serviceWorker.register("/service-worker.js").catch((error) => {
      console.warn("Service worker registration failed", error);
    });
  });
}

renderRecent();
loadEvents();
loadMetrics();
setInterval(loadMetrics, 1000 * 60 * 2);
