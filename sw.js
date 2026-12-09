/* 현장기록 자동화 서비스 워커
   - 앱 셸만 미리 캐시하고, 화면(HTML)은 네트워크 우선 → 새 배포가 바로 반영된다.
   - 새 버전은 자동으로 새로고침하지 않는다. 앱이 "업데이트" 배너를 띄우고,
     구매자가 누를 때만 skipWaiting 한다. (입력 중 새로고침 금지)
   - 캐시 이름에 버전을 넣는다. 배포할 때 VERSION과 CACHE_VER을 함께 올린다. */
var VERSION = '2.1.1';
var CACHE_VER = 'siteLog-2.1.1';
var ASSETS = [
  './',
  './index.html',
  './manifest.webmanifest',
  './icons/icon-192.png',
  './icons/icon-512.png',
  './icons/icon-maskable-512.png',
  './icons/apple-touch-icon.png'
];

self.addEventListener('install', function (e) {
  e.waitUntil(
    caches.open(CACHE_VER).then(function (c) {
      return c.addAll(ASSETS);
    }).then(function () {
      /* 자동 skipWaiting 하지 않는다 — 앱의 업데이트 버튼에서만 */
    })
  );
});

self.addEventListener('activate', function (e) {
  e.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(keys.filter(function (k) { return k !== CACHE_VER; })
        .map(function (k) { return caches.delete(k); }));
    }).then(function () {
      return self.clients.claim();
    })
  );
});

self.addEventListener('message', function (e) {
  if (e.data && e.data.type === 'SKIP_WAITING') self.skipWaiting();
});

self.addEventListener('fetch', function (e) {
  var req = e.request;
  if (req.method !== 'GET') return;                       // 구글 시트 POST는 그대로 통과
  var url;
  try { url = new URL(req.url); } catch (err) { return; }
  if (url.origin !== self.location.origin) return;        // 외부(Apps Script 등)는 건드리지 않음

  if (req.mode === 'navigate') {
    /* 신호가 약해 응답이 늦으면 3초 뒤 캐시로 열어 준다 (I7) */
    e.respondWith(new Promise(function (resolve) {
      var settled = false;
      function fromCache() {
        caches.match('./index.html').then(function (hit) { resolve(hit || caches.match('./')); });
      }
      var timer = setTimeout(function () {
        if (settled) return;
        settled = true;
        fromCache();
      }, 3000);
      fetch(req).then(function (res) {
        if (settled) return;
        settled = true;
        clearTimeout(timer);
        var copy = res.clone();
        caches.open(CACHE_VER).then(function (c) { c.put('./index.html', copy); });
        resolve(res);
      }).catch(function () {
        if (settled) return;
        settled = true;
        clearTimeout(timer);
        fromCache();
      });
    }));
    return;
  }

  e.respondWith(
    caches.match(req).then(function (hit) {
      if (hit) return hit;
      return fetch(req).then(function (res) {
        if (res && res.status === 200 && res.type === 'basic') {
          var copy = res.clone();
          caches.open(CACHE_VER).then(function (c) { c.put(req, copy); });
        }
        return res;
      });
    })
  );
});
