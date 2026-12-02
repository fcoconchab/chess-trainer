const CACHE = 'ajedrez-v2.5.4';
const ENGINE_CACHE = 'ajedrez-motor-17.1-lite'; // el motor (7 MB) se guarda aparte y no se borra al actualizar la app
const FILES = ['./', './index.html', './manifest.webmanifest', './icon-192.png', './icon-512.png', './apple-touch-icon.png'];
// v2.5.4: la app abre al instante desde la copia guardada y se actualiza en segundo plano (stale-while-revalidate).
// Antes era "primero la red" sin límite de tiempo: con señal mala la app se quedaba en blanco esperando.
self.addEventListener('install', e => {
  // cache:'reload' salta la caché HTTP de GitHub Pages (10 min) para guardar justo la versión recién publicada
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES.map(f => new Request(f, { cache: 'reload' })))).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE && k !== ENGINE_CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return; // Lichess y otros: siempre red
  if (url.pathname.includes('/sf/')) {
    // motor: primero la copia guardada, si no hay, red y se guarda
    e.respondWith(caches.open(ENGINE_CACHE).then(cache => cache.match(req).then(hit => hit || fetch(req).then(r => { if (r.ok) cache.put(req, r.clone()); return r; }))));
    return;
  }
  const key = url.origin + url.pathname;
  // copia nueva en segundo plano: se guarda solo si llegó completa y sin redirecciones
  const fresh = fetch(new Request(key, { cache: 'no-cache', credentials: 'same-origin' })).then(r => {
    if (!r.ok || r.redirected) return r;
    const c = r.clone(); return caches.open(CACHE).then(cache => cache.put(key, c)).then(() => r, () => r);
  });
  e.waitUntil(fresh.then(() => {}, () => {}));
  e.respondWith(caches.match(req, { ignoreSearch: true }).then(hit => hit || fresh.then(r => r.redirected && req.mode === 'navigate' ? fetch(req) : r).catch(() => caches.match('./index.html'))));
});
