const CACHE = 'events-cache-v1';
const toCache = ['/','/static/css/style.css'];
self.addEventListener('install', evt =>{
  evt.waitUntil(caches.open(CACHE).then(c=>c.addAll(toCache)));
});
self.addEventListener('fetch', evt =>{
  evt.respondWith(caches.match(evt.request).then(r=>r||fetch(evt.request)));
});
