const V = "agreg-ecrit-6";
const FILES = ["./", "index.html", "data/chapitres.json", "data/annales.json", "manifest.webmanifest", "icon-192.png", "icon-512.png", "katex/katex.min.css", "katex/katex.min.js", "katex/auto-render.min.js"];
self.addEventListener("install", e => e.waitUntil(caches.open(V).then(c => c.addAll(FILES.map(f => new Request(f, {cache:"reload"})))).then(() => self.skipWaiting())));
self.addEventListener("activate", e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== V).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener("fetch", e => {
  if (e.request.method !== "GET") return;
  const net = fetch(e.request).then(r => { if (r.ok) { const cp = r.clone(); caches.open(V).then(c => c.put(e.request, cp)); } return r; });
  e.respondWith(caches.match(e.request).then(hit => { if (hit) { e.waitUntil(net.catch(() => {})); return hit; } return net; }));
});
