const VERSION = "clon-shell-2027-01-02-release-header";
const SHELL = [
  "/",
  "/index.html",
  "/offline.html",
  "/css/home.css",
  "/css/release.css",
  "/css/offline.css",
  "/js/protect.js",
  "/js/home.js",
  "/js/release.js",
  "/js/offline.js",
  "/images/logo-512.png",
  "/images/apple-touch-icon.png",
  "/media/hero-poster.webp",
  "/media/hero-poster.jpg",
  "/fonts/italiana.woff2",
  "/fonts/outfit.woff2",
  "/fonts/playfair-display.woff2",
  "/fonts/playfair-display-italic.woff2",
  "/favicon.ico",
  "/favicon.svg",
  "/favicon-48.png",
  "/favicon-96.png",
  "/favicon-192.png",
  "/site.webmanifest"
];

self.addEventListener("install", function (event) {
  event.waitUntil(
    caches.open(VERSION).then(function (cache) {
      return cache.addAll(SHELL);
    }).then(function () {
      return self.skipWaiting();
    })
  );
});

self.addEventListener("activate", function (event) {
  event.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(keys.filter(function (key) {
        return key !== VERSION;
      }).map(function (key) {
        return caches.delete(key);
      }));
    }).then(function () {
      return self.clients.claim();
    })
  );
});

function isHTML(request) {
  return request.mode === "navigate" || (request.headers.get("accept") || "").indexOf("text/html") !== -1;
}

function isImage(request, url) {
  return request.destination === "image" || /\.(?:png|jpe?g|webp|avif|gif|svg|ico)$/i.test(url.pathname);
}

self.addEventListener("fetch", function (event) {
  var request = event.request;
  if (request.method !== "GET") return;
  var url = new URL(request.url);
  if (url.origin !== self.location.origin) return;
  if (/\/media\/[^/]+\.(?:mp4|webm)$/i.test(url.pathname)) return;

  if (isHTML(request)) {
    event.respondWith(
      fetch(request).then(function (response) {
        var copy = response.clone();
        caches.open(VERSION).then(function (cache) { cache.put(request, copy); });
        return response;
      }).catch(function () {
        return caches.match(request).then(function (cached) {
          return cached || caches.match("/offline.html");
        });
      })
    );
    return;
  }

  if (isImage(request, url)) {
    event.respondWith(
      caches.open(VERSION).then(function (cache) {
        return cache.match(request).then(function (cached) {
          var fetched = fetch(request).then(function (response) {
            if (response && response.ok) cache.put(request, response.clone());
            return response;
          }).catch(function () {
            return cached;
          });
          return cached || fetched;
        });
      })
    );
    return;
  }

  event.respondWith(
    caches.match(request).then(function (cached) {
      var fetched = fetch(request).then(function (response) {
        if (response && response.ok) {
          var copy = response.clone();
          caches.open(VERSION).then(function (cache) { cache.put(request, copy); });
        }
        return response;
      }).catch(function () {
        return cached;
      });
      return cached || fetched;
    })
  );
});
