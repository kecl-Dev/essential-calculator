// Offline support: serve the app from cache, update it in the background.
// Bump VERSION when releasing: the browser then installs this new worker,
// which downloads fresh copies of every file and replaces the old cache.
const VERSION = 'ec-1.0.6';
const SHELL = [
  './', 'index.html', 'css/styles.css', 'js/app.js', 'js/exact.js', 'js/units.js', 'js/currency.js', 'js/clock.js',
  'manifest.webmanifest', 'icons/icon.svg', 'icons/icon-192.png', 'icons/icon-512.png', 'icons/apple-touch-icon.png',
];

// cache: 'reload' skips the browser's own HTTP cache. GitHub Pages lets
// browsers keep files for 10 minutes, which otherwise fills a new version's
// cache with the previous version's files.
self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(VERSION)
    .then((c) => c.addAll(SHELL.map((u) => new Request(u, { cache: 'reload' }))))
    .then(() => self.skipWaiting()));
});

self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys()
    .then((keys) => Promise.all(keys.filter((k) => k !== VERSION).map((k) => caches.delete(k))))
    .then(() => self.clients.claim()));
});

// App files: answer from cache at once, and refresh the cached copy in the
// background (a cheap "has it changed?" check with the server).
// Exchange-rate APIs are not cached here (the app keeps its own dated copy).
self.addEventListener('fetch', (e) => {
  const url = new URL(e.request.url);
  if (e.request.method !== 'GET' || url.origin !== location.origin) return;
  e.respondWith(caches.open(VERSION).then(async (cache) => {
    const hit = await cache.match(e.request, { ignoreSearch: true });
    const net = fetch(url.href, { cache: 'no-cache', credentials: 'same-origin' }).then((res) => {
      if (res.ok) cache.put(e.request, res.clone());
      return res;
    }).catch(() => hit);
    if (hit) e.waitUntil(net.catch(() => {}));
    return hit || net;
  }));
});
