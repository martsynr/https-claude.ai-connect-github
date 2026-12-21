// Офлайн-кеш і пуш-сповіщення
const CACHE = "agro-v141";
const FILES = ["./", "index.html", "manifest.webmanifest", "favicon.png", "apple-touch-icon.png", "icon-192.png", "icon-512.png", "icon-maskable-512.png", "privacy.html", "terms.html", "install-ios.html",
  "vendor/fonts/montserrat-cyrillic.woff2","vendor/fonts/montserrat-latin.woff2","vendor/firebase-app-compat.js", "vendor/firebase-auth-compat.js", "vendor/firebase-firestore-compat.js", "vendor/firebase-messaging-compat.js"];

// Натискання на сповіщення: відкрити застосунок (або розділ із посилання), а не корінь github.io.
// Обробник стоїть до Firebase, щоб спрацювати першим.
self.addEventListener("notificationclick", e => {
  const m = e.notification.data && e.notification.data.FCM_MSG;
  if (!m || e.action) return;
  e.stopImmediatePropagation(); e.notification.close();
  const scope = self.registration.scope;
  let link = (m.fcmOptions && m.fcmOptions.link) || (m.notification && m.notification.click_action) || (m.data && m.data.link) || "";
  if (/^#/.test(link)) link = scope + link;
  else if (/^(catalog|fields|demo|log)$/.test(link)) link = scope + "#" + link;
  if (!link || !link.startsWith("http") || new URL(link).origin === self.location.origin && !link.startsWith(scope)) link = scope;
  e.waitUntil(clients.matchAll({ type: "window", includeUncontrolled: true }).then(ws => {
    const w = ws.find(x => x.url.startsWith(scope));
    if (w) return w.focus().then(w2 => (w2 || w).navigate ? (w2 || w).navigate(link) : null).catch(() => clients.openWindow(link));
    return clients.openWindow(link);
  }));
});

// Кожне пуш-сповіщення зберігаємо в IndexedDB — застосунок показує їх у Профілі → «Сповіщення».
const IDB = () => new Promise((ok, no) => { const r = indexedDB.open("agro-inbox", 1); r.onupgradeneeded = () => r.result.createObjectStore("m", { keyPath: "id" }); r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error); });
self.addEventListener("push", e => {
  let p; try { p = e.data && e.data.json(); } catch (x) { return; }
  if (!p) return;
  const n = p.notification || {}, d = p.data || {}, title = n.title || d.title;
  if (!title) return;
  if (d.kind === "mgr" || d.kind === "chat") return; // заявки менеджеру; відповіді в чаті застосунок додає сам // сповіщення менеджеру про заявку — не в «Сповіщення» клієнта
  const m = { id: "p_" + (p.fcmMessageId || p.messageId || Date.now()), t: Date.now(), kind: "push", read: false, title: String(title).slice(0, 200),
    body: String(n.body || d.body || "").slice(0, 1000), link: String((p.fcmOptions && p.fcmOptions.link) || n.click_action || d.link || "").slice(0, 500) };
  e.waitUntil(IDB().then(db => new Promise(ok => { const tx = db.transaction("m", "readwrite"); tx.objectStore("m").put(m); tx.oncomplete = ok; tx.onerror = ok; }))
    .then(() => self.clients.matchAll({ type: "window", includeUncontrolled: true })).then(ws => ws.forEach(w => w.postMessage({ inbox: 1 }))).catch(() => {}));
});

importScripts("vendor/firebase-app-compat.js", "vendor/firebase-messaging-compat.js");
firebase.initializeApp({apiKey:"AIzaSyAZ5jJwvA40SX68q9ZytcBTJAHpB8EZ4RI",authDomain:"mais-2a69b.firebaseapp.com",projectId:"mais-2a69b",storageBucket:"mais-2a69b.firebasestorage.app",messagingSenderId:"906195211407",appId:"1:906195211407:web:a1aaddf120722e24eb4cfa"});
firebase.messaging();

self.addEventListener("install", e => e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting())));
self.addEventListener("activate", e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener("fetch", e => {
  // кешуємо лише файли самого застосунку; запити до Google, Firebase і погоди йдуть напряму
  if (e.request.method !== "GET" || new URL(e.request.url).origin !== location.origin) return;
  // no-cache: завжди перевіряти свіжу версію на сервері, щоб оновлення приходили одразу
  e.respondWith(fetch(e.request, { cache: "no-cache" }).then(r => { const c = r.clone(); caches.open(CACHE).then(x => x.put(e.request, c)); return r; }).catch(() => caches.match(e.request, { ignoreSearch: true })));
});
