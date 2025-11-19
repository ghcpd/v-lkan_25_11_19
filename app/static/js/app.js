const root = document.getElementById('app') || document.body;
const eventsEl = document.getElementById('events');
const category = document.getElementById('category');
const type = document.getElementById('type');
const search = document.getElementById('search');

async function fetchEvents() {
  const c = category ? `&category=${category.value}` : '';
  const t = type ? `&type=${type.value}` : '';
  const res = await fetch(`/api/events?${c}${t}`);
  const list = await res.json();
  renderEvents(list);
}

function renderEvents(list) {
  eventsEl.innerHTML = '';
  list.forEach(e=>{
    const card = document.createElement('div');
    card.className='card';
    const rem = e.capacity - e.registered;
    card.innerHTML = `<h3>${e.title}</h3><p class="small">${new Date(e.datetime).toLocaleString()} • ${e.location}</p><p class="small">Remaining: ${rem}</p><div style="margin-top:.6rem"><button data-id="${e.id}" class="btn">Register</button></div>`;
    eventsEl.appendChild(card);
    card.querySelector('button').addEventListener('click', ()=>{register(e.id)});
  })
}

async function register(id) {
  const name = prompt('Your name');
  const email = prompt('Email');
  if(!name||!email) return; 
  const res = await fetch(`/api/events/${id}/register`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name, email})});
  if(res.ok){
    alert('Registered');
    fetchEvents();
    // store recent
    const recent = JSON.parse(localStorage.getItem('recent')||'[]');
    recent.unshift(id); if(recent.length>5) recent.pop();
    localStorage.setItem('recent', JSON.stringify(recent));
  }else{
    alert('Failed to register');
  }
}

category.addEventListener('change', fetchEvents);
type.addEventListener('change', fetchEvents);
search.addEventListener('input', (e)=>{/* filter in client simple*/});

// socket listen
const sock = io();
sock.on('connect', ()=>console.log('ws connected'));
sock.on('registration', (data)=>{
  // small toast
  console.log('Real-time:', data);
});

// register service worker
if('serviceWorker' in navigator){
  navigator.serviceWorker.register('/static/js/sw.js').then(()=>console.log('SW registered'));
}

// initial
fetchEvents();
