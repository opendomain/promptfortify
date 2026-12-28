// Keeps one copy of the compressor page, so that it opens without a connection.
// Only the page itself is saved. Prompts and links never are, and this file contacts no other site.
const CACHE = 'promptfortify-compressor', PAGE = self.registration.scope, WAIT = 4000;

self.addEventListener('install', event => {
  self.skipWaiting();
  event.waitUntil(caches.open(CACHE).then(cache => cache.add(PAGE)));
});
self.addEventListener('activate', event => event.waitUntil(self.clients.claim()));

// The newest page always wins. The saved copy is used without a connection, when the server fails,
// or when it has not answered after a few seconds.
self.addEventListener('fetch', event => {
  const url = new URL(event.request.url), address = url.origin + url.pathname;
  if (event.request.mode !== 'navigate' || ![PAGE, PAGE + 'index.html'].includes(address)) return;
  const online = fetch(event.request), saved = caches.match(PAGE, {cacheName: CACHE, ignoreVary: true});
  event.waitUntil(online.then(async response => {
    if (!response.ok || response.redirected || address !== PAGE || url.search) return;
    const copy = response.clone(), old = await saved, version = response.headers.get('last-modified');
    if (old && version && version === old.headers.get('last-modified')) return copy.body?.cancel();  // unchanged
    await (await caches.open(CACHE)).put(PAGE, copy);
  }).catch(() => {}));
  const late = new Promise(done => setTimeout(done, WAIT)).then(() => saved).then(copy => copy || online);
  event.respondWith(Promise.race([online, late]).then(
    async response => response.status >= 500 && await saved || response,
    async () => await saved || Response.error()));
});
