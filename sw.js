const VERSION = '2.10.0'; // igual a APP_VERSION de index.html
const CACHE = 'ajedrez-v' + VERSION;
const ENGINE_CACHE = 'ajedrez-motor-17.1-lite'; // el motor (7 MB) se guarda aparte y no se borra al actualizar la app
const SHELL = ['./', './index.html', './manifest.webmanifest', './icon-192.png', './icon-512.png', './apple-touch-icon.png', './fonts/zilla-slab-700.woff2'];
const dataUrl = f => './data/' + f + '?v=' + VERSION;
// v2.5.5: cada versión se guarda completa y junta (index.html + todos sus datos) al instalarse, y la app se sirve
// siempre desde esa copia. Así nunca se mezcla un index.html nuevo con datos de otra versión. Una versión nueva entra
// cuando cambia este archivo: se instala en segundo plano y la página muestra "Hay una versión nueva".
self.addEventListener('install', e => {
  e.waitUntil((async () => {
    const cache = await caches.open(CACHE);
    // cache:'reload' salta la caché HTTP de GitHub Pages (10 min) para guardar justo la versión recién publicada
    const get = async url => { const r = await fetch(new Request(url, { cache: 'reload' })); if (!r.ok || r.redirected) throw new Error(url + ' ' + r.status); return r; };
    const idxRes = await get(dataUrl('indice.json'));
    const idx = await idxRes.clone().json();
    const files = [];
    idx.forEach(x => { (x.archivos || [x.archivo]).forEach(f => files.push(dataUrl(f))); });
    const all = await Promise.all(SHELL.concat(files).map(u => get(u).then(r => [u, r])));
    // se guarda solo si llegó todo: una instalación a medias no reemplaza a la versión anterior
    await cache.put(dataUrl('indice.json'), idxRes);
    await Promise.all(all.map(([u, r]) => cache.put(u, r)));
    await self.skipWaiting();
  })());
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
  // app y datos de esta versión: desde la copia guardada (los datos por su URL exacta, con ?v=)
  e.respondWith((async () => {
    const cache = await caches.open(CACHE);
    const hit = await cache.match(req, { ignoreSearch: req.mode === 'navigate', ignoreVary: true });
    if (hit) return hit;
    try {
      return await fetch(req);
    } catch (err) {
      const shell = req.mode === 'navigate' && await cache.match('./index.html');
      if (shell) return shell;
      throw err;
    }
  })());
});
