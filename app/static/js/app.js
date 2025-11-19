// Lightweight front-end JS for EventHub
(function(){
    const ws = new WebSocket((location.protocol === 'https:' ? 'wss://' : 'ws://') + location.host + '/ws');
    ws.onopen = () => console.log('WS connected');
    ws.onmessage = (evt) => {
        try {
            const data = JSON.parse(evt.data);
            if (data.type === 'registration') {
                // update any DOM with matching event id
                const cards = document.querySelectorAll('[data-id]');
                cards.forEach(card => {
                    if (parseInt(card.getAttribute('data-id')) === data.event_id) {
                        const remainingEl = card.querySelector('.remaining');
                        if (remainingEl) remainingEl.textContent = data.remaining;
                        const badges = card.querySelector('.badge');
                        if (badges) {
                            badges.textContent = badges.textContent; // no-op, reserved for future
                        }
                    }
                });
                // If currently on event page, update counts
                if (window.__EVENT__ && parseInt(window.__EVENT__.id) === data.event_id) {
                    const remaining = document.getElementById('remaining');
                    const registered = document.getElementById('registered');
                    if (remaining) remaining.textContent = data.remaining;
                    if (registered) registered.textContent = data.registered;
                    const btn = document.getElementById('register-btn');
                    if (btn && (data.remaining <= 0 || window.__EVENT__.status === 'ended')) {
                        btn.textContent = 'Full';
                        btn.disabled = true;
                        btn.classList.remove('primary');
                    } else if (btn) {
                        btn.textContent = 'Registered';
                        btn.classList.add('primary');
                    }
                    // push toast or notification
                    showToast(`New user registered: ${data.name} (${data.registered}/${window.__EVENT__.capacity})`);
                    // update window.__EVENT__
                    window.__EVENT__.registered = data.registered;
                    window.__EVENT__.remaining = data.remaining;
                }
            }
        } catch(e) { console.error(e) }
    }

    ws.onclose = () => console.log('WS closed');

    // search and filters
    const searchInput = document.getElementById('search-input');
    const filterCategory = document.getElementById('filter-category');
    const filterType = document.getElementById('filter-type');

    function filterCards() {
        const q = searchInput ? searchInput.value.toLowerCase() : '';
        const category = filterCategory ? filterCategory.value : '';
        const type = filterType ? filterType.value : '';
        const cards = document.querySelectorAll('.grid .card');
        cards.forEach(card => {
            const title = (card.querySelector('h3')?.textContent || '').toLowerCase();
            const cat = (card.querySelector('.meta')?.textContent || '').toLowerCase();
            let visible = true;
            if (q && !title.includes(q)) visible = false;
            if (category && !card.textContent.includes(category)) visible = false;
            if (type && !card.textContent.includes(type)) visible = false;
            card.style.display = visible ? 'block' : 'none';
        });
    }
    if (searchInput) searchInput.addEventListener('input', filterCards);
    if (filterCategory) filterCategory.addEventListener('change', filterCards);
    if (filterType) filterType.addEventListener('change', filterCards);

    function showToast(msg) {
        const t = document.createElement('div');
        t.className = 'toast';
        t.textContent = msg;
        t.style.position='fixed';t.style.bottom='20px';t.style.right='20px';t.style.background='#0b1220';t.style.color='white';t.style.padding='12px 16px';t.style.borderRadius='8px';t.style.boxShadow='0 6px 22px rgba(0,0,0,0.4)';
        document.body.appendChild(t);
        setTimeout(()=> t.remove(), 4500);
    }

    // on event page -> register form
    const form = document.getElementById('register-form');
    if (form) {
        // Load history
        const historyList = document.getElementById('history-list');
        fetch(`/api/events/${window.__EVENT__.id}/history`).then(r=>r.json()).then(hists=>{
            for (const h of hists) {
                const li = document.createElement('li');
                li.textContent = `${h.name} • ${new Date(h.created_at).toLocaleString()}`;
                historyList.appendChild(li);
            }
        }).catch(()=>{});

        // set button state based on remaining and status
        (function(){
            const btn = document.getElementById('register-btn');
            if (!btn) return;
            if (window.__EVENT__.remaining <= 0 || window.__EVENT__.status === 'ended'){
                btn.disabled = true; btn.textContent = 'Full';
            }
        })();

        // register
        form.addEventListener('submit', async (ev)=>{
            ev.preventDefault();
            const name = document.getElementById('name').value;
            const email = document.getElementById('email').value;
            const formData = new FormData();
            formData.append('name', name);
            formData.append('email', email);
            const btn = document.getElementById('register-btn');
            btn.disabled = true;
            const res = await fetch(`/api/events/${window.__EVENT__.id}/register`, {method: 'POST', body: formData});
            if (!res.ok) {
                const err = await res.json();
                showToast(err.detail||'Registration failed');
                btn.disabled = false;
                return;
            }
            const data = await res.json();
            document.getElementById('registered').textContent = data.registered;
            document.getElementById('remaining').textContent = data.remaining;
            btn.textContent = 'Registered';
            btn.classList.add('primary');
            // save to history in localStorage
            const recent = JSON.parse(localStorage.getItem('recently_viewed')||'[]');
            const existing = recent.find(r=> r.id === window.__EVENT__.id);
            if (!existing) {
                recent.unshift({id: window.__EVENT__.id, title: window.__EVENT__.title});
                if (recent.length>6) recent.pop();
            }
            localStorage.setItem('recently_viewed', JSON.stringify(recent));
            // push to history list
            const li = document.createElement('li');
            li.textContent = `${name} • ${new Date().toLocaleString()}`;
            historyList.insertBefore(li, historyList.firstChild);
        });
    }

    // localStorage for recently viewed on index page
    function renderRecent() {
        const box = document.querySelector('.recent');
        if (!box) return;
        const recent = JSON.parse(localStorage.getItem('recently_viewed')||'[]');
        if (recent.length === 0) {
            box.innerHTML = '<small>No recently viewed events</small>';
            return;
        }
        box.innerHTML = '<strong>Recently viewed:</strong> ' + recent.map(r=>`<a href="/events/${r.id}">${r.title}</a>`).join(' • ');
    }
    renderRecent();

    // when card view clicked, add to recent
    document.querySelectorAll('.grid .card a').forEach(a=>{
        a.addEventListener('click', ()=>{
            const card = a.closest('.card');
            const id = parseInt(card.getAttribute('data-id'));
            const title = card.querySelector('h3').textContent;
            const recent = JSON.parse(localStorage.getItem('recently_viewed')||'[]');
            const existing = recent.find(r=>r.id === id);
            if (!existing) {
                recent.unshift({id, title});
                if (recent.length>6) recent.pop();
                localStorage.setItem('recently_viewed', JSON.stringify(recent));
            }
        });
    });
})();
