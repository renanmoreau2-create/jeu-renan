/* Dernier Bastion : jouer sans réseau.
   Réseau d'abord (une mise à jour publiée est donc prise dès l'ouverture), cache en secours.
   Si le réseau ne répond pas en 4 secondes, la version gardée s'ouvre et la nouvelle se range pour la prochaine fois. */
const CACHE = 'dernier-bastion-1';
const BASE = ['./', 'index.html', 'manifest.webmanifest', 'icones/icone-192.png', 'icones/icone-512.png', 'icones/apple-180.png', 'icones/favicon-64.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => Promise.allSettled(BASE.map(u => c.add(new Request(u, { cache: 'reload' }))))).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(L => Promise.all(L.filter(k => k.startsWith('dernier-bastion-') && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== 'GET' || u.origin !== self.location.origin) return;
  e.respondWith((async () => {
    const cache = await caches.open(CACHE);
    const net = fetch(r.mode === 'navigate' ? new Request(r.url, { cache: 'no-cache', credentials: 'same-origin' }) : r).then(q => { if (q.status === 200 && q.type === 'basic') cache.put(r, q.clone()).catch(() => {}); return q; });
    net.catch(() => {});
    const garde = async () => (await cache.match(r, { ignoreSearch: true })) || (r.mode === 'navigate' && u.pathname.replace(/index\.html$/, '') === new URL(self.registration.scope).pathname ? cache.match('index.html') : undefined);
    let t; const attente = new Promise(ok => { t = setTimeout(ok, 4000, null); });
    try {
      const q = await Promise.race([net, attente]);
      if (q) return q;
      return (await garde()) || net;
    } catch (err) {
      const g = await garde(); if (g) return g; throw err;
    } finally { clearTimeout(t); }
  })());
});
