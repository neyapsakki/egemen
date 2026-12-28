/* Bilgin Kaydet — Depo'nun «Bağla» sayfasından anahtarı alır (yalnız blog. / ev-blog.bilgin.biz.tr/eklenti-bagla sayfasında çalışır). */
'use strict';
window.addEventListener('message', function (e) {
  if (e.source !== window || !e.data || e.data.tip !== 'bk-anahtar') return;
  if (e.origin !== location.origin) return;
  browser.runtime.sendMessage({ tip: 'baglandi', anahtar: e.data.anahtar, kullanici: e.data.kullanici }).then(function (j) {
    if (j && j.ok) window.postMessage({ tip: 'bk-alindi' }, location.origin);
  });
});
