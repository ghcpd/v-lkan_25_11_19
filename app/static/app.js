const toastEl = document.getElementById('toast');

function showToast(message, timeout = 3000) {
	if (!toastEl) return;
	toastEl.textContent = message;
	toastEl.classList.add('show');
	setTimeout(() => toastEl.classList.remove('show'), timeout);
}

function getRecentEvents() {
	try {
		return JSON.parse(localStorage.getItem('recentEvents') || '[]');
	} catch (e) {
		return [];
	}
}

function addRecentEvent(event) {
	const recent = getRecentEvents();
	const filtered = recent.filter((e) => e.id !== event.id);
	filtered.unshift({ id: event.id, title: event.title, viewed_at: new Date().toISOString() });
	localStorage.setItem('recentEvents', JSON.stringify(filtered.slice(0, 10)));
}

function renderRecentList(containerId = 'recent-list', sectionId = 'recent-section') {
	const recent = getRecentEvents();
	const section = document.getElementById(sectionId);
	const list = document.getElementById(containerId);
	if (!section || !list) return;
	if (!recent.length) {
		section.style.display = 'none';
		return;
	}
	section.style.display = '';
	list.innerHTML = '';
	recent.forEach((ev) => {
		const chip = document.createElement('a');
		chip.href = `/events/${ev.id}`;
		chip.className = 'recent-chip';
		chip.textContent = ev.title;
		list.appendChild(chip);
	});
}

// ------------------ Home Page ------------------
function renderEvents(events) {
	const grid = document.getElementById('events-grid');
	const empty = document.getElementById('no-events');
	if (!grid) return;
	grid.innerHTML = '';
	if (!events.length) {
		empty && (empty.style.display = 'block');
		return;
	}
	empty && (empty.style.display = 'none');

	events.forEach((event) => {
		const card = document.createElement('div');
		card.className = 'event-card';
		card.innerHTML = `
			<div class="status-badge status-${event.status}">${event.status?.toUpperCase() || ''}</div>
			<h3>${event.title}</h3>
			<p class="muted">${new Date(event.start_time).toLocaleString()} · ${event.location}</p>
			<p class="muted">${event.category || 'General'} · ${event.type || 'Event'}</p>
			<div class="card-footer">
				<div>
					<strong>${event.remaining_seats}</strong> seats left
				</div>
				<a class="cta" href="/events/${event.id}">View details →</a>
			</div>
		`;
		grid.appendChild(card);
	});
}

function uniqueValues(list, key) {
	return [...new Set(list.map((x) => x[key]).filter(Boolean))];
}

function initFilters(events) {
	const categorySel = document.getElementById('filter-category');
	const typeSel = document.getElementById('filter-type');

	uniqueValues(events, 'category').forEach((cat) => {
		const opt = document.createElement('option');
		opt.value = cat;
		opt.textContent = cat;
		categorySel?.appendChild(opt);
	});
	uniqueValues(events, 'type').forEach((t) => {
		const opt = document.createElement('option');
		opt.value = t;
		opt.textContent = t;
		typeSel?.appendChild(opt);
	});
}

function applyFilters(events) {
	const search = document.getElementById('search')?.value.toLowerCase() || '';
	const category = document.getElementById('filter-category')?.value || '';
	const type = document.getElementById('filter-type')?.value || '';
	const date = document.getElementById('filter-date')?.value || '';

	return events.filter((e) => {
		const matchesSearch = e.title.toLowerCase().includes(search) || e.description.toLowerCase().includes(search);
		const matchesCategory = !category || e.category === category;
		const matchesType = !type || e.type === type;
		const matchesDate = !date || new Date(e.start_time).toISOString().slice(0, 10) === date;
		return matchesSearch && matchesCategory && matchesType && matchesDate;
	});
}

function initHomePage() {
	const events = window.__EVENTS__ || [];
	initFilters(events);
	renderEvents(events);
	renderRecentList();

	const filterForm = document.getElementById('filter-form');
	filterForm?.addEventListener('input', () => {
		const filtered = applyFilters(events);
		renderEvents(filtered);
	});
}

// ------------------ Event Detail Page ------------------
function setRegisteredState(btn, note, email) {
	if (!btn) return;
	btn.disabled = true;
	btn.textContent = 'Registered';
	btn.classList.add('success-state');
	if (note && email) {
		note.textContent = `Registered as ${email}`;
	}
}

function maybeDisableForEnded(event, btn, statusEl) {
	const now = new Date();
	const ended = new Date(event.end_time) <= now;
	if (ended) {
		btn && (btn.disabled = true);
		statusEl && (statusEl.textContent = 'Ended');
		statusEl && statusEl.classList.remove('status-upcoming', 'status-ongoing');
		statusEl && statusEl.classList.add('status-ended');
	}
	return ended;
}

