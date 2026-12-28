/* Bilgin Kaydet 1.0 — arka plan: Depo ile konuşur, resimleri indirir, bağlantı yokken kayıtları telefonda bekletir. */
'use strict';
var ADRES_INTERNET = 'https://blog.bilgin.biz.tr';
var ADRES_YEREL = 'https://ev-blog.bilgin.biz.tr:5801';
var RESIM_SINIR = 10 * 1024 * 1024;
var yerelSon = { zaman: 0, var_: false };

function depola(o) { return browser.storage.local.set(o); }
function oku(k) { return browser.storage.local.get(k); }

function zamanAsimi(ms, p) {
  return new Promise(function (ok, red) {
    var z = setTimeout(function () { red(new Error('zaman')); }, ms);
    p.then(function (v) { clearTimeout(z); ok(v); }, function (e) { clearTimeout(z); red(e); });
  });
}

/* Ev / dükkân Wi-Fi'sindeyken doğrudan laptopa (hızlı yol); değilse internet adresine. Sonuç 60 sn saklanır. */
function adresBul() {
  if (Date.now() - yerelSon.zaman < 60000) return Promise.resolve(yerelSon.var_ ? ADRES_YEREL : ADRES_INTERNET);
  return zamanAsimi(1500, fetch(ADRES_YEREL + '/saglik', { credentials: 'omit', cache: 'no-store' }))
    .then(function (r) { return r.ok; }, function () { return false; })
    .then(function (v) { yerelSon = { zaman: Date.now(), var_: v }; return v ? ADRES_YEREL : ADRES_INTERNET; });
}

/* Ağ hatası → {ag: true}; Depo «hayır» dedi → {hata: '...'} */
function api(yol, yontem, govde) {
  return oku(['anahtar']).then(function (a) {
    if (!a.anahtar) return { hata: 'Depo\'ya bağlı değil. Önce «Bağla»ya dokunun.', bagsiz: true };
    return adresBul().then(function (adres) {
      var s = { method: yontem || 'GET', credentials: 'omit', cache: 'no-store', headers: { 'X-Depo': '1', 'X-Depo-Anahtar': a.anahtar } };
      if (govde !== undefined) { s.headers['Content-Type'] = 'application/json'; s.body = JSON.stringify(govde); }
      return zamanAsimi(govde && govde.parcalar ? 120000 : 20000, fetch(adres + yol, s)).then(function (r) {
        return r.json().catch(function () { return { ok: false, hata: 'Depo beklenmeyen bir cevap verdi (' + r.status + ').' }; }).then(function (j) {
          if (r.status === 401) return { hata: 'Bağlantı kaldırılmış ya da geçersiz. Ayarlar\'dan yeniden «Bağla»ya dokunun.', bagsiz: true };
          if (r.status >= 500 && r.status !== 503) return { ag: true, hata: j.hata || 'Depo şu an cevap vermiyor.' };
          if (r.status === 503) return { ag: true, hata: j.hata || 'Depo şu an hazır değil.' };
          if (!j.ok) return { hata: j.hata || 'Kaydedilemedi.' };
          return j;
        });
      }, function () { yerelSon.zaman = 0; return { ag: true, hata: 'Bağlantı yok.' }; });
    });
  });
}

function base64(blob) {
  return new Promise(function (ok, red) {
    var f = new FileReader();
    f.onload = function () { ok(String(f.result).split(',')[1] || ''); };
    f.onerror = function () { red(f.error); };
    f.readAsDataURL(blob);
  });
}

var TURLER = { 'image/jpeg': 1, 'image/png': 1, 'image/gif': 1, 'image/webp': 1, 'image/avif': 1, 'image/bmp': 1 };
function resimGetir(src) {
  return zamanAsimi(30000, fetch(src, { credentials: 'include' })).then(function (r) {
    if (!r.ok) throw new Error('resim ' + r.status);
    return r.blob();
  }).then(function (b) {
    var tur = (b.type || '').split(';')[0].toLowerCase();
    if (!TURLER[tur]) throw new Error('tur');
    if (b.size > RESIM_SINIR) throw new Error('buyuk');
    return base64(b).then(function (v) { return { mime: tur, veri: v }; });
  });
}
function resimAdi(src, i) {
  var a = '';
  try { a = decodeURIComponent(new URL(src).pathname.split('/').pop() || ''); } catch (e) {}
  return (a.replace(/[^\wçğıöşüÇĞİÖŞÜ.-]+/g, '-').slice(0, 50) || ('resim-' + (i + 1)));
}

/* Sayfadan gelen parçalar → Depo'ya gidecek gövde (resimler indirilip içine konur) */
function govdeHazirla(m) {
  var i = 0;
  return Promise.all((m.parcalar || []).map(function (p) {
    if (p.resim) return Promise.resolve({ resim: p.resim, aciklama: p.aciklama || '' });      /* sayfanın kendi okuduğu (blob:) resim */
    if (!p.resim_src) return Promise.resolve({ bicim: p.bicim, metin: p.metin });
    var n = i++;
    return resimGetir(p.resim_src).then(function (r) {
      return { resim: { mime: r.mime, veri: r.veri, ad: resimAdi(p.resim_src, n) }, aciklama: p.aciklama || '' };
    }, function () {
      return { bicim: 'p', metin: '[Resim alınamadı: ' + p.resim_src + ']' };
    });
  })).then(function (l) { return { not_id: m.not_id, parcalar: l, kaynak: m.kaynak }; });
}

