// cache first for previously visited pages
const CACHE = 'eventhub-cache-v1';
const assets = [
  '/',
  '/static/css/styles.css',
  '/static/js/app.js',
];
self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(assets)));
});
self.addEventListener('fetch', (e) => {
  e.respondWith(caches.match(e.request).then(cached => cached || fetch(e.request).then(res => {
    // cache new pages
    if (e.request.method === 'GET' && e.request.headers.get('accept')?.includes('text/html')) {
      caches.open(CACHE).then(cache => cache.put(e.request, res.clone()));
    }
    return res;
  }).catch(()=>cached)));
});
self.addEventListener('activate', (e)=>{
  e.waitUntil(clients.claim());
});
