const CACHE_NAME = 'eventhub-static-v1';
const DYNAMIC_CACHE = 'eventhub-dynamic-v1';

const PRECACHE_URLS = [
	'/',
	'/static/styles.css',
	'/static/app.js',
	'/static/manifest.json'
];

self.addEventListener('install', (event) => {
	event.waitUntil(
		caches.open(CACHE_NAME).then((cache) => cache.addAll(PRECACHE_URLS))
	);
	self.skipWaiting();
});

self.addEventListener('activate', (event) => {
	event.waitUntil(
		caches.keys().then((keys) =>
			Promise.all(keys.map((key) => {
				if (![CACHE_NAME, DYNAMIC_CACHE].includes(key)) {
					return caches.delete(key);
				}
			}))
		)
	);
	self.clients.claim();
});

async function cacheFirst(request) {
	const cache = await caches.open(CACHE_NAME);
	const cached = await cache.match(request);
	if (cached) return cached;
	const res = await fetch(request);
	cache.put(request, res.clone());
	return res;
}

async function networkFirst(request) {
	const dynCache = await caches.open(DYNAMIC_CACHE);
	try {
		const res = await fetch(request);
		dynCache.put(request, res.clone());
		return res;
	} catch (err) {
		const cached = await dynCache.match(request) || await caches.match(request);
		if (cached) return cached;
		throw err;
	}
}

self.addEventListener('fetch', (event) => {
	const { request } = event;
	if (request.method !== 'GET') return;
	const url = new URL(request.url);

	// Static assets
	if (PRECACHE_URLS.includes(url.pathname) || url.pathname.startsWith('/static/')) {
		event.respondWith(cacheFirst(request));
		return;
	}

	// Event pages and APIs (cache previously viewed)
	if (url.pathname.startsWith('/events') || url.pathname.startsWith('/api/events')) {
		event.respondWith(networkFirst(request));
		return;
	}
});