function initEventDetailPage() {
	const event = window.__EVENT__;
	if (!event) return;
	addRecentEvent(event);

	const regForm = document.getElementById('register-form');
	const regBtn = document.getElementById('register-btn');
	const regNote = document.getElementById('register-note');
	const feedback = document.getElementById('register-feedback');
	const statusEl = document.querySelector('.status-badge');
	const registeredCountEl = document.getElementById('registered-count');
	const remainingSeatsEl = document.getElementById('remaining-seats');

	const storedRegs = JSON.parse(localStorage.getItem('registrations') || '{}');
	if (storedRegs[event.id]) {
		setRegisteredState(regBtn, regNote, storedRegs[event.id]);
	}

	maybeDisableForEnded(event, regBtn, statusEl);
	// periodic check
	setInterval(() => maybeDisableForEnded(event, regBtn, statusEl), 30_000);

	regForm?.addEventListener('submit', async (e) => {
		e.preventDefault();
		if (!regBtn || regBtn.disabled) return;
		regBtn.disabled = true;
		regBtn.textContent = 'Registering…';
		feedback.textContent = '';

		const formData = new FormData(regForm);
		const payload = Object.fromEntries(formData.entries());
		try {
			const res = await fetch(`/api/events/${event.id}/register`, {
				method: 'POST',
				headers: { 'Content-Type': 'application/json' },
				body: JSON.stringify(payload),
			});
			if (!res.ok) throw new Error((await res.json()).detail || 'Failed to register');
			const data = await res.json();
			feedback.textContent = data.message;
			feedback.classList.remove('error');
			feedback.classList.add('success');
			registeredCountEl.textContent = data.registered_count;
			remainingSeatsEl.textContent = data.remaining_seats;
			setRegisteredState(regBtn, regNote, payload.email);
			storedRegs[event.id] = payload.email;
			localStorage.setItem('registrations', JSON.stringify(storedRegs));
		} catch (err) {
			feedback.textContent = err.message || 'Failed to register';
			feedback.classList.remove('success');
			feedback.classList.add('error');
			regBtn.disabled = false;
			regBtn.textContent = 'Register';
		}
	});

	// WebSocket live updates
	let wsProtocol = location.protocol === 'https:' ? 'wss' : 'ws';
	const ws = new WebSocket(`${wsProtocol}://${location.host}/ws`);
	ws.onmessage = (eventMsg) => {
		try {
			const msg = JSON.parse(eventMsg.data);
			if (msg.type === 'registration') {
				if (msg.event_id === event.id) {
					registeredCountEl.textContent = msg.registered_count;
					remainingSeatsEl.textContent = msg.remaining_seats;
					showToast('New user registered for this event');
				} else {
					// Optionally, show toast for other events
				}
			}
		} catch (e) {}
	};
	ws.onerror = () => showToast('WebSocket connection error');
}

// ------------------ Create Event Page ------------------
function initCreateEventPage() {
	const form = document.getElementById('create-event-form');
	const feedback = document.getElementById('create-feedback');
	if (!form) return;

	// Set default times
	const now = new Date();
	const start = new Date(now.getTime() + 60 * 60 * 1000);
	const end = new Date(start.getTime() + 60 * 60 * 1000);
	form.elements['start_time'].value = start.toISOString().slice(0, 16);
	form.elements['end_time'].value = end.toISOString().slice(0, 16);
	form.elements['start_time'].min = now.toISOString().slice(0, 16);

	form.addEventListener('submit', async (e) => {
		e.preventDefault();
		feedback.textContent = '';
		const formData = new FormData(form);
		const payload = Object.fromEntries(formData.entries());
		// Convert datetime-local to ISO
		payload.start_time = new Date(payload.start_time).toISOString();
		payload.end_time = new Date(payload.end_time).toISOString();
		payload.capacity = Number(payload.capacity);
		try {
			const res = await fetch('/api/events', {
				method: 'POST',
				headers: { 'Content-Type': 'application/json' },
				body: JSON.stringify(payload),
			});
			if (!res.ok) throw new Error((await res.json()).detail || 'Failed to create event');
			const data = await res.json();
			feedback.classList.remove('error');
			feedback.classList.add('success');
			feedback.innerHTML = `Event created! <a href="/events/${data.id}">View event →</a>`;
			form.reset();
		} catch (err) {
			feedback.classList.remove('success');
			feedback.classList.add('error');
			feedback.textContent = err.message || 'Failed to create event';
		}
	});
}

// ------------------ Init ------------------
document.addEventListener('DOMContentLoaded', () => {
	const page = document.body.dataset.page;
	if (page === 'home') initHomePage();
	if (page === 'event-detail') initEventDetailPage();
	if (page === 'create-event') initCreateEventPage();

	// Register service worker
	if ('serviceWorker' in navigator) {
		navigator.serviceWorker.register('/static/sw.js').catch(() => {});
	}
});
