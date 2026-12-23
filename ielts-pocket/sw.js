const version = 'ielts-pocket-0544c574ae2e';
const base = self.registration.scope;
self.addEventListener('install', e => e.waitUntil(
  caches.open(version).then(c => c.addAll(['./','index.html','app.js','style.css','library.js','app.webmanifest','180.png','192.png','512.png']))
));
self.addEventListener('activate', e => e.waitUntil(
  caches.keys().then(keys => Promise.all(keys.filter(k => k.startsWith('ielts-pocket-') && k !== version).map(k => caches.delete(k))))
    .then(() => self.clients.claim())
));
self.addEventListener('fetch', e => {
  if (e.request.method === 'GET' && e.request.url.startsWith(base)) {
    e.respondWith(caches.open(version).then(async c => (await c.match(e.request, {ignoreSearch:true})) || fetch(e.request)));
  }
});
