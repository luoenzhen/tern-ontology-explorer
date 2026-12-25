// Lets the page work offline once it has been opened. The page itself comes from the network whenever that answers
// within a few seconds, so an update shows on the next visit. Fonts and icons come from the saved copy first.
// Change the name below only when the list of files changes.
const CACHE = 'tern-explorer-1';
const FILES = ['./', 'manifest.webmanifest', 'icons/icon.svg', 'icons/icon-192.png', 'icons/icon-512.png',
  'icons/maskable-512.png', 'icons/apple-touch-icon.png', 'fonts/overpass-400.woff2', 'fonts/overpass-600.woff2',
  'fonts/overpass-800.woff2', 'fonts/overpass-mono-400.woff2', 'fonts/overpass-mono-600.woff2'];
const urls = FILES.map(f => new URL(f, self.registration.scope).href), page = urls[0];

self.addEventListener('install', e => e.waitUntil((async () => {
  const cache = await caches.open(CACHE);
  await cache.addAll(urls.map(u => new Request(u, { cache: 'reload' })));
  await self.skipWaiting();
})()));

self.addEventListener('activate', e => e.waitUntil((async () => {
  for (const name of await caches.keys()) if (name.startsWith('tern-explorer-') && name !== CACHE) await caches.delete(name);
  await self.clients.claim();
})()));

self.addEventListener('fetch', e => {
  const url = e.request.url.split(/[?#]/)[0], key = url === page + 'index.html' ? page : url;
  if (e.request.method !== 'GET' || !urls.includes(key)) return;   // anything else goes to the network as usual
  const fresh = (async () => {
    // GitHub Pages lets browsers reuse a page for 10 minutes. "no-cache" asks each time whether it has changed.
    const answer = await (key === page ? fetch(page, { cache: 'no-cache' }) : fetch(e.request));
    if (answer.ok) await (await caches.open(CACHE)).put(key, answer.clone());
    return answer;
  })();
  e.waitUntil(fresh.catch(() => {}));
  e.respondWith((async () => {
    const saved = await (await caches.open(CACHE)).match(key);
    if (!saved) return fresh;
    if (key !== page) return saved;
    const slow = new Promise(done => setTimeout(done, 4000, saved));
    return Promise.race([fresh.then(a => a.ok ? a : saved, () => saved), slow]);
  })());
});
