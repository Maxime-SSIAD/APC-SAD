/* Réseau d'abord (les nouveautés arrivent tout de suite), copie gardée pour le hors connexion. */
const CACHE = "smartpocket-1";
const BASE = ["./", "index.html", "manifest.webmanifest", "icone-192.png"];
self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(BASE)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", (e) => e.waitUntil(self.clients.claim()));
self.addEventListener("fetch", (e) => {
  const url = new URL(e.request.url);
  const liste = url.hostname === "raw.githubusercontent.com";
  if (e.request.method !== "GET" || (url.origin !== location.origin && !liste)) return;
  const cle = url.origin + url.pathname;   /* sans le « ?t=… » anti-cache */
  e.respondWith(
    fetch(e.request, { cache: "no-cache" }).then((r) => {
      if (r.ok) { const copie = r.clone(); e.waitUntil(caches.open(CACHE).then((c) => c.put(cle, copie))); }
      return r;
    }).catch(() => caches.match(cle).then((r) => r || Response.error()))
  );
});