function kuyrukOku() { return oku(['kuyruk', 'sorunlu']).then(function (a) { return { kuyruk: a.kuyruk || [], sorunlu: a.sorunlu || [] }; }); }

var gonderiyor = false;
function kuyrukGonder() {
  if (gonderiyor) return Promise.resolve();
  gonderiyor = true;
  function adim() {
    return kuyrukOku().then(function (k) {
      if (!k.kuyruk.length) return;
      var o = k.kuyruk[0];
      return api('/api/eklenti/kaydet', 'POST', o.govde).then(function (j) {
        if (j.ag || j.bagsiz) return;                          // hâlâ bağlantı yok: sonra yine denenir
        return kuyrukOku().then(function (k2) {
          var kalan = k2.kuyruk.filter(function (x) { return x.id !== o.id; }), sorunlu = k2.sorunlu;
          if (!j.ok) sorunlu = sorunlu.concat([{ id: o.id, not_baslik: o.not_baslik, sayfa: (o.govde.kaynak || {}).baslik || '', hata: j.hata, zaman: o.zaman, govde: o.govde }]);
          return depola({ kuyruk: kalan, sorunlu: sorunlu });
        }).then(adim);
      });
    });
  }
  return adim().then(function () { gonderiyor = false; }, function () { gonderiyor = false; });
}

function kaydet(m) {
  return govdeHazirla(m).then(function (govde) {
    return api('/api/eklenti/kaydet', 'POST', govde).then(function (j) {
      if (j.ag) {
        return kuyrukOku().then(function (k) {
          k.kuyruk.push({ id: Date.now() + '-' + Math.random().toString(36).slice(2, 7), not_baslik: m.not_baslik, govde: govde, zaman: new Date().toISOString() });
          return depola({ kuyruk: k.kuyruk }).then(function () { return { ok: true, bekliyor: true, bekleyen: k.kuyruk.length }; });
        });
      }
      if (j.ok) kuyrukGonder();
      return j;
    });
  });
}

function durum() {
  return oku(['anahtar', 'kullanici', 'secili_not', 'dugme_gizli', 'kuyruk', 'sorunlu']).then(function (a) {
    return { bagli: !!a.anahtar, kullanici: a.kullanici || '', secili_not: a.secili_not || null, dugme_gizli: !!a.dugme_gizli,
             bekleyen: (a.kuyruk || []).length, sorunlu: (a.sorunlu || []).map(function (x) { return { id: x.id, not_baslik: x.not_baslik, sayfa: x.sayfa, hata: x.hata, zaman: x.zaman }; }) };
  });
}

browser.runtime.onMessage.addListener(function (m, gonderen) {
  switch (m && m.tip) {
    case 'durum': return durum();
    case 'notlar': return api('/api/eklenti/notlar');
    case 'yeni_not': return api('/api/eklenti/notlar', 'POST', { baslik: m.baslik || '' });
    case 'not_sec': return depola({ secili_not: { id: m.id, baslik: m.baslik } }).then(function () { return { ok: true }; });
    case 'kaydet': return kaydet(m);
    case 'dugme': return depola({ dugme_gizli: !!m.gizli }).then(function () { return { ok: true }; });
    case 'simdi_gonder': return kuyrukGonder().then(durum);
    case 'sorunlu_sil': return kuyrukOku().then(function (k) { return depola({ sorunlu: k.sorunlu.filter(function (x) { return x.id !== m.id; }) }); }).then(durum);
    case 'sorunlu_tasi': return kuyrukOku().then(function (k) {      /* sorunlu kaydı seçili nota yeniden gönderir */
      var o = k.sorunlu.filter(function (x) { return x.id === m.id; })[0];
      if (!o) return durum();
      return oku(['secili_not']).then(function (a) {
        if (!a.secili_not) return { hata: 'Önce bir not seçin.' };
        var g = Object.assign({}, o.govde, { not_id: a.secili_not.id });
        return depola({ sorunlu: k.sorunlu.filter(function (x) { return x.id !== m.id; }), kuyruk: k.kuyruk.concat([{ id: o.id, not_baslik: a.secili_not.baslik, govde: g, zaman: o.zaman }]) })
          .then(kuyrukGonder).then(durum);
      });
    });
    case 'baglandi':      /* yalnız Depo'nun kendi «bağla» sayfasından (bagla.js) gelir */
      if (!gonderen || !gonderen.url || !/^https:\/\/(blog|ev-blog)\.bilgin\.biz\.tr(:\d+)?\/eklenti-bagla/.test(gonderen.url)) return Promise.resolve({ ok: false });
      if (!m.anahtar || String(m.anahtar).length < 20) return Promise.resolve({ ok: false });
      return depola({ anahtar: String(m.anahtar), kullanici: String(m.kullanici || '') }).then(function () { kuyrukGonder(); return { ok: true }; });
    case 'baglanti_kaldir': return browser.storage.local.remove(['anahtar', 'kullanici', 'secili_not']).then(durum);
    case 'bagla_ac': return browser.tabs.create({ url: ADRES_INTERNET + '/eklenti-bagla' }).then(function () { return { ok: true }; });
  }
  return undefined;
});

browser.browserAction.onClicked.addListener(function (sekme) {
  browser.tabs.sendMessage(sekme.id, { tip: 'paneli_ac' }).catch(function () { browser.runtime.openOptionsPage(); });
});

browser.alarms.create('kuyruk', { periodInMinutes: 1 });
browser.alarms.onAlarm.addListener(function (a) { if (a.name === 'kuyruk') kuyrukGonder(); });
browser.runtime.onStartup.addListener(function () { kuyrukGonder(); });
