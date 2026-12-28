/* Bilgin Depo 1.1 — servis çalışanı: yalnız bildirimler (sayfa önbelleği YOK; sayfalar her zaman sunucudan gelir).
   Titreşim yok: «sessiz» bildirim varsayılan (Ayarlar → Bildirimler'den değişir). */
'use strict';
self.addEventListener('install', function () { self.skipWaiting(); });
self.addEventListener('activate', function (e) { e.waitUntil(self.clients.claim()); });

self.addEventListener('push', function (e) {
  var v = {};
  try { v = e.data ? e.data.json() : {}; } catch (x) { v = { metin: e.data ? e.data.text() : '' }; }
  var se = {
    body: v.metin || '', tag: v.etiket || 'depo', renotify: true, icon: '/statik/ikon-192.png', badge: '/statik/ikon-192.png',
    silent: v.sessiz !== false, requireInteraction: !!v.id, data: { adres: v.adres || '/', id: v.id || null }
  };
  if (!se.silent) se.vibrate = [];
  if (v.id) se.actions = [{ action: 'ertele', title: '10 dk ertele' }, { action: 'tamam', title: 'Tamam' }];
  e.waitUntil(self.registration.showNotification(v.baslik || 'Bilgin Depo', se));
});

function yaz(id, govde) {
  return fetch('/api/hatirlatma/' + id, { method: 'POST', credentials: 'same-origin', headers: { 'X-Depo': '1', 'Content-Type': 'application/json' }, body: JSON.stringify(govde) })
    .catch(function () {});
}

self.addEventListener('notificationclick', function (e) {
  var d = e.notification.data || {};
  e.notification.close();
  if (e.action === 'ertele' && d.id) return e.waitUntil(yaz(d.id, { islem: 'ertele', dakika: 10 }));
  if (e.action === 'tamam' && d.id) return e.waitUntil(yaz(d.id, { durum: 'tamam' }));
  e.waitUntil(self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(function (l) {
    for (var i = 0; i < l.length; i++) { if ('focus' in l[i]) { l[i].navigate(d.adres || '/').catch(function () {}); return l[i].focus(); } }
    return self.clients.openWindow(d.adres || '/');
  }));
});
