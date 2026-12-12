// Hulpbestand voor de app-versie van het dashboard.
// - De pagina en de grafiekbibliotheken: eerst internet, anders de laatst bewaarde versie.
// - Gegevens van intervals.icu: eerst internet, anders het laatst bekende antwoord (zo zie je zonder bereik je laatste stand).
// Alles blijft op dit apparaat. Je key wordt niet bewaard.
const CACHE = 'training-v3';

self.addEventListener('install', (e) => { self.skipWaiting(); });
self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  const isApi = url.pathname.startsWith('/api/');
  const isOwn = url.origin === self.location.origin;
  const isLib = /cdn\.jsdelivr\.net|cdnjs\.cloudflare\.com|fonts\.(googleapis|gstatic)\.com/.test(url.hostname);
  if (!isApi && !isOwn && !isLib) return;
  // Grote activiteitdetails (streams) niet bewaren.
  if (/\/streams/.test(url.pathname)) return;
  e.respondWith((async () => {
    try {
      const res = await fetch(req);
      if (res.ok && (res.type === 'basic' || res.type === 'cors')) {
        const copy = res.clone();
        caches.open(CACHE).then((c) => c.put(req.url, copy)).catch(() => {});
      }
      return res;
    } catch (err) {
      const hit = await caches.match(req.url);
      if (hit) return hit;
      throw err;
    }
  })());
});
