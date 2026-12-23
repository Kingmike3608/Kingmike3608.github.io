/* Newest page when online, saved copy when offline. Entries are never touched here. */
const CACHE = 'algorithm-7a2bffbf2f', FILES = ["./", "fonts/jakarta.woff2", "fonts/playfair-italic.woff2", "fonts/playfair.woff2", "icons/bowls-180.png", "icons/bowls-192.png", "icons/bowls-512.png", "icons/bowls-mask.png", "icons/bowls-tab.png", "manifest.webmanifest"];
self.addEventListener('install', e => e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES.map(f => new Request(f, {cache:'reload'})))).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('algorithm-') && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET' || new URL(r.url).origin !== location.origin) return;
  if (r.mode === 'navigate') {
    e.respondWith(fetch(r).then(res => { if (res.ok) { const copy = res.clone(); e.waitUntil(caches.open(CACHE).then(c => c.put('./', copy))); } return res; })
      .catch(() => caches.open(CACHE).then(c => c.match('./')).then(hit => hit || Response.error())));
  } else e.respondWith(caches.open(CACHE).then(c => c.match(r)).then(hit => hit || fetch(r)));
});
