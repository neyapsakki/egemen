/* Bilgin Depo — arayüz (tek dosya, derleme yok). */
'use strict';
(function () {
  // ------------------------------------------------------------ yardımcılar
  var $ = function (s, k) { return (k || document).querySelector(s); };
  var IK = {
    okul: '<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11.5V17c3.5 2.6 8.500 2.600 12 0v-5.500M22 9v6"/>',
    telefon: '<rect x="7" y="2.5" width="10" height="19" rx="2"/><path d="M11 18.5h2"/>',
    not: '<path d="M6 3h9l5 5v13H6z"/><path d="M15 3v5h5M9 12h8M9 16h6"/>',
    dosya: '<path d="M3 7a2 2 0 0 1 2-2h5l2 2h7a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
    blog: '<path d="M4 4h16v16H4z"/><path d="M8 8h8M8 12h8M8 16h5"/>',
    yedek: '<path d="M12 3a9 9 0 1 0 9 9"/><path d="M21 3v6h-6"/><path d="M12 7v5l3 2"/>',
    ayar: '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/>',
    ara: '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
    arti: '<path d="M12 5v14M5 12h14"/>', gonder: '<path d="M4 12l16-8-6 16-2.5-6.5z"/>', egemen: '<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="3.2"/><path d="M12 1.5v3M12 19.5v3M1.5 12h3M19.5 12h3"/>', geri: '<path d="M15 18l-6-6 6-6"/>', kapat: '<path d="M6 6l12 12M18 6 6 18"/>',
    mikrofon: '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/>',
    yukari: '<path d="M12 19V5M6 11l6-6 6 6"/>', dur: '<rect x="7" y="7" width="10" height="10" rx="1.5" fill="currentColor"/>',
    ek: '<path d="M21 12.5 12.5 21a5 5 0 0 1-7-7L14 5.5a3.3 3.3 0 0 1 4.7 4.7L10.2 18.7a1.7 1.7 0 0 1-2.4-2.4L15.5 8.6"/>',
    uc: '<circle cx="5" cy="12" r="1.6" fill="currentColor"/><circle cx="12" cy="12" r="1.6" fill="currentColor"/><circle cx="19" cy="12" r="1.6" fill="currentColor"/>',
    yazi: '<path d="M4 7h16M4 12h16M4 17h10"/>', resim: '<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="10" r="2"/><path d="m21 17-5-5-9 8"/>',
    video: '<rect x="3" y="5" width="13" height="14" rx="2"/><path d="m16 10 5-3v10l-5-3"/>', belge: '<path d="M6 3h9l5 5v13H6z"/><path d="M15 3v5h5"/>',
    gunes: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    ay: '<path d="M21 13A9 9 0 1 1 11 3a7 7 0 0 0 10 10z"/>', izgara: '<rect x="4" y="4" width="7" height="7" rx="1.5"/><rect x="13" y="4" width="7" height="7" rx="1.5"/><rect x="4" y="13" width="7" height="7" rx="1.5"/><rect x="13" y="13" width="7" height="7" rx="1.5"/>',
    liste: '<path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/>', indir: '<path d="M12 4v12M6 10l6 6 6-6M4 20h16"/>',
    cop: '<path d="M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13"/>', yildiz: '<path d="m12 3 2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.5 2.9 1-6.1L3.2 9.5l6.1-.9z"/>',
    ekip: '<rect x="5" y="7" width="14" height="11" rx="3"/><path d="M12 3v4M9 12h.01M15 12h.01M9.5 15.5h5M3 12v2M21 12v2"/>',
    arac: '<path d="M14.5 6.5a4 4 0 0 0-5.2 5.2L4 17v3h3l5.3-5.3a4 4 0 0 0 5.2-5.2L15 12l-3-3z"/>', linux: '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="m7 9 3 3-3 3M12.5 15H17"/>', etiket: '<path d="M12 3H4v8l9 9 8-8z"/><path d="M8 7.5h.01"/>',
    sec: '<rect x="4" y="4" width="16" height="16" rx="3"/><path d="m8 12 3 3 5-6"/>', gecmis: '<path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5M12 7v5l3 2"/>',
    dunya: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>', simsek: '<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>',
    tv: '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="m8 3 4 4 4-4"/>',
    muzik: '<path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/>',
    zil: '<path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.9 1.9 0 0 0 3.4 0"/>', kopya: '<rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v1"/>'
  };
  function ikon(ad, ek) { return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"' + (ek || '') + '>' + (IK[ad] || '') + '</svg>'; }
  function h(t) { return String(t == null ? '' : t).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function el(html) { var d = document.createElement('template'); d.innerHTML = html.trim(); return d.content.firstElementChild; }
  function boyutYaz(b) { if (b == null) return ''; var u = ['B', 'KB', 'MB', 'GB', 'TB'], i = 0; while (b >= 1024 && i < 4) { b /= 1024; i++; } return (i ? b.toFixed(1) : b) + ' ' + u[i]; }
  function saat(z) { return (z || '').slice(11, 16); }
  function gunYaz(z) { if (!z) return ''; var p = z.slice(0, 10).split('-'); var bugun = new Date().toISOString().slice(0, 10); return z.slice(0, 10) === bugun ? 'Bugün' : p[2] + '.' + p[1] + '.' + p[0]; }
  function zamanYaz(z) { return gunYaz(z) + ' ' + saat(z); }
  function kimlikUret() { var a = new Uint8Array(16); crypto.getRandomValues(a); return Array.from(a, function (x) { return ('0' + x.toString(16)).slice(-2); }).join(''); }

  /* ------------------------------------------------------------ 1.2 EV AĞI HIZLI YOLU (Korgun'daki yöntem)
     Sayfa hep internet adresinde kalır, hiçbir zaman başka adrese geçmez. Telefon ev / dükkân Wi-Fi'sindeyken VERİ istekleri doğrudan laptoptaki
     yerel adrese gider; yerel adres cevap vermezse (Wi-Fi'dan çıkıldı) aynı istek anında internet yolundan gider. Uygulamadan çıkıp girmek gerekmez. */
  var YL = { yol: 'tunel', y: null, t: 0, deneme: null, sayac: { yerel: 0, tunel: 0, donus: 0 } };
  try { YL.y = localStorage.getItem('depo_yerel_koken') || null; } catch (e) {}
  var asilFetch = window.fetch.bind(window);
  function ylAcik() { try { return localStorage.getItem('depo_hizli') !== '0'; } catch (e) { return true; } }
  function ylMobil() { var c = navigator.connection; return !!(c && c.type === 'cellular'); }
  function ylBildir() { try { document.dispatchEvent(new Event('depo-yol')); } catch (e) {} }
  function ylTunele() { if (YL.yol !== 'tunel') { YL.yol = 'tunel'; YL.t = Date.now(); ylBildir(); } }
  function ylDene() {
    if (!YL.y || !ylAcik() || ylMobil() || location.origin === YL.y) { ylTunele(); return Promise.resolve(false); }
    if (YL.deneme) return YL.deneme;
    var ctl = new AbortController(), z = setTimeout(function () { ctl.abort(); }, 1500);
    YL.deneme = asilFetch(YL.y + '/api/yerel', { mode: 'cors', credentials: 'include', cache: 'no-store', signal: ctl.signal })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (j) { return !!(j && j.ok && j.o); }, function () { return false; })
      .then(function (ok) { clearTimeout(z); YL.deneme = null; var eski = YL.yol; YL.yol = ok ? 'yerel' : 'tunel'; YL.t = Date.now(); if (eski !== YL.yol) ylBildir(); return ok; });
    return YL.deneme;
  }
  var YL_HARIC = /^\/(statik\/|sw\.js|giris|api\/giris|api\/cikis|api\/devret|devret|yazdir)/;
  function ylHedef(u) {
    if (YL.yol !== 'yerel' || !YL.y || !ylAcik()) return null;
    if (typeof u !== 'string') return null;
    var url; try { url = new URL(u, location.href); } catch (e) { return null; }
    if (url.origin !== location.origin || YL_HARIC.test(url.pathname)) return null;
    return YL.y + url.pathname + url.search;
  }
  window.fetch = function (u, ayar) {
    var hd = ylHedef(u);
    if (!hd) { YL.sayac.tunel++; return asilFetch(u, ayar); }
    var a2 = {}; for (var k in (ayar || {})) a2[k] = ayar[k];
    a2.mode = 'cors'; a2.credentials = 'include';
    var yontem = String(a2.method || 'GET').toUpperCase();
    YL.sayac.yerel++;
    return asilFetch(hd, a2).then(function (r) {
      if (r.status !== 401) return r;
      ylTunele(); YL.sayac.donus++;      /* oturum laptopta geçmedi: aynı istek internet yolundan (işlenmemişti) */
      return asilFetch(u, ayar);
    }, function (e) {
      if ((e && e.name === 'AbortError') || (ayar && ayar.signal && ayar.signal.aborted)) throw e;
      ylTunele(); YL.sayac.donus++;
      setTimeout(ylDene, 20000);
      if (yontem === 'GET' || yontem === 'HEAD' || yontem === 'PUT') return asilFetch(u, ayar);      /* PUT: dosya parçası, aynı yere yazılır (iki kez yazılmaz) */
      throw new Error('Bağlantı değişti; yazılan kayıt gitmemiş olabilir, bir daha deneyin.');
    });
  };
  /* ses bağlantısı (WebSocket): ev ağındaysa laptopa doğrudan; 2,5 sn'de açılmazsa kendiliğinden internet yolundan */
  function soket(yol) {
    var s = { onopen: null, onmessage: null, onclose: null, _w: null, _kapali: false, _acik: [], binaryType: 'arraybuffer' };
    Object.defineProperty(s, 'readyState', { get: function () { return s._kapali ? 3 : (s._w ? s._w.readyState : 0); } });
    Object.defineProperty(s, 'bufferedAmount', { get: function () { return s._w ? s._w.bufferedAmount || 0 : 0; } });      /* 1.8.4: yavaş bağlantı göstergesi */
    function adres(koken) { return koken.replace(/^http/, 'ws') + yol; }
    function ac(url, yedek) {
      var w = new WebSocket(url), acildi = false; w.binaryType = 'arraybuffer'; s._w = w;
      var z = yedek ? setTimeout(function () { if (!acildi) try { w.close(); } catch (e) {} }, 2500) : null;
      w.onopen = function () { acildi = true; clearTimeout(z); var l = s._acik; s._acik = []; l.forEach(function (f) { try { f(); } catch (e) {} }); if (s.onopen) s.onopen(); };
      w.onmessage = function (e) { if (s.onmessage) s.onmessage(e); };
      w.onclose = function (e) { clearTimeout(z); if (!acildi && yedek && !s._kapali) { ylTunele(); ac(yedek, null); return; } s._kapali = true; if (s.onclose) s.onclose(e); };
    }
    s.send = function (x) { s._w.send(x); };
    s.close = function () { s._kapali = true; try { s._w && s._w.close(); } catch (e) {} };
    s.addEventListener = function (t, f) { if (t === 'open') s._acik.push(f); };
    var tunel = location.origin;
    if (YL.yol === 'yerel' && YL.y && ylAcik()) ac(adres(YL.y), adres(tunel)); else ac(adres(tunel), null);
    return s;
  }
  window.DepoYerel = { durum: function () { return { yol: YL.yol, adres: YL.y, acik: ylAcik(), sayac: YL.sayac }; }, dene: ylDene, soket: soket,
    _zorla: function (y) { YL.yol = y; ylBildir(); } };      /* _zorla: yalnız deneme için */

  function api(yontem, url, govde) {
    var o = { method: yontem, headers: { 'X-Depo': '1' }, credentials: 'same-origin' };
    if (govde !== undefined) { o.headers['Content-Type'] = 'application/json'; o.body = JSON.stringify(govde); }
    return fetch(url, o).catch(function (e) { ylDene(); throw new Error(e && e.message && /Bağlantı/.test(e.message) ? e.message : 'İnternet bağlantısı yok. Bağlantı gelince yeniden deneyin.'); }).then(function (r) {
      return r.json().catch(function () { return { ok: false, hata: 'Sunucu cevabı okunamadı (' + r.status + ')' }; }).then(function (j) {
        if (j.giris) { location.href = '/giris'; throw new Error('giriş'); }
        if (!j.ok) throw new Error(j.hata || 'Hata');
        return j;
      });
    });
  }
  function bildir(m, hata) {
    var b = el('<div class="bildirim' + (hata ? ' hata' : '') + '">' + h(m) + '</div>');
    document.body.appendChild(b); setTimeout(function () { b.remove(); }, hata ? 5000 : 2600);
  }
  function hataGoster(e) { if (e && e.message !== 'giriş') bildir(e.message || String(e), true); }

  // ------------------------------------------------------------ menü ve pencereler
  var acikMenu = null;
  function menuKapat() { if (acikMenu) { acikMenu.remove(); acikMenu = null; } }
  document.addEventListener('click', function (e) { if (acikMenu && !acikMenu.contains(e.target)) menuKapat(); }, true);
  function menu(dugme, ogeler) {
    menuKapat();
    var m = el('<div class="menu"></div>');
    ogeler.forEach(function (o) {
      if (!o) return;
      if (o === '-') { m.appendChild(el('<hr>')); return; }
      if (o.bilgi) { m.appendChild(el('<div class="menu-bilgi">' + h(o.bilgi) + '</div>')); return; }      /* 1.8.2: tıklanmaz bilgi satırı */
      if (o.g && gizli(o.g)) return;
      var b = el('<button class="' + (o.tehlike ? 'tehlike' : '') + '">' + (o.ikon ? ikon(o.ikon, ' width="18" height="18"') : '') + '<span>' + h(o.ad) + '</span></button>');
      b.onclick = function () { menuKapat(); o.f(); };
      m.appendChild(b);
    });
    document.body.appendChild(m);
    var r = dugme.getBoundingClientRect(), mw = m.offsetWidth, mh = m.offsetHeight;
    m.style.left = Math.max(8, Math.min(r.right - mw, innerWidth - mw - 8)) + 'px';
    m.style.top = (r.bottom + mh + 8 < innerHeight ? r.bottom + 4 : Math.max(8, r.top - mh - 4)) + 'px';
    acikMenu = m;
  }
  function pencere(icHtml, kur) {
    return new Promise(function (coz) {
      var p = el('<div class="perde"><div class="pencere">' + icHtml + '</div></div>');
      document.body.appendChild(p);
      function kapat(v) { p.remove(); coz(v); }
      p.addEventListener('click', function (e) { if (e.target === p) kapat(null); });
      kur(p, kapat);
      var g = p.querySelector('input,textarea'); if (g) setTimeout(function () { g.focus(); }, 30);
    });
  }
  function sor(baslik, deger, ipucu, cokSatir) {
    return pencere('<h3>' + h(baslik) + '</h3>' + (cokSatir ? '<textarea class="girdi" rows="4"></textarea>' : '<input class="girdi">') +
      (ipucu ? '<p class="soluk kucuk">' + h(ipucu) + '</p>' : '') + '<div class="dugmeler"><button class="dugme" data-v>Vazgeç</button><button class="dugme ana-d" data-t>Tamam</button></div>',
      function (p, kapat) {
        var g = p.querySelector('.girdi'); g.value = deger || '';
        p.querySelector('[data-v]').onclick = function () { kapat(null); };
        p.querySelector('[data-t]').onclick = function () { kapat(g.value); };
        g.addEventListener('keydown', function (e) { if (e.key === 'Enter' && !cokSatir) kapat(g.value); });
      });
  }
  function onayla(metin, tehlike) {
    return pencere('<h3>Onaylıyor musunuz?</h3><p>' + h(metin) + '</p><div class="dugmeler"><button class="dugme" data-v>Vazgeç</button><button class="dugme ' + (tehlike ? 'tehlike dolu' : 'ana-d') + '" data-t>Evet, onayla</button></div>',
      function (p, kapat) { p.querySelector('[data-v]').onclick = function () { kapat(false); }; p.querySelector('[data-t]').onclick = function () { kapat(true); }; });
  }
  function secim(baslik, secenekler) {
    return pencere('<h3>' + h(baslik) + '</h3><div class="secenekler"></div><div class="dugmeler"><button class="dugme" data-v>Vazgeç</button></div>', function (p, kapat) {
      var k = p.querySelector('.secenekler');
      secenekler.forEach(function (s) { var b = el('<button>' + s.html + '</button>'); b.onclick = function () { kapat(s.v); }; k.appendChild(b); });
      p.querySelector('[data-v]').onclick = function () { kapat(null); };
    });
  }

  // ------------------------------------------------------------ görünüm (gizle / göster) ve tema
  var GORUNUM = { gizli: [] };
  var GIZLENEBILIR = [
    ['ekip-yapilanlar', 'Asistan: Yapılanlar satırı'], ['ayar-egemen', 'Ayarlar: Egemen kartı'], ['ayar-ozellik', 'Ayarlar: Egemen özellikleri kartı'], ['dosya-telefon', 'Dosyalar: Telefonu yedekle düğmesi'], ['ayar-telefon', 'Ayarlar: Telefonu yedekle kartı'], ['ayar-kim', 'Ayarlar: Kimin sesi kartı'], ['ekip-karsi', 'Asistan: Karşı görüş düğmesi'], ['ekip-gece', 'Asistan: Geceye bırak düğmesi'], ['ekip-dinle', 'Asistan: Dinle düğmesi'], ['ekip-uygulama', 'Asistan: Uygulama olarak ekle düğmesi'], ['gez-egemen', 'Menü: Egemen'], ['egemen-durum', 'Egemen: üstteki durum şeridi'], ['egemen-hizli', 'Egemen: hızlı düğmeler'], ['egemen-mik', 'Egemen: mikrofon düğmesi'], ['ayar-tanitim', 'Ayarlar: Asistan tanıtımı kartı'], ['ekip-tanitim', 'Asistan: «Neler yapabilir?» bağlantısı'], ['ekip-komut', 'Asistan menüsü: uyut / ekran kartını boşalt'], ['ekip-mikrofon', 'Asistan: mikrofon düğmesi'], ['ekip-ek', 'Asistan: dosya / fotoğraf ekleme düğmesi'], ['ekip-kritik', 'Asistan: «Kritik» düğmesi'], ['ekip-kabul', 'Asistan işi: kabul listesi kartı'], ['ekip-kabul-duzelt', 'Asistan işi: kabul listesini düzelt düğmesi'], ['ekip-sonuc-kabul', 'Asistan işi: «Kabul ediyorum» düğmesi'], ['gez-notlar', 'Menü: Notlar'], ['gez-dosyalar', 'Menü: Dosyalar'], ['gez-ekip', 'Menü: Asistan (yapay zekâ)'], ['gez-video', 'Menü: Video'], ['gez-blog', 'Menü: Blog'], ['gez-yedek', 'Menü: Yedekler'],
    ['gez-araclar', 'Menü: Araçlar'], ['ara', 'Üstteki arama kutusu'], ['tema', 'Tema düğmesi'], ['yolrozet', 'Bağlantı yolu işareti (Ev ağı / İnternet)'],
    ['yazma-mikrofon', 'Yazma kutusu: mikrofon'], ['yazma-ek', 'Yazma kutusu: dosya ekle'], ['yazma-bicim', 'Yazma kutusu: «Aa» yazı biçimi'],
    ['satir-tasi', 'Satır menüsü: başka nota taşı'], ['satir-kopyala', 'Satır menüsü: kopyala'], ['satir-blog', 'Satır menüsü: blogda yayımla'],
    ['satir-neden', 'Satır menüsü: neden ekle'], ['satir-yukari', 'Satır menüsü: yukarı / aşağı'], ['not-sec', 'Not: seçme düğmesi'],
    ['not-gecmis', 'Not: geçmiş düğmesi'], ['notlar-sec', 'Notlar: seç / dışarı ver'], ['hatirlat', 'Hatırlatma düğmeleri'], ['dosya-yeni', 'Dosyalar: yeni klasör'], ['dosya-cop', 'Dosyalar: çöp kutusu'], ['dosya-gorunum', 'Dosyalar: ızgara / liste']
  ];
  // 1.6: üye (yöneticinin eklediği kullanıcı) blog ve yedekleri görmez; kendi notları, kendi klasörü
  var ROL = 'yonetici', UYE_GIZLI = ['gez-blog', 'gez-yedek', 'gez-video', 'gez-ekip', 'gez-egemen', 'satir-blog'];
  function gizli(k) { return GORUNUM.gizli.indexOf(k) >= 0 || (ROL === 'uye' && UYE_GIZLI.indexOf(k) >= 0); }
  function gizlilikUygula(kok) { (kok || document).querySelectorAll('[data-g]').forEach(function (e) { e.hidden = gizli(e.dataset.g); }); }
  function temaDugme() { var t = document.documentElement.dataset.tema || (matchMedia('(prefers-color-scheme: dark)').matches ? 'koyu' : 'acik'); $('#temaD').innerHTML = ikon(t === 'koyu' ? 'gunes' : 'ay'); }
  $('#temaD').onclick = function () {
    var simdi = document.documentElement.dataset.tema || (matchMedia('(prefers-color-scheme: dark)').matches ? 'koyu' : 'acik');
    var yeni = simdi === 'koyu' ? 'acik' : 'koyu'; document.documentElement.dataset.tema = yeni;
    try { localStorage.setItem('depo_tema', yeni); } catch (e) {} temaDugme();
  };

  // ------------------------------------------------------------ gezinme
  var SAYFALAR = [['notlar', 'Notlar', 'not'], ['dosyalar', 'Dosyalar', 'dosya'], ['egemen', 'Egemen', 'egemen'], ['ekip', 'Asistan', 'ekip'], ['video', 'Video', 'video'], ['araclar', 'Araçlar', 'arac'], ['blog', 'Blog', 'blog'], ['yedek', 'Yedekler', 'yedek'], ['ayarlar', 'Ayarlar', 'ayar']];
  function gezCiz(aktif) {
    var y = $('#yanGez'), a = $('#altGez'); y.innerHTML = ''; a.innerHTML = '';
    SAYFALAR.forEach(function (s) {
      if (ROL === 'uye' && (s[0] === 'blog' || s[0] === 'yedek' || s[0] === 'video' || s[0] === 'ekip' || s[0] === 'egemen')) return;
      var g = s[0] === 'ayarlar' ? null : 'gez-' + s[0];
      var b1 = el('<button class="gez' + (aktif === s[0] ? ' secili' : '') + '"' + (g ? ' data-g="' + g + '"' : '') + '>' + ikon(s[2]) + '<span>' + s[1] + '</span></button>');
      var b2 = el('<button class="' + (aktif === s[0] ? 'secili' : '') + '"' + (g ? ' data-g="' + g + '"' : '') + '>' + ikon(s[2]) + '<span>' + s[1] + '</span></button>');
      b1.onclick = b2.onclick = function () { location.hash = '#' + s[0]; };
      y.appendChild(b1); a.appendChild(b2);
    });
    gizlilikUygula();
  }
  function ustBaslik(metin, geri) {
    $('#baslik').textContent = metin;
    var g = $('#geriD'); g.hidden = !geri; g.innerHTML = ikon('geri'); g.onclick = function () { if (typeof geri === 'function') geri(); else history.back(); };
    $('#ust').classList.toggle('baslikli', !!geri);
  }
  $('#araIkon').innerHTML = ikon('ara', ' width="18" height="18" style="color:var(--soluk)"');
  var araZ = null;
  function videoSayfasi() { return location.hash.indexOf('#video') === 0; }
  function videoAra(q) { if (q.length >= 2) location.hash = '#video/ara/' + encodeURIComponent(q); }
  $('#araGirdi').addEventListener('input', function () {
    clearTimeout(araZ); var q = this.value.trim();
    if (videoSayfasi()) { araZ = setTimeout(function () { if (!q && location.hash.indexOf('#video/ara') === 0) location.hash = '#video/ara'; else videoAra(q); }, q ? 900 : 200); return; }      /* 1.7: Video sayfasında üstteki kutu video arar; 1.8.3: kutu boşalınca son aramalar */
    araZ = setTimeout(function () { if (q.length >= 2) location.hash = '#ara/' + encodeURIComponent(q); else if (location.hash.indexOf('#ara/') === 0) location.hash = '#notlar'; }, 350);
  });
  $('#araGirdi').addEventListener('keydown', function (e) { if (e.key === 'Enter' && videoSayfasi()) { clearTimeout(araZ); videoAra(this.value.trim()); vAramaKaydet(this.value); this.blur(); } });

  var icerik = $('#icerik');
  var SAYFA_NO = 0;      /* 1.8.4: her sayfa açılışında artar; geç gelen cevap yeni sayfayı bozmaz */
  function yonlendir() {
    SAYFA_NO++; menuKapat(); egKapat();
    var hs = decodeURIComponent(location.hash.slice(1) || 'notlar'), p = hs.split('/'), s = p[0];
    var gezS = { not: 'notlar', yazi: 'blog', ara: 'notlar', hatirlatmalar: 'notlar', cikti: 'notlar', tanitim: 'ayarlar', takip: 'araclar', celiski: 'araclar', kanun: 'araclar', fisler: 'araclar', fis: 'araclar', uygulamalar: 'araclar', uygulama: 'araclar', sozler: 'araclar', telefon: 'araclar', olcer: 'araclar', ogren: 'araclar', asildisk: 'ayarlar' }[s] || s;
    if (ROL === 'uye' && (gezS === 'blog' || gezS === 'yedek' || gezS === 'video' || gezS === 'ekip' || gezS === 'egemen')) { location.hash = '#notlar'; return; }
    gezCiz(gezS);
    yazmaKapat();
    $('#araGirdi').placeholder = s === 'video' ? 'Video ara (bütün kaynaklar)' : 'Notlarda ve dosyalarda ara';
    if (s !== 'video') { if (VP) vKapat(true); kisaDurdur(); }
    if (s === 'video') return videoCiz(p.slice(1));
    if (s === 'notlar') return notlarCiz();
    if (s === 'not') return notCiz(+p[1]);
    if (s === 'dosyalar') return dosyalarCiz(p.slice(1).join('/'));
    if (s === 'cop') return copCiz();
    if (s === 'blog') return blogCiz();
    if (s === 'yazi') return yaziCiz(+p[1]);
    if (s === 'yedek') return yedekCiz();
    if (s === 'egemen' || s === 'jarvis') return egemenCiz();
    if (s === 'ekip') return ekipCiz(p[1]);
    if (s === 'ayarlar') return ayarlarCiz();
    if (s === 'araclar') return araclarCiz();
    if (s === 'takip') return takipCiz();
    if (s === 'celiski') return celiskiCiz();
    if (s === 'kanun') return kanunCiz(p[1], p[2]);
    if (s === 'fisler') return fislerCiz(p.slice(1).join('/'));
    if (s === 'fis') return fisCiz(+p[1]);
    if (s === 'uygulamalar') return uygulamalarCiz();
    if (s === 'yapilanlar') return yapilanlarCiz();
    if (s === 'uygulama') return uygulamaCiz(+p[1]);
    if (s === 'sozler') return sozlerCiz();
    if (s === 'telefon') return telefonCiz();
    if (s === 'asildisk' && ROL !== 'uye') return asilDiskCiz();
    if (s === 'olcer') return p[1] ? olcerAyrinti(+p[1]) : olcerCiz();
    if (s === 'ogren') return p[1] === 'karisik' ? karisikCiz() : p[1] === 'kavram' ? kavramCiz(+p[2]) : p[1] ? dersCiz(+p[1]) : ogrenCiz();
    if (s === 'tanitim') return tanitimCiz();
    if (s === 'gecmis') return gecmisCiz(p.slice(1).join('/'));
    if (s === 'ara') return araCiz(p.slice(1).join('/'));
    if (s === 'hatirlatmalar') return hatirlatmalarCiz();
    if (s === 'cikti') return sepetCiz();
    notlarCiz();
  }
  window.addEventListener('hashchange', yonlendir);

  // ------------------------------------------------------------ 2.0 EGEMEN (konuşarak / yazarak asistan; JARVIS tarzı)
  /* İşletme sahibi 21.12.2026: «Konuşarak da bir şey yapsın. Konuşunca ekranda yazılar da gelsin. Cevap versin, yazılı olarak da versin.
     Görüntüsü güzel olsun.» Söylenen canlı yazıya döner (Sunucu'daki Whisper), sessizlik olunca kendiliğinden gönderilir; cevap yazılı gelir ve
     (açıksa) Türkçe sesle okunur. Silen / değiştiren komutlarda iki dokunuşlu onay. Titreşim yok. */
  var EG = { oturum: null, mik: null, konusma: false, anim: null, seviye: 0, durum: 'hazir', z: null, bekleyen: {}, sayfa: 0 };
  var EG_BEYIN = { komut: 'Komut', bulut: 'Bulut', pc: 'Asıl bilgisayar', bekliyor: 'Sırada', onay: 'Onay', yok: '—', fis: 'Fişler' };
  function egOturum() {
    if (EG.oturum) return EG.oturum;
    try { EG.oturum = localStorage.getItem('egemen_oturum'); } catch (e) {}
    if (!EG.oturum) egYeniOturum();
    return EG.oturum;
  }
  function egYeniOturum() { EG.oturum = 'o' + Date.now().toString(36); try { localStorage.setItem('egemen_oturum', EG.oturum); } catch (e) {} }
  function egSesAcik() { try { return localStorage.getItem('egemen_ses') !== '0'; } catch (e) { return true; } }
  function egKapat() {
    clearTimeout(EG.z); if (EG.mik) EG.mik.iptal(); egSus();
    if (EG.anim) { cancelAnimationFrame(EG.anim); EG.anim = null; }
  }
  function egemenCiz() {
    ustBaslik('Egemen');
    EG.sayfa = SAYFA_NO;
    icerik.innerHTML = '';
    var k = el('<div class="eg">' +
      '<div class="eg-ust" data-g="egemen-durum"><span class="eg-ad">EGEMEN</span><span class="eg-rozet" id="egBulut">Bulut</span><span class="eg-rozet" id="egPc">PC</span>' +
      '<span class="bosluk"></span><button class="eg-ikon" id="egSes" title="Sesli cevap"></button><button class="eg-ikon" id="egMenu" title="Menü">' + ikon('uc') + '</button></div>' +
      '<div class="eg-halka-alan"><canvas id="egHalka" width="320" height="320" aria-hidden="true"></canvas><div class="eg-durum" id="egDurum">Hazır</div></div>' +
      '<div class="eg-canli" id="egCanli" hidden><span id="egCanliYazi"></span> <button class="eg-iptal" id="egIptal">İptal</button></div>' +
      '<div class="eg-akis" id="egAkis"></div>' +
      '<div class="eg-hizli" data-g="egemen-hizli"><button data-h="Not al: ">Not al</button><button data-h="yarın 9\'da  hatırlat" data-imlec="13">Hatırlat</button>' +
      '<button data-gonder="Bilgisayarı uyandır">Bilgisayarı uyandır</button><button data-h="Bilgisayara iş ver: ">Bilgisayara iş ver</button></div>' +
      '<div class="eg-alt"><textarea id="egYazi" rows="1" placeholder="Yazın ya da mikrofona dokunun" enterkeyhint="send"></textarea>' +
      '<button class="eg-gonder" id="egGonder" title="Gönder" hidden>' + ikon('gonder') + '</button>' +
      '<button class="eg-mik" id="egMik" data-g="egemen-mik" title="Konuş">' + ikon('mikrofon') + '</button></div></div>');
    icerik.appendChild(k);
    gizlilikUygula(k);
    var yazi = $('#egYazi'), gonder = $('#egGonder');
    function sesDugme() { $('#egSes').innerHTML = egSesAcik() ? '🔊' : '🔇'; $('#egSes').title = egSesAcik() ? 'Sesli cevap açık' : 'Sesli cevap kapalı'; }
    sesDugme();
    $('#egSes').onclick = function () { try { localStorage.setItem('egemen_ses', egSesAcik() ? '0' : '1'); } catch (e) {} if (!egSesAcik()) egSus(); sesDugme(); };
    $('#egMenu').onclick = function () {
      menu(this, [
        { ad: 'Yeni sohbet', ikon: 'arti', f: function () { egYeniOturum(); egemenCiz(); } },
        { ad: 'Bilgisayarı uyandır', ikon: 'ekip', f: function () { egGonder('Bilgisayarı uyandır', false); } },
        { ad: 'Ayarlar (bulut, telefon bağla)', ikon: 'ayar', f: function () { location.hash = '#ayarlar'; } }
      ]);
    };
    yazi.addEventListener('input', function () { this.style.height = 'auto'; this.style.height = Math.min(this.scrollHeight, 120) + 'px'; gonder.hidden = !this.value.trim(); });
    yazi.addEventListener('keydown', function (e) { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); gonder.click(); } });
    gonder.onclick = function () { var t = yazi.value.trim(); if (!t) return; yazi.value = ''; yazi.style.height = 'auto'; gonder.hidden = true; egGonder(t, false); };
    k.querySelectorAll('.eg-hizli button').forEach(function (b) {
      b.onclick = function () {
        if (b.dataset.gonder) return egGonder(b.dataset.gonder, false);
        yazi.value = b.dataset.h; gonder.hidden = false; yazi.focus();
        var i = b.dataset.imlec ? +b.dataset.imlec : yazi.value.length; try { yazi.setSelectionRange(i, i); } catch (e) {}
      };
    });
    $('#egMik').onclick = function () { if (EG.mik) EG.mik.bitir(); else egDinle(); };
    $('#egIptal').onclick = function () { if (EG.mik) EG.mik.iptal(); };
    egHalkaBaslat();
    api('GET', '/api/jarvis/durum?mesajlar=1&oturum=' + egOturum()).then(function (j) {
      if (EG.sayfa !== SAYFA_NO) return;
      (j.mesajlar || []).forEach(function (m) { egBalon(m.rol === 'kullanici' ? 'sen' : 'o', m.metin, m.beyin, m.id); if (m.beyin === 'bekliyor') EG.bekleyen[m.id] = 1; });
      if (!(j.mesajlar || []).length) egBalon('o', 'Merhaba. Konuşmak için mikrofona dokunun ya da yazın. Örnek: «yarın 7\'de su faturasını hatırlat», «not al: un siparişi», «bilgisayarı uyandır».', 'bilgi');
      egDurumYaz(j); egAkisSon();
      if (Object.keys(EG.bekleyen).length) egBekle();
    }).catch(hataGoster);
    (function tazele() { EG.z = setTimeout(function () { if (EG.sayfa !== SAYFA_NO) return; api('GET', '/api/jarvis/durum?oturum=' + egOturum()).then(function (j) { egDurumYaz(j); egYeniler(j.yeni); }).catch(function () {}); tazele(); }, 20000); })();
  }
  function egDurumYaz(j) {
    var b = $('#egBulut'), p = $('#egPc'); if (!b || !p) return;
    b.className = 'eg-rozet ' + (j.bulut && j.bulut.acik ? 'acik' : 'kapali'); b.textContent = 'Bulut ' + (j.bulut && j.bulut.acik ? 'hazır' : 'kapalı'); b.title = 'Ücretsiz bulut: ' + (j.bulut && j.bulut.acik ? 'çalışıyor' : 'kapalı');
    var pc = j.pc || {}; p.className = 'eg-rozet ' + (pc.cevrimici ? (pc.mesgul ? 'mesgul' : 'acik') : 'kapali');
    p.textContent = 'PC ' + (!pc.var ? 'yok' : pc.cevrimici ? (pc.mesgul ? 'meşgul' : 'açık') : 'kapalı'); p.title = 'Asıl bilgisayar ' + (!pc.var ? 'bağlı değil' : pc.cevrimici ? (pc.mesgul ? 'başka iş yapıyor' : 'açık') : 'kapalı');
  }
  function egAkisSon() { var a = $('#egAkis'); if (a) a.scrollTop = a.scrollHeight; }
  /* 2.4.4: cevaptaki adresler dokununca açılır (metin hiçbir zaman HTML sayılmaz) */
  function egMetinYaz(e, metin) {
    e.textContent = '';
    var er = /\n?⟦ekran:(\d+)⟧/.exec(metin || '');      // 2.4.8: bilgisayarın ekranı sohbette resim olarak
    if (er) { metin = metin.replace(er[0], ''); setTimeout(function () { var g = new Image(); g.className = 'eg-ekran'; g.alt = 'Bilgisayarın ekranı'; g.onload = egAkisSon; g.onerror = function () { g.remove(); }; g.onclick = function () { window.open(g.src, '_blank', 'noopener'); }; g.src = '/api/ekip/is/' + er[1] + '/dosya/ekran.jpg'; e.appendChild(g); }, 0); }
    String(metin == null ? '' : metin).split(/(https?:\/\/[^\s<>"«»]+[^\s<>"«».,;:!?)\]])/).forEach(function (p, i) {
      if (!(i % 2)) return e.appendChild(document.createTextNode(p));
      var a = document.createElement('a'), ek = /\/#(ekip(?:\/\d+)?|kanun(?:\/[\w-]+){0,2})$/.exec(p); a.className = 'eg-bag';
      if (ek) { a.href = '#' + ek[1]; a.textContent = ek[1].indexOf('kanun') === 0 ? (/\d$/.test(ek[1]) ? 'Maddeyi aç' : 'Aç') : ek[1] === 'ekip' ? '📂 Bütün işleri aç' : '📂 İşi ve dosyalarını aç'; e.appendChild(a); return; }      // 2.5.0: kendi işimiz yeni sekmede değil, burada açılır
      a.href = p; a.target = '_blank'; a.rel = 'noopener noreferrer';
      a.textContent = /youtube\.com/.test(p) ? "▶ YouTube'da aç" : /google\.com\/maps/.test(p) ? '📍 Haritada aç' : /google\.com\/search|google\.com\/$/.test(p) ? "🔎 Google'da aç" : p.length > 60 ? p.slice(0, 57) + '…' : p; e.appendChild(a);
    });
  }
  function egBalon(kim, metin, beyin, id) {
    var a = $('#egAkis'); if (!a) return null;
    var rozet = kim === 'o' && beyin && EG_BEYIN[beyin] ? '<span class="eg-beyin ' + h(beyin) + '">' + h(EG_BEYIN[beyin]) + '</span>' : '';
    var b = el('<div class="eg-balon ' + kim + (beyin === 'bekliyor' ? ' bekliyor' : '') + '"' + (id ? ' data-id="' + id + '"' : '') + '>' + rozet + '<div class="eg-metin"></div></div>');
    egMetinYaz(b.querySelector('.eg-metin'), metin);
    a.appendChild(b); egAkisSon();
    return b;
  }
  function egBalonGuncelle(id, metin, beyin) {
    var b = document.querySelector('.eg-balon[data-id="' + id + '"]'); if (!b) return false;
    b.classList.toggle('bekliyor', beyin === 'bekliyor'); egMetinYaz(b.querySelector('.eg-metin'), metin);
    var r = b.querySelector('.eg-beyin'); if (r) { r.className = 'eg-beyin ' + beyin; r.textContent = EG_BEYIN[beyin] || ''; }
    var a = $('#egAkis'); if (a && a.lastElementChild === b) egAkisSon();
    return true;
  }
  function egYeniler(l) {
    (l || []).forEach(function (m) { if (m.beyin === 'bekliyor') { EG.bekleyen[m.mesaj_id] = 1; egBalonGuncelle(m.mesaj_id, m.cevap, m.beyin); egDurumAyarla('dusunuyor', 'İş yapılıyor…'); return; } delete EG.bekleyen[m.mesaj_id]; if (egBalonGuncelle(m.mesaj_id, m.cevap, m.beyin)) { egKonus(m.cevap); egDurumAyarla('hazir'); } });
  }
  function egBekle() {
    var sn = SAYFA_NO;
    setTimeout(function () {
      if (sn !== SAYFA_NO || !Object.keys(EG.bekleyen).length) return;
      api('GET', '/api/jarvis/durum?oturum=' + egOturum()).then(function (j) { egYeniler(j.yeni); egDurumYaz(j); egBekle(); }).catch(function () { egBekle(); });
    }, 2000);
  }
  function egDurumAyarla(d, yazi) {
    EG.durum = d;
    var t = $('#egDurum'); if (t) t.textContent = yazi || { hazir: 'Hazır', dinliyor: 'Dinliyorum…', anliyor: 'Anlıyorum…', dusunuyor: 'Düşünüyorum…', konusuyor: 'Konuşuyor' }[d] || '';
    var m = $('#egMik'); if (m) m.classList.toggle('acik', d === 'dinliyor');
  }
  function egGonder(metin, sesli) {
    egSus();
    egBalon('sen', metin);
    var dusun = egBalon('o', '…', 'bekliyor');
    egDurumAyarla('dusunuyor');
    api('POST', '/api/jarvis/sor', { metin: metin, oturum: egOturum(), sesli: !!sesli }).then(function (j) {
      dusun.remove();
      var b = egBalon('o', j.cevap, j.beyin, j.mesaj_id);
      if (j.onay) return egOnayKarti(b, j.onay);
      if (j.beyin === 'bekliyor') { EG.bekleyen[j.mesaj_id] = 1; egDurumAyarla('dusunuyor', j.is_verildi ? 'İş yapılıyor…' : j.pc_cevrimici ? 'Asıl bilgisayar düşünüyor…' : 'Sırada bekliyor'); egBekle(); return; }
      egDurumAyarla('hazir'); egKonus(j.cevap);
    }).catch(function (e) { dusun.remove(); egDurumAyarla('hazir'); hataGoster(e); });
  }
  function egOnayKarti(b, o) {
    egDurumAyarla('hazir', 'Onay bekliyor');
    var d = el('<div class="eg-onay"><button class="dugme">Vazgeç</button><button class="dugme tehlike dolu">Onayla</button></div>');
    b.appendChild(d); egAkisSon(); egKonus(o.soru);
    function bitti(j) { d.remove(); egBalon('o', j.cevap, j.beyin); egKonus(j.cevap); egDurumAyarla('hazir'); }
    d.children[0].onclick = function () { api('POST', '/api/jarvis/onay/' + o.id, { belirtec: o.belirtec, vazgec: true }).then(bitti).catch(function (e) { d.remove(); hataGoster(e); }); };
    ikiDokunus(d.children[1], 'Emin misiniz? Bir daha dokunun', function (ac) {
      api('POST', '/api/jarvis/onay/' + o.id, { belirtec: o.belirtec }).then(bitti).catch(function (e) { ac(); hataGoster(e); });
    });
  }
  /* ses → yazı: konuşurken canlı yazı; konuşma bitince (1,6 sn sessizlik) kendiliğinden gönderilir */
  function egDinle() {
    if (!navigator.mediaDevices || !window.AudioWorkletNode || !window.isSecureContext) return bildir('Bu tarayıcıda mikrofon açılamıyor.', true);
    egSus();
    var ws, ctx, kaynak, dugum, akis, bekleyen = [], bitti = false, konustu = false, sessiz = 0, t0 = Date.now();
    var canli = $('#egCanli'), cy = $('#egCanliYazi');
    canli.hidden = false; cy.textContent = ''; cy.className = 'gecici';
    egDurumAyarla('dinliyor');
    function temizle() { try { dugum && dugum.disconnect(); kaynak && kaynak.disconnect(); } catch (e) {} try { akis && akis.getTracks().forEach(function (x) { x.stop(); }); } catch (e) {} try { ctx && ctx.close(); } catch (e) {} EG.seviye = 0; }
    function son(metin) {
      if (bitti) return; bitti = true; temizle(); try { ws.close(); } catch (e) {} EG.mik = null;
      canli.hidden = true;
      if (metin && metin.trim()) egGonder(metin.trim(), true); else egDurumAyarla('hazir', metin === '' ? 'Ses anlaşılamadı' : 'Hazır');
    }
    EG.mik = {
      bitir: function () { if (bitti) return; temizle(); egDurumAyarla('anliyor'); try { ws.send(JSON.stringify({ t: 'bitir' })); } catch (e) { son(null); } },
      iptal: function () { try { ws.send(JSON.stringify({ t: 'iptal' })); } catch (e) {} son(null); }
    };
    ws = soket('/ws/ses?komut=1');
    ws.onopen = function () { bekleyen.forEach(function (b) { ws.send(b); }); bekleyen = []; };
    ws.onmessage = function (e) {
      var m = JSON.parse(e.data);
      if (m.t === 'canli') { cy.textContent = (m.kesin + ' ' + (m.gecici || '')).trim(); egAkisSon(); }
      else if (m.t === 'son') son(m.metin || '');
      else if (m.t === 'hata') { bildir(m.hata, true); son(null); }
    };
    ws.onclose = function () { son(null); };
    navigator.mediaDevices.getUserMedia({ audio: { channelCount: 1, echoCancellation: true, noiseSuppression: true, autoGainControl: true } }).then(function (a) {
      akis = a; if (bitti) return temizle();
      ctx = new (window.AudioContext || window.webkitAudioContext)({ sampleRate: 16000 });
      return ctx.audioWorklet.addModule('/statik/ses-isleyici.js').then(function () {
        kaynak = ctx.createMediaStreamSource(akis); dugum = new AudioWorkletNode(ctx, 'ses-isleyici', { processorOptions: { hedef: 16000 } }); kaynak.connect(dugum);
        dugum.port.onmessage = function (e) {
          if (bitti) return;
          var s = e.data.seviye || 0; EG.seviye = EG.seviye * 0.6 + s * 0.4;
          if (s > 0.06) { konustu = true; sessiz = 0; } else if (konustu && s < 0.025) { sessiz += 100; if (sessiz >= 1600) EG.mik && EG.mik.bitir(); }
          if (!konustu && Date.now() - t0 > 12000) EG.mik && EG.mik.iptal();      /* 12 sn hiç konuşulmazsa kapanır */
          if (ws.readyState === 1) ws.send(e.data.pcm); else if (ws.readyState === 0) bekleyen.push(e.data.pcm);
        };
      });
    }).catch(function (e) { bildir('Mikrofon açılamadı: ' + (e.message || e), true); son(null); });
  }
  /* yazı → ses (telefonun kendi Türkçe sesi); cümle cümle okunur */
  function egSus() { try { window.speechSynthesis && speechSynthesis.cancel(); } catch (e) {} EG.konusma = false; if (EG.durum === 'konusuyor') egDurumAyarla('hazir'); }
  function egKonus(metin) {
    metin = String(metin || '').split('\n📖 Dayanak')[0].replace(/https?:\/\/\S+/g, '');
    if (!egSesAcik() || !window.speechSynthesis || !metin.trim() || EG.sayfa !== SAYFA_NO) return;
    try {
      speechSynthesis.cancel();
      var ses = (speechSynthesis.getVoices() || []).filter(function (v) { return /^tr/i.test(v.lang); })[0];
      var parcalar = (window.Okunus ? Okunus.cevir(metin) : String(metin).replace(/[*_#`>]/g, '')).match(/[^.!?…\n]+[.!?…]*/g) || [metin];
      parcalar.forEach(function (p, i) {
        var u = new SpeechSynthesisUtterance(p.trim()); u.lang = 'tr-TR'; if (ses) u.voice = ses; u.rate = 1.02;
        if (i === 0) u.onstart = function () { EG.konusma = true; egDurumAyarla('konusuyor'); };
        if (i === parcalar.length - 1) u.onend = u.onerror = function () { EG.konusma = false; if (EG.durum === 'konusuyor') egDurumAyarla('hazir'); };
        speechSynthesis.speak(u);
      });
    } catch (e) {}
  }
  /* halka: dinlerken sese göre büyür, düşünürken döner, konuşurken dalgalanır; «hareketi azalt» açıksa durağan */
  function egHalkaBaslat() {
    var c = $('#egHalka'); if (!c) return;
    var g = c.getContext('2d'), az = matchMedia('(prefers-reduced-motion: reduce)').matches, aci = 0, olcek = 0;
    var r = c.width / 2;
    function renk(a) { var t = getComputedStyle(document.documentElement).getPropertyValue('--eg-vurgu').trim() || '#8fe6f2'; return t; }
    function ciz() {
      if (!document.body.contains(c)) { EG.anim = null; return; }
      var v = renk(), d = EG.durum;
      var hedef = d === 'dinliyor' ? Math.min(1, EG.seviye * 6) : d === 'konusuyor' ? 0.35 + 0.25 * Math.sin(Date.now() / 140) : d === 'dusunuyor' || d === 'anliyor' ? 0.25 : 0.08;
      olcek += (hedef - olcek) * 0.25;
      aci += az ? 0 : (d === 'dusunuyor' || d === 'anliyor' ? 0.05 : 0.008);
      g.clearRect(0, 0, c.width, c.height);
      g.save(); g.translate(r, r);
      g.strokeStyle = v; g.globalAlpha = 0.25; g.lineWidth = 1;
      g.beginPath(); g.arc(0, 0, r - 6, 0, Math.PI * 2); g.stroke();
      for (var i = 0; i < 72; i++) {      /* dış çerçeve çentikleri */
        var a = i / 72 * Math.PI * 2, uz = i % 6 === 0 ? 10 : 4;
        g.globalAlpha = i % 6 === 0 ? 0.6 : 0.25;
        g.beginPath(); g.moveTo(Math.cos(a) * (r - 8), Math.sin(a) * (r - 8)); g.lineTo(Math.cos(a) * (r - 8 - uz), Math.sin(a) * (r - 8 - uz)); g.stroke();
      }
      g.lineWidth = 3; g.globalAlpha = 0.9;      /* dönen yaylar */
      for (var k2 = 0; k2 < 3; k2++) { var b = aci * (k2 % 2 ? -1.4 : 1) + k2 * 2.1; g.beginPath(); g.arc(0, 0, r - 30 - k2 * 12, b, b + 0.9 + 0.3 * k2); g.stroke(); }
      var ic = (r - 80) * (0.55 + olcek * 0.45);      /* ses çekirdeği */
      var gr = g.createRadialGradient(0, 0, ic * 0.2, 0, 0, ic);
      gr.addColorStop(0, v); gr.addColorStop(1, 'rgba(0,0,0,0)');
      g.globalAlpha = 0.18 + olcek * 0.5; g.fillStyle = gr; g.beginPath(); g.arc(0, 0, ic, 0, Math.PI * 2); g.fill();
      g.globalAlpha = 0.95; g.lineWidth = 2; g.beginPath();
      for (var j = 0; j <= 96; j++) { var a2 = j / 96 * Math.PI * 2, dalga = olcek * 10 * Math.sin(a2 * 6 + Date.now() / 160); var rr = ic * 0.62 + (az ? 0 : dalga); g.lineTo(Math.cos(a2) * rr, Math.sin(a2) * rr); }
      g.closePath(); g.stroke();
      g.restore();
      EG.anim = az && d === 'hazir' ? null : requestAnimationFrame(ciz);
      if (az && d !== 'hazir') setTimeout(function () { if (!EG.anim) ciz(); }, 300);
    }
    if (EG.anim) cancelAnimationFrame(EG.anim);
    ciz();
  }
  /* Ayarlar → Egemen kartı: ücretsiz bulut adresi / anahtarı, telefon bağlama (QR), bağlı telefonlar */
  function egemenKarti() {
    var k = el('<div class="kart ic" data-g="ayar-egemen"><h2 style="font-size:16px;margin:0 0 6px">Egemen</h2>' +
      '<p class="soluk kucuk">Genel sorular ücretsiz buluta (Sunucu\'daki FreeLLMAPI) gider; kişisel bilgi içerenler yalnız Asıl bilgisayarda işlenir.</p>' +
      '<div class="anahtar"><span>Ücretsiz bulut</span><span id="egBulDurum" class="rozet">bakılıyor…</span></div>' +
      '<div class="anahtar"><span>Kullanılsın</span><label class="dugme-sw"><input type="checkbox" id="egBulAcik"><span></span></label></div>' +
      '<label class="kucuk soluk">Adres</label><input class="girdi" id="egBulAdres" autocomplete="off" spellcheck="false">' +
      '<label class="kucuk soluk">Birleşik anahtar (FreeLLMAPI panelindeki)</label><input class="girdi" id="egBulAnahtar" type="password" autocomplete="off" placeholder="değiştirmek için yazın">' +
      '<div class="dugmeler"><button class="dugme ana-d" id="egBulKaydet">Kaydet ve dene</button></div><hr>' +
      '<div class="anahtar"><span>Telefon uygulaması (Egemen)</span><button class="dugme" id="egTelBagla">Telefon bağla</button></div>' +
      '<div id="egCihazlar"></div></div>');
    function bulYaz(b) {
      var d = k.querySelector('#egBulDurum'); d.className = 'rozet ' + (b.acik ? 'yesil' : 'kirmizi'); d.textContent = b.acik ? 'çalışıyor' : (b.etkin ? 'ulaşılamıyor' : 'kapalı');
      k.querySelector('#egBulAcik').checked = !!b.etkin; k.querySelector('#egBulAdres').value = b.adres || '';
      k.querySelector('#egBulAnahtar').placeholder = b.anahtar_var ? 'kayıtlı (değiştirmek için yazın)' : 'yok';
    }
    function cihazYaz(l) {
      var c = k.querySelector('#egCihazlar'); c.innerHTML = '';
      if (!l.length) { c.appendChild(el('<p class="soluk kucuk">Bağlı telefon yok.</p>')); return; }
      l.forEach(function (x) {
        var s = el('<div class="anahtar"><span>' + h(x.ad) + '<br><span class="soluk kucuk">son: ' + h(x.son || 'hiç') + '</span></span><button class="dugme tehlike">Kaldır</button></div>');
        ikiDokunus(s.querySelector('button'), 'Emin misiniz?', function (ac) { api('POST', '/api/egemen/cihaz', { kaldir: x.id }).then(function (j) { cihazYaz(j.cihazlar); bildir('Telefonun erişimi kaldırıldı.'); }).catch(function (e) { ac(); hataGoster(e); }); });
        c.appendChild(s);
      });
    }
    api('GET', '/api/jarvis/ayar').then(function (j) { bulYaz(j.bulut); }).catch(function () {});
    api('GET', '/api/egemen/cihaz').then(function (j) { cihazYaz(j.cihazlar); }).catch(function () {});
    k.querySelector('#egBulKaydet').onclick = function () {
      var b = this; b.disabled = true;
      api('POST', '/api/jarvis/ayar', { etkin: k.querySelector('#egBulAcik').checked, adres: k.querySelector('#egBulAdres').value, anahtar: k.querySelector('#egBulAnahtar').value })
        .then(function (j) { k.querySelector('#egBulAnahtar').value = ''; bulYaz(j.bulut); bildir(j.bulut.acik ? 'Bulut çalışıyor.' : 'Kaydedildi ama buluta ulaşılamadı.', !j.bulut.acik); })
        .catch(hataGoster).then(function () { b.disabled = false; });
    };
    k.querySelector('#egTelBagla').onclick = function () {
      sor('Telefonun adı', 'Telefonum').then(function (ad) {
        if (ad === null) return;
        return Promise.all([api('POST', '/api/egemen/cihaz', { ad: ad }), qrYukle()]).then(function (r) {
          var j = r[0]; cihazYaz(j.cihazlar);
          pencere('<h3>Telefonu bağla</h3><p class="kucuk">Bu sayfa bağlayacağınız telefondaysa aşağıdaki düğmeye basın. Başka telefonsa Egemen uygulamasında <b>Modeller → + → Uzak sunucu</b> → QR simgesiyle bu kodu okutun.</p>' +
            (/Android/i.test(navigator.userAgent) ? '<div class="dugmeler"><a class="dugme ana-d" data-bu>Bu telefonu bağla</a><a class="dugme" data-yaz>Egemen Yaz\'ı bağla</a></div>' : '') +
            '<div class="eg-qr"></div><p class="soluk kucuk">Bu kod yalnız şimdi görünür. Telefon kaybolursa Ayarlar → Egemen\'den «Kaldır».</p>' +
            '<div class="dugmeler"><button class="dugme" data-k>Adresi kopyala</button><button class="dugme ana-d" data-t>Tamam</button></div>', function (p, kapat) {
            var q = qrcode(0, 'M'); q.addData(j.qr); q.make();
            p.querySelector('.eg-qr').innerHTML = q.createSvgTag({ cellSize: 5, margin: 3, scalable: true });
            p.querySelector('[data-k]').onclick = function () { panoya(j.qr); };
            var bu_ = p.querySelector('[data-bu]'); if (bu_) bu_.href = 'intent://bagla?q=' + encodeURIComponent(j.qr) + '#Intent;scheme=egemen;package=com.bilgin.egemen;end';
            var yz_ = p.querySelector('[data-yaz]'); if (yz_) yz_.href = 'intent://bagla?q=' + encodeURIComponent(j.qr) + '#Intent;scheme=egemenyaz;package=com.bilgin.yaz;end';
            p.querySelector('[data-t]').onclick = function () { kapat(null); };
          });
        });
      }).catch(hataGoster);
    };
    k.hidden = gizli('ayar-egemen');
    return k;
  }
  function qrYukle() {
    if (window.qrcode) return Promise.resolve();
    return new Promise(function (coz, red) { var s = document.createElement('script'); s.src = '/statik/qrcode.js?v=1'; s.onload = coz; s.onerror = function () { red(new Error('QR çizici yüklenemedi.')); }; document.head.appendChild(s); });
  }

  // ------------------------------------------------------------ 1.9 ASİSTAN («Bilgin Ekip»: Asıl bilgisayardaki yapay zekâ ekibi)
  /* İşletme sahibi 20.12.2026: telefondan söylerim, Asıl bilgisayarım yapar; yönetici işi uzmanlara böler, denetçi test eder, sonuç buraya gelir.
     Tehlikeli işlerde iki dokunuşla onay (irsaliyedeki gibi). Zorlanırsa danışma dosyası hazırlar; talimat dosyası buraya yüklenir. */
  var EKIP_TUR = [['otomatik', 'Otomatik'], ['kod', 'Kod'], ['bilgisayar', 'Bilgisayar'], ['belge', 'Belge'], ['not', 'Notlarım'], ['arastirma', 'Araştırma'], ['medya', 'Medya'], ['toplanti', 'Toplantı']];
  var EKIP_DURUM = { ek_bekliyor: ['📎', 'Ekler yükleniyor', 'mavi'], bekliyor: ['⏳', 'Sırada', 'mavi'], calisiyor: ['⚙️', 'Çalışıyor', 'mavi'], onay: ['🔐', 'Onay gerekiyor', 'sari'],
    dogrulandi: ['✅', 'Doğrulandı', 'yesil'], teslim: ['📦', 'Teslim · kesin testi yok', 'yesil'], kabul: ['👍', 'Kabul ettiniz', 'yesil'], cevap: ['💬', 'Cevaplandı', 'yesil'], dogrulanamadi: ['⚠️', 'Bitti ama doğrulanamadı', 'sari'], basarisiz: ['❌', 'Başarısız', 'kirmizi'],
    danisma: ['❓', 'Danışma gerekiyor', 'sari'], iptal: ['✋', 'İptal edildi', ''] };
  var ekipZ = null;
  function ikiDokunus(b, soru, f) {      /* ilk dokunuş «emin misiniz?», ikinci dokunuş kabul */
    var asil = b.innerHTML, z = null;
    b.onclick = function () {
      if (!b.dataset.emin) { b.dataset.emin = '1'; b.textContent = soru || 'Emin misiniz? Bir daha dokunun'; if (b.scrollIntoView) b.scrollIntoView({ block: 'nearest' }); z = setTimeout(function () { delete b.dataset.emin; b.innerHTML = asil; }, 4000); return; }
      clearTimeout(z); delete b.dataset.emin; b.innerHTML = asil; b.disabled = true; f(function () { b.disabled = false; });
    };
  }
  function ekipRozet(d) { var x = EKIP_DURUM[d] || ['', d, '']; return '<span class="rozet ' + x[2] + '">' + x[0] + ' ' + h(x[1]) + '</span>'; }
  function ekipCiz(isId) {
    clearTimeout(ekipZ);
    if (isId) return ekipIsCiz(+isId);
    ustBaslik('Asistan');
    var sn_ = SAYFA_NO;
    icerik.innerHTML = '';
    var dk = el('<div class="kart ic ekip-durum"><div class="ekip-satir ekip-ust"><b>Asıl bilgisayar</b><span id="ekD" class="soluk kucuk">bakılıyor…</span><span class="bosluk"></span>' +
      '<button class="dugme" id="ekUyan">Uyandır</button><button class="ikon-d" id="ekMenu" title="Asistan menüsü">' + ikon('uc') + '</button></div></div>');
    icerik.appendChild(dk);
    var yk = el('<div class="kart ic ekip-yeni"><textarea class="girdi" id="ekMetin" rows="3" placeholder="Ne yapılsın? Örnek: İndirilenler\'deki PDF\'leri aylara göre klasörle."></textarea>' +
      '<div class="cips" id="ekTur"></div><div class="cips ekip-sec"><button class="cip" id="ekKarsi" data-g="ekip-karsi">Karşı görüş</button><button class="cip" id="ekGece" data-g="ekip-gece">Geceye bırak</button><button class="cip" id="ekKritik" data-g="ekip-kritik">Kritik</button></div>' +
      '<div class="dugmeler"><span class="soluk kucuk" id="ekTurBilgi">Tür: Otomatik (yönetici kendisi seçer)</span><span class="bosluk"></span>' +
      '<label class="ikon-d" id="ekEkD" data-g="ekip-ek" title="Fotoğraf / dosya ekle">' + ikon('ek') + '<input type="file" multiple hidden id="ekDosya"></label>' +
      '<button class="ikon-d" id="ekMik" data-g="ekip-mikrofon" title="Sesle söyle">' + ikon('mikrofon') + '</button><button class="dugme ana-d" id="ekGonder">Gönder</button></div>' +
      '<div id="ekEkler" class="ekip-ekler"></div><div id="ekYuk" class="soluk kucuk" hidden></div>' +
      '<a class="kucuk" href="#tanitim" data-g="ekip-tanitim">Neler yapabilir? (örnekler ve videolar)</a></div>');
    icerik.appendChild(yk);
    if (!gizli('ekip-yapilanlar')) { var ypD = el('<div class="kart arac-sat tikla"><span class="k-ikon">' + ikon('resim', ' width="24" height="24"') + '</span><span class="ad"><b>Yapılanlar</b><div class="soluk kucuk">Egemen\'in yaptığı video, oyun, uygulama ve tasarımlar. Dokunup deneyin.</div></span></div>'); ypD.onclick = function () { location.hash = '#yapilanlar'; }; icerik.appendChild(ypD); }
    try { var tsl = sessionStorage.getItem('ekip_taslak'); if (tsl) { $('#ekMetin').value = tsl; sessionStorage.removeItem('ekip_taslak'); setTimeout(function () { $('#ekMetin').focus(); }, 50); } } catch (e) {}
    var tLink = yk.querySelector('[data-g="ekip-tanitim"]'); if (tLink) tLink.hidden = gizli('ekip-tanitim');
    var tur = 'otomatik', sec = { kritik: false, karsi: false, gece: false };
    var SEC_YAZI = { kritik: 'Kritik iş: iki ayrı çözüm denenir, testi geçen seçilir (daha uzun sürer)', karsi: 'Karşı görüş: kararınızı yazın; zayıf yerlerini dayanağıyla söyler', gece: 'Gece 22.00\'den sonra yapılır (ucuz elektrik saatleri)' };
    function turBilgi(son) { var t = EKIP_TUR.filter(function (x) { return x[0] === tur; })[0];
      $('#ekTurBilgi').textContent = son && sec[son] ? SEC_YAZI[son] : tur === 'toplanti' ? 'Toplantı: ses kaydını ekleyin; kararları, sözleri ve tarihleri çıkarır' : 'Tür: ' + t[1] + (tur === 'otomatik' ? ' (yönetici kendisi seçer)' : ''); }
    [['ekKritik', 'kritik'], ['ekKarsi', 'karsi'], ['ekGece', 'gece']].forEach(function (x) { $('#' + x[0]).onclick = function () { sec[x[1]] = !sec[x[1]]; this.classList.toggle('secili', sec[x[1]]); if (x[1] === 'karsi') $('#ekMetin').placeholder = sec.karsi ? 'Kararınızı yazın. Örnek: İkinci fırını alayım mı?' : 'Ne yapılsın?'; turBilgi(x[1]); }; });
    EKIP_TUR.forEach(function (t) {
      var c = el('<button class="cip' + (t[0] === tur ? ' secili' : '') + '">' + h(t[1]) + '</button>');
      c.onclick = function () { tur = t[0]; yk.querySelectorAll('#ekTur .cip').forEach(function (x) { x.classList.remove('secili'); }); c.classList.add('secili'); turBilgi(); };
      $('#ekTur').appendChild(c);
    });
    $('#ekMik').onclick = function () {
      var k = $('#ekMetin');
      sesleMetin(function (iyi, eski) { if (iyi && eski && k.value.indexOf(eski.trim()) >= 0) { k.value = k.value.replace(eski.trim(), iyi.trim()); bildir('Yazı büyük modelle düzeltildi.'); } })
        .then(function (t) { if (!t) return; k.value = (k.value.trim() ? k.value.trim() + ' ' : '') + t.trim(); k.focus(); });
    };
    var ekDosyalar = [];      /* 1.9: işe eklenecek fotoğraf / belge / video (Gönder'e basınca yüklenir) */
    function ekCiz() {
      var k = $('#ekEkler'); k.innerHTML = '';
      ekDosyalar.forEach(function (f, i) {
        var c = el('<span class="cip"><span></span><button title="Çıkar">×</button></span>');
        c.querySelector('span').textContent = f.name + ' · ' + boyutYaz(f.size);
        c.querySelector('button').onclick = function () { ekDosyalar.splice(i, 1); ekCiz(); };
        k.appendChild(c);
      });
    }
    $('#ekDosya').onchange = function () {
      Array.prototype.forEach.call(this.files, function (f) {
        if (ekDosyalar.length >= 12) return bildir('Bir işe en çok 12 ek.', true);
        if (f.size > 500 * 1024 * 1024) return bildir('«' + f.name + '» çok büyük (en çok 500 MB).', true);
        ekDosyalar.push(f);
      });
      this.value = ''; ekCiz();
    };
    function ekYukle(iid, f, i, n) {
      return new Promise(function (coz, red) {
        var x = new XMLHttpRequest(), y = $('#ekYuk');
        x.open('POST', '/api/ekip/is/' + iid + '/ek?ad=' + encodeURIComponent(f.name));
        x.setRequestHeader('X-Depo', '1');
        x.upload.onprogress = function (e) { if (e.lengthComputable && y) y.textContent = 'Ek ' + (i + 1) + '/' + n + ' yükleniyor… %' + Math.round(e.loaded / e.total * 100); };
        x.onload = function () { var j = {}; try { j = JSON.parse(x.responseText); } catch (e) {}
          if (x.status === 413) return red(new Error('«' + f.name + '» internet yolundan gönderilemeyecek kadar büyük (100 MB üstü). Ev ağındayken deneyin.'));
          if (!j.ok) return red(new Error(j.hata || 'Ek yüklenemedi (' + x.status + ').')); coz(); };
        x.onerror = function () { red(new Error('Bağlantı koptu; ek yüklenemedi.')); };
        x.send(f);
      });
    }
    $('#ekGonder').onclick = function () {
      var m = $('#ekMetin').value.trim();
      if (!m && tur === 'toplanti' && ekDosyalar.length) m = 'Bu toplantı kaydını özetle: kararlar, sözler, tarihler.';
      if (!m) return bildir('Ne yapılacağını yazın.', true);
      this.disabled = true; var b = this, ekl = ekDosyalar.slice(), y = $('#ekYuk');
      api('POST', '/api/ekip/isler', { metin: m, tur: tur, ek_var: ekl.length > 0, kritik: sec.kritik, karsi: sec.karsi, gece: sec.gece }).then(function (j) {
        if (!ekl.length) return j;
        y.hidden = false;
        var p = Promise.resolve();
        ekl.forEach(function (f, i) { p = p.then(function () { return ekYukle(j.id, f, i, ekl.length); }); });
        return p.then(function () { return api('POST', '/api/ekip/is/' + j.id, { islem: 'ekler_tamam' }); }).then(function () { return j; }, function (e) {
          return api('POST', '/api/ekip/is/' + j.id, { islem: 'iptal' }).catch(function () {}).then(function () { throw new Error(e.message + ' İş başlatılmadı; ekler sizde seçili duruyor, yeniden «Gönder»e basabilirsiniz.'); });
        });
      }).then(function (j) { $('#ekMetin').value = ''; ekDosyalar = []; ekCiz(); y.hidden = true; bildir(sec.gece ? 'İş geceye bırakıldı.' : 'İş sıraya alındı.'); location.hash = '#ekip/' + j.id; })
        .catch(function (e) { y.hidden = true; hataGoster(e); }).then(function () { b.disabled = false; });
    };
    var lk = el('<div class="kart ekip-liste"><div class="ic" style="padding:12px 16px 4px"><h2 style="font-size:16px;margin:0">İşler</h2></div><div id="ekL"></div></div>');
    icerik.appendChild(lk);
    var isci = null;
    $('#ekUyan').onclick = function () {
      var b = this; b.disabled = true;
      api('POST', '/api/ekip/uyandir', {}).then(function () { bildir('Uyandırma gönderildi. Bilgisayar 1–2 dakikada hazır olur.'); }).catch(hataGoster).then(function () { b.disabled = false; });
    };
    $('#ekMenu').onclick = function () {
      menu(this, [
        { ad: 'Asıl bilgisayarı bağla (eşleştirme kodu)', ikon: 'arti', f: ekipKodGoster },
        isci && isci.cevrimici ? { ad: 'Ekran kartını boşalt (oyun için)', ikon: 'simsek', g: 'ekip-komut', f: function () { ekipKomut('model_bosalt', 'Model kapatılıp ekran kartı boşaltılsın mı? Yeni iş gelince yeniden yüklenir.'); } } : null,
        isci && isci.cevrimici ? { ad: 'Modeli yeniden yükle', ikon: 'yedek', g: 'ekip-komut', f: function () { ekipKomut('model_yukle'); } } : null,
        isci && isci.cevrimici ? { ad: 'Asıl bilgisayarı uyut', ikon: 'ay', g: 'ekip-komut', f: function () { ekipKomut('uyu', 'Asıl bilgisayar uyusun mu? Çalışan iş varsa iş bitince uyumaz; «Uyandır» ile açılır.'); } } : null,
        isci ? { ad: 'Bağlantıyı kaldır: ' + isci.ad, ikon: 'cop', tehlike: true, f: function () { onayla('«' + isci.ad + '» bağlantısı kaldırılsın mı? İşçi bir daha iş alamaz; yeniden bağlamak için yeni kod gerekir.', true).then(function (e) { if (e) api('POST', '/api/ekip/isci/' + isci.id + '/sil', {}).then(function () { bildir('Kaldırıldı.'); ekipCiz(); }).catch(hataGoster); }); } } : null
      ]);
    };
    function yenile() {
      if (sn_ !== SAYFA_NO) return;
      Promise.all([api('GET', '/api/ekip/durum'), api('GET', '/api/ekip/isler')]).then(function (r) {
        if (sn_ !== SAYFA_NO) return;
        isci = r[0].isciler[0] || null;
        var d = $('#ekD');
        if (!isci) { d.innerHTML = 'bağlı değil — <a href="#" id="ekBagla">bağla</a>'; $('#ekBagla').onclick = function (e) { e.preventDefault(); ekipKodGoster(); }; $('#ekUyan').hidden = true; }
        else {
          var b_ = isci.bilgi || {};
          var md = b_.model_durum || 'hazır', calisan = b_.calisan_is;
          d.innerHTML = !isci.cevrimici ? '<span class="rozet">⚪ Kapalı</span>' :
            md !== 'hazır' ? '<span class="rozet sari">⏳ Açık · model: ' + h(md.slice(0, 60)) + '</span>' :
            '<span class="rozet yesil">🟢 Hazır</span>' + (calisan ? ' <span class="soluk kucuk">iş #' + h(calisan) + ' yapılıyor</span>' : (b_.model ? ' <span class="soluk kucuk ekip-model">' + h(b_.model) + '</span>' : '')) + (b_.teftis ? ' <span class="soluk kucuk" title="Takılmaları kendisi bulup çözer">' + (b_.teftis.acik ? '· Teftiş açık' + (b_.teftis.cozulen ? ' (' + (+b_.teftis.cozulen) + ' çözdü)' : '') : '· Teftiş kapalı') + '</span>' : '');
          $('#ekUyan').hidden = isci.cevrimici || !isci.mac;
        }
        var l = $('#ekL'); l.innerHTML = '';
        if (!r[1].isler.length) l.appendChild(el('<p class="soluk" style="padding:0 16px 14px">Henüz iş yok. Yukarıya ne yapılacağını yazın.</p>'));
        r[1].isler.forEach(function (x) {
          var s = el('<button class="ekip-is"><div class="m"><div class="b"></div><div class="soluk kucuk">' + zamanYaz(x.olusturma) + (x.deneme ? ' · ' + (x.deneme + 1) + '. deneme' : '') + (x.zaman && x.durum === 'bekliyor' ? ' · 🌙 ' + saat(x.zaman) + '\'da başlar' : '') + (x.kaynak === 'telegram' ? ' · Telegram\'dan' : x.kaynak === 'zamanli' ? ' · zamanlanmış' : '') + '</div></div>' + ekipRozet(x.bekleyen_onay ? 'onay' : x.durum) + '</button>');
          s.querySelector('.b').textContent = x.metin.split('\n')[0];
          s.onclick = function () { location.hash = '#ekip/' + x.id; };
          l.appendChild(s);
        });
        ekipZ = setTimeout(yenile, 5000);
      }).catch(function (e) { hataGoster(e); ekipZ = setTimeout(yenile, 15000); });
    }
    gizlilikUygula(icerik);
    yenile();
  }
  function ekipKomut(k, soru) {
    var git = function () { api('GET', '/api/ekip/durum').then(function (d) { var i = d.isciler[0]; if (!i) throw new Error('Bağlı bilgisayar yok.');
      return api('POST', '/api/ekip/isci/' + i.id + '/komut', { komut: k }); }).then(function (j) { bildir(j.metin + ' (20 sn içinde)'); }).catch(hataGoster); };
    if (soru) onayla(soru).then(function (e) { if (e) git(); }); else git();
  }
  function ekipKodGoster() {
    api('POST', '/api/ekip/kod', {}).then(function (j) {
      pencere('<h3>Asıl bilgisayarı bağla</h3><p>Asıl bilgisayardaki kurulum bu kodu sorduğunda yazın:</p><p class="ekip-kod">' + h(j.kod.slice(0, 4) + ' ' + j.kod.slice(4)) + '</p>' +
        '<p class="soluk kucuk">Kod ' + j.gecerlilik_dk + ' dakika geçerli ve tek kullanımlık.</p><div class="dugmeler"><button class="dugme ana-d" data-t>Tamam</button></div>',
        function (p, kapat) { p.querySelector('[data-t]').onclick = function () { kapat(true); }; });
    }).catch(hataGoster);
  }
  function ekipIsCiz(iid) {
    ustBaslik('İş #' + iid, function () { location.hash = '#ekip'; });
    var sn_ = SAYFA_NO, son = 0, ilk = true, ilkEk = true;
    icerik.innerHTML = '';
    var ust = el('<div class="kart ic"><div class="ekip-satir"><span id="eiD"></span><span class="bosluk"></span><button class="dugme" id="eiIptal">Durdur</button><button class="dugme" id="eiHemen" hidden>Beklemeden başlat</button><button class="dugme" id="eiYeniden" hidden>Yeniden dene</button></div><div class="ekip-metin" id="eiM"></div></div>');
    var onaylar = el('<div id="eiOnay"></div>');
    var sonuc = el('<div class="kart ic" id="eiSonuc" hidden><div class="ekip-satir" style="margin-bottom:8px"><h2 style="font-size:16px;margin:0">Sonuç</h2><span class="bosluk"></span><button class="dugme kucuk" id="eiDinle" data-g="ekip-dinle">🔊 Dinle</button></div><div class="ekip-metin ekip-md" id="eiS"></div><div id="eiDos"></div><div id="eiDog"></div>' +
      '<div class="dugmeler" id="eiKabulD" hidden><span class="bosluk"></span><button class="dugme ana-d" id="eiKabul" data-g="ekip-sonuc-kabul">👍 Kabul ediyorum</button></div></div>');
    /* 2.0.2: kabul listesi — iş bunlara göre denetlenir. Kullanıcı satır satır düzeltebilir (sonraki denetim yeni listeyle). */
    var kab = el('<div class="kart ic" id="eiKab" hidden><div class="ekip-satir"><h2 style="font-size:16px;margin:0">Kabul listesi</h2><span class="bosluk"></span>' +
      '<button class="dugme" id="eiKabDuz" data-g="ekip-kabul-duzelt">Düzelt</button></div><p class="soluk kucuk" style="margin:4px 0 8px">İş bu maddelere göre denetlenir.</p><div id="eiKabL"></div>' +
      '<div id="eiKabF" hidden><textarea class="girdi" id="eiKabT" rows="6" placeholder="Her satıra bir madde"></textarea><div class="dugmeler"><button class="dugme" id="eiKabVaz">Vazgeç</button><span class="bosluk"></span><button class="dugme ana-d" id="eiKabKay">Kaydet</button></div></div></div>');
    var dan = el('<div class="kart ic" id="eiDan" hidden><h2 style="font-size:16px;margin:0 0 6px">❓ Danışma</h2><p class="soluk kucuk">Asistan bu işte zorlandı. Danışma dosyasını indirip Claude\'a ya da Gemini\'ye verin; gelen talimat dosyasını aşağıya yapıştırın ya da yükleyin.</p>' +
      '<div class="dugmeler"><a class="dugme" id="eiDanIndir">⬇ Danışma dosyasını indir</a></div><textarea class="girdi" id="eiTal" rows="5" placeholder="Talimat dosyasının içeriğini buraya yapıştırın"></textarea>' +
      '<div class="dugmeler"><label class="dugme">📎 .md dosyası seç<input type="file" accept=".md,.txt,text/markdown,text/plain" id="eiTalDosya" hidden></label><span class="bosluk"></span><button class="dugme ana-d" id="eiTalGonder">Talimatı uygula</button></div></div>');
    var olay = el('<div class="kart"><div class="ic" style="padding:12px 16px 4px"><h2 style="font-size:16px;margin:0">Adımlar</h2></div><div class="ekip-olaylar" id="eiO"></div></div>');
    var ekk = el('<div class="kart ic" id="eiEk" hidden><h2 style="font-size:16px;margin:0 0 4px">Eklediğiniz dosyalar</h2><div id="eiEkL"></div></div>');
    [ust, ekk, onaylar, sonuc, kab, dan, olay].forEach(function (x) { icerik.appendChild(x); });
    gizlilikUygula(icerik);
    var KAB_IKON = { kesin_gecti: '✅', kapsandi: '✅', destek_gecti: '☑️', denetci_gecti: '☑️', kesin_kaldi: '❌', denetci_kaldi: '❌', belirsiz: '❔', kanitsiz: '⏳' };
    var KAB_AD = { kesin_gecti: 'kesin kontrolle', kapsandi: 'sizin testinizle', destek_gecti: 'komutla doğrulandı', denetci_gecti: 'denetçi uygun buldu', kesin_kaldi: 'kontrolden geçmedi', denetci_kaldi: 'denetçi eksik buldu', belirsiz: 'denetçiler anlaşamadı — bakın', kanitsiz: 'bekliyor' };
    var kabMetin = '';
    $('#eiKabDuz').onclick = function () { $('#eiKabT').value = kabMetin; $('#eiKabF').hidden = false; $('#eiKabDuz').hidden = true; };
    $('#eiKabVaz').onclick = function () { $('#eiKabF').hidden = true; $('#eiKabDuz').hidden = gizli('ekip-kabul-duzelt'); };
    ikiDokunus($('#eiKabKay'), 'Emin misiniz? Kaydetmek için bir daha dokunun', function (bit) { api('POST', '/api/ekip/is/' + iid, { islem: 'kabul_duzelt', metin: $('#eiKabT').value }).then(function () { bildir('Kabul listesi kaydedildi; sonraki denetim yeni listeyle yapılır.'); $('#eiKabF').hidden = true; $('#eiKabDuz').hidden = gizli('ekip-kabul-duzelt'); yenile(); }).catch(hataGoster).then(bit); });
    ikiDokunus($('#eiKabul'), 'Emin misiniz? Kabul etmek için bir daha dokunun', function (bit) { api('POST', '/api/ekip/is/' + iid, { islem: 'sonucu_kabul' }).then(function () { bildir('Sonucu kabul ettiniz.'); yenile(); }).catch(hataGoster).then(bit); });
    $('#eiDanIndir').href = '/api/ekip/is/' + iid + '/danisma.md';
    $('#eiTalDosya').onchange = function () { var f = this.files[0]; if (!f) return; var r = new FileReader(); r.onload = function () { $('#eiTal').value = r.result; }; r.readAsText(f); };
    $('#eiTalGonder').onclick = function () { var t = $('#eiTal').value.trim(); if (!t) return bildir('Talimat boş.', true); api('POST', '/api/ekip/is/' + iid, { islem: 'talimat', talimat: t }).then(function () { bildir('Talimat yüklendi; iş yeniden sıraya alındı.'); $('#eiTal').value = ''; yenile(); }).catch(hataGoster); };
    ikiDokunus($('#eiIptal'), 'Emin misiniz? Durdurmak için bir daha dokunun', function (bit) { api('POST', '/api/ekip/is/' + iid, { islem: 'iptal' }).then(function () { bildir('Durdurma istendi.'); yenile(); }).catch(hataGoster).then(bit); });
    $('#eiHemen').onclick = function () { api('POST', '/api/ekip/is/' + iid, { islem: 'hemen' }).then(function () { bildir('Başlatılıyor.'); yenile(); }).catch(hataGoster); };
    var dinleMetin = '', okuyor = false, kayitSes = null;
    $('#eiDinle').onclick = function () {
      var b = this; if (!window.speechSynthesis) return bildir('Bu tarayıcı seslendirme yapamıyor.', true);
      if (okuyor) { speechSynthesis.cancel(); okuyor = false; b.textContent = '🔊 Dinle'; return; }
      var ses = (speechSynthesis.getVoices() || []).filter(function (v) { return /^tr/i.test(v.lang); })[0], l = (window.Okunus ? Okunus.cevir(dinleMetin) : dinleMetin).match(/[^.!?…\n]+[.!?…]*/g) || [];
      if (!l.length) return; speechSynthesis.cancel(); okuyor = true; b.textContent = '⏹ Durdur';
      l.forEach(function (p, i) { var u = new SpeechSynthesisUtterance(p.trim()); u.lang = 'tr-TR'; if (ses) u.voice = ses; if (i === l.length - 1) u.onend = u.onerror = function () { okuyor = false; b.textContent = '🔊 Dinle'; }; speechSynthesis.speak(u); });
    };
    $('#eiYeniden').onclick = function () { api('POST', '/api/ekip/is/' + iid, { islem: 'yeniden' }).then(function () { bildir('Yeniden sıraya alındı.'); yenile(); }).catch(hataGoster); };
    function yenile() {
      if (sn_ !== SAYFA_NO) return;
      api('GET', '/api/ekip/is/' + iid + '?sonra=' + son).then(function (j) {
        if (sn_ !== SAYFA_NO) return;
        var x = j.is, bekleyen = x.onaylar.filter(function (o) { return o.durum === 'bekliyor'; });
        $('#eiD').innerHTML = ekipRozet(bekleyen.length ? 'onay' : x.durum) + ' <span class="soluk kucuk">' + h((EKIP_TUR.filter(function (t) { return t[0] === x.tur; })[0] || ['', x.tur])[1]) + '</span>';
        if (ilk) { $('#eiM').textContent = x.metin; ilk = false; }
        var bitti = ['dogrulandi', 'teslim', 'cevap', 'dogrulanamadi', 'kabul', 'basarisiz', 'danisma', 'iptal'].indexOf(x.durum) >= 0;
        var mo = null; try { mo = x.motor ? JSON.parse(x.motor) : null; } catch (e) { mo = null; }
        var kl = (mo && mo.maddeler && mo.maddeler.length) ? mo.maddeler : null;
        if (!kl) { try { kl = x.kabul ? JSON.parse(x.kabul) : null; } catch (e) { kl = null; } }
        if (kl && kl.length) {
          $('#eiKab').hidden = gizli('ekip-kabul');
          var kk = $('#eiKabL'); kk.innerHTML = '';
          kl.forEach(function (m) {
            var r = el('<div class="ekip-madde"><span class="ekip-madde-i"></span><span class="ekip-madde-m"><b></b> <span></span><br><span class="soluk kucuk"></span></span></div>');
            r.querySelector('.ekip-madde-i').textContent = KAB_IKON[m.durum] || '⏳';
            r.querySelector('b').textContent = m.no; r.querySelectorAll('.ekip-madde-m > span')[0].textContent = m.metin;
            r.querySelectorAll('.ekip-madde-m > span')[1].textContent = (KAB_AD[m.durum] || '') + (m.kanit ? ' · ' + m.kanit : '');
            kk.appendChild(r);
          });
          kabMetin = x.kabul_duzeltme || kl.map(function (m) { return m.metin; }).join('\n');
        }
        $('#eiKabulD').hidden = !(x.durum === 'dogrulanamadi' || x.durum === 'teslim') || gizli('ekip-sonuc-kabul');
        $('#eiIptal').hidden = bitti; $('#eiYeniden').hidden = !bitti; $('#eiHemen').hidden = !(x.durum === 'bekliyor' && x.zaman);
        var ok = $('#eiOnay'); ok.innerHTML = '';
        bekleyen.forEach(function (o) {
          var k = el('<div class="kart ic ekip-onay"><b>🔐 Onay gerekiyor</b><p class="ekip-metin"></p><p class="soluk kucuk ekip-metin"></p><div class="dugmeler"><button class="dugme ana-d">Onayla</button><button class="dugme">Reddet</button></div></div>');
          k.querySelectorAll('p')[0].textContent = o.soru; k.querySelectorAll('p')[1].textContent = o.ayrinti || '';
          var bt = k.querySelectorAll('button');
          ikiDokunus(bt[0], 'Emin misiniz? Onaylamak için bir daha dokunun', function (bit) { api('POST', '/api/ekip/onay/' + o.id, { evet: true }).then(function () { bildir('Onaylandı.'); yenile(); }).catch(hataGoster).then(bit); });
          bt[1].onclick = function () { api('POST', '/api/ekip/onay/' + o.id, { evet: false }).then(function () { bildir('Reddedildi.'); yenile(); }).catch(hataGoster); };
          ok.appendChild(k);
        });
        if (x.sonuc || x.dogrulama) {
          $('#eiSonuc').hidden = false;
          if ($('#eiS').dataset.m !== (x.sonuc || '')) {
            $('#eiS').dataset.m = x.sonuc || ''; $('#eiS').innerHTML = mdYaz(x.sonuc);
            var sk = (x.ekler || []).filter(function (d) { return /\.(mp3|m4a|wav|ogg|opus|aac|flac|amr|mp4|webm|mov)$/i.test(d.ad); })[0];
            if (x.tur === 'toplanti' && sk) {      /* dakikaya dokununca kaydın orası çalar */
              kayitSes = el('<audio controls preload="none" class="ekip-ses"></audio>'); kayitSes.src = '/api/ekip/is/' + iid + '/ek/' + encodeURIComponent(sk.ad); $('#eiS').prepend(kayitSes);
              $('#eiS').querySelectorAll('li').forEach(function (li) { li.innerHTML = li.innerHTML.replace(/ · (?:(\d+):)?(\d{1,2}):(\d{2})$/, function (t, s, d, n) { return ' <button class="cip ekip-an" data-sn="' + ((+s || 0) * 3600 + d * 60 + +n) + '">▶ ' + t.slice(3) + '</button>'; }); });
              $('#eiS').onclick = function (e) { var b = e.target.closest('.ekip-an'); if (b) { kayitSes.currentTime = Math.max(0, +b.dataset.sn - 1); kayitSes.play().catch(function () { bildir('Kayıt çalınamadı.', true); }); } };
            }
          }
          dinleMetin = (mo && mo.ozet) || x.sonuc || ''; $('#eiDinle').hidden = !x.sonuc || !window.speechSynthesis || gizli('ekip-dinle');
          $('#eiDog').innerHTML = x.dogrulama ? '<details><summary class="soluk kucuk">Doğrulama kanıtı</summary><pre class="ekip-kanit"></pre></details>' : '';
          if (x.dogrulama) $('#eiDog pre').textContent = x.dogrulama;
        }
        if (ilkEk && (x.ekler || []).length) {
          ilkEk = false; $('#eiEk').hidden = false;
          x.ekler.forEach(function (d) {
            var a = el('<a class="ekip-dosya">' + ikon('ek', ' width="16" height="16"') + '<span></span><span class="soluk kucuk"></span></a>');
            a.href = '/api/ekip/is/' + iid + '/ek/' + encodeURIComponent(d.ad);
            a.querySelectorAll('span')[0].textContent = d.ad; a.querySelectorAll('span')[1].textContent = boyutYaz(d.boyut);
            $('#eiEkL').appendChild(a);
          });
        }
        var dk = $('#eiDos'); dk.innerHTML = '';
        (x.dosyalar || []).forEach(function (d) {      /* işin ürettiği dosyalar: dokununca telefona iner */
          var a = el('<a class="ekip-dosya">' + ikon('indir', ' width="16" height="16"') + '<span></span><span class="soluk kucuk"></span></a>');
          a.href = '/api/ekip/is/' + iid + '/dosya/' + encodeURIComponent(d.ad);
          if (/\.(glb|stl)$/i.test(d.ad)) a.onclick = function (e) { e.preventDefault(); izle3({ ad: d.ad, yol: d.ad }, a.href + '?a=1'); };      /* 2.1: 3 boyutlu dosya telefonda döner */
          a.querySelectorAll('span')[0].textContent = d.ad; a.querySelectorAll('span')[1].textContent = boyutYaz(d.boyut);
          dk.appendChild(a);
          if (/\.(png|jpe?g|webp)$/i.test(d.ad)) { var g_ = el('<a class="ekip-onizle"><img alt="" loading="lazy"></a>'); g_.href = a.href; g_.querySelector('img').src = a.href; g_.querySelector('img').alt = d.ad; dk.appendChild(g_); }
          if (/\.html?$/i.test(d.ad) && bitti && !gizli('ekip-uygulama')) { var u_ = el('<button class="dugme ana-d ekip-uy">Uygulama olarak ekle</button>'); u_.onclick = function () { u_.disabled = true; api('POST', '/api/uygulama', { is_id: iid, dosya: d.ad }).then(function (j_) { bildir(j_.guncellendi ? 'Uygulama yenilendi; kayıtlarınız duruyor.' : 'Uygulamalarım\'a eklendi.'); location.hash = '#uygulama/' + j_.id; }).catch(function (e) { u_.disabled = false; hataGoster(e); }); }; dk.appendChild(u_); }
        });
        $('#eiDan').hidden = !(x.danisma && (x.durum === 'danisma' || x.durum === 'basarisiz'));
        var ol = $('#eiO');
        x.olaylar.forEach(function (o) {
          son = Math.max(son, o.id);
          var r = el('<div class="ekip-olay"><span class="soluk kucuk">' + saat(o.zaman) + '</span><span class="m"></span></div>');
          r.querySelector('.m').textContent = o.metin; ol.appendChild(r);
        });
        if (!bitti) ekipZ = setTimeout(yenile, 3000);
      }).catch(function (e) { hataGoster(e); ekipZ = setTimeout(yenile, 15000); });
    }
    yenile();
  }

  // ------------------------------------------------------------ 1.8 VİDEO (işletme sahibi 17.12.2026 08:27–08:32)
  /* Keşfet (her seferinde görülmemiş videolar, bütün kaynaklar), Kısa (dikey kısa videolar), Ara (bütün kaynaklarda), Canlı TV, Favoriler.
     Yalnız yönetici görür. Kaynaklar: YouTube, Dailymotion, Vimeo, Internet Archive, NASA, Wikimedia, PeerTube. Telefonda tek sütun. */
  var VKAT = ['Bilim', 'Yapay zekâ', 'Teknoloji', 'Uzay', 'Doğa', 'Tarih', 'Gezi', 'Yemek', 'Usta işi', 'Müzik', 'Kısa film', 'Sanat', 'İş ve para', 'Sağlık', 'Düşünce', 'Spor', 'Otomobil', 'Komedi', 'Film', 'Dinlendirici'];
  var VKAYNAK = [['hepsi', 'Bütün kaynaklar'], ['yt', 'YouTube'], ['kanal', 'YouTube kanalları'], ['ia', 'Internet Archive'], ['nasa', 'NASA'], ['wm', 'Wikimedia'], ['pt', 'PeerTube']];
  var VSUZ = [['video', 'En uygun'], ['tarih', 'En yeni önce'], ['bugun', 'Bugün yüklenen'], ['yeni', 'Bu hafta'], ['trend', 'Bu haftanın trendi'], ['uzun', 'Uzun (20 dk+)'], ['izlenen', 'En çok izlenen'], ['canli', 'Canlı']];
  var VD = { q: '', suzgec: 'video', kaynak: 'hepsi', sonuc: [], devam: null, ulke: 'TR', tur: '', tvq: '', fav: [], gecmis: [], favYuklendi: false,
    kat: '', kliste: [], kisa: [], ki: 0, kkat: '' };
  var ULKE_AD = null;
  try { ULKE_AD = new Intl.DisplayNames(['tr'], { type: 'region' }); } catch (e) {}
  function ulkeAd(k) { if (k === 'HEPSI') return 'Bütün dünya'; try { return (ULKE_AD && ULKE_AD.of(k)) || k; } catch (e) { return k; } }
  /* 1.8.3: arama geçmişi, albümler, «geçmişi kaydet» ayarları sunucudaki kişisel kayıttan */
  function vBenimAl(j) { VD.fav = j.favoriler || []; VD.gecmis = j.gecmis || []; VD.aramalar = j.aramalar || []; VD.albumler = j.albumler || []; VD.kanallarim = j.kanallar || []; VD.ayar = j.ayar || { gecmis_kaydet: true, arama_kaydet: true }; return j; }
  function vBenimIs(g) { return api('POST', '/api/video/benim', g).then(vBenimAl); }
  function vAramaKaydet(q) { q = (q || '').trim(); if (q.length < 2 || (VD.ayar && VD.ayar.arama_kaydet === false)) return; vBenimIs({ islem: 'arama-ekle', q: q }).catch(function () {}); }
  function vFavMi(o) { return VD.fav.some(function (x) { return x.tur === o.tur && x.id === o.id; }); }
  function vBenimYukle() { return api('GET', '/api/video/benim').then(function (j) { vBenimAl(j); VD.favYuklendi = true; return j; }); }
  // 1.8.2: dil tercihi (Türkçe öncelikli / Karışık); bu cihazda hatırlanır
  function vDil() { try { return localStorage.getItem('depo_v_dil') === 'karisik' ? 'karisik' : 'tr'; } catch (e) { return 'tr'; } }
  function vDilDugme(yenile) {
    var b = el('<button class="dugme" title="Videoların dili">' + (vDil() === 'tr' ? 'Dil: Türkçe' : 'Dil: Karışık') + '</button>');
    b.onclick = function () { try { localStorage.setItem('depo_v_dil', vDil() === 'tr' ? 'karisik' : 'tr'); } catch (e) {} yenile(); };
    return b;
  }
  function vKalite() { try { return localStorage.getItem('depo_v_kalite') || 'oto'; } catch (e) { return 'oto'; } }
  function vAnahtar(o) { return o.tur + ':' + o.id; }

  function videoCiz(p) {
    var sekme = ['kisa', 'muzik', 'ara', 'tv', 'benim', 'kanal'].indexOf(p[0]) >= 0 ? p[0] : 'kesfet';
    ustBaslik('Video');
    icerik.innerHTML = '<div class="v-sekme">' + [['kesfet', 'Keşfet', 'simsek'], ['kisa', 'Kısa', 'video'], ['muzik', 'Müzik', 'muzik'], ['ara', 'Ara', 'ara'], ['tv', 'Canlı TV', 'tv'], ['benim', 'Favoriler', 'yildiz']].map(function (s) {
      return '<button data-s="' + s[0] + '" class="' + (sekme === s[0] ? 'secili' : '') + '">' + ikon(s[2]) + '<span>' + s[1] + '</span></button>';
    }).join('') + '</div><div id="vIc"></div>';
    icerik.querySelectorAll('.v-sekme button').forEach(function (b) {
      b.onclick = function () { location.hash = '#video' + (b.dataset.s === 'kesfet' ? '' : b.dataset.s === 'ara' && VD.q ? '/ara/' + encodeURIComponent(VD.q) : '/' + b.dataset.s); };
    });
    if (!VD.favYuklendi) vBenimYukle().catch(function () {});
    kisaDurdur();
    if (sekme === 'kesfet') return vKesfetCiz();
    if (sekme === 'kisa') return vKisaCiz();
    if (sekme === 'muzik') return vMuzikCiz();
    if (sekme === 'tv') return vTvCiz();
    if (sekme === 'benim') return vBenimCiz();
    if (sekme === 'kanal') return vKanalCiz(p[1] || '');
    var q = p.slice(1).join('/');
    if (q) { $('#araGirdi').value = q; if (q !== VD.q) { VD.q = q; VD.sonuc = []; VD.devam = null; } }
    else { VD.q = ''; VD.sonuc = []; VD.devam = null; }      /* 1.8.3: «#video/ara» = boş arama → son aramalarım */
    vAraCiz();
  }
  /* 1.8.4 (işletme sahibi 18.12 07:48: «kategorileri seçmek zor; dokununca aşağı açılsın, elimle kaydırıp seçeyim»): yana kayan düğme şeridi
     yerine tek düğme («Konu: Karışık ▾»); dokununca alttan liste açılır, aşağı kaydırılarak seçilir. */
  function vCipler(kutu, liste, secili, sec, etiket) {
    var su = liste.filter(function (s) { return s[0] === secili; })[0] || liste[0];
    var b = el('<button class="v-secici"><span class="v-secici-et">' + h(etiket || 'Seçim') + '</span><b>' + h(su ? String(su[1]).split(' (')[0] : '') + '</b><span class="v-secici-ok">▾</span></button>');
    b.onclick = function () { altListe(etiket || 'Seçin', liste, secili, sec); };
    kutu.appendChild(b);
  }
  function altListe(baslik, liste, secili, sec) {
    var p = el('<div class="alt-perde"><div class="alt-liste" role="dialog" aria-label="' + h(baslik) + '"><div class="alt-ust"><h3>' + h(baslik) + '</h3>' +
      '<button class="yuvarlak" title="Kapat" aria-label="Kapat">' + ikon('kapat') + '</button></div><div class="alt-ic"></div></div></div>');
    var ic = p.querySelector('.alt-ic');
    function kapat() { p.remove(); document.removeEventListener('keydown', esc); }
    function esc(e) { if (e.key === 'Escape') kapat(); }
    liste.forEach(function (s_) {
      var r = el('<button class="alt-sat' + (secili === s_[0] ? ' secili' : '') + '"><span>' + h(String(s_[1]).split(' (')[0]) + (String(s_[1]).indexOf(' (') > 0 ? '<small class="alt-acik">' + h(String(s_[1]).slice(String(s_[1]).indexOf(' (') + 2).replace(/\)$/, '')) + '</small>' : '') + '</span>' + (secili === s_[0] ? '<b>✓</b>' : '') + '</button>');
      r.onclick = function () { kapat(); if (secili !== s_[0]) sec(s_[0]); };
      ic.appendChild(r);
    });
    p.onclick = function (e) { if (e.target === p) kapat(); };
    p.querySelector('.alt-ust .yuvarlak').onclick = kapat;
    document.addEventListener('keydown', esc);
    document.body.appendChild(p);
    var se = ic.querySelector('.secili'); if (se) se.scrollIntoView({ block: 'center' });
  }
  function vKart(o) {
    var c = el('<button class="v-kart' + (o.dikey ? ' dikey' : '') + '">' +
      '<span class="v-resim' + (o.tur === 'tv' ? ' tv-resim' : '') + '">' + (o.resim || o.logo ? '<img loading="lazy" alt="" referrerpolicy="no-referrer" src="' + h(o.resim || o.logo) + '">' : '') +
      (o.kaynak ? '<i class="v-kaynak">' + h(o.kaynak) + '</i>' : '') +
      (o.canli || o.tur === 'tv' ? '<i class="v-rozet canli">CANLI</i>' : (o.sure ? '<i class="v-rozet">' + h(o.sure) + '</i>' : '')) + '</span>' +
      '<span class="v-bilgi"><b>' + h(o.baslik) + '</b><small>' + h(o.tur === 'tv' ? ulkeAd(o.ulke || '') : [o.kanal, o.izlenme, o.zaman].filter(Boolean).join(' · ')) + '</small></span></button>');
    var im = c.querySelector('img'); if (im) im.onerror = function () { im.remove(); };
    c.onclick = function () { vOynat(o); };
    return c;
  }

  // ---- keşfet: her seferinde görülmemiş videolar
  /* 1.8.4 (işletme sahibi 18.12 07:52): «ilk başta trend videolar; bir tıkla ilgi çekici / yeni / eski; hangisi ilk gelsin ben ayarlayayım» —
     seçilen sıra bir sonraki açılışta da ilk gelir (sunucuda saklı, telefon / tablet aynı). */
  var VSIRA = [['trend', '🔥 Trendler (bu hafta en çok izlenen)'], ['yeni', '🆕 En yeniler (bugün yüklenen)'], ['ilgi', '✨ İlgi çekici (karışık)'], ['klasik', '📼 Klasikler (tüm zamanlar)']];
  function vSira() {
    if (VD.sira) return VD.sira;
    if (VD.ayar && VD.ayar.kesfet_sira) return VD.ayar.kesfet_sira;
    try { return localStorage.getItem('depo_v_sira') || 'trend'; } catch (e) { return 'trend'; }
  }
  function vKesfetCiz() {
    var k = $('#vIc');
    if (!VD.sira && !VD.favYuklendi && !VD._siraBekledi) {      /* 1.8.4: ilk sıra sunucudaki ayardan (başka cihazda seçilen de geçerli); en çok 1,5 sn beklenir */
      VD._siraBekledi = true; k.innerHTML = '<p class="soluk v-ipucu">Yeni videolar aranıyor…</p>';
      var bitti = false, devam = function () { if (bitti) return; bitti = true; if ($('#vIc') === k) vKesfetCiz(); };
      vBenimYukle().then(devam, devam); setTimeout(devam, 1500); return;
    }
    k.innerHTML = '<div class="v-secim-satir"><div class="v-cips" id="vSira"></div><div class="v-cips" id="vKat"></div></div><div class="dugmeler v-ust-d"><button class="dugme ana-d" id="vYeni">🔄 Yeni videolar getir</button>' +
      '<span class="soluk kucuk">Gördükleriniz bir daha gelmez.</span></div><div id="vSonuc"></div>';
    vCipler($('#vSira'), VSIRA, vSira(), function (x) {
      VD.sira = x; VD.kliste = []; try { localStorage.setItem('depo_v_sira', x); } catch (e) {}
      vBenimIs({ islem: 'ayar', ad: 'kesfet_sira', deger: x }).catch(function () {});
      vKesfetCiz();
    }, 'Sıra');
    vCipler($('#vKat'), [['', 'Karışık']].concat(VKAT.map(function (x) { return [x, x]; })), VD.kat, function (x) { VD.kat = x; VD.kliste = []; vKesfetCiz(); }, 'Konu');
    $('#vYeni').onclick = function () { VD.kliste = []; vKesfetGetir(false); scrollTo(0, 0); };
    $('#vYeni').parentNode.insertBefore(vDilDugme(function () { VD.kliste = []; vKesfetCiz(); }), $('#vYeni').nextSibling);
    if (VD.kliste.length) vKesfetListe(); else vKesfetGetir(false);
  }
  function vKesfetGetir(ekle) {
    var s = $('#vSonuc'); if (!s) return;
    if (!ekle) s.innerHTML = '<p class="soluk v-ipucu">Yeni videolar aranıyor…</p>';
    var kat = VD.kat, sr = vSira();
    return api('GET', '/api/video/kesfet?dil=' + vDil() + '&sira=' + sr + '&kat=' + encodeURIComponent(kat)).then(function (j) {
      if (kat !== VD.kat || sr !== vSira()) return;
      VD.kliste = ekle ? VD.kliste.concat(j.sonuc) : j.sonuc;
      if ($('#vKat')) vKesfetListe(ekle && !j.sonuc.length);
    }).catch(function (e) { if ($('#vSonuc') && !ekle) $('#vSonuc').innerHTML = '<div class="bos">' + ikon('video') + '<p>' + h(e.message) + '</p></div>'; else hataGoster(e); });
  }
  function vKesfetListe(bitti) {
    var s = $('#vSonuc'); if (!s) return; s.innerHTML = '';
    if (!VD.kliste.length) { s.innerHTML = '<div class="bos">' + ikon('video') + '<p>Şu an yeni video bulunamadı. Başka bir konu seçin ya da birazdan yeniden deneyin.</p></div>'; return; }
    var g = el('<div class="v-izgara"></div>');
    VD.kliste.forEach(function (o) { g.appendChild(vKart(o)); });
    s.appendChild(g);
    var d = el('<div class="v-daha"><button class="dugme">' + (bitti ? 'Bu konuda yenisi kalmadı' : 'Daha fazla getir') + '</button></div>');
    d.firstChild.disabled = !!bitti;
    d.firstChild.onclick = function () { d.firstChild.disabled = true; d.firstChild.textContent = 'Getiriliyor…'; vKesfetGetir(true); };
    s.appendChild(d);
  }

  // ---- 1.8.2 MÜZİK (işletme sahibi 18.12 01:23): kategoriler (türkü, pop, rap…) → müzik videoları; «Benim müziklerim» = Dosyalar'daki MP3'ler.
  // Kendi dosyaları sayfanın altındaki küçük çalarda çalar; başka sayfaya geçince de çalmaya devam eder, biri bitince sıradaki.
  var MKAT = ['Türkü', 'Halk müziği', 'Sanat müziği', 'Pop', 'Rock', 'Arabesk', 'Rap / Hip-hop', 'Tasavvuf', 'Enstrümantal', 'Karadeniz', 'Klasik', 'Caz', 'Dinlendirici', 'Nostalji', 'Çocuk'];
  var MZ = { kat: '', liste: [], dosyalar: null };
  function vMuzikCiz() {
    var k = $('#vIc');
    k.innerHTML = '<div class="v-cips" id="mKat"></div><div id="mSonuc"></div>';
    vCipler($('#mKat'), [['', 'Karışık'], ['fav', '⭐ Favorilerim'], ['albumler', '💿 Albümlerim'], ['benim', '📁 Benim müziklerim']].concat(MKAT.map(function (x) { return [x, x]; })), MZ.kat, function (x) { MZ.kat = x; MZ.liste = []; MZ.album = null; vMuzikCiz(); }, 'Tür');
    if (MZ.kat === 'benim') return mDosyaCiz();
    if (MZ.kat === 'fav') return mFavCiz();
    if (MZ.kat === 'albumler') return MZ.album ? mAlbumCiz(MZ.album) : mAlbumlerCiz();
    if (MZ.liste.length) mListe(); else mGetir(false);
  }
  function mGetir(ekle) {
    var s = $('#mSonuc'); if (!s) return;
    if (!ekle) s.innerHTML = '<p class="soluk v-ipucu">Müzikler getiriliyor…</p>';
    var kat = MZ.kat;
    return api('GET', '/api/video/kesfet?muzik=1&kat=' + encodeURIComponent(kat)).then(function (j) {
      if (kat !== MZ.kat) return;
      var var_ = {}; MZ.liste.forEach(function (o) { var_[vAnahtar(o)] = 1; });
      j.sonuc.forEach(function (o) { o.muzik = true; });      /* 1.8.3: favoriye / albüme eklenince «müzik» olarak bilinir */
      MZ.liste = (ekle ? MZ.liste : []).concat(j.sonuc.filter(function (o) { return !var_[vAnahtar(o)]; }));
      if ($('#mKat')) mListe();
    }).catch(function (e) { if ($('#mSonuc') && !ekle) $('#mSonuc').innerHTML = '<div class="bos">' + ikon('muzik') + '<p>' + h(e.message) + '</p></div>'; else hataGoster(e); });
  }
  function mListe() {
    var s = $('#mSonuc'); if (!s) return; s.innerHTML = '';
    if (!MZ.liste.length) { s.innerHTML = '<div class="bos">' + ikon('muzik') + '<p>Şu an müzik bulunamadı. Başka bir tür seçin.</p></div>'; return; }
    var g = el('<div class="v-izgara"></div>');
    MZ.liste.forEach(function (o) { g.appendChild(vKart(o)); });
    s.appendChild(g);
    var d = el('<div class="v-daha"><button class="dugme">Daha fazla getir</button></div>');
    d.firstChild.onclick = function () { d.firstChild.disabled = true; d.firstChild.textContent = 'Getiriliyor…'; mGetir(true); };
    s.appendChild(d);
  }
  function mDosyaCiz() {
    var s = $('#mSonuc'); if (!s) return;
    if (!MZ.dosyalar) {
      s.innerHTML = '<p class="soluk v-ipucu">Dosyalarınızdaki müzikler aranıyor…</p>';
      return api('GET', '/api/video/muzik-dosya').then(function (j) { MZ.dosyalar = j.dosyalar; if (MZ.kat === 'benim' && $('#mSonuc')) mDosyaCiz(); }).catch(hataGoster);
    }
    s.innerHTML = '';
    if (!MZ.dosyalar.length) { s.innerHTML = '<div class="bos">' + ikon('muzik') + '<p>Dosyalar\'da müzik (MP3) bulunamadı. Dosyalar sayfasından bir klasöre MP3 yükleyin; burada listelenir.</p></div>'; return; }
    var u = el('<div class="dugmeler m-ust"><button class="dugme ana-d">▶ Hepsini çal</button><button class="dugme">🔀 Karışık çal</button><span class="soluk kucuk">' + MZ.dosyalar.length + ' parça</span></div>');
    u.children[0].onclick = function () { mCal(MZ.dosyalar.slice(), 0); };
    u.children[1].onclick = function () { var l = MZ.dosyalar.slice(); for (var i = l.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = l[i]; l[i] = l[j]; l[j] = t; } mCal(l, 0); };
    s.appendChild(u);
    var k = el('<div class="kart d-liste m-liste"></div>');
    MZ.dosyalar.forEach(function (o, i) {
      k.appendChild(mSatir(mDosyaOge(o), i, function () { mCal(MZ.dosyalar.map(mDosyaOge), i); }));
    });
    s.appendChild(k);
  }
  /* 1.8.3 (işletme sahibi 18.12 06:45): ⭐ Favorilerim, 💿 Albümlerim. Albüme internetteki müzik videosu da kendi MP3'i de girer. */
  function mDosyaOge(d) { return { tur: 'dosya', id: d.yol, baslik: d.ad, klasor: d.klasor || '', muzik: true }; }
  function mSatir(o, i, cal, ekBtn) {
    var dosyami = o.tur === 'dosya';
    var r = el('<div class="d-sat m-sat"><button class="m-cal"><span class="m-no">' + (i + 1) + '</span><span class="ad"><b>' + h(o.baslik) + '</b><small class="soluk">' +
      h(dosyami ? '🎵 ' + (o.klasor || 'Dosyalar') : '🎬 ' + [o.kanal, o.sure].filter(Boolean).join(' · ')) + '</small></span></button>' +
      '<button class="m-k" data-f title="Favori">' + (vFavMi(o) ? '★' : '☆') + '</button><button class="m-k" data-a title="Albüme ekle">💿</button></div>');
    r.querySelector('.m-cal').onclick = cal;
    var fb = r.querySelector('[data-f]');
    fb.onclick = function () { vBenimIs({ islem: vFavMi(o) ? 'fav-sil' : 'fav-ekle', oge: o }).then(function () { fb.textContent = vFavMi(o) ? '★' : '☆'; }).catch(hataGoster); };
    r.querySelector('[data-a]').onclick = function () { albumSec(o, r.querySelector('[data-a]')); };
    if (ekBtn) ekBtn(r);
    return r;
  }
  function albumSec(o, dugme) {
    var yeni = function () {
      return sor('Yeni albüm', '', 'Albümün adını yazın (ör. «Yol türküleri»).').then(function (ad) {
        if (!ad || !ad.trim()) return;
        return vBenimIs({ islem: 'album-yeni', ad: ad }).then(function () { var a = VD.albumler[VD.albumler.length - 1]; return a && ekle(a); });
      }).catch(hataGoster);
    };
    var ekle = function (a) { return vBenimIs({ islem: 'album-ekle', id: a.id, oge: o }).then(function () { bildir('«' + a.ad + '» albümüne eklendi.'); }).catch(hataGoster); };
    if (!(VD.albumler || []).length) return yeni();
    menu(dugme, VD.albumler.map(function (a) { return { ad: '💿 ' + a.ad + ' (' + a.ogeler.length + ')', f: function () { ekle(a); } }; }).concat(['-', { ad: '➕ Yeni albüm…', f: yeni }]));
  }
  function mFavCiz() {
    var s_ = $('#mSonuc'); if (!s_) return;
    var l = (VD.fav || []).filter(function (o) { return o.muzik || o.tur === 'dosya'; });
    s_.innerHTML = '';
    if (!l.length) { s_.innerHTML = '<div class="bos">' + ikon('muzik') + '<p>Henüz favori müzik yok. Bir müziği açıp ☆ Favorilere ekle\'ye ya da listede ☆\'a dokunun.</p></div>'; return; }
    var u = el('<div class="dugmeler m-ust"><button class="dugme ana-d">▶ Hepsini çal</button><span class="soluk kucuk">' + l.length + ' parça</span></div>');
    u.firstChild.onclick = function () { mCal(l.slice(), 0); };
    s_.appendChild(u);
    var k = el('<div class="kart d-liste m-liste"></div>');
    l.forEach(function (o, i) { k.appendChild(mSatir(o, i, function () { mCal(l.slice(), i); })); });
    s_.appendChild(k);
  }
  function mAlbumlerCiz() {
    var s_ = $('#mSonuc'); if (!s_) return;
    s_.innerHTML = '';
    var u = el('<div class="dugmeler m-ust"><button class="dugme ana-d">➕ Yeni albüm</button></div>');
    u.firstChild.onclick = function () {
      sor('Yeni albüm', '', 'Albümün adını yazın (ör. «Yol türküleri»).').then(function (ad) { if (ad && ad.trim()) return vBenimIs({ islem: 'album-yeni', ad: ad }).then(mAlbumlerCiz); }).catch(hataGoster);
    };
    s_.appendChild(u);
    if (!(VD.albumler || []).length) { s_.appendChild(el('<div class="bos">' + ikon('muzik') + '<p>Henüz albüm yok. «➕ Yeni albüm» ile açın; sonra bir müziğin yanındaki 💿 ile ekleyin.</p></div>')); return; }
    var k = el('<div class="kart d-liste m-liste"></div>');
    VD.albumler.forEach(function (a) {
      var r = el('<div class="d-sat m-sat"><button class="m-cal"><span class="m-no">💿</span><span class="ad"><b>' + h(a.ad) + '</b><small class="soluk">' + a.ogeler.length + ' parça</small></span></button>' +
        '<button class="m-k" data-c title="Çal">▶</button><button class="m-k" data-m title="Diğer">⋯</button></div>');
      r.querySelector('.m-cal').onclick = function () { MZ.album = a.id; mAlbumCiz(a.id); };
      r.querySelector('[data-c]').onclick = function () { if (a.ogeler.length) mCal(a.ogeler.slice(), 0); else bildir('Albüm boş.', true); };
      r.querySelector('[data-m]').onclick = function () { albumMenu(a, r.querySelector('[data-m]'), mAlbumlerCiz); };
      k.appendChild(r);
    });
    s_.appendChild(k);
  }
  function albumMenu(a, dugme, sonra) {
    menu(dugme, [
      { ad: 'Adını değiştir', f: function () { sor('Albümün adı', a.ad).then(function (ad) { if (ad && ad.trim() && ad !== a.ad) return vBenimIs({ islem: 'album-ad', id: a.id, ad: ad }).then(sonra); }).catch(hataGoster); } },
      { ad: 'Albümü sil', ikon: 'cop', tehlike: true, f: function () {
        onayla('«' + a.ad + '» albümü silinsin mi? İçindeki müzikler (dosyalarınız, favorileriniz) silinmez; yalnız albüm listesi silinir.', true).then(function (e) {
          if (e) vBenimIs({ islem: 'album-sil', id: a.id }).then(function () { MZ.album = null; mAlbumlerCiz(); }).catch(hataGoster); });
      } }
    ]);
  }
  function mAlbumCiz(id) {
    var s_ = $('#mSonuc'); if (!s_) return;
    var a = (VD.albumler || []).filter(function (x) { return x.id === id; })[0];
    if (!a) { MZ.album = null; return mAlbumlerCiz(); }
    s_.innerHTML = '';
    var b = el('<div class="baslik-satir m-alb-bas"><button class="dugme">← Albümler</button><h2>' + h(a.ad) + '</h2><span style="flex:1"></span><button class="yuvarlak" title="Diğer">⋯</button></div>');
    b.children[0].onclick = function () { MZ.album = null; mAlbumlerCiz(); };
    b.querySelector('.yuvarlak').onclick = function () { albumMenu(a, b.querySelector('.yuvarlak'), function () { mAlbumCiz(id); }); };
    s_.appendChild(b);
    if (!a.ogeler.length) { s_.appendChild(el('<div class="bos">' + ikon('muzik') + '<p>Albüm boş. Müzik listelerinde bir parçanın yanındaki 💿\'a dokunup bu albümü seçin.</p></div>')); return; }
    var u = el('<div class="dugmeler m-ust"><button class="dugme ana-d">▶ Çal</button><button class="dugme">🔀 Karışık çal</button><span class="soluk kucuk">' + a.ogeler.length + ' parça</span></div>');
    u.children[0].onclick = function () { mCal(a.ogeler.slice(), 0); };
    u.children[1].onclick = function () { var l = a.ogeler.slice(); for (var i = l.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = l[i]; l[i] = l[j]; l[j] = t; } mCal(l, 0); };
    s_.appendChild(u);
    var k = el('<div class="kart d-liste m-liste"></div>');
    a.ogeler.forEach(function (o, i) {
      k.appendChild(mSatir(o, i, function () { mCal(a.ogeler.slice(), i); }, function (r) {
        r.querySelector('[data-a]').remove();
        r.insertAdjacentHTML('beforeend', '<button class="m-k" data-y title="Yukarı">↑</button><button class="m-k" data-s title="Albümden çıkar">' + ikon('kapat', ' width="16" height="16"') + '</button>');
        r.querySelector('[data-y]').onclick = function () { vBenimIs({ islem: 'album-tasi', id: id, oge: o, yon: 'yukari' }).then(function () { mAlbumCiz(id); }).catch(hataGoster); };
        r.querySelector('[data-s]').onclick = function () { vBenimIs({ islem: 'album-cikar', id: id, oge: o }).then(function () { mAlbumCiz(id); }).catch(hataGoster); };
      }));
    });
    s_.appendChild(k);
  }
  /* küçük çalar: sayfa değişse de çalar (gövdeye bağlı) */
  var CALAR = { el: null, ses: null, liste: [], i: 0 };
  function mCal(liste, i) {
    if (!CALAR.el) {
      CALAR.el = el('<div class="m-calar"><button class="m-d" id="mcOnce" title="Önceki">⏮</button><button class="m-d m-ana" id="mcOyna" title="Duraklat / çal">⏸</button>' +
        '<button class="m-d" id="mcSonra" title="Sonraki">⏭</button><span class="m-ad" id="mcAd"></span><button class="m-d" id="mcKapat" title="Kapat">' + ikon('kapat') + '</button><audio id="mcSes" preload="auto"></audio></div>');
      document.body.appendChild(CALAR.el); document.body.classList.add('m-calar-acik');
      CALAR.ses = $('#mcSes');
      CALAR.ses.onended = function () { mGit(1); };
      CALAR.ses.onplay = function () { var d = $('#mcOyna'); if (d) d.textContent = '⏸'; };
      CALAR.ses.onpause = function () { var d = $('#mcOyna'); if (d) d.textContent = '▶'; };      /* 1.8.4: ✕ ile kapanınca gelen geç «durdu» olayı hata vermesin */
      CALAR.ses.onerror = function () { bildir('Bu parça çalınamadı; sıradakine geçildi.', true); mGit(1); };
      $('#mcOnce').onclick = function () { mGit(-1); };
      $('#mcSonra').onclick = function () { mGit(1); };
      $('#mcOyna').onclick = function () { if (CALAR.ses.paused) CALAR.ses.play().catch(function () {}); else CALAR.ses.pause(); };
      $('#mcKapat').onclick = function () { CALAR.ses.pause(); CALAR.ses.removeAttribute('src'); CALAR.el.remove(); CALAR.el = null; document.body.classList.remove('m-calar-acik'); };
    }
    CALAR.liste = liste; CALAR.i = i; mParca();
  }
  function mGit(y) { var n = CALAR.i + y; if (!CALAR.el || n < 0 || n >= CALAR.liste.length) return; CALAR.i = n; mParca(); }
  function mParca() {
    var o = CALAR.liste[CALAR.i]; if (!o) return;
    if (o.yol) o = CALAR.liste[CALAR.i] = mDosyaOge(o);      /* eski biçim: {ad, yol} */
    $('#mcAd').textContent = (CALAR.i + 1) + '/' + CALAR.liste.length + ' · ' + o.baslik;
    if (o.tur !== 'dosya') {      /* 1.8.3: albümdeki müzik videosu oynatıcıda açılır, bitince sıradaki parçaya geçilir */
      CALAR.ses.pause(); CALAR.ses.removeAttribute('src'); $('#mcOyna').textContent = '▶';
      return vOynat(o, { bitince: function () { mGit(1); } });
    }
    if (VP) vKapat();
    CALAR.ses.src = '/dosya?yol=' + encodeURIComponent(o.id);
    CALAR.ses.play().catch(function () { $('#mcOyna').textContent = '▶'; });
    try { if ('mediaSession' in navigator) navigator.mediaSession.metadata = new MediaMetadata({ title: o.baslik, album: o.klasor || 'Bilgin Depo' }); } catch (e) {}
  }

  // ---- kısa videolar (1.8.1: liste + tam ekran oynatıcı; biri bitince sıradaki)
  var KISA = { cerceve: null, el: null, yukleniyor: false };
  function kisaDurdur() { if (KISA.el) kisaKapat(true); }
  window.addEventListener('message', function (e) {      /* 1.8.3: albümden açılan müzik videosu bitince sıradaki */
    if (!VP || !VP.cerceve || !VP.bitince || e.source !== VP.cerceve.contentWindow || !/^https:\/\/www\.youtube(-nocookie)?\.com$/.test(e.origin)) return;
    var d; try { d = typeof e.data === 'string' ? JSON.parse(e.data) : e.data; } catch (x) { return; }
    if (d && ((d.event === 'onStateChange' && d.info === 0) || (d.event === 'infoDelivery' && d.info && d.info.playerState === 0))) { var b_ = VP.bitince; VP.bitince = null; b_(); }
  });
  window.addEventListener('message', function (e) {
    if (!KISA.cerceve || e.source !== KISA.cerceve.contentWindow || !/^https:\/\/www\.youtube(-nocookie)?\.com$/.test(e.origin)) return;
    var d; try { d = typeof e.data === 'string' ? JSON.parse(e.data) : e.data; } catch (x) { return; }
    if (d && ((d.event === 'onStateChange' && d.info === 0) || (d.event === 'infoDelivery' && d.info && d.info.playerState === 0))) kisaGit(1);
  });
  function vKisaCiz() {
    var k = $('#vIc');
    k.innerHTML = '<div class="v-cips" id="kKat"></div><div class="dugmeler v-ust-d"><button class="dugme ana-d" id="kBasla">▶ Baştan izle</button>' +
      '<button class="dugme" id="kYeni">🔄 Yenilerini getir</button></div><div id="kListe"></div>';
    vCipler($('#kKat'), [['', 'Karışık']].concat(VKAT.map(function (x) { return [x, x]; })), VD.kkat, function (x) { VD.kkat = x; VD.kisa = []; VD.ki = 0; vKisaCiz(); }, 'Konu');
    $('#kBasla').onclick = function () { if (VD.kisa.length) kisaAc(0); };
    $('#kYeni').onclick = function () { VD.kisa = []; VD.ki = 0; kisaGetir(); };
    $('#kYeni').parentNode.appendChild(vDilDugme(function () { VD.kisa = []; VD.ki = 0; vKisaCiz(); }));
    if (VD.kisa.length) kisaListe(); else kisaGetir();
  }
  function kisaListe() {
    var l = $('#kListe'); if (!l) return; l.innerHTML = '';
    if (!VD.kisa.length) { l.innerHTML = '<div class="bos">' + ikon('video') + '<p>Şu an yeni kısa video bulunamadı. Başka bir konu seçin.</p></div>'; return; }
    var g = el('<div class="k-izgara"></div>');
    VD.kisa.forEach(function (o, i) {
      var c = el('<button class="k-kart"><span class="k-resim"><img loading="lazy" alt="" src="' + h(o.resim) + '"></span><b>' + h(o.baslik) + '</b></button>');
      var im = c.querySelector('img'); im.onerror = function () { im.onerror = function () { im.remove(); }; im.src = 'https://i.ytimg.com/vi/' + encodeURIComponent(o.id) + '/hqdefault.jpg'; };
      c.onclick = function () { kisaAc(i); };
      g.appendChild(c);
    });
    l.appendChild(g);
    var d = el('<div class="v-daha"><button class="dugme">Daha fazla getir</button></div>');
    d.firstChild.onclick = function () { d.firstChild.disabled = true; d.firstChild.textContent = 'Getiriliyor…'; kisaGetir(); };
    l.appendChild(d);
  }
  function kisaGetir() {
    if (KISA.yukleniyor) return; KISA.yukleniyor = true;
    var kat = VD.kkat, bos = !VD.kisa.length;
    if (bos && $('#kListe')) $('#kListe').innerHTML = '<p class="soluk v-ipucu">Kısa videolar getiriliyor…</p>';
    api('GET', '/api/video/kesfet?kisa=1&dil=' + vDil() + '&kat=' + encodeURIComponent(kat)).then(function (j) {
      KISA.yukleniyor = false;
      if (kat !== VD.kkat) return;
      VD.kisa = VD.kisa.concat(j.sonuc);
      kisaListe();
      if (KISA.el) kisaAlt();
    }).catch(function (e) { KISA.yukleniyor = false; if (bos && $('#kListe')) $('#kListe').innerHTML = '<div class="bos">' + ikon('video') + '<p>' + h(e.message) + '</p></div>'; else hataGoster(e); });
  }
  function kisaAc(i) {
    if (VP) vKapat(true);
    if (!KISA.el) {
      KISA.el = el('<div class="k-perde"><div class="k-ekran" id="kEkran"></div><div class="k-ad" id="kAd"></div>' +
        '<div class="k-dugme"><button class="dugme" id="kOnce">▲ Önceki</button><button class="dugme" id="kFav"></button>' +
        '<button class="dugme ana-d" id="kSonra">▼ Sonraki</button><button class="dugme" id="kKapat">' + ikon('kapat') + '</button></div></div>');
      document.body.appendChild(KISA.el); document.body.classList.add('v-acik');
      try { history.pushState({ kp: 1 }, ''); } catch (e) {}
      $('#kOnce').onclick = function () { kisaGit(-1); };
      $('#kSonra').onclick = function () { kisaGit(1); };
      $('#kKapat').onclick = function () { kisaKapat(); };
      $('#kFav').onclick = function () {
        var o = VD.kisa[VD.ki]; if (!o) return;
        api('POST', '/api/video/benim', { islem: vFavMi(o) ? 'fav-sil' : 'fav-ekle', oge: o }).then(function (j) { VD.fav = j.favoriler; kisaAlt(); }).catch(hataGoster);
      };
    }
    VD.ki = i; kisaGoster();
  }
  function kisaKapat(geriden) {
    if (!KISA.el) return;
    KISA.el.remove(); KISA.el = null; KISA.cerceve = null; document.body.classList.remove('v-acik');
    if (!geriden && history.state && history.state.kp) history.back();
  }
  window.addEventListener('popstate', function () { if (KISA.el) kisaKapat(true); });
  function kisaGit(yon) {
    if (!KISA.el) return;
    var y = VD.ki + yon; if (y < 0) return;
    if (y >= VD.kisa.length) { kisaGetir(); return; }
    VD.ki = y; kisaGoster();
  }
  function kisaAlt() {
    var o = VD.kisa[VD.ki]; if (!o || !KISA.el) return;
    $('#kAd').innerHTML = '<b>' + h(o.baslik) + '</b><small>' + h([o.kaynak, (VD.ki + 1) + ' / ' + VD.kisa.length].filter(Boolean).join(' · ')) + '</small>';
    $('#kOnce').disabled = VD.ki === 0;
    var b = $('#kFav'); b.textContent = vFavMi(o) ? '★' : '☆'; b.classList.toggle('ana-d', vFavMi(o));
  }
  function kisaGoster() {
    var o = VD.kisa[VD.ki], e = $('#kEkran'); if (!o || !e) return;
    var src = 'https://www.youtube-nocookie.com/embed/' + encodeURIComponent(o.id) + '?autoplay=1&rel=0&playsinline=1&enablejsapi=1&origin=' + encodeURIComponent(location.origin);
    e.innerHTML = '<iframe src="' + h(src) + '" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe>';
    var f = e.firstChild; KISA.cerceve = f;
    f.onload = function () {
      if (KISA.cerceve !== f) return;
      try {
        f.contentWindow.postMessage(JSON.stringify({ event: 'listening', id: 1, channel: 'widget' }), '*');
        f.contentWindow.postMessage(JSON.stringify({ event: 'command', func: 'addEventListener', args: ['onStateChange'], id: 1, channel: 'widget' }), '*');
      } catch (x) {}
    };
    kisaAlt();
    api('POST', '/api/video/benim', { islem: 'gecmis-ekle', oge: o }).then(function (j) { VD.gecmis = j.gecmis; }).catch(function () {});
    if (VD.ki >= VD.kisa.length - 4) kisaGetir();
  }
  document.addEventListener('keydown', function (e) {
    if (!KISA.el) return;
    if (e.key === 'ArrowDown') { e.preventDefault(); kisaGit(1); } else if (e.key === 'ArrowUp') { e.preventDefault(); kisaGit(-1); } else if (e.key === 'Escape') kisaKapat();
  });

  // ---- arama: bütün kaynaklar
  function vAraCiz() {
    var k = $('#vIc');
    k.innerHTML = '<div class="v-secim-satir"><div class="v-cips" id="vKay"></div>' + (VD.kaynak === 'yt' ? '<div class="v-cips" id="vSuz"></div>' : '') + '</div><div id="vSonuc"></div>';
    vCipler($('#vKay'), VKAYNAK, VD.kaynak, function (x) { if (VD.kaynak === x) return; VD.kaynak = x; VD.sonuc = []; VD.devam = null; VD.kanallar = null; vAraCiz(); }, 'Kaynak');
    if (VD.kaynak === 'yt') vCipler($('#vSuz'), VSUZ, VD.suzgec, function (x) { if (VD.suzgec === x) return; VD.suzgec = x; VD.sonuc = []; VD.devam = null; vAraCiz(); }, 'Süzgeç');
    if (!VD.q) {
      $('#vSonuc').innerHTML = '<p class="soluk v-ipucu">Üstteki kutuya ne aradığınızı yazın. Arama seçtiğiniz kaynakta (ya da hepsinde birden) yapılır.</p><div id="vAraGec"></div>';
      vAramaGecmisCiz($('#vAraGec'));
      vBenimYukle().then(function () { var g_ = $('#vAraGec'); if (g_ && !VD.q) { g_.innerHTML = ''; vAramaGecmisCiz(g_); } }).catch(function () {});      /* güncel liste */
      return;
    }
    if (VD.kaynak === 'kanal') return vKanalAra();      /* 1.8.4 */
    if (VD.sonuc.length) return vSonucCiz();
    $('#vSonuc').innerHTML = '<p class="soluk v-ipucu">Aranıyor…</p>';
    var qq = VD.q, ss = VD.suzgec, kk = VD.kaynak;
    api('GET', '/api/video/ara?dil=' + vDil() + '&q=' + encodeURIComponent(qq) + '&suzgec=' + ss + '&kaynak=' + kk).then(function (j) {
      if (qq !== VD.q || ss !== VD.suzgec || kk !== VD.kaynak) return;
      VD.sonuc = j.sonuc; VD.devam = j.devam; vSonucCiz();
    }).catch(function (e) { var s_ = $('#vSonuc'); if (s_) s_.innerHTML = '<div class="bos">' + ikon('video') + '<p>' + h(e.message) + '</p></div>'; });
  }
  /* 1.8.3: son aramalar — dokununca yeniden arar; ✕ tek tek, «Hepsini sil»; Ayarlar'dan (Favoriler sekmesinin altı) kapatılabilir */
  function vAramaGecmisCiz(k) {
    var l = VD.aramalar || [];
    if (!l.length) return;
    var b = el('<div class="baslik-satir a-gec-bas"><h2>Son aramalarım</h2><span style="flex:1"></span><button class="dugme">' + ikon('cop') + 'Hepsini sil</button></div>');
    b.querySelector('button').onclick = function () { onayla('Arama geçmişinin hepsi silinsin mi?', true).then(function (e) { if (e) vBenimIs({ islem: 'arama-temizle' }).then(function () { k.innerHTML = ''; }).catch(hataGoster); }); };
    k.appendChild(b);
    var u = el('<div class="kart d-liste a-gec"></div>');
    l.forEach(function (q) {
      var r = el('<div class="d-sat a-gec-sat"><button class="a-gec-q">' + ikon('gecmis', ' width="16" height="16"') + '<span>' + h(q) + '</span></button><button class="a-gec-sil" title="Bu aramayı sil" aria-label="Bu aramayı sil">' + ikon('kapat', ' width="16" height="16"') + '</button></div>');
      r.querySelector('.a-gec-q').onclick = function () { $('#araGirdi').value = q; videoAra(q); vAramaKaydet(q); };
      r.querySelector('.a-gec-sil').onclick = function () { vBenimIs({ islem: 'arama-sil', q: q }).then(function () { r.remove(); if (!VD.aramalar.length) k.innerHTML = ''; }).catch(hataGoster); };
      u.appendChild(r);
    });
    k.appendChild(u);
  }
  /* 1.8.4: YouTube kanalları — ara, kanal sayfası (videoları, kanalın içinde ara), kanalı kaydet (Favoriler → Kanallarım) */
  function vKanalSatir(c, sil) {
    var r = el('<div class="d-sat k-sat"><button class="k-ac">' + (c.resim ? '<img class="k-av" alt="" loading="lazy" referrerpolicy="no-referrer" src="' + h(c.resim) + '">' : '<span class="k-av">📺</span>') +
      '<span class="ad"><b>' + h(c.ad) + '</b><small class="soluk">' + h(c.bilgi || 'YouTube kanalı') + '</small></span></button></div>');
    var im = r.querySelector('img'); if (im) im.onerror = function () { im.replaceWith(el('<span class="k-av">📺</span>')); };
    r.querySelector('.k-ac').onclick = function () { VD.kanalOn = c; location.hash = '#video/kanal/' + c.id; };
    if (sil) { var x = el('<button class="m-k" title="Kanallarımdan çıkar" aria-label="Kanallarımdan çıkar">' + ikon('kapat', ' width="16" height="16"') + '</button>'); x.onclick = function () { sil(r); }; r.appendChild(x); }
    return r;
  }
  function vKanalAra() {
    var k = $('#vSonuc'), qq = VD.q;
    if (VD.kanallar && VD.kanallarQ === qq) return ciz();
    k.innerHTML = '<p class="soluk v-ipucu">Kanallar aranıyor…</p>';
    api('GET', '/api/video/kanal?ara=' + encodeURIComponent(qq)).then(function (j) { if (qq !== VD.q) return; VD.kanallar = j.kanallar; VD.kanallarQ = qq; ciz(); })
      .catch(function (e) { var s_ = $('#vSonuc'); if (s_) s_.innerHTML = '<div class="bos">' + ikon('video') + '<p>' + h(e.message) + '</p></div>'; });
    function ciz() {
      var s_ = $('#vSonuc'); if (!s_) return; s_.innerHTML = '';
      if (!VD.kanallar.length) { s_.innerHTML = '<div class="bos">' + ikon('video') + '<p>Bu adla kanal bulunamadı.</p></div>'; return; }
      var u = el('<div class="kart d-liste k-liste"></div>');
      VD.kanallar.forEach(function (c) { u.appendChild(vKanalSatir(c)); });
      s_.appendChild(u);
    }
  }
  function vKanalMi(id) { return (VD.kanallarim || []).some(function (x) { return x.id === id; }); }
  function vKanalCiz(id) {
    var k = $('#vIc'), on = VD.kanalOn && VD.kanalOn.id === id ? VD.kanalOn : { id: id, ad: '', resim: '' };
    var KN = { q: '', sonuc: [], devam: null, kanal: on };
    k.innerHTML = '<div class="kart ic k-bas"><span id="kAv"></span><div class="ad"><h2 id="kAd"></h2><small class="soluk" id="kBilgi"></small></div><button class="dugme" id="kKaydet"></button></div>' +
      '<form class="k-ara" id="kAraF"><input class="girdi" type="search" id="kAraG" placeholder="Bu kanalda ara" enterkeyhint="search"><button class="dugme ana-d">Ara</button></form><div id="kSonuc"></div>';
    function basCiz() {
      var c = KN.kanal;
      $('#kAd').textContent = c.ad || 'YouTube kanalı';
      $('#kAv').innerHTML = c.resim ? '<img class="k-av buyuk" alt="" referrerpolicy="no-referrer" src="' + h(c.resim) + '">' : '<span class="k-av buyuk">📺</span>';
      $('#kBilgi').textContent = c.bilgi || '';
      var kb = $('#kKaydet'); kb.textContent = vKanalMi(id) ? '★ Kayıtlı' : '☆ Kanalı kaydet'; kb.classList.toggle('ana-d', vKanalMi(id));
    }
    $('#kKaydet').onclick = function () {
      var c = KN.kanal; vBenimIs({ islem: vKanalMi(id) ? 'kanal-sil' : 'kanal-ekle', kanal: { id: id, ad: c.ad, resim: c.resim } }).then(function (j) { VD.kanallarim = j.kanallar; basCiz(); }).catch(hataGoster);
    };
    $('#kAraF').onsubmit = function (e) { e.preventDefault(); KN.q = $('#kAraG').value.trim(); KN.sonuc = []; KN.devam = null; getir(false); $('#kAraG').blur(); };
    basCiz();
    function getir(ekle) {
      var s_ = $('#kSonuc'); if (!s_) return;
      if (!ekle) s_.innerHTML = '<p class="soluk v-ipucu">' + (KN.q ? 'Kanalda aranıyor…' : 'Kanalın videoları getiriliyor…') + '</p>';
      var qq = KN.q;
      return api('GET', '/api/video/kanal?id=' + encodeURIComponent(id) + (qq ? '&q=' + encodeURIComponent(qq) : '') + (ekle && KN.devam ? '&devam=' + encodeURIComponent(KN.devam) : '')).then(function (j) {
        if (qq !== KN.q || !$('#kSonuc')) return;
        if (j.kanal && j.kanal.ad) { KN.kanal = Object.assign({}, KN.kanal, j.kanal, { bilgi: KN.kanal.bilgi }); basCiz(); }
        KN.sonuc = (ekle ? KN.sonuc : []).concat(j.sonuc); KN.devam = j.devam; liste();
      }).catch(function (e) { var s2 = $('#kSonuc'); if (s2 && !ekle) s2.innerHTML = '<div class="bos">' + ikon('video') + '<p>' + h(e.message) + '</p></div>'; else hataGoster(e); });
    }
    function liste() {
      var s_ = $('#kSonuc'); s_.innerHTML = '';
      if (!KN.sonuc.length) { s_.innerHTML = '<div class="bos">' + ikon('video') + '<p>' + (KN.q ? 'Bu kanalda «' + h(KN.q) + '» ile video bulunamadı.' : 'Bu kanalda oynatılabilir video bulunamadı.') + '</p></div>'; return; }
      var g = el('<div class="v-izgara"></div>');
      KN.sonuc.forEach(function (o) { g.appendChild(vKart(o)); });
      s_.appendChild(g);
      if (KN.devam) {
        var d = el('<div class="v-daha"><button class="dugme">Daha fazla göster</button></div>');
        d.firstChild.onclick = function () { d.firstChild.disabled = true; d.firstChild.textContent = 'Yükleniyor…'; getir(true); };
        s_.appendChild(d);
      }
    }
    getir(false);
  }
  function vSonucCiz() {
    var k = $('#vSonuc'); if (!k) return;
    k.innerHTML = '';
    if (!VD.sonuc.length) { k.innerHTML = '<div class="bos">' + ikon('video') + '<p>Oynatılabilir video bulunamadı. Başka bir kelime ya da kaynak deneyin.</p></div>'; return; }
    var g = el('<div class="v-izgara"></div>');
    VD.sonuc.forEach(function (o) { var c_ = vKart(o), eskiF = c_.onclick; c_.onclick = function () { vAramaKaydet(VD.q); eskiF(); }; g.appendChild(c_); });
    k.appendChild(g);
    if (VD.devam) {
      var d = el('<div class="v-daha"><button class="dugme">Daha fazla göster</button></div>');
      d.firstChild.onclick = function () {
        d.firstChild.disabled = true; d.firstChild.textContent = 'Yükleniyor…';
        api('GET', '/api/video/ara?kaynak=yt&suzgec=' + VD.suzgec + '&devam=' + encodeURIComponent(VD.devam)).then(function (j) {
          var var_ = {}; VD.sonuc.forEach(function (x) { var_[vAnahtar(x)] = 1; });
          j.sonuc.forEach(function (x) { if (!var_[vAnahtar(x)]) { VD.sonuc.push(x); g.appendChild(vKart(x)); } });
          VD.devam = j.devam; if (VD.devam) { d.firstChild.disabled = false; d.firstChild.textContent = 'Daha fazla göster'; } else d.remove();
        }).catch(function (e) { hataGoster(e); d.firstChild.disabled = false; d.firstChild.textContent = 'Daha fazla göster'; });
      };
      k.appendChild(d);
    }
  }

  // ---- canlı TV
  var TV_ZAMAN = null;
  function vTvCiz() {
    clearTimeout(TV_ZAMAN);
    var k = $('#vIc');
    k.innerHTML = '<div class="v-tv-ust"><select id="tvUlke" class="girdi"></select><input id="tvAra" class="girdi" type="search" placeholder="Kanal adı" value="' + h(VD.tvq) + '"></div>' +
      '<div class="v-cips" id="tvTur"></div><div id="tvListe"><p class="soluk v-ipucu">Kanallar yükleniyor…</p></div><div id="tvYt"></div>';
    var z = null;
    $('#tvAra').addEventListener('input', function () { clearTimeout(z); var v = this.value; z = setTimeout(function () { VD.tvq = v.trim(); vTvYukle(); }, 300); });
    $('#tvUlke').onchange = function () { VD.ulke = this.value; VD.tur = ''; vTvYukle(); };
    vTvYukle();
  }
  function vTvYukle() {
    api('GET', '/api/video/tv?ulke=' + encodeURIComponent(VD.ulke) + '&tur=' + encodeURIComponent(VD.tur) + '&q=' + encodeURIComponent(VD.tvq)).then(function (j) {
      if (!$('#tvListe')) return;
      if (!j.hazir) {
        var il = j.ilerleme;
        $('#tvListe').innerHTML = '<div class="bos">' + ikon('tv') + '<p>Kanal listesi hazırlanıyor: program her kanalı tek tek deniyor' +
          (il ? ' (' + il[0] + ' / ' + il[1] + ')' : '') + '.<br>Türkiye kanalları birkaç dakikada, diğer ülkeler yaklaşık 20 dakikada hazır olur; sayfa kendiliğinden yenilenir.</p></div>';
        TV_ZAMAN = setTimeout(vTvYukle, 10000);
      } else {
        var s_ = $('#tvUlke');
        if (!s_.options.length || s_.dataset.n !== String(j.ulkeler.length)) {
          s_.dataset.n = j.ulkeler.length;
          var ul = j.ulkeler.slice().sort(function (a, b) { return a[0] === 'TR' ? -1 : b[0] === 'TR' ? 1 : ulkeAd(a[0]).localeCompare(ulkeAd(b[0]), 'tr'); });
          var top = ul.reduce(function (t, u) { return t + u[1]; }, 0);
          s_.innerHTML = ul.map(function (u) { return '<option value="' + h(u[0]) + '">' + h(ulkeAd(u[0])) + ' (' + u[1] + ')</option>'; }).join('') +
            '<option value="HEPSI">Bütün dünya (' + top + ')</option>';
        }
        s_.value = VD.ulke;
        var tk = $('#tvTur'); tk.innerHTML = '';
        vCipler(tk, [['', 'Hepsi']].concat(j.turler.map(function (t) { return [t[0], t[1] + ' (' + t[2] + ')']; })), VD.tur, function (x) { VD.tur = x; vTvYukle(); }, 'Tür');
        var l = $('#tvListe'); l.innerHTML = '';
        if (!j.kanallar.length) l.innerHTML = '<div class="bos">' + ikon('tv') + '<p>Bu seçimde açılan kanal yok.</p></div>';
        else {
          l.appendChild(el('<div class="baslik-satir"><h2>TV kanalları</h2><span class="soluk kucuk">' + j.toplam + ' kanal · son deneme ' + h(gunYaz(j.zaman) + ' ' + j.zaman.slice(11)) + '</span></div>'));
          var g = el('<div class="tv-izgara"></div>');
          j.kanallar.forEach(function (c) {
            var o = { tur: 'tv', id: c.id, baslik: c.ad, logo: c.logo, url: c.url, kalite: c.kalite, ulke: c.ulke, vekil: !!c.vekil };
            var b = el('<button class="tv-kart"><span class="tv-logo">' + (c.logo ? '<img loading="lazy" alt="" referrerpolicy="no-referrer" src="' + h(c.logo) + '">' : '<b>' + h(c.ad.slice(0, 2)) + '</b>') + '</span>' +
              '<span class="tv-ad"><b>' + h(c.ad) + '</b><small>' + (c.kalite >= 720 ? '<i class="v-hd">' + (c.kalite >= 1080 ? 'FHD' : 'HD') + '</i>' : '') +
              h(c.turler.map(function (t) { var x = j.turler.filter(function (y) { return y[0] === t; })[0]; return x ? x[1] : ''; }).filter(Boolean).slice(0, 2).join(', ')) + '</small></span></button>');
            var im = b.querySelector('img'); if (im) im.onerror = function () { im.replaceWith(el('<b>' + h(c.ad.slice(0, 2)) + '</b>')); };
            b.onclick = function () { vOynat(o); };
            g.appendChild(b);
          });
          l.appendChild(g);
        }
      }
      /* Türkiye seçiliyken: YouTube'da şu an canlı olan Türk kanalları da (kendi resmî yayınları) */
      var yt = $('#tvYt');
      if (VD.ulke === 'TR' && !VD.tur && !VD.tvq) {
        if (!yt.dataset.y) {
          yt.dataset.y = '1';
          api('GET', '/api/video/ara?kaynak=yt&q=' + encodeURIComponent('canlı yayın tv') + '&suzgec=canli').then(function (r) {
            if (!$('#tvYt') || !r.sonuc.length) return;
            yt.innerHTML = '<div class="baslik-satir" style="margin-top:18px"><h2>YouTube\'da şu an canlı</h2></div>';
            var g2 = el('<div class="v-izgara"></div>'); r.sonuc.slice(0, 12).forEach(function (o) { g2.appendChild(vKart(o)); }); yt.appendChild(g2);
          }).catch(function () {});
        }
      } else { yt.innerHTML = ''; delete yt.dataset.y; }
    }).catch(hataGoster);
  }

  // ---- favoriler / geçmiş
  function vBenimCiz() {
    var k = $('#vIc'); k.innerHTML = '<p class="soluk v-ipucu">Yükleniyor…</p>';
    vBenimYukle().then(function () {
      k.innerHTML = '';
      [['Favoriler', VD.fav, 'Henüz favori yok. Bir videoyu açıp ☆ Favorilere ekle\'ye dokunun.'], ['Son izlediklerim', VD.gecmis, 'Henüz izlenen yok.']].forEach(function (b, i) {
        var bs = el('<div class="baslik-satir"><h2>' + b[0] + '</h2><span style="flex:1"></span></div>');
        if (i === 1 && b[1].length) {
          var t = el('<button class="dugme">' + ikon('cop') + 'Hepsini sil</button>');
          t.onclick = function () { onayla('İzleme geçmişinin hepsi silinecek. Favoriler silinmez.', true).then(function (e) { if (e) api('POST', '/api/video/benim', { islem: 'gecmis-temizle' }).then(function () { VD.gecmis = []; vBenimCiz(); }).catch(hataGoster); }); };
          bs.appendChild(t);
        }
        k.appendChild(bs);
        if (!b[1].length) { k.appendChild(el('<p class="soluk v-ipucu">' + h(i === 1 && VD.ayar.gecmis_kaydet === false ? 'İzleme geçmişi kapalı (aşağıdaki ayardan açılır).' : b[2]) + '</p>')); return; }
        var g = el('<div class="v-izgara"></div>');
        b[1].forEach(function (o) {
          var c_ = vKart(o);
          if (i === 1) {      /* 1.8.3: izleme geçmişinden tek tek silme */
            var w = el('<div class="v-sarmal"></div>'), x = el('<button class="v-kart-sil" title="Geçmişten sil" aria-label="Geçmişten sil">' + ikon('kapat', ' width="16" height="16"') + '</button>');
            x.onclick = function (e) { e.stopPropagation(); vBenimIs({ islem: 'gecmis-sil', oge: o }).then(function () { w.remove(); }).catch(hataGoster); };
            w.appendChild(c_); w.appendChild(x); g.appendChild(w);
          } else g.appendChild(c_);
        });
        k.appendChild(g);
      });
      /* 1.8.4: Kanallarım */
      var kb_ = el('<div class="baslik-satir"><h2>Kanallarım</h2></div>'); k.insertBefore(kb_, k.children[2] || null);
      if (!(VD.kanallarim || []).length) kb_.after(el('<p class="soluk v-ipucu">Henüz kayıtlı kanal yok. Ara → Kaynak: «YouTube kanalları» ile bir kanal bulup ☆ Kanalı kaydet\'e dokunun.</p>'));
      else {
        var ku = el('<div class="kart d-liste k-liste"></div>');
        VD.kanallarim.forEach(function (c) { ku.appendChild(vKanalSatir(c, function (r) { vBenimIs({ islem: 'kanal-sil', kanal: c }).then(function () { r.remove(); }).catch(hataGoster); })); });
        kb_.after(ku);
      }
      /* 1.8.3: geçmiş ayarları — kapatınca hiç tutulmaz, eskisi de silinir */
      var ay = el('<div class="kart ic v-ayar"><h2>Geçmiş ayarları</h2>' +
        '<div class="anahtar"><span>İzleme geçmişini kaydet<small class="soluk v-ayar-not">Kapatınca «Son izlediklerim» silinir ve tutulmaz.</small></span><label class="dugme-sw"><input type="checkbox" data-a="gecmis_kaydet"><span></span></label></div>' +
        '<div class="anahtar"><span>Arama geçmişini kaydet<small class="soluk v-ayar-not">Kapatınca «Son aramalarım» silinir ve tutulmaz.</small></span><label class="dugme-sw"><input type="checkbox" data-a="arama_kaydet"><span></span></label></div></div>');
      ay.querySelectorAll('input').forEach(function (c) {
        c.checked = VD.ayar[c.dataset.a] !== false;
        c.onchange = function () {
          var ac = c.checked, is_ = function () { return vBenimIs({ islem: 'ayar', ad: c.dataset.a, deger: ac }).then(function () { bildir(ac ? 'Geçmiş yeniden kaydediliyor.' : 'Geçmiş silindi; artık kaydedilmeyecek.'); vBenimCiz(); }).catch(function (e) { c.checked = !ac; hataGoster(e); }); };
          if (ac) return is_();
          onayla((c.dataset.a === 'gecmis_kaydet' ? 'İzleme' : 'Arama') + ' geçmişi silinecek ve bundan sonra kaydedilmeyecek.', true).then(function (e) { if (e) is_(); else c.checked = true; });
        };
      });
      k.appendChild(ay);
      var s = el('<div class="dugmeler" style="margin-top:22px"><button class="dugme">Keşfet\'i sıfırla</button><span class="soluk kucuk">Daha önce gösterilen videolar Keşfet\'te yeniden çıkabilir.</span></div>');
      s.firstChild.onclick = function () {
        onayla('Keşfet ve Kısa\'da «görüldü» sayılan videolar unutulacak; aynı videolar yeniden çıkabilir. Favoriler ve geçmiş silinmez.', false).then(function (e) {
          if (e) api('POST', '/api/video/benim', { islem: 'gorulen-sifirla' }).then(function () { VD.kliste = []; VD.kisa = []; VD.ki = 0; bildir('Keşfet sıfırlandı.'); }).catch(hataGoster);
        });
      };
      k.appendChild(s);
    }).catch(hataGoster);
  }

  // ---- oynatıcı (tam ekran perde; telefonun «geri» tuşu kapatır)
  var VP = null;
  function vKapat(geriden) {
    if (!VP) return;
    var p = VP; VP = null;
    try { if (p.hls) p.hls.destroy(); } catch (e) {}
    clearTimeout(p.zaman);
    p.el.remove(); document.body.classList.remove('v-acik');
    if (!geriden && history.state && history.state.vp) history.back();
  }
  window.addEventListener('popstate', function () { if (VP) vKapat(true); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && VP) vKapat(); });
  var V_CERCEVE = {
    yt: function (o) { return 'https://www.youtube-nocookie.com/embed/' + encodeURIComponent(o.id) + '?autoplay=1&rel=0&playsinline=1&modestbranding=1'; },
    vm: function (o) { var e = String(o.embed || ''); return /^https:\/\/player\.vimeo\.com\/video\/\d+/.test(e) ? e + (e.indexOf('?') >= 0 ? '&' : '?') + 'autoplay=1' : 'https://player.vimeo.com/video/' + encodeURIComponent(o.id) + '?autoplay=1'; },
    ia: function (o) { return 'https://archive.org/embed/' + encodeURIComponent(o.id) + '?autoplay=1'; },
    pt: function (o) { var e = String(o.embed || ''); return /^https:\/\/[^\/]+\/videos\/embed\/[\w-]+$/.test(e) ? e + '?autoplay=1' : ''; }
  };
  var V_ASIL = {
    yt: function (o) { return ['YouTube\'da aç', 'https://www.youtube.com/watch?v=' + encodeURIComponent(o.id)]; },
    dm: function (o) { return ['Dailymotion\'da aç', 'https://www.dailymotion.com/video/' + encodeURIComponent(o.id)]; },
    vm: function (o) { return ['Vimeo\'da aç', 'https://vimeo.com/' + encodeURIComponent(o.id)]; },
    ia: function (o) { return ['Arşiv\'de aç', 'https://archive.org/details/' + encodeURIComponent(o.id)]; }
  };
  function vOynat(o, ops) {
    ops = ops || {};
    if (VP) vKapat(true);
    if (CALAR.ses && !ops.bitince && !CALAR.ses.paused) CALAR.ses.pause();      /* 1.8.3: video açılınca çalan müzik durur */
    if (o.tur === 'yt' && o.dikey) { var ki = VD.kisa.findIndex(function (x) { return x.id === o.id; }); if (ki < 0) { VD.kisa.unshift(o); ki = 0; } return kisaAc(ki); }
    var cerceve = V_CERCEVE[o.tur], asil = V_ASIL[o.tur] ? V_ASIL[o.tur](o) : null, tvmi = o.tur === 'tv';
    var p = el('<div class="v-perde"><div class="v-kutu' + (o.dikey ? ' dikey' : '') + '"><div class="v-ekran"></div><div class="v-alt">' +
      '<div class="v-ad"><b>' + h(o.baslik) + '</b><small>' + h(tvmi ? ulkeAd(o.ulke || '') + (o.kalite ? ' · ' + o.kalite + 'p' : '') : [o.kaynak, o.kanal, o.izlenme].filter(Boolean).join(' · ')) + '</small>' +
      '<small class="v-tarih"' + (o.zaman && o.tur !== 'yt' ? '>📅 ' + h(o.zaman) : ' hidden>') + '</small></div>' +
      '<div class="v-dugmeler">' + (cerceve ? '' : '<select class="girdi v-kalite" title="Görüntü kalitesi" hidden></select>') +
      '<button class="dugme" data-f></button>' +
      (ops.bitince ? '<button class="dugme" data-sonraki title="Sıradaki parça">⏭ Sıradaki</button>' : '') +
      (tvmi ? '' : '<button class="dugme v-diger" data-m title="Diğer: albüme ekle, bağlantı, paylaş" aria-label="Diğer">⋯</button>') +
      '<button class="dugme" data-k>' + ikon('kapat') + 'Kapat</button></div>' +
      '<p class="v-not" data-d>' + (o.tur === 'yt' ? 'Kalite: oynatıcıdaki ⚙ simgesinden seçilir.' : '') + '</p></div></div></div>');
    document.body.appendChild(p); document.body.classList.add('v-acik');
    VP = { el: p, hls: null, zaman: null };
    try { history.pushState({ vp: 1 }, ''); } catch (e) {}
    p.querySelector('[data-k]').onclick = function () { vKapat(); };
    var fb = p.querySelector('[data-f]');
    function favCiz() { fb.innerHTML = vFavMi(o) ? '★ Favorilerde' : '☆ Favorilere ekle'; fb.classList.toggle('ana-d', vFavMi(o)); }
    favCiz();
    fb.onclick = function () {
      api('POST', '/api/video/benim', { islem: vFavMi(o) ? 'fav-sil' : 'fav-ekle', oge: o }).then(function (j) { VD.fav = j.favoriler; favCiz(); }).catch(hataGoster);
    };
    /* 1.8.3 (işletme sahibi 18.12 06:56: «gereksiz büyük düğme koyma; tek düğmeden bağlantıyı kopyalayayım, paylaşayım»): ⋯ menüsü */
    var mb = p.querySelector('[data-m]');
    if (mb) mb.onclick = function () {
      var bag = asil ? asil[1] : (/^https:\/\//.test(o.url || '') ? o.url : '');
      menu(mb, [
        { ad: '💿 Albüme ekle', f: function () { albumSec(o, mb); } },
        o.tur === 'yt' && /^UC[\w-]{22}$/.test(o.kanal_id || '') ? { ad: '📺 Kanala git' + (o.kanal ? ' (' + o.kanal + ')' : ''), f: function () { vKapat(); VD.kanalOn = { id: o.kanal_id, ad: o.kanal || '' }; setTimeout(function () { location.hash = '#video/kanal/' + o.kanal_id; }, 50); } } : null,
        bag ? { ad: '🔗 Bağlantıyı kopyala', f: function () { panoya(bag); } } : null,
        bag && navigator.share ? { ad: '📤 Paylaş', f: function () { navigator.share({ title: o.baslik || '', url: bag }).catch(function () {}); } } : null,
        asil ? { ad: '↗ ' + asil[0], f: function () { window.open(asil[1], '_blank', 'noopener'); } } : null
      ]);
    };
    if (o.tur === 'yt') api('GET', '/api/video/bilgi?id=' + encodeURIComponent(o.id)).then(function (j) {      /* yayın tarihi */
      var t = p.querySelector('.v-tarih'); if (!t || !j.tarih) return;
      var d = new Date(j.tarih + 'T12:00:00'), gun = Math.max(0, Math.floor((Date.now() - d.getTime()) / 864e5));
      t.textContent = '📅 ' + d.toLocaleDateString('tr-TR', { day: 'numeric', month: 'long', year: 'numeric' }) + ' · ' + (gun === 0 ? 'bugün' : gun.toLocaleString('tr-TR') + ' gün önce') +
        (j.izlenme != null ? ' · ' + j.izlenme.toLocaleString('tr-TR') + ' izlenme' : '');
      t.hidden = false;
    }).catch(function () {});
    var snr = p.querySelector('[data-sonraki]'); if (snr) snr.onclick = function () { ops.bitince(); };
    VP.bitince = ops.bitince || null;
    api('POST', '/api/video/benim', { islem: 'gecmis-ekle', oge: o }).then(function (j) { VD.gecmis = j.gecmis; }).catch(function () {});
    var ekran = p.querySelector('.v-ekran'), dn = p.querySelector('[data-d]');
    if (cerceve) {
      var src = cerceve(o);
      if (!src) { dn.textContent = 'Bu video açılamıyor.'; dn.classList.add('hata'); return; }
      if (o.tur === 'yt' && ops.bitince) src += '&enablejsapi=1&origin=' + encodeURIComponent(location.origin);      /* albüm: bitince sıradaki */
      /* küçük / bağımsız sitelerin oynatıcıları kısıtlı çerçevede açılır (sayfayı başka yere götüremez) */
      var kisit = (o.tur === 'pt' || o.tur === 'ia') ? ' sandbox="allow-scripts allow-same-origin allow-presentation allow-popups"' : '';
      ekran.innerHTML = '<iframe src="' + h(src) + '" title="' + h(o.baslik) + '"' + kisit + ' allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe>';
      if (o.tur === 'yt' && ops.bitince) {
        var fr = ekran.firstChild; VP.cerceve = fr;
        fr.onload = function () {
          try {
            fr.contentWindow.postMessage(JSON.stringify({ event: 'listening', id: 1, channel: 'widget' }), '*');
            fr.contentWindow.postMessage(JSON.stringify({ event: 'command', func: 'addEventListener', args: ['onStateChange'], id: 1, channel: 'widget' }), '*');
          } catch (x) {}
        };
      }
      return;
    }
    var v = el('<video controls autoplay playsinline></video>'); ekran.appendChild(v);
    var acildi = false;
    v.addEventListener('playing', function () { acildi = true; if (!dn.classList.contains('hata')) dn.textContent = ''; });
    var sec = p.querySelector('.v-kalite');
    if (!tvmi) {      /* NASA / Wikimedia: doğrudan video dosyası */
      var hataYaz = function () { if (VP && VP.el === p && !acildi) { dn.textContent = 'Bu video şu an açılamadı.'; dn.classList.add('hata'); } };
      v.addEventListener('error', hataYaz);
      if (o.tur === 'nasa') {
        api('GET', '/api/video/coz?id=' + encodeURIComponent(o.id)).then(function (j) {
          if (!VP || VP.el !== p) return;
          var kl = j.kaliteler, i0 = Math.min(1, kl.length - 1);
          if (kl.length > 1) {
            sec.innerHTML = kl.map(function (x, i) { return '<option value="' + i + '">Kalite: ' + h(x[0]) + '</option>'; }).join(''); sec.value = String(i0); sec.hidden = false;
            sec.onchange = function () { var t = v.currentTime; v.src = kl[+sec.value][1]; v.currentTime = t; v.play().catch(function () {}); };
          }
          v.src = kl[i0][1];
        }).catch(function (e) { dn.textContent = e.message; dn.classList.add('hata'); });
      } else if (/^https:\/\//.test(o.url || '')) v.src = o.url; else hataYaz();
      return;
    }
    /* canlı TV: vekil kanallar Depo üzerinden (ev ağındaysa doğrudan laptop), diğerleri yayıncıdan doğrudan */
    var yerelde = o.vekil && YL.yol === 'yerel' && YL.y && ylAcik();
    var adres = o.vekil ? (yerelde ? YL.y : '') + '/video/akis?k=' + encodeURIComponent(o.id) : o.url;
    function bozuk() {
      if (!VP || VP.el !== p || acildi) return;
      dn.textContent = 'Bu kanal şu an açılmıyor. Listeden geçici olarak çıkarıldı; başka bir kanal seçin.';
      dn.classList.add('hata');
      api('POST', '/api/video/tv', { id: o.id }).catch(function () {});
    }
    VP.zaman = setTimeout(function () { if (!acildi && v.readyState < 2) bozuk(); }, 25000);
    function kaliteKur(hls) {
      var sev = hls.levels.map(function (l, i) { return { i: i, y: l.height || 0, b: l.bitrate || 0 }; }).filter(function (x) { return x.y || x.b; });
      if (sev.length < 2) return;
      var gorulen = {}, se = [];
      sev.sort(function (a, b) { return b.y - a.y || b.b - a.b; }).forEach(function (x) { var a = x.y ? x.y + 'p' : Math.round(x.b / 1000) + ' kbps'; if (!gorulen[a]) { gorulen[a] = 1; se.push([x.i, a, x.y]); } });
      sec.innerHTML = '<option value="-1">Kalite: Otomatik</option>' + se.map(function (x) { return '<option value="' + x[0] + '" data-y="' + x[2] + '">' + x[1] + '</option>'; }).join('');
      sec.hidden = false;
      var tercih = vKalite();
      if (tercih !== 'oto') {        /* son seçilen kaliteye en yakın (onu geçmeyen) seviye */
        var hy = +tercih, en = null;
        se.forEach(function (x) { if (x[2] && x[2] <= hy && (!en || x[2] > en[2])) en = x; });
        if (!en) en = se[se.length - 1];
        hls.currentLevel = en[0]; sec.value = String(en[0]);
      }
      sec.onchange = function () {
        var i = +sec.value; hls.currentLevel = i;
        try { localStorage.setItem('depo_v_kalite', i < 0 ? 'oto' : (sec.options[sec.selectedIndex].dataset.y || 'oto')); } catch (e) {}
      };
    }
    function hlsIle() {
      var ay = { capLevelToPlayerSize: true, maxBufferLength: 20, backBufferLength: 30 };
      if (yerelde) ay.xhrSetup = function (x) { x.withCredentials = true; };
      var hls = new window.Hls(ay);
      VP.hls = hls;
      hls.on(window.Hls.Events.MANIFEST_PARSED, function () { kaliteKur(hls); var pr = v.play(); if (pr && pr.catch) pr.catch(function () {}); });
      var ag = 0;
      hls.on(window.Hls.Events.ERROR, function (e, d) {
        if (!d.fatal) return;
        if (d.type === window.Hls.ErrorTypes.NETWORK_ERROR && ag++ < 2 && acildi) { hls.startLoad(); return; }
        if (d.type === window.Hls.ErrorTypes.MEDIA_ERROR && ag++ < 2) { hls.recoverMediaError(); return; }
        bozuk();
      });
      hls.loadSource(adres); hls.attachMedia(v);
    }
    function yerli() { v.src = o.vekil ? '/video/akis?k=' + encodeURIComponent(o.id) : o.url; v.addEventListener('error', bozuk); }      /* hls.js çalışmayan tarayıcı: kendi oynatıcısı */
    if (window.Hls) return window.Hls.isSupported() ? hlsIle() : yerli();
    if (window.MediaSource || window.ManagedMediaSource) {      /* hls.js yalnız canlı TV açılınca bir kez iner */
      var sc = document.createElement('script'); sc.src = '/statik/hls.min.js?v=1.5.20';
      sc.onload = function () { if (VP && VP.el === p) { if (window.Hls.isSupported()) hlsIle(); else yerli(); } };
      sc.onerror = yerli; document.head.appendChild(sc); return;
    }
    yerli();
  }

  // ------------------------------------------------------------ NOTLAR
  var N_SECIM = new Set(), N_SECIM_KIPI = false, N_LISTE = [];
  function notlarCiz() {
    ustBaslik('Notlar');
    icerik.innerHTML = '<div class="baslik-satir"><h2>Notlarım</h2><span class="bosluk" style="flex:1"></span>' +
      '<button class="dugme" id="hatD" data-g="hatirlat" title="Hatırlatmalar">' + ikon('zil') + 'Hatırlatmalar</button>' +
      (sepet().length ? '<button class="dugme" id="ciktiD">📤 Çıktı (' + sepet().length + ')</button>' : '') +
      '<button class="dugme" id="nSecD" data-g="notlar-sec">' + ikon('sec') + (N_SECIM_KIPI ? 'Bitti' : 'Seç') + '</button>' +
      '<button class="dugme ana-d" id="yeniNot">' + ikon('arti') + 'Yeni not</button></div><div id="nTopluK"></div><div id="notListe"></div>';
    $('#hatD').onclick = function () { location.hash = '#hatirlatmalar'; };
    $('#nSecD').onclick = function () { N_SECIM_KIPI = !N_SECIM_KIPI; N_SECIM.clear(); notlarCiz(); };
    if ($('#ciktiD')) $('#ciktiD').onclick = function () { location.hash = '#cikti'; };
    if (N_SECIM_KIPI) notlarTopluCiz();
    $('#yeniNot').onclick = function () {
      sor('Yeni not', '', 'Not adı (boş bırakılırsa tarih ve saat yazılır).').then(function (ad) {
        if (ad === null) return;
        api('POST', '/api/notlar', { baslik: ad }).then(function (j) { location.hash = '#not/' + j.id; }).catch(hataGoster);
      });
    };
    var sn_ = SAYFA_NO; api('GET', '/api/notlar').then(function (j) { if (sn_ !== SAYFA_NO) return;      /* 1.8.4: bu arada başka sayfaya geçildiyse dokunma */
      var k = $('#notListe'); if (!k) return;
      if (!j.notlar.length) { k.innerHTML = '<div class="bos">' + ikon('not') + '<p>Henüz not yok. «Yeni not» ile başlayın; sesle de yazabilirsiniz.</p></div>'; return; }
      N_LISTE = j.notlar;
      var g = el('<div class="not-izgara"></div>');
      j.notlar.forEach(function (n) {
        var c = el('<div class="kart not-kart' + (N_SECIM.has(n.id) ? ' secili' : '') + '">' +
          '<div class="nk-ust">' + (N_SECIM_KIPI ? '<span class="blk-no">' + (N_SECIM.has(n.id) ? Array.from(N_SECIM).indexOf(n.id) + 1 : '') + '</span>' : '') +
          '<b>' + (n.sabit ? '📌 ' : '') + h(n.baslik) + '</b><button class="ikon-d nk-menu" title="Not menüsü">' + ikon('uc') + '</button></div>' +
          '<p>' + h(n.son_metin || '') + '</p><div class="alt"><span>' + zamanYaz(n.guncelleme) +
          '</span><span>·</span><span>' + n.satir_sayisi + ' satır</span></div></div>');
        c.onclick = function (e) {
          if (e.target.closest('.nk-menu')) return notKartMenu(e.target.closest('.nk-menu'), n);
          if (N_SECIM_KIPI) { if (N_SECIM.has(n.id)) N_SECIM.delete(n.id); else N_SECIM.add(n.id); notlarNumara(); notlarSayi(); return; }
          location.hash = '#not/' + n.id;
        };
        c.dataset.nid = n.id;
        uzunBas(c, function () { if (!N_SECIM_KIPI) { N_SECIM_KIPI = true; N_SECIM.clear(); N_SECIM.add(n.id); notlarCiz(); } });      /* 1.4: basılı tut → seçim */
        g.appendChild(c);
      });
      k.appendChild(g);
      gizlilikUygula(icerik);
    }).catch(hataGoster);
  }
  /* 1.1 (işletme sahibi 14.12.2026): notları tikle → panoya kopyala / .md indir / PDF; sesle komut da verilir */
  function notlarTopluCiz() {      /* 1.8.2: ince tek satır — ✕ · N not seçili · İşlemler ▾ */
    var k = $('#nTopluK');
    k.innerHTML = '<div class="toplu-cubuk ince"><button class="tc-kapat" title="Seçimden çık" aria-label="Seçimden çık">✕</button><b id="nSecSay">' + N_SECIM.size + ' not seçili</b><button class="tc-islem">İşlemler ▾</button></div>';
    k.querySelector('.tc-kapat').onclick = function () { notlarIslem('bitti'); };
    var ib = k.querySelector('.tc-islem');
    ib.onclick = function () {
      menu(ib, [
        { ad: 'Panoya kopyala', ikon: 'kopya', f: function () { notlarIslem('pano'); } },
        { ad: '.md olarak indir', ikon: 'indir', f: function () { notlarIslem('md'); } },
        { ad: 'PDF olarak indir', ikon: 'belge', f: function () { notlarIslem('pdf'); } },
        { ad: 'Çıktı sepetine ekle', f: function () { notlarIslem('sepet'); } },
        '-',
        { ad: 'Hepsini seç', f: function () { notlarIslem('hepsi'); } },
        { ad: 'Sesle komut ver', ikon: 'mikrofon', f: function () { notlarIslem('ses'); } }
      ]);
    };
  }
  function notlarNumara() {
    var l = Array.from(N_SECIM);
    icerik.querySelectorAll('.not-kart').forEach(function (c) { var i = l.indexOf(Number(c.dataset.nid)); c.classList.toggle('secili', i >= 0); var b = c.querySelector('.blk-no'); if (b) b.textContent = i >= 0 ? i + 1 : ''; });
  }
  function notlarSayi() { var s_ = $('#nSecSay'); if (s_) s_.textContent = N_SECIM.size + ' not seçili'; }
  function notlarIslem(t) {
    var idler = Array.from(N_SECIM);
    if (t === 'bitti') { N_SECIM_KIPI = false; N_SECIM.clear(); return notlarCiz(); }
    if (t === 'hepsi') { N_LISTE.forEach(function (n) { N_SECIM.add(n.id); }); return notlarCiz(); }
    if (t === 'temizle') { N_SECIM.clear(); return notlarCiz(); }
    if (t === 'ses') return sesleKomut().then(function (m) { if (m) notlarIslem(m); });
    if (!idler.length) return bildir('Önce not seçin (kutucukları tikleyin).', true);
    if (t === 'sepet') { sepeteEkle(idler.map(function (x) { var n = N_LISTE.find(function (y) { return y.id === x; }); return { t: 'n', id: x, ad: n ? n.baslik : 'Not' }; })); return notlarCiz(); }
    var q = 'ogeler=' + idler.map(function (x) { return 'n' + x; }).join(',');
    if (t === 'pano') return api('GET', '/api/disa?' + q).then(function (j) { panoya(j.metin); }).catch(hataGoster);
    if (t === 'md') { location.href = '/api/disa?bicim=md&' + q; return; }
    if (t === 'pdf') { location.href = '/yazdir?' + q; return; }
  }
  function notKartMenu(d, n) {
    menu(d, [
      { ad: 'Adını değiştir', ikon: 'yazi', f: function () { sor('Not adı', n.baslik).then(function (v) { if (v && v.trim() && v !== n.baslik) api('PATCH', '/api/not/' + n.id, { baslik: v }).then(function () { bildir('Adı değişti.'); notlarCiz(); }).catch(hataGoster); }); } },
      { ad: n.sabit ? 'Sabitlemeyi kaldır' : 'Üste sabitle', ikon: 'yildiz', f: function () { api('PATCH', '/api/not/' + n.id, { sabit: !n.sabit }).then(function () { notlarCiz(); }).catch(hataGoster); } },
      { ad: 'Hatırlatma kur…', ikon: 'zil', g: 'hatirlat', f: function () { hatirlatmaKur(n.baslik, n.id, null); } },
      { ad: 'Panoya kopyala', ikon: 'kopya', f: function () { api('GET', '/api/disa?notlar=' + n.id).then(function (j) { panoya(j.metin); }).catch(hataGoster); } },
      { ad: '.md olarak indir', ikon: 'indir', f: function () { location.href = '/api/disa?bicim=md&notlar=' + n.id; } },
      { ad: 'PDF olarak kaydet', ikon: 'belge', f: function () { location.href = '/yazdir?notlar=' + n.id; } },
      '-',
      { ad: 'Notu sil (çöp kutusuna)', ikon: 'cop', tehlike: true, f: function () { onayla('«' + n.baslik + '» notu çöp kutusuna taşınsın mı? 30 gün içinde geri alınabilir.', true).then(function (e) { if (e) api('DELETE', '/api/not/' + n.id).then(function () { notlarCiz(); }).catch(hataGoster); }); } }
    ]);
  }
  /* sesli komut: kısa bir kayıt alınır, söylenen komuta çevrilir (kayıt saklanmaz) */
  function sesleKomut() {
    return new Promise(function (coz) {
      if (!navigator.mediaDevices || !window.AudioWorkletNode || !window.isSecureContext) { bildir('Bu tarayıcıda mikrofon açılamıyor.', true); return coz(null); }
      var ws, ctx, kaynak, dugum, akis, bekleyen = [], bitti = false;
      pencere('<h3>🎤 Söyleyin</h3><p class="soluk kucuk">Örnek: «panoya kopyala», «markdown indir», «PDF yap», «hepsini seç», «seçimi temizle».</p><p id="skMetin" class="gecici">Dinliyorum…</p>' +
        '<div class="dugmeler"><button class="dugme" data-v>Vazgeç</button><button class="dugme ana-d" data-t>Bitti</button></div>', function (p, kapat) {
        function temizle() { try { dugum && dugum.disconnect(); kaynak && kaynak.disconnect(); } catch (e) {} try { akis && akis.getTracks().forEach(function (x) { x.stop(); }); } catch (e) {} try { ctx && ctx.close(); } catch (e) {} }
        function son(m) { if (bitti) return; bitti = true; temizle(); try { ws.close(); } catch (e) {} kapat(m); }
        p.querySelector('[data-v]').onclick = function () { son(null); };
        p.querySelector('[data-t]').onclick = function () { temizle(); try { ws.send(JSON.stringify({ t: 'bitir' })); } catch (e) { son(null); } p.querySelector('#skMetin').textContent = 'Anlaşılıyor…'; };
        ws = soket('/ws/ses?komut=1');
        ws.onopen = function () { bekleyen.forEach(function (b) { ws.send(b); }); bekleyen = []; };
        ws.onmessage = function (e) {
          var m = JSON.parse(e.data);
          if (m.t === 'canli') p.querySelector('#skMetin').textContent = (m.kesin + ' ' + (m.gecici || '')).trim() || 'Dinliyorum…';
          else if (m.t === 'son') son(komutCoz(m.metin || ''));
          else if (m.t === 'hata') { bildir(m.hata, true); son(null); }
        };
        ws.onclose = function () { son(null); };
        navigator.mediaDevices.getUserMedia({ audio: { channelCount: 1, echoCancellation: true, noiseSuppression: true } }).then(function (a) {
          akis = a; if (bitti) return temizle();
          ctx = new (window.AudioContext || window.webkitAudioContext)({ sampleRate: 16000 });
          return ctx.audioWorklet.addModule('/statik/ses-isleyici.js').then(function () {
            kaynak = ctx.createMediaStreamSource(akis); dugum = new AudioWorkletNode(ctx, 'ses-isleyici', { processorOptions: { hedef: 16000 } }); kaynak.connect(dugum);
            dugum.port.onmessage = function (e) { if (bitti) return; if (ws.readyState === 1) ws.send(e.data.pcm); else if (ws.readyState === 0) bekleyen.push(e.data.pcm); };
          });
        }).catch(function (e) { bildir('Mikrofon açılamadı: ' + (e.message || e), true); son(null); });
      }).then(function (m) {
        if (m === null) return coz(null);
        if (!m) { bildir('Komut anlaşılamadı. Düğmelerle de yapabilirsiniz.', true); return coz(null); }
        coz(m);
      });
    });
  }
  /* 1.9: söyle → yazı (Asistan kutusu için). sesleKomut ile aynı yol; komuta çevirmeden yazıyı döndürür (kayıt saklanmaz). */
  function sesleMetin(iyiGelince) {
    return new Promise(function (coz) {
      if (!navigator.mediaDevices || !window.AudioWorkletNode || !window.isSecureContext) { bildir('Bu tarayıcıda mikrofon açılamıyor.', true); return coz(null); }
      var ws, ctx, kaynak, dugum, akis, bekleyen = [], bitti = false;
      pencere('<h3>🎤 Söyleyin</h3><p class="soluk kucuk">Asistana ne yapacağını söyleyin. Bitince «Bitti».</p><p id="skMetin" class="gecici">Dinliyorum…</p>' +
        '<div class="dugmeler"><button class="dugme" data-v>Vazgeç</button><button class="dugme ana-d" data-t>Bitti</button></div>', function (p, kapat) {
        function temizle() { try { dugum && dugum.disconnect(); kaynak && kaynak.disconnect(); } catch (e) {} try { akis && akis.getTracks().forEach(function (x) { x.stop(); }); } catch (e) {} try { ctx && ctx.close(); } catch (e) {} }
        function son(m) { if (bitti) return; bitti = true; temizle(); try { ws.close(); } catch (e) {} kapat(m); }
        p.querySelector('[data-v]').onclick = function () { son(null); };
        p.querySelector('[data-t]').onclick = function () { temizle(); try { ws.send(JSON.stringify({ t: 'bitir' })); } catch (e) { son(null); } p.querySelector('#skMetin').textContent = 'Anlaşılıyor…'; };
        ws = soket('/ws/ses?komut=1&iyilestir=1');      /* kayıt saklanmaz; büyük model sonra iyileştirir */
        ws.onopen = function () { bekleyen.forEach(function (b) { ws.send(b); }); bekleyen = []; };
        ws.onmessage = function (e) {
          var m = JSON.parse(e.data);
          if (m.t === 'canli') p.querySelector('#skMetin').textContent = (m.kesin + ' ' + (m.gecici || '')).trim() || 'Dinliyorum…';
          else if (m.t === 'son') { if (bitti) return; bitti = true; temizle(); kapat(m.metin || ''); }
          else if (m.t === 'iyi') { if (iyiGelince) iyiGelince(m.metin || '', m.eski || ''); try { ws.close(); } catch (e) {} }
          else if (m.t === 'hata') { bildir(m.hata, true); son(null); }
        };
        ws.onclose = function () { son(null); };
        navigator.mediaDevices.getUserMedia({ audio: { channelCount: 1, echoCancellation: true, noiseSuppression: true } }).then(function (a) {
          akis = a; if (bitti) return temizle();
          ctx = new (window.AudioContext || window.webkitAudioContext)({ sampleRate: 16000 });
          return ctx.audioWorklet.addModule('/statik/ses-isleyici.js').then(function () {
            kaynak = ctx.createMediaStreamSource(akis); dugum = new AudioWorkletNode(ctx, 'ses-isleyici', { processorOptions: { hedef: 16000 } }); kaynak.connect(dugum);
            dugum.port.onmessage = function (e) { if (bitti) return; if (ws.readyState === 1) ws.send(e.data.pcm); else if (ws.readyState === 0) bekleyen.push(e.data.pcm); };
          });
        }).catch(function (e) { bildir('Mikrofon açılamadı: ' + (e.message || e), true); son(null); });
      }).then(function (m) {
        if (m === null) return coz(null);
        if (!m.trim()) { bildir('Ses anlaşılamadı; yeniden deneyin ya da yazın.', true); return coz(null); }
        coz(m);
      });
    });
  }
  function komutCoz(t) {
    var x = ' ' + String(t).toLocaleLowerCase('tr-TR').replace(/[^a-zçğıöşü0-9 ]/g, ' ') + ' ';
    if (/ (hepsini|tümünü|tamamını|bütün) ?(notları )?seç/.test(x)) return 'hepsi';
    if (/seçim\w* (temizle|kaldır|iptal)|temizle /.test(x)) return 'temizle';
    if (/ pdf | pe de fe | pede fe | pdf olarak/.test(x)) return 'pdf';
    if (/markdown|mark daun| md | em de |\.md/.test(x)) return 'md';
    if (/pano|kopyala/.test(x)) return 'pano';
    return '';
  }

  /* ============================================================ 1.4 NOT = YAZI SAYFASI (Google Keep / Apple Notlar gibi)
     Not, serbest yazılan bir sayfadır: her paragraf bir «blok» (yazı, başlık, madde, ✓ yapılacak, dosya, sesle yazılan). Yazdıkça kendiliğinden
     kaydedilir. Enter yeni paragraf açar, paragraf başında silme ile bir üsttekiyle birleşir. «# » başlık, «- » madde, «[] » ✓ kutusu yapar.
     Bir paragrafa BASILI TUTUNCA seçim başlar; seçilenler seçim sırasıyla 1, 2, 3 diye numaralanır: 📋 panoya, 📄 .md, 📕 PDF, 📤 çıktı sepetine,
     taşı, sil. Saatler gizli (paragrafa basılı tutunca altta yazar). */
  var NOT = null, SECIM = [], SECIM_KIPI = false, ODAK = null, KUYRUK = Promise.resolve(), KAYIT_Z = {};
  var KUYRUK_SAYI = 0;
  function kuyruk(f) { KUYRUK_SAYI++; KUYRUK = KUYRUK.then(f).catch(function (e) { hataGoster(e); }).then(function () { KUYRUK_SAYI--; }); return KUYRUK; }
  function notCiz(nid) {
    SECIM = []; SECIM_KIPI = false; ODAK = null;
    ustBaslik('Not', function () { location.hash = '#notlar'; });
    icerik.innerHTML = '<div class="bos soluk">Açılıyor…</div>';
    api('GET', '/api/not/' + nid).then(function (j) { NOT = j.not; notIcCiz(); yazmaAc(); sesIsit(); }).catch(function (e) { hataGoster(e); location.hash = '#notlar'; });
  }
  function notYenile() {
    return kuyruk(function () { return api('GET', '/api/not/' + NOT.id).then(function (j) { NOT = j.not; notIcCiz(); }); });
  }
  function blokBul(id) { return NOT.satirlar.find(function (x) { return String(x.id) === String(id); }); }
  function notIcCiz() {
    ustBaslik(NOT.baslik, function () { location.hash = '#notlar'; });
    icerik.innerHTML = '';
    var bas = el('<div class="belge-ust"><input class="belge-baslik" maxlength="200" aria-label="Notun adı"><button class="ikon-d" id="notMenu" title="Not menüsü">' + ikon('uc') + '</button></div>');
    icerik.appendChild(bas);
    var bi = bas.querySelector('.belge-baslik'); bi.value = NOT.baslik;
    bi.addEventListener('change', function () { var v = bi.value.trim(); if (!v || v === NOT.baslik) { bi.value = NOT.baslik; return; } kuyruk(function () { return api('PATCH', '/api/not/' + NOT.id, { baslik: v }).then(function () { NOT.baslik = v; ustBaslik(v, function () { location.hash = '#notlar'; }); bildir('Adı değişti.'); }); }); });
    bi.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); bi.blur(); var ilk = icerik.querySelector('.bk-ic'); if (ilk) odakla(ilk, 0); } });
    $('#notMenu').onclick = function () {
      menu(this, [
        { ad: 'Seç (paragrafları)', ikon: 'sec', g: 'not-sec', f: function () { secimBaslat(null); } },
        { ad: NOT.sabit ? 'Sabitlemeyi kaldır' : 'Üste sabitle', ikon: 'yildiz', f: function () { api('PATCH', '/api/not/' + NOT.id, { sabit: !NOT.sabit }).then(function () { NOT.sabit = !NOT.sabit; bildir('Tamam.'); }); } },
        { ad: 'Hatırlatma kur…', ikon: 'zil', g: 'hatirlat', f: function () { hatirlatmaKur(NOT.baslik, NOT.id, null); } },
        { ad: '📋 Panoya kopyala (bütün not)', ikon: 'kopya', f: function () { api('GET', '/api/disa?ogeler=n' + NOT.id).then(function (j) { panoya(j.metin); }).catch(hataGoster); } },
        { ad: '📄 Markdown (.md) indir', ikon: 'indir', f: function () { location.href = '/api/disa?bicim=md&ogeler=n' + NOT.id; } },
        { ad: '📕 PDF olarak kaydet', ikon: 'belge', f: function () { location.href = '/yazdir?ogeler=n' + NOT.id; } },
        { ad: '📤 Çıktı sepetine ekle', ikon: 'arti', f: function () { sepeteEkle([{ t: 'n', id: NOT.id, ad: NOT.baslik }]); } },
        { ad: 'Klasörünü aç (Dosyalar)', ikon: 'dosya', f: function () { location.hash = '#dosyalar/' + NOT.klasor; } },
        { ad: 'Bu notun geçmişi', ikon: 'gecmis', g: 'not-gecmis', f: function () { location.hash = '#gecmis'; } },
        '-',
        { ad: 'Notu sil (çöp kutusuna)', ikon: 'cop', tehlike: true, f: function () { onayla('«' + NOT.baslik + '» notu çöp kutusuna taşınsın mı? 30 gün içinde geri alınabilir.', true).then(function (e) { if (e) api('DELETE', '/api/not/' + NOT.id).then(function () { location.hash = '#notlar'; }).catch(hataGoster); }); } }
      ]);
    };
    if (SECIM_KIPI) icerik.appendChild(secimCubugu());
    var bl = el('<div class="belge' + (SECIM_KIPI ? ' secim-kipi' : '') + '"></div>');
    NOT.satirlar.forEach(function (s) { bl.appendChild(blokCiz(s)); });
    icerik.appendChild(bl);
    var alt = el('<div class="belge-alt" title="Yazmak için dokunun"></div>');
    alt.onclick = function () { if (SECIM_KIPI) return; var son = NOT.satirlar[NOT.satirlar.length - 1]; if (son && son.tur !== 'dosya' && !(son.metin || '').trim()) { var e = icerik.querySelector('.blk[data-id="' + son.id + '"] .bk-ic'); if (e) return odakla(e, 0); } yeniBlok(son ? son.id : null, 'p', '', true); };
    if (!NOT.satirlar.length) alt.innerHTML = '<span class="soluk">Yazmaya başlamak için buraya dokunun ya da 🎤 ile konuşun.</span>';
    icerik.appendChild(alt);
    gizlilikUygula(icerik);
  }
  function blokCiz(s) {
    var b = s.bicim || 'p', secS = SECIM.indexOf(String(s.id));
    var r = el('<div class="blk b-' + (s.tur === 'dosya' ? 'dosya' : b) + (s.tamam ? ' tamam' : '') + (secS >= 0 ? ' secili' : '') + '" data-id="' + s.id + '"></div>');
    r._s = s;
    if (SECIM_KIPI) r.appendChild(el('<span class="blk-no">' + (secS >= 0 ? secS + 1 : '') + '</span>'));
    if (s.tur === 'dosya') {
      var res = /^image\/|^video\//.test(s.mime || '');
      var ek = el('<div class="ek">' + (res ? '<img loading="lazy" src="/onizleme?yol=' + encodeURIComponent(s.dosya) + '&en=480" alt="">' :
        '<span class="dosya-ikon">' + h((s.dosya_ad || '').split('.').pop().slice(0, 4).toUpperCase()) + '</span>') +
        '<div style="min-width:0"><div class="ad">' + h(s.dosya_ad) + '</div><div class="soluk kucuk">' + boyutYaz(s.boyut) + (s.neden ? ' · ' + h(s.neden) : '') + '</div></div></div>');
      ek.onclick = function () { if (!SECIM_KIPI) izle({ yol: s.dosya, ad: s.dosya_ad, mime: s.mime }); };
      r.appendChild(ek);
    } else if (b === 'kaynak') {      /* 1.8.5: Bilgin Kaydet — kaydın kaynağı (sayfa adı, adresi, saati); dokununca sayfa açılır */
      var url = /^https?:\/\//i.test(s.neden || '') ? s.neden : '', no = 0;
      for (var i_ = 0; i_ < NOT.satirlar.length; i_++) { if ((NOT.satirlar[i_].bicim || 'p') === 'kaynak') no++; if (NOT.satirlar[i_] === s) break; }
      var ka = el('<a class="kaynak"' + (url ? ' href="' + h(url) + '" target="_blank" rel="noopener noreferrer"' : '') + '><span class="kaynak-no">🔗 Kayıt ' + no + '</span><span class="kaynak-ad"></span><span class="kaynak-alt"></span></a>');
      ka.querySelector('.kaynak-ad').textContent = s.metin || url;
      ka.querySelector('.kaynak-alt').textContent = (url ? url.replace(/^https?:\/\/(www\.)?/i, '').split(/[\/?#]/)[0] + ' · ' : '') + zamanYaz(s.olusturma || '');
      r.appendChild(ka);
    } else {
      if (b === 'todo') { var k = el('<input type="checkbox" class="bk-kutu"' + (s.tamam ? ' checked' : '') + ' aria-label="Yapıldı">'); k.onchange = function () { s.tamam = k.checked ? 1 : 0; r.classList.toggle('tamam', k.checked); kuyruk(function () { return gercek(s) ? api('PATCH', '/api/satir/' + s.id, { tamam: s.tamam }) : null; }); }; r.appendChild(k); }
      if (b === 'li') r.appendChild(el('<span class="bk-nokta">•</span>'));
      var ic = el('<div class="bk-ic" contenteditable="' + (SECIM_KIPI ? 'false' : 'true') + '" spellcheck="true"></div>');
      ic.textContent = s.metin || '';
      blokOlaylari(r, ic, s);
      r.appendChild(ic);
      if (s.ses) { var a = el('<button class="bk-ses" title="Ses kaydını dinle">▶</button>'); a.onclick = function (e) { e.stopPropagation(); var au = r.querySelector('audio'); if (au) { au.remove(); return; } au = el('<audio controls autoplay src="/dosya?yol=' + encodeURIComponent(s.ses) + '"></audio>'); r.appendChild(au); }; r.appendChild(a); }
    }
    uzunBas(r, function () { if (!SECIM_KIPI) secimBaslat(String(s.id)); });
    r.addEventListener('click', function (e) { if (SECIM_KIPI) { e.preventDefault(); secimDegis(String(s.id)); } });
    return r;
  }
  function uzunBas(r, f) {
    var z = null, x0 = 0, y0 = 0;
    r.addEventListener('touchstart', function (e) { var t = e.touches[0]; x0 = t.clientX; y0 = t.clientY; z = setTimeout(function () { z = 'uzun'; f(); }, 550); }, { passive: true });
    r.addEventListener('touchmove', function (e) { var t = e.touches[0]; if (z && z !== 'uzun' && (Math.abs(t.clientX - x0) > 10 || Math.abs(t.clientY - y0) > 10)) { clearTimeout(z); z = null; } }, { passive: true });
    r.addEventListener('touchend', function (e) { if (z === 'uzun') { e.preventDefault(); } else clearTimeout(z); z = null; });
    r.addEventListener('contextmenu', function (e) { e.preventDefault(); f(); });
  }
  function odakla(ic, konum) {
    ic.focus();
    try {
      var sel = window.getSelection(), rg = document.createRange();
      var tn = ic.firstChild;
      if (!tn) { rg.setStart(ic, 0); } else { var n = konum == null ? (tn.textContent || '').length : Math.min(konum, (tn.textContent || '').length); rg.setStart(tn, n); }
      rg.collapse(true); sel.removeAllRanges(); sel.addRange(rg);
    } catch (e) { /* */ }
  }
  function imlec(ic) {
    var sel = window.getSelection(); if (!sel.rangeCount) return { bas: 0, son: 0 };
    var r = sel.getRangeAt(0), on = document.createRange(); on.selectNodeContents(ic); on.setEnd(r.startContainer, r.startOffset);
    var bas = on.toString().length; return { bas: bas, son: bas + r.toString().length };
  }
  function metinAl(ic) { return (ic.innerText || ic.textContent || '').replace(/ /g, ' ').replace(/\n$/, ''); }
  function gercek(s) { return s && String(s.id).indexOf('y') !== 0; }
  function idGuncelle(s) { icerik.querySelectorAll('.blk').forEach(function (e) { if (e._s === s) e.dataset.id = String(s.id); }); }
  function kaydetGec(r, ic, hemen) {
    var s = r._s; if (!s) return;
    clearTimeout(s._z);
    var f = function () { s._z = null; var m = metinAl(ic); if (s.metin === m) return; s.metin = m; kuyruk(function () { return gercek(s) ? api('PATCH', '/api/satir/' + s.id, { metin: s.metin }) : null; }); };
    if (hemen) f(); else s._z = setTimeout(f, 700);
  }
  function blokOlaylari(r, ic, s) {
    ic.addEventListener('focus', function () { ODAK = r.dataset.id; siraCiz(); });
    ic.addEventListener('input', function () {
      var m = metinAl(ic), b = s.bicim || 'p';
      var kisa = { '# ': 'h', '## ': 'h', '- ': 'li', '* ': 'li', '[] ': 'todo', '[ ] ': 'todo' };
      for (var k in kisa) if (b === 'p' && m.indexOf(k) === 0) { ic.textContent = m.slice(k.length); bicimVer(r, kisa[k]); return; }
      kaydetGec(r, ic);
    });
    ic.addEventListener('blur', function () { kaydetGec(r, ic, true); });
    ic.addEventListener('paste', function (e) { e.preventDefault(); var t = (e.clipboardData || window.clipboardData).getData('text/plain'); document.execCommand('insertText', false, t); });
    ic.addEventListener('keydown', function (e) {
      var m = metinAl(ic), ik = imlec(ic), b = s.bicim || 'p';
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        if ((b === 'li' || b === 'todo') && !m.trim()) return bicimVer(r, 'p');      // boş maddede Enter: listeden çık
        var once = m.slice(0, ik.bas), sonra = m.slice(ik.son);
        ic.textContent = once; kaydetGec(r, ic, true);
        yeniBlok(r.dataset.id, (b === 'li' || b === 'todo') ? b : 'p', sonra, true);
      } else if (e.key === 'Backspace' && ik.bas === 0 && ik.son === 0) {
        if (b !== 'p') { e.preventDefault(); return bicimVer(r, 'p'); }
        var onceki = r.previousElementSibling, oic = onceki && onceki.querySelector('.bk-ic');
        if (!oic) return;
        e.preventDefault();
        var birles = metinAl(oic).length;
        oic.textContent = metinAl(oic) + m;
        kaydetGec(onceki, oic, true);
        blokSilYerel(r); odakla(oic, birles);
      }
    });
  }
  function bicimVer(r, b) {
    var s = r._s; if (!s) return;
    s.bicim = b; var ic = r.querySelector('.bk-ic'), m = ic ? metinAl(ic) : '';
    s.metin = m;
    kuyruk(function () { return gercek(s) ? api('PATCH', '/api/satir/' + s.id, { bicim: s.bicim, metin: s.metin }) : null; });      /* yeni paragraf henüz kaydedilmediyse biçimi kayıtla birlikte gider */
    var y = blokCiz(s); r.replaceWith(y); var yic = y.querySelector('.bk-ic'); if (yic) odakla(yic, null);
  }
  var YEREL_NO = 0;
  function yeniBlok(sonraId, bicim, metin, odak) {
    var gecici = 'y' + (++YEREL_NO), s = { id: gecici, tur: 'yazi', metin: metin || '', bicim: bicim || 'p', tamam: 0, olusturma: '', guncelleme: '' };
    var i = sonraId ? NOT.satirlar.findIndex(function (x) { return String(x.id) === String(sonraId); }) : NOT.satirlar.length - 1;
    NOT.satirlar.splice(i + 1, 0, s);
    var r = blokCiz(s), kap = icerik.querySelector('.belge');
    var once = sonraId && kap.querySelector('.blk[data-id="' + sonraId + '"]');
    if (once) once.after(r); else kap.appendChild(r);
    var alt = icerik.querySelector('.belge-alt'); if (alt) alt.innerHTML = '';
    if (odak) odakla(r.querySelector('.bk-ic'), 0);
    function once_s() { var i = NOT.satirlar.indexOf(s); var o = i > 0 ? NOT.satirlar[i - 1] : null; return o && gercek(o) ? Number(o.id) : null; }
    kuyruk(function () {
      var on_ = once_s();
      return api('POST', '/api/not/' + NOT.id + '/satir', { tur: 'yazi', metin: s.metin, bicim: s.bicim, bos_olur: true, sonra_id: on_ })
        .then(function (j) { s.id = j.id; idGuncelle(s); if (ODAK === gecici) ODAK = String(j.id); var e = icerik.querySelector('.blk[data-id="' + s.id + '"]'), ic = e && e.querySelector('.bk-ic'); if (ic && metinAl(ic) !== s.metin) kaydetGec(e, ic, true); });
    });
    return r;
  }
  function blokSilYerel(r) {
    var s = r._s, i = NOT.satirlar.indexOf(s);
    if (i >= 0) NOT.satirlar.splice(i, 1);
    r.remove(); if (s) { clearTimeout(s._z); s._silindi = true; }
    kuyruk(function () { return gercek(s) ? api('DELETE', '/api/satir/' + s.id) : null; });
  }
  /* ---- seçim: basılı tut → numaralı seçim */
  function secimBaslat(id) { SECIM_KIPI = true; SECIM = id ? [id] : []; try { document.activeElement && document.activeElement.blur(); } catch (e) { /* */ } notIcCiz(); siraCiz(); }
  function secimBitir() { SECIM_KIPI = false; SECIM = []; notIcCiz(); siraCiz(); }
  function secimDegis(id) {
    var i = SECIM.indexOf(id); if (i >= 0) SECIM.splice(i, 1); else SECIM.push(id);
    icerik.querySelectorAll('.blk').forEach(function (b) { var j = SECIM.indexOf(b.dataset.id); b.classList.toggle('secili', j >= 0); var n = b.querySelector('.blk-no'); if (n) n.textContent = j >= 0 ? j + 1 : ''; });
    var ss = $('#secSay'); if (ss) ss.textContent = SECIM.length + ' seçili';
    secimBilgi();
  }
  function secimBilgi() { /* 1.8.2: ayrıntı «İşlemler» menüsünün başında */ }
  function secimYazildi() {
    if (SECIM.length !== 1) return '';
    var s = blokBul(SECIM[0]);
    return s && s.olusturma ? 'Yazıldı: ' + zamanYaz(s.olusturma) + (s.guncelleme && s.guncelleme !== s.olusturma ? ' · düzeltildi: ' + zamanYaz(s.guncelleme) : '') : '';
  }
  /* 1.8.2 (işletme sahibi 18.12 00:42 «kocaman, karmaşık»): ince tek satır — ✕ · N seçili · İşlemler ▾; işlemler sade listede */
  function secimCubugu() {
    var tc = el('<div class="toplu-cubuk ince"><button class="tc-kapat" title="Seçimden çık" aria-label="Seçimden çık">✕</button><b id="secSay">' + SECIM.length + ' seçili</b><button class="tc-islem">İşlemler ▾</button></div>');
    tc.querySelector('.tc-kapat').onclick = function () { topluIslem('bitti'); };
    var ib = tc.querySelector('.tc-islem');
    ib.onclick = function () {
      var y = secimYazildi();
      menu(ib, [
        y ? { bilgi: y } : null, y ? '-' : null,
        { ad: 'Panoya kopyala', ikon: 'kopya', f: function () { topluIslem('pano'); } },
        { ad: '.md olarak indir', ikon: 'indir', f: function () { topluIslem('md'); } },
        { ad: 'PDF olarak indir', ikon: 'belge', f: function () { topluIslem('pdf'); } },
        { ad: 'Çıktı sepetine ekle', f: function () { topluIslem('sepet'); } },
        ROL === 'uye' ? null : { ad: 'Bloga gönder', ikon: 'yazi', f: function () { topluIslem('bloga'); } },
        '-',
        { ad: 'Başka nota taşı', f: function () { topluIslem('tasi'); } },
        { ad: 'Başka nota kopyala', f: function () { topluIslem('kopyala'); } },
        { ad: 'Yukarı taşı', f: function () { topluIslem('yukari'); } },
        { ad: 'Aşağı taşı', f: function () { topluIslem('asagi'); } },
        { ad: 'Hatırlatma kur', ikon: 'zil', f: function () { topluIslem('hatirlat'); } },
        '-',
        { ad: 'Sil (çöp kutusuna)', ikon: 'cop', tehlike: true, f: function () { topluIslem('sil'); } }
      ]);
    };
    return tc;
  }
  function topluIslem(t) {
    var idler = SECIM.filter(function (x) { return x.indexOf('y') !== 0; });
    if (t === 'bitti') return secimBitir();
    if (!idler.length) return bildir('Önce paragraflara dokunarak seçin.', true);
    var og = idler.map(function (x) { return 's' + x; }).join(',');
    if (t === 'pano') return api('GET', '/api/disa?ogeler=' + og).then(function (j) { panoya(j.metin); }).catch(hataGoster);
    if (t === 'md') { location.href = '/api/disa?bicim=md&ogeler=' + og; return; }
    if (t === 'pdf') { location.href = '/yazdir?ogeler=' + og; return; }
    if (t === 'sepet') return sepeteEkle(idler.map(function (x) { var s = blokBul(x); return { t: 's', id: Number(x), ad: NOT.baslik + ' · ' + ((s && (s.metin || s.dosya_ad)) || '').slice(0, 60) }; }));
    if (t === 'bloga') return bloga(idler.map(Number));
    if (t === 'hatirlat') { var s1 = blokBul(idler[0]); return hatirlatmaKur((s1 && (s1.metin || s1.dosya_ad)) || NOT.baslik, NOT.id, Number(idler[0])); }
    if (t === 'yukari' || t === 'asagi') {
      if (idler.length !== 1) return bildir('Yer değiştirmek için tek paragraf seçin.', true);
      var i = NOT.satirlar.findIndex(function (x) { return String(x.id) === idler[0]; });
      var g = t === 'yukari' ? (i > 1 ? { sonra_id: NOT.satirlar[i - 2].id } : (i === 1 ? { en_uste: true } : null)) : (i < NOT.satirlar.length - 1 ? { sonra_id: NOT.satirlar[i + 1].id } : null);
      if (!g) return;
      return api('POST', '/api/satir/' + idler[0] + '/tasi', g).then(function () { return notYenile(); }).catch(hataGoster);
    }
    if (t === 'sil') return onayla(idler.length + ' paragraf çöp kutusuna taşınsın mı? 30 gün içinde geri alınabilir.', true).then(function (e) { if (e) api('POST', '/api/toplu', { islem: 'sil', satirlar: idler.map(Number) }).then(function () { SECIM = []; notYenile(); }).catch(hataGoster); });
    notSec(t === 'tasi' ? 'Hangi nota taşınsın?' : 'Hangi nota kopyalansın?', t === 'tasi' ? NOT.id : null).then(function (n) {
      if (n) api('POST', '/api/toplu', { islem: t, satirlar: idler.map(Number), not_id: n }).then(function () { bildir('Tamam.'); SECIM = []; notYenile(); }).catch(hataGoster);
    });
  }
  /* ---- 📤 ÇIKTI SEPETİ: değişik notlardan seçilenler, istediğiniz sırayla tek çıktı */
  function sepet() { try { return JSON.parse(localStorage.getItem('depo_sepet') || '[]'); } catch (e) { return []; } }
  function sepetYaz(l) { try { localStorage.setItem('depo_sepet', JSON.stringify(l)); } catch (e) { /* */ } }
  function sepeteEkle(ogeler) {
    var l = sepet(), var_ = {}; l.forEach(function (o) { var_[o.t + o.id] = 1; });
    ogeler.forEach(function (o) { if (!var_[o.t + o.id]) l.push(o); });
    sepetYaz(l); bildir('📤 Çıktı sepetinde ' + l.length + ' parça. Notlar → «📤 Çıktı» ile sıralayıp indirin.');
  }
  function sepetCiz() {
    ustBaslik('Çıktı', function () { location.hash = '#notlar'; });
    var l = sepet();
    icerik.innerHTML = '<div class="sepet-ust"><h2>📤 Çıktı sırası</h2><p class="soluk kucuk">Sırayı ↑ ↓ ile değiştirin; panoya, .md ya da PDF bu sırayla çıkar.</p></div>';
    if (!l.length) { icerik.appendChild(el('<div class="bos">' + ikon('belge') + '<p>Sepet boş. Notlar listesinde ya da bir notun içinde basılı tutup seçin, «📤 Sepete» deyin.</p></div>')); return; }
    var k = el('<div class="kart d-liste sepet-liste"></div>');
    l.forEach(function (o, i) {
      var r = el('<div class="d-sat"><span class="blk-no">' + (i + 1) + '</span><span class="ad">' + (o.t === 'n' ? '📝 ' : '¶ ') + h(o.ad) + '</span><button class="ikon-d" title="Yukarı">↑</button><button class="ikon-d" title="Aşağı">↓</button><button class="ikon-d" title="Çıkar">' + ikon('kapat') + '</button></div>');
      var b = r.querySelectorAll('button');
      b[0].onclick = function () { if (i) { var x = l.splice(i, 1)[0]; l.splice(i - 1, 0, x); sepetYaz(l); sepetCiz(); } };
      b[1].onclick = function () { if (i < l.length - 1) { var x = l.splice(i, 1)[0]; l.splice(i + 1, 0, x); sepetYaz(l); sepetCiz(); } };
      b[2].onclick = function () { l.splice(i, 1); sepetYaz(l); sepetCiz(); };
      k.appendChild(r);
    });
    icerik.appendChild(k);
    var og = l.map(function (o) { return o.t + o.id; }).join(',');
    var dg = el('<div class="dugmeler" style="margin:14px 0"><button class="dugme ana-d">📋 Panoya kopyala</button><button class="dugme">📄 .md indir</button><button class="dugme">📕 PDF</button><span style="flex:1"></span><button class="dugme tehlike">Sepeti boşalt</button></div>');
    var d = dg.querySelectorAll('button');
    d[0].onclick = function () { api('GET', '/api/disa?ogeler=' + og).then(function (j) { panoya(j.metin); }).catch(hataGoster); };
    d[1].onclick = function () { location.href = '/api/disa?bicim=md&ogeler=' + og; };
    d[2].onclick = function () { location.href = '/yazdir?ogeler=' + og; };
    d[3].onclick = function () { onayla('Sepet boşalsın mı? (Notlar silinmez.)').then(function (e) { if (e) { sepetYaz([]); sepetCiz(); } }); };
    icerik.appendChild(dg);
    var on = el('<div class="kart ic onizleme-md"><p class="soluk">Ön izleme hazırlanıyor…</p></div>'); icerik.appendChild(on);
    api('GET', '/api/disa?ogeler=' + og).then(function (j) { on.innerHTML = '<pre class="md-on"></pre>'; on.firstChild.textContent = j.metin; }).catch(function (e) { on.innerHTML = '<p>' + h(e.message) + '</p>'; });
  }
  function notSec(baslik, haric) {
    return api('GET', '/api/notlar').then(function (j) {
      var l = j.notlar.filter(function (n) { return n.id !== haric; }).map(function (n) { return { html: '<b>' + h(n.baslik) + '</b><br><span class="soluk kucuk">' + zamanYaz(n.guncelleme) + '</span>', v: n.id }; });
      l.unshift({ html: '<b>＋ Yeni not oluştur</b>', v: 'yeni' });
      return secim(baslik, l).then(function (v) {
        if (v !== 'yeni') return v;
        return sor('Yeni not adı', '').then(function (ad) { if (ad === null) return null; return api('POST', '/api/notlar', { baslik: ad }).then(function (k) { return k.id; }); });
      });
    });
  }
  function yaziSec() {
    return api('GET', '/api/blog').then(function (j) {
      var l = j.yazilar.map(function (y) { return { html: '<b>' + h(y.baslik) + '</b> <span class="rozet ' + (y.durum === 'yayinda' ? 'yesil' : '') + '">' + (y.durum === 'yayinda' ? 'yayında' : 'taslak') + '</span>', v: y.id }; });
      l.unshift({ html: '<b>＋ Yeni blog yazısı</b>', v: 'yeni' });
      return secim('Hangi blog yazısına?', l);
    });
  }
  function bloga(idler) {
    return yaziSec().then(function (v) {
      if (v === null) return;
      var p = v === 'yeni' ? sor('Yazının başlığı', NOT ? NOT.baslik : '') : Promise.resolve(null);
      return p.then(function (baslik) {
        if (v === 'yeni' && baslik === null) return;
        return api('POST', '/api/toplu', { islem: 'bloga', satirlar: idler, yazi_id: v === 'yeni' ? null : v, baslik: baslik || '' }).then(function (j) {
          bildir(j.eklenen + ' satır blog yazısına eklendi (henüz yayında değil).');
          onayla('Blog yazısını şimdi açıp yayımlamak ister misiniz?').then(function (e) { if (e) location.hash = '#yazi/' + j.yazi_id; });
        });
      });
    }).catch(hataGoster);
  }
  function panoya(t) {
    (navigator.clipboard ? navigator.clipboard.writeText(t) : Promise.reject()).then(function () { bildir('Panoya kopyalandı.'); }).catch(function () {
      var a = document.createElement('textarea'); a.value = t; document.body.appendChild(a); a.select(); try { document.execCommand('copy'); bildir('Panoya kopyalandı.'); } catch (e) {} a.remove();
    });
  }
  // ------------------------------------------------------------ YAZMA KUTUSU + SESLE YAZMA
  var yazma = $('#yazma'), DIKTE = null, YZ_SES = null, YZ_DIKTE = null, YZ_BEKLE = false;      /* YZ_BEKLE: ■'e basıldı, son hâl yolda */      /* 1.8.2: YZ_SES = kutudaki yazının ses kaydı; YZ_DIKTE = sesle gelen ilk hâl (iyileştirme için) */
  function yazmaKapat() { yazma.hidden = true; if (DIKTE) DIKTE.iptal(); }
  function yazmaAc() {
    yazma.hidden = false;
    var eski = $('#yzMetin') ? $('#yzMetin').value : '';
    yazma.innerHTML = '<div class="kutu k14"><textarea id="yzMetin" rows="1" placeholder="Buraya yazın ya da 🎤 ile söyleyin…"></textarea><div class="canli" id="yzCanli" hidden></div><div class="sira" id="yzSira"></div></div>';
    var t = $('#yzMetin'); t.value = eski;
    t.addEventListener('input', function () { yzBoy(); yzGonderDurum(); });
    t.addEventListener('keydown', function (e) { if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); yzGonder(); } });
    siraCiz(); yzBoy();
  }
  /* 1.8.2 (işletme sahibi 18.12.2026 01:16–01:17, «Claude'daki gibi»): konuş → ■ → yazı kutuya gelir, düzeltilebilir → ↑ ile nota eklenir.
     Klavyeyle de kutuya yazılıp ↑ ile eklenir. Hiçbir şey kendiliğinden nota eklenmez; yazı kaybolmaz. */
  function yzBoy() { var t = $('#yzMetin'); if (!t) return; t.style.height = 'auto'; t.style.height = Math.min(t.scrollHeight, innerHeight * 0.4) + 'px'; }
  function yzGonderDurum() {      /* 1.8.3: «düzeltiliyor» yazısı yok; son hâl gelene kadar ↑ içinde küçük dönen halka */
    var g = $('#yzGonder'), t = $('#yzMetin');
    if (g && t) { g.disabled = !t.value.trim() || YZ_BEKLE; g.classList.toggle('bekliyor', YZ_BEKLE); g.title = YZ_BEKLE ? 'Son hâli geliyor…' : 'Nota ekle'; }
  }
  function yzKutuya(metin, sesYolu) {
    var t = $('#yzMetin'); if (!t) return;
    t.value = metin || ''; if (sesYolu && !YZ_SES) YZ_SES = sesYolu;
    t.hidden = false; yzBoy(); yzGonderDurum();
  }
  function yzGonder() {
    var t = $('#yzMetin'); if (!t || DIKTE) return;
    var metin = t.value.trim(); if (!metin) return;
    var s = dikteEkle(metin, YZ_SES);
    SON_BLOK = YZ_DIKTE && YZ_DIKTE === metin ? { s: s, metin: metin } : null;      /* büyük modelin düzeltmesi sonradan gelirse, elle değiştirilmediyse */
    t.value = ''; YZ_SES = null; YZ_DIKTE = null; yzBoy(); yzGonderDurum();
  }
  /* 1.4: alt çubuk = biçim düğmeleri + 📎 + 🎤 + ↑ */
  function siraCiz() {
    var s = $('#yzSira'); if (!s) return;
    if (DIKTE) {
      s.innerHTML = '<button class="yuvarlak" id="yzIptal" title="Söyleneni sil">' + ikon('kapat') + '</button><div class="dalga" id="yzDalga"></div><span class="sure" id="yzSure">0:00</span>' +
        '<button class="yuvarlak gonder" id="yzDur" title="Durdur (yazı kutuya gelir)">' + ikon('dur') + '</button>';
      $('#yzIptal').onclick = function () { DIKTE.iptal(); };
      $('#yzDur').onclick = function () { DIKTE.bitir(true); };
      var d = $('#yzDalga'); for (var i = 0; i < 48; i++) d.appendChild(document.createElement('i'));
      return;
    }
    var kt = s.closest('.kutu'); if (kt) kt.style.display = SECIM_KIPI ? 'none' : '';      /* 1.8.2: seçimdeyken alttaki şerit yer kaplamaz */
    if (SECIM_KIPI) { s.innerHTML = ''; return; }
    var tm = $('#yzMetin'); if (tm) tm.hidden = false;
    var b = ODAK && NOT && blokBul(ODAK), bc = b ? (b.bicim || 'p') : '';
    /* 1.8.3 (işletme sahibi 18.12 06:45): yazı biçimleri en solda tek «Aa» düğmesinde, dokununca açılır (Word'deki gibi); satır: Aa · 📎 · 🎤 · ↑ */
    s.innerHTML = '<button class="yuvarlak aa183" id="yzAa" data-g="yazma-bicim" title="Yazı biçimi">Aa</button>' +
      '<button class="yuvarlak" id="yzEk" data-g="yazma-ek" title="Dosya / resim ekle">' + ikon('ek') + '</button><span class="bosluk"></span>' +
      '<button class="yuvarlak buyuk-mik mik182" id="yzMik" data-g="yazma-mikrofon" title="Sesle yaz">' + ikon('mikrofon') + '</button>' +
      '<button class="yuvarlak gonder" id="yzGonder" title="Nota ekle" aria-label="Nota ekle">' + ikon('yukari') + '</button>';
    var aa = $('#yzAa');
    aa.onmousedown = function (e) { e.preventDefault(); };      // yazıdaki imleç kaybolmasın
    aa.onclick = function () {
      menu(aa, [['p', '¶  Yazı (paragraf)'], ['h', 'B  Başlık'], ['li', '•  Madde'], ['todo', '☑  Yapılacak kutusu']].map(function (x) {
        return { ad: (bc === x[0] ? '✓ ' : '') + x[1], f: function () {
          var r = ODAK && icerik.querySelector('.blk[data-id="' + ODAK + '"]');
          if (!r) { var son = NOT.satirlar[NOT.satirlar.length - 1]; return yeniBlok(son ? son.id : null, x[0], '', true); }
          bicimVer(r, x[0]); siraCiz();
        } };
      }));
    };
    $('#yzEk').onclick = dosyaEkleNot;
    $('#yzMik').onclick = dikteBasla;
    $('#yzGonder').onclick = yzGonder; yzGonderDurum();
    gizlilikUygula(s);
  }
  /* sesle yazılan: imlecin olduğu paragrafın altına yeni paragraf (ses kaydıyla) */
  var SON_BLOK = null;
  /* 1.5: büyük model aynı kaydı daha doğru yazınca, paragraf o arada elle değiştirilmediyse sessizce yenilenir */
  function dikteIyilestir(s, eski, yeni) {
    if (!s || s._silindi || !yeni || yeni === eski || NOT.satirlar.indexOf(s) < 0 || s.metin !== eski) return;
    var e = Array.prototype.find.call(icerik.querySelectorAll('.blk'), function (x) { return x._s === s; }), ic = e && e.querySelector('.bk-ic');
    if (!ic || document.activeElement === ic || metinAl(ic) !== eski) return;
    ic.textContent = yeni; kaydetGec(e, ic, true);
  }
  function dikteEkle(metin, sesYolu) {
    if (!NOT || !metin) return null;
    var sonra = ODAK && blokBul(ODAK) ? ODAK : (NOT.satirlar.length ? NOT.satirlar[NOT.satirlar.length - 1].id : null);
    var s = { id: 'y' + (++YEREL_NO), tur: sesYolu ? 'ses' : 'yazi', metin: metin, bicim: 'p', ses: sesYolu, tamam: 0 };
    var i = sonra ? NOT.satirlar.findIndex(function (x) { return String(x.id) === String(sonra); }) : -1;
    NOT.satirlar.splice(i + 1, 0, s);
    var r = blokCiz(s), kap = icerik.querySelector('.belge'), once = sonra && kap.querySelector('.blk[data-id="' + sonra + '"]');
    if (once) once.after(r); else kap.appendChild(r);
    var alt = icerik.querySelector('.belge-alt'); if (alt) alt.innerHTML = '';
    ODAK = s.id;
    r.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
    kuyruk(function () {
      var on = r.previousElementSibling ? r.previousElementSibling.dataset.id : null;
      return api('POST', '/api/not/' + NOT.id + '/satir', { tur: s.tur, metin: metin, ses: sesYolu || null, sonra_id: on && on.indexOf('y') !== 0 ? Number(on) : null })
        .then(function (j) { s.id = j.id; idGuncelle(s); ODAK = String(j.id); if (s.metin !== metin) return api('PATCH', '/api/satir/' + s.id, { metin: s.metin }); });
    });
    return s;
  }

  function dikteBasla() {
    if (!navigator.mediaDevices || !window.AudioWorkletNode) return bildir('Bu tarayıcı mikrofonu desteklemiyor (Chrome ya da Safari kullanın).', true);
    if (!window.isSecureContext) return bildir('Mikrofon yalnız güvenli (https) adreste çalışır.', true);
    var t = $('#yzMetin'), canli = $('#yzCanli'), onEk = t ? t.value.trim() : '';      /* 1.8.2: kutuda yazı varsa söylenen arkasına eklenir */
    var ws, ctx, kaynak, dugum, akis, bas = Date.now(), zaman, bitti = false, gonderSonra = false, bekleZ = null, kayit = null, yavasZ = null;
    /* 1.8.4 (işletme sahibi 18.12 07:51: «mobil veride çok bekliyorum»): tarayıcı destekliyorsa ses sıkıştırılarak (Opus, ~32 kbit/sn) gönderilir —
       ham sesin yaklaşık sekizde biri; desteklemiyorsa (bazı iPhone'lar) eski yol. */
    var OPUS = 'audio/webm;codecs=opus', sikistir = !!(window.MediaRecorder && MediaRecorder.isTypeSupported && MediaRecorder.isTypeSupported(OPUS));
    DIKTE = {
      iptal: function () { bitti = true; temizle(); try { ws && ws.readyState === 1 && ws.send(JSON.stringify({ t: 'iptal' })); } catch (e) {} kapatGorunum(onEk); },
      bitir: function (hemen) {
        if (bitti) return; bitti = true; gonderSonra = hemen; if (!kayit || kayit.state === 'inactive') temizle(true); else { clearInterval(zaman); try { dugum && dugum.disconnect(); } catch (e) {} }
        /* 1.8.2 (işletme sahibi 01:20 «çok bekletiyor»): ■'e basar basmaz canlı yazı kutuya gelir; son hâl ~1 sn içinde üstüne yazılır */
        var anlik = canli.textContent.replace(/Dinliyorum… konuşun\.|Mikrofon açılıyor…|Ses tanıma hazırlanıyor…[^]*$/, '').trim();
        YZ_BEKLE = true; YZ_DIKTE = anlik; DIKTE = null; canli.hidden = true; siraCiz(); yzKutuya(anlik, null);
        bekleZ = setTimeout(function () { if (YZ_BEKLE) { YZ_BEKLE = false; yzGonderDurum(); } }, 30000);      /* son hâl gelmezse yazılan kalır, gönderilebilir */
        yavasGoster();
        var bitirGonder = function () { try { if (ws.readyState === 0) ws.addEventListener('open', function () { ws.send(JSON.stringify({ t: 'bitir' })); }); else ws.send(JSON.stringify({ t: 'bitir' })); } catch (e) { kapatGorunum(onEk); } };
        if (kayit && kayit.state !== 'inactive') { kayit.onstop = function () { setTimeout(bitirGonder, 0); temizle(true); }; try { kayit.stop(); } catch (e) { bitirGonder(); } }      /* son parça gitsin */
        else bitirGonder();
      }
    };
    t.hidden = true; canli.hidden = false; canli.innerHTML = '<span class="gecici">Mikrofon açılıyor…</span>'; siraCiz();
    /* 1.1 (Pusula §4): bağlantı mikrofonla AYNI ANDA açılır; bağlantı açılana kadar söylenen ses tamponda bekler (ilk sözcük kaybolmaz) */
    var bekleyen = [];
    ws = soket('/ws/ses' + (sikistir ? '?bicim=webm' : ''));
    /* 1.8.4: notun başlığı ve son paragrafları bağlam olarak gider (doğru anlaması için: «aşağıya» ↔ «dışarıya» gibi karışmalar azalır) */
    var baglam = '';
    try { baglam = [NOT && NOT.baslik].concat((NOT && NOT.satirlar || []).slice(-3).map(function (x) { return x.metin || ''; })).filter(Boolean).join('. ').slice(-300); } catch (e) {}
    /* 1.8.4: bağlantı yavaşsa (gönderilemeyen ses birikiyorsa) bunu açıkça göster */
    function yavasGoster() {
      clearInterval(yavasZ);
      yavasZ = setInterval(function () {
        var b = ws && ws.readyState === 1 ? ws.bufferedAmount : 0, esik = sikistir ? 12000 : 64000, su = $('#yzSure'), tk = $('#yzMetin');
        if (su && su.classList.contains('yavas') !== b > esik) { su.classList.toggle('yavas', b > esik); su.textContent = su.textContent.replace('📶 yavaş · ', '').replace(/^/, b > esik ? '📶 yavaş · ' : ''); }
        if (tk) tk.placeholder = YZ_BEKLE && b > 0 ? '📶 Bağlantı yavaş — ses gönderiliyor…' : (YZ_BEKLE ? 'Yazıya dökülüyor…' : 'Buraya yazın ya da 🎤 ile söyleyin…');
        if (!DIKTE && !YZ_BEKLE) { clearInterval(yavasZ); if (tk) tk.placeholder = 'Buraya yazın ya da 🎤 ile söyleyin…'; }
      }, 400);
    }
    yavasGoster();
    var hazirZ = setTimeout(function () { if (!bitti && /açılıyor|Dinliyorum/.test(canli.textContent)) canli.innerHTML = '<span class="gecici">Ses tanıma hazırlanıyor… konuşabilirsiniz, söyledikleriniz kaybolmaz.</span>'; }, 2500);      /* 1.3 */
    ws.onopen = function () {
      if (baglam) try { ws.send(JSON.stringify({ t: 'baglam', metin: baglam })); } catch (e) {}
      while (bekleyen.length) { try { ws.send(bekleyen.shift()); } catch (e) { break; } }
    };
    ws.onmessage = function (e) {
      var m = JSON.parse(e.data);
      if (m.t === 'hazir') { clearTimeout(hazirZ); if (!canli.textContent || /açılıyor|hazırlanıyor/.test(canli.textContent)) canli.innerHTML = '<span class="gecici">Dinliyorum… konuşun.</span>'; }
      else if (m.t === 'canli') canli.innerHTML = h((onEk ? onEk + ' ' : '') + m.kesin) + (m.gecici ? ' <span class="gecici">' + h(m.gecici) + '</span>' : '');
      else if (m.t === 'hata') {          // ses tanıma çalışmadı: söylenen kısım kaybolmaz, kutuya döner; sebep ekranda yazar
        if (YZ_BEKLE) { YZ_BEKLE = false; clearTimeout(bekleZ); yzGonderDurum(); bildir(m.hata, true); temizle(); return; }      /* anlık yazı kutuda kalır */
        bitti = true; temizle(); var simdiki = canli.textContent.replace(/Dinliyorum… konuşun\.|Mikrofon açılıyor…/, '').trim();
        kapatGorunum(simdiki || onEk); bildir(m.hata + ' (Ayarlar → Sesle yazma)', true);
      }
      else if (m.t === 'son') {
        var metin = ((onEk ? onEk + ' ' : '') + (m.metin || '')).trim();
        clearTimeout(bekleZ);
        if (YZ_BEKLE) {      /* kutudaki anlık yazı, kullanıcı o arada değiştirmediyse son hâlle değişir */
          var tk2 = $('#yzMetin'); YZ_BEKLE = false;
          if (tk2 && tk2.value.trim() === (YZ_DIKTE || '')) { yzKutuya(metin, m.ses || null); YZ_DIKTE = metin || null; }
          else { if (m.ses && !YZ_SES) YZ_SES = m.ses; YZ_DIKTE = null; yzGonderDurum(); }
        } else { kapatGorunum(metin, m.ses || null); YZ_DIKTE = metin || null; }      /* 1.8.2: nota eklenmez; kutuya gelir, ↑ ile eklenir */
        setTimeout(function () { try { ws.close(); } catch (e) {} }, 45000);      /* 1.5: büyük modelin iyileştirmesi bu sürede gelir */
      }
      else if (m.t === 'iyi') {
        var iyi = ((onEk ? onEk + ' ' : '') + m.metin).trim(), tk = $('#yzMetin');
        if (YZ_DIKTE && tk && tk.value.trim() === YZ_DIKTE) { tk.value = iyi; YZ_DIKTE = iyi; yzBoy(); yzGonderDurum(); }      /* kutuda, elle değişmediyse */
        else if (SON_BLOK && SON_BLOK.s) dikteIyilestir(SON_BLOK.s, SON_BLOK.metin, iyi);      /* çoktan gönderildiyse, paragrafta */
        SON_BLOK = null; try { ws.close(); } catch (e) {}
      }
    };
    ws.onclose = function () {
      if (!bitti) { bitti = true; temizle(); kapatGorunum(onEk + ' ' + (canli.textContent || '').replace(/Dinliyorum… konuşun\.|Mikrofon açılıyor…/, '')); bildir('Ses bağlantısı kesildi; yazılan kısım kutuda.', true); }
      else if (YZ_BEKLE) { YZ_BEKLE = false; clearTimeout(bekleZ); yzGonderDurum(); }      /* 1.8.2: son hâl gelmeden bağlantı kapandıysa kutudaki yazı gönderilebilir */
    };
    function kapatGorunum(metin, sesYolu) {
      DIKTE = null; canli.hidden = true; siraCiz(); yzKutuya((metin || '').trim(), sesYolu || null);      /* 1.8.2: söylenen kaybolmaz, kutuda bekler */
    }
    function temizle(wsAcikKalsin) {
      clearInterval(zaman);
      try { if (kayit && kayit.state !== 'inactive' && !wsAcikKalsin) { kayit.onstop = null; kayit.stop(); } } catch (e) {}
      try { dugum && dugum.disconnect(); kaynak && kaynak.disconnect(); } catch (e) {}
      try { akis && akis.getTracks().forEach(function (x) { x.stop(); }); } catch (e) {}
      try { ctx && ctx.close(); } catch (e) {}
      if (!wsAcikKalsin) try { ws && ws.close(); } catch (e) {}
    }
    navigator.mediaDevices.getUserMedia({ audio: { channelCount: 1, echoCancellation: true, noiseSuppression: true, autoGainControl: true } }).then(function (a) {
      akis = a; if (bitti) return temizle();
      ctx = new (window.AudioContext || window.webkitAudioContext)({ sampleRate: 16000 });
      return ctx.audioWorklet.addModule('/statik/ses-isleyici.js').then(function () {
        kaynak = ctx.createMediaStreamSource(akis);
        dugum = new AudioWorkletNode(ctx, 'ses-isleyici', { processorOptions: { hedef: 16000 } });
        kaynak.connect(dugum);
        var dalga = $('#yzDalga');
        if (sikistir && !bitti) {      /* 1.8.4: sıkıştırılmış ses (çeyrek saniyelik parçalar) */
          try {
            kayit = new MediaRecorder(akis, { mimeType: OPUS, audioBitsPerSecond: 32000 });
            kayit.ondataavailable = function (e) {
              if (!e.data || !e.data.size) return;
              if (ws.readyState === 1) ws.send(e.data); else if (ws.readyState === 0 && bekleyen.length < 2400) bekleyen.push(e.data);
            };
            kayit.start(250);
          } catch (x) { kayit = null; sikistir = false; try { var bm = JSON.stringify({ t: 'bicim', bicim: 'pcm' }); if (ws.readyState === 1) ws.send(bm); else bekleyen.unshift(bm); } catch (y) {} }
        }
        dugum.port.onmessage = function (e) {
          if (!bitti && !kayit) { if (ws.readyState === 1) ws.send(e.data.pcm); else if (ws.readyState === 0 && bekleyen.length < 600) bekleyen.push(e.data.pcm); }
          if (dalga) { var i = dalga.firstChild; dalga.appendChild(i); i.style.height = Math.max(3, Math.min(28, e.data.seviye * 120)) + 'px'; }
        };
        zaman = setInterval(function () { var sn = Math.floor((Date.now() - bas) / 1000); var su = $('#yzSure'); if (su) su.textContent = (su.classList.contains('yavas') ? '📶 yavaş · ' : '') + Math.floor(sn / 60) + ':' + ('0' + sn % 60).slice(-2); }, 500);
      });
    }).catch(function (e) { bitti = true; temizle(); kapatGorunum(onEk); bildir('Mikrofon açılamadı: ' + (e.message || e) + '. Tarayıcıda mikrofon iznini verin.', true); });
  }

  // ------------------------------------------------------------ YÜKLEME (parça parça, kaldığı yerden)
  var YUK = [];
  function yukle(dosya, klasor, ek) {
    return new Promise(function (coz, red) {
      var kimlik = kimlikUret(), ad = dosya.name, parca = 8 * 1024 * 1024;
      var s = el('<div class="yuk"><span class="ad" style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">' + h(ad) + '</span><span class="y">0%</span><div class="cubuk"><i></i></div></div>');
      $('#yukListe').appendChild(s); $('#yuklemeler').hidden = false; YUK.push(s);
      var q = '?klasor=' + encodeURIComponent(klasor) + '&ad=' + encodeURIComponent(ad) + '&kimlik=' + kimlik, bas = Date.now();
      function adim(ofset, deneme) {
        if (ofset >= dosya.size) {
          return api('POST', '/api/yukle/bitir', Object.assign({ klasor: klasor, ad: ad, kimlik: kimlik, boyut: dosya.size }, ek || {})).then(function (j) {
            var sn = (Date.now() - bas) / 1000; s.querySelector('.y').textContent = '✓ ' + (sn > 0.5 ? boyutYaz(dosya.size / sn) + '/sn' : '');
            setTimeout(function () { s.remove(); YUK.splice(YUK.indexOf(s), 1); if (!YUK.length) $('#yuklemeler').hidden = true; }, 2500);
            coz(j.yol);
          }).catch(red);
        }
        return fetch('/api/yukle' + q + '&ofset=' + ofset, { method: 'PUT', headers: { 'X-Depo': '1' }, body: dosya.slice(ofset, ofset + parca) })
          .then(function (r) { return r.json(); }).then(function (j) {
            if (!j.ok) throw new Error(j.hata);
            var y = Math.round(j.ofset / Math.max(1, dosya.size) * 100);
            s.querySelector('i').style.width = y + '%'; s.querySelector('.y').textContent = y + '%';
            return adim(j.ofset, 0);
          }).catch(function (e) {
            if (deneme > 30) { s.querySelector('.y').textContent = 'hata'; return red(e); }
            s.querySelector('.y').textContent = 'bağlantı bekleniyor…';
            return new Promise(function (b) { setTimeout(b, Math.min(15000, 1000 * (deneme + 1))); }).then(function () {
              return fetch('/api/yukle' + q, { headers: { 'X-Depo': '1' } }).then(function (r) { return r.json(); }).then(function (j) { return adim(j.ofset || 0, deneme + 1); }, function () { return adim(ofset, deneme + 1); });
            });
          });
      }
      adim(0, 0);
    });
  }
  function dosyaSecici(coklu, kabul) {
    return new Promise(function (coz) {
      var i = document.createElement('input'); i.type = 'file'; i.multiple = !!coklu; if (kabul) i.accept = kabul;
      i.onchange = function () { coz(Array.from(i.files || [])); }; i.click();
    });
  }
  function dosyaEkleNot() {
    dosyaSecici(true).then(function (dosyalar) {
      if (!dosyalar.length) return;
      sor('Neden ekliyorsunuz? (isteğe bağlı)', '', 'Örnek: «geçen ayın faturası, karşılaştırmak için». Boş bırakabilirsiniz.').then(function (nd) {
        if (nd === null) return;
        var sonra = ODAK && blokBul(ODAK) && String(ODAK).indexOf('y') !== 0 ? Number(ODAK) : null;
        return dosyalar.reduce(function (z, f) {
          return z.then(function () {
            return yukle(f, NOT.klasor, { not_id: NOT.id }).then(function (yol) {
              return api('POST', '/api/not/' + NOT.id + '/satir', { tur: 'dosya', yol: yol, dosya_ad: f.name, neden: nd || '', sonra_id: sonra }).then(function (j) { if (sonra) sonra = j.id; });
            });
          });
        }, Promise.resolve()).then(function () { notYenile(); });
      }).catch(hataGoster);
    });
  }

  // ------------------------------------------------------------ İZLEYİCİ (resim, video, ses, pdf)
  function izle(o) {
    var u = '/dosya?yol=' + encodeURIComponent(o.yol), m = o.mime || '', ic;
    if (/^image\//.test(m)) ic = '<img src="' + u + '" alt="">';
    else if (/^video\//.test(m)) ic = '<video src="' + u + '" controls autoplay playsinline></video>';
    else if (/^audio\//.test(m)) ic = '<audio src="' + u + '" controls autoplay></audio>';
    else if (m === 'application/pdf' || /^text\//.test(m)) ic = '<iframe src="' + u + '"></iframe>';
    else if (/\.(glb|stl)$/i.test(o.ad || o.yol)) return izle3(o, u);
    else { location.href = u + '&indir=1'; return; }
    var z = el('<div class="izleyici"><div class="ust-c"><b>' + h(o.ad || '') + '</b><a class="ikon-d" href="' + u + '&indir=1" title="İndir">' + ikon('indir') + '</a><button class="ikon-d" title="Kapat">' + ikon('kapat') + '</button></div><div class="orta">' + ic + '</div></div>');
    z.querySelector('button').onclick = function () { z.remove(); };
    document.addEventListener('keydown', function k(e) { if (e.key === 'Escape') { z.remove(); document.removeEventListener('keydown', k); } });
    document.body.appendChild(z);
  }

  /* 2.1: 3 boyutlu dosya (.glb / .stl) — parmakla döndür, iki parmakla yakınlaştır */
  function izle3(o, u) {
    var z = el('<div class="izleyici"><div class="ust-c"><b>' + h(o.ad || '') + '</b><button class="ikon-d" data-d title="Kendi dönsün">' + ikon('yedek') + '</button><a class="ikon-d" href="' + u + '&indir=1" title="İndir">' + ikon('indir') + '</a><button class="ikon-d" data-k title="Kapat">' + ikon('kapat') + '</button></div>' +
      '<div class="orta uc"><p class="uc-bilgi">Açılıyor…</p></div></div>'), v = null, kapandi = false;
    function kapat() { kapandi = true; if (v) v.kapat(); z.remove(); document.removeEventListener('keydown', k); window.removeEventListener('hashchange', kapat); }
    function k(e) { if (e.key === 'Escape') kapat(); }
    document.addEventListener('keydown', k); window.addEventListener('hashchange', kapat);
    z.querySelector('[data-k]').onclick = kapat; z.querySelector('[data-d]').onclick = function () { if (v) v.dondur(); };
    document.body.appendChild(z); var b = z.querySelector('.uc-bilgi');
    import('/statik/uc.js?v=1').then(function (m) { return m.ac(z.querySelector('.uc'), u, o.ad || o.yol); }).then(function (r) { if (kapandi) return r.kapat(); v = r; b.textContent = r.olcu + ' · ' + r.ucgen.toLocaleString('tr-TR') + ' üçgen'; })
      .catch(function (e) { b.textContent = 'Gösterilemedi: ' + (e.message || e) + '. İndir düğmesiyle alabilirsiniz.'; });
  }

  // ------------------------------------------------------------ DOSYALAR (Drive gibi)
  var D_GORUNUM = 'izgara', D_SECIM = new Set();
  try { D_GORUNUM = localStorage.getItem('depo_dgor') || 'izgara'; } catch (e) {}
  function dosyalarCiz(yol) {
    D_SECIM.clear();
    ustBaslik(yol ? yol.split('/').pop() : 'Dosyalar', yol ? function () { var p = yol.split('/'); p.pop(); location.hash = '#dosyalar/' + p.join('/'); } : null);
    icerik.innerHTML = '<div class="bos soluk">Açılıyor…</div>';
    api('GET', '/api/dosyalar?yol=' + encodeURIComponent(yol || '')).then(function (j) {
      icerik.innerHTML = '';
      var parcalar = j.yol ? j.yol.split('/') : [];
      var yc = el('<div class="yol-cubuk"></div>');
      var ilk = el('<button>Depo</button>'); ilk.onclick = function () { location.hash = '#dosyalar'; }; yc.appendChild(ilk);
      parcalar.forEach(function (p, i) { yc.appendChild(el('<span class="soluk">›</span>')); var b = el('<button>' + h(p) + '</button>'); b.onclick = function () { location.hash = '#dosyalar/' + parcalar.slice(0, i + 1).join('/'); }; yc.appendChild(b); });
      var bas = el('<div class="baslik-satir"></div>'); bas.appendChild(yc); bas.appendChild(el('<span style="flex:1"></span>'));
      var dg = el('<div class="dugmeler"></div>');
      if (!j.salt_okunur) {
        var yk = el('<button class="dugme ana-d">' + ikon('yukari') + 'Yükle</button>');
        yk.onclick = function () { dosyaSecici(true).then(function (f) { topluYukle(f, j.yol); }); };
        var yn = el('<button class="dugme" data-g="dosya-yeni">' + ikon('arti') + 'Klasör</button>');
        yn.onclick = function () { sor('Yeni klasör adı', '').then(function (a) { if (a) api('POST', '/api/klasor', { ust: j.yol, ad: a }).then(function () { dosyalarCiz(j.yol); }).catch(hataGoster); }); };
        dg.appendChild(yk); dg.appendChild(yn);
        if (!j.yol) { var ty = el('<button class="dugme" data-g="dosya-telefon">' + ikon('telefon') + 'Telefonu yedekle</button>'); ty.onclick = function () { location.hash = '#telefon'; }; dg.appendChild(ty); }
      } else dg.appendChild(el('<span class="rozet sari">Salt okunur (Korgun yedeği)</span>'));
      var gr = el('<button class="ikon-d" data-g="dosya-gorunum" title="Görünüm">' + ikon(D_GORUNUM === 'izgara' ? 'liste' : 'izgara') + '</button>');
      gr.onclick = function () { D_GORUNUM = D_GORUNUM === 'izgara' ? 'liste' : 'izgara'; try { localStorage.setItem('depo_dgor', D_GORUNUM); } catch (e) {} dosyalarCiz(j.yol); };
      var cp = el('<button class="ikon-d" data-g="dosya-cop" title="Çöp kutusu">' + ikon('cop') + '</button>'); cp.onclick = function () { location.hash = '#cop'; };
      dg.appendChild(gr); dg.appendChild(cp); bas.appendChild(dg);
      icerik.appendChild(bas);
      icerik.appendChild(diskSerit(j));      /* 13.12: disk toplam / dolu / boş ve bu klasörün boyutu */
      if (!j.ogeler.length) { icerik.appendChild(el('<div class="bos">' + ikon('dosya') + '<p>Bu klasör boş. Dosyaları buraya sürükleyin ya da «Yükle»ye basın.</p></div>')); }
      else icerik.appendChild(D_GORUNUM === 'izgara' ? izgaraCiz(j) : listeCiz(j));
      gizlilikUygula(icerik);
      surukleBirak(j);
      boyutlariDoldur(j);
    }).catch(function (e) { hataGoster(e); if (yol) location.hash = '#dosyalar'; });
  }
  /* 13.12.2026: klasör boyutları ve disk alanı */
  function kBoyutYazi(b) { return b ? (b.tam ? '' : 'en az ') + boyutYaz(b.boyut) : ''; }
  function diskSerit(j) {
    var d = j.disk, s = el('<div class="kart disk-serit"></div>');
    if (j.alan) {      // 1.6: kullanıcı kendi alanını görür
      var a = j.alan, sb = a.kota_gb ? a.kota_gb * 1073741824 : 0, ya = sb ? Math.min(100, Math.round(a.kullanim * 100 / sb)) : 0;
      s.innerHTML = '<div class="ds-ust"><span><b>Alanım</b></span><span>Kullanılan <b>' + boyutYaz(a.kullanim || 0) + '</b>' + (sb ? ' · Sınır <b>' + a.kota_gb + ' GB</b>' : ' · sınırsız') + '</span></div>' +
        (sb ? '<div class="ds-cubuk"><i style="width:' + ya + '%"></i></div>' : '') + '<div class="ds-alt soluk kucuk"><span>' + (sb ? '%' + ya + ' dolu' : '') + '</span><span data-bu>' + (j.yol ? 'Bu klasör: hesaplanıyor…' : '') + '</span></div>';
    } else if (d && d.toplam) {
      var y = Math.round(d.dolu * 100 / d.toplam);
      s.innerHTML = '<div class="ds-ust"><span><b>Disk</b> · Toplam ' + boyutYaz(d.toplam) + '</span><span>Dolu <b>' + boyutYaz(d.dolu) + '</b> · Boş <b>' + boyutYaz(d.bos) + '</b></span></div>' +
        '<div class="ds-cubuk"><i style="width:' + y + '%"></i></div><div class="ds-alt soluk kucuk"><span>%' + y + ' dolu</span><span data-bu>' + (j.yol ? 'Bu klasör: hesaplanıyor…' : '') + '</span></div>';
    } else s.innerHTML = '<span class="soluk kucuk">Disk bilgisi okunamadı.</span>';
    return s;
  }
  function boyutlariDoldur(j) {
    var su = location.hash;
    api('GET', '/api/boyutlar?yol=' + encodeURIComponent(j.yol || '')).then(function (k) {
      if (location.hash !== su) return;
      Object.keys(k.boyutlar || {}).forEach(function (y) {
        icerik.querySelectorAll('[data-kb]').forEach(function (e) { if (e.getAttribute('data-kb') === y) e.textContent = (e.getAttribute('data-on') || '') + kBoyutYazi(k.boyutlar[y]); });
      });
      var bu = icerik.querySelector('[data-bu]');
      if (bu && k.bu && j.yol) bu.textContent = 'Bu klasör: ' + kBoyutYazi(k.bu) + ' · ' + k.bu.dosya_n + ' dosya';
    }).catch(function () {});
  }
  function ozellikGoster(o) {
    var p = pencere('<h3>Özellikler</h3><div class="ozellik"><p class="soluk">Hesaplanıyor… (büyük klasörde birkaç saniye sürebilir)</p></div><div class="dugmeler"><button class="dugme ana-d" data-t>Kapat</button></div>',
      function (pp, kapat) {
        pp.querySelector('[data-t]').onclick = function () { kapat(null); };
        api('GET', '/api/ozellik?yol=' + encodeURIComponent(o.yol)).then(function (v) {
          var sat = function (a, b) { return '<div class="oz-sat"><span class="soluk">' + a + '</span><b>' + b + '</b></div>'; };
          var x = sat('Ad', h(v.ad)) + sat('Yer', h('Depo/' + (v.yol || ''))) + sat('Tür', v.klasor ? 'Klasör' : h(v.mime || 'Dosya'));
          x += sat('Boyut', (v.klasor ? kBoyutYazi(v) : boyutYaz(v.boyut)) + ' <span class="soluk kucuk">(' + Number(v.boyut).toLocaleString('tr-TR') + ' bayt)</span>');
          if (v.klasor) x += sat('İçindekiler', v.dosya_n.toLocaleString('tr-TR') + ' dosya · ' + v.klasor_n.toLocaleString('tr-TR') + ' klasör' + (v.tam ? '' : ' (tamamı sayılamadı)'));
          x += sat('Değiştirilme', h(v.degisme)) + sat('Oluşturulma', h(v.olusturma));
          if (v.disk && v.disk.toplam) {
            x += '<div class="oz-ara"></div>' + sat('Disk toplam', boyutYaz(v.disk.toplam)) + sat('Dolu', boyutYaz(v.disk.dolu) + ' (%' + Math.round(v.disk.dolu * 100 / v.disk.toplam) + ')') + sat('Boş', boyutYaz(v.disk.bos));
            if (v.boyut) x += sat('Diskin', '%' + (v.boyut * 100 / v.disk.toplam).toFixed(2) + '\'si bu ' + (v.klasor ? 'klasör' : 'dosya'));
          }
          pp.querySelector('.ozellik').innerHTML = x;
        }).catch(function (e) { pp.querySelector('.ozellik').innerHTML = '<p>' + h(e.message || 'Okunamadı.') + '</p>'; });
      });
    return p;
  }
  function ogeIkon(o) { return o.klasor ? 'dosya' : /^image\//.test(o.mime) ? 'resim' : /^video\//.test(o.mime) ? 'video' : /^audio\//.test(o.mime) ? 'mikrofon' : 'belge'; }
  function ogeAc(o) { if (o.klasor) location.hash = '#dosyalar/' + o.yol; else izle(o); }
  function izgaraCiz(j) {
    var g = el('<div class="d-izgara"></div>');
    j.ogeler.forEach(function (o) {
      var res = !o.klasor && /^image\/|^video\//.test(o.mime);
      var c = el('<div class="kart d-oge"><div class="resim' + (o.klasor ? ' klasor' : '') + '">' + (res ? '<img loading="lazy" src="/onizleme?yol=' + encodeURIComponent(o.yol) + '" alt="" onerror="this.replaceWith(document.createElement(\'span\'))">' : ikon(ogeIkon(o))) + '</div>' +
        (/^video\//.test(o.mime || '') ? '<span class="video-isaret">▶ video</span>' : '') + '<div class="alt"><b>' + h(o.ad) + '</b><span class="soluk"' + (o.klasor ? ' data-kb="' + h(o.yol) + '" data-on="Klasör · ">Klasör' + (o.k_boyut ? ' · ' + kBoyutYazi(o.k_boyut) : '') : '>' + boyutYaz(o.boyut)) + '</span></div></div>');
      ogeOlay(c, o, j);
      g.appendChild(c);
    });
    return g;
  }
  function listeCiz(j) {
    var g = el('<div class="kart d-liste"></div>');
    j.ogeler.forEach(function (o) {
      var res = !o.klasor && /^image\//.test(o.mime);
      var c = el('<div class="d-sat">' + (res ? '<img loading="lazy" src="/onizleme?yol=' + encodeURIComponent(o.yol) + '&en=96" alt="">' : '<span class="k-ikon">' + ikon(ogeIkon(o), ' width="18" height="18"') + '</span>') +
        '<span class="ad">' + h(o.ad) + '</span><span class="soluk kucuk gz"' + (o.klasor ? ' data-kb="' + h(o.yol) + '">' + (o.k_boyut ? kBoyutYazi(o.k_boyut) : '…') : '>' + boyutYaz(o.boyut)) + '</span><span class="soluk kucuk gz">' + h(o.zaman) + '</span><button class="ikon-d">' + ikon('uc') + '</button></div>');
      ogeOlay(c, o, j);
      g.appendChild(c);
    });
    return g;
  }
  function ogeOlay(c, o, j) {
    var basili = null;
    c.addEventListener('click', function (e) {
      if (e.target.closest('.ikon-d')) return ogeMenu(e.target.closest('.ikon-d'), o, j);
      if (D_SECIM.size || e.ctrlKey || e.metaKey) { secDegistir(c, o); return; }
      ogeAc(o);
    });
    c.addEventListener('contextmenu', function (e) { e.preventDefault(); ogeMenu(c, o, j); });
    c.addEventListener('touchstart', function () { basili = setTimeout(function () { basili = 'uzun'; ogeMenu(c, o, j); }, 550); }, { passive: true });
    c.addEventListener('touchend', function (e) { if (basili === 'uzun') e.preventDefault(); clearTimeout(basili); basili = null; });
    c.addEventListener('touchmove', function () { clearTimeout(basili); basili = null; }, { passive: true });
  }
  function secDegistir(c, o) { if (D_SECIM.has(o.yol)) D_SECIM.delete(o.yol); else D_SECIM.add(o.yol); c.classList.toggle('secili', D_SECIM.has(o.yol)); }
  function klasorSec(baslik, baslangic) {
    return new Promise(function (coz) {
      var su = baslangic || '';
      pencere('<h3>' + h(baslik) + '</h3><div class="yol-cubuk" id="ksYol"></div><div class="secenekler" id="ksListe"></div><div class="dugmeler"><button class="dugme" data-v>Vazgeç</button><button class="dugme ana-d" data-t>Buraya</button></div>', function (p, kapat) {
        function ciz() {
          api('GET', '/api/dosyalar?yol=' + encodeURIComponent(su)).then(function (j) {
            p.querySelector('#ksYol').innerHTML = '<span class="soluk">Depo / ' + h(su || '') + '</span>';
            var l = p.querySelector('#ksListe'); l.innerHTML = '';
            if (su) { var u = el('<button>⬑ Üst klasör</button>'); u.onclick = function () { var a = su.split('/'); a.pop(); su = a.join('/'); ciz(); }; l.appendChild(u); }
            j.ogeler.filter(function (x) { return x.klasor; }).forEach(function (x) { var b = el('<button>📁 ' + h(x.ad) + '</button>'); b.onclick = function () { su = x.yol; ciz(); }; l.appendChild(b); });
          }).catch(hataGoster);
        }
        ciz();
        p.querySelector('[data-v]').onclick = function () { kapat(null); };
        p.querySelector('[data-t]').onclick = function () { kapat(su); };
      }).then(coz);
    });
  }
  function ogeMenu(d, o, j) {
    var yollar = D_SECIM.size ? Array.from(D_SECIM) : [o.yol];
    var ro = j.salt_okunur;
    menu(d, [
      { ad: o.klasor ? 'Aç' : 'Önizle', ikon: 'ara', f: function () { ogeAc(o); } },
      !o.klasor ? { ad: 'İndir', ikon: 'indir', f: function () { location.href = '/dosya?indir=1&yol=' + encodeURIComponent(o.yol); } } : null,
      { ad: 'Özellikler (boyut, alan)', ikon: 'belge', f: function () { ozellikGoster(o); } },
      { ad: D_SECIM.has(o.yol) ? 'Seçimi kaldır' : 'Seç (çoklu işlem)', ikon: 'sec', f: function () { var c = d.closest('.d-oge,.d-sat') || d; secDegistir(c, o); } },
      '-',
      !ro ? { ad: 'Adını değiştir', ikon: 'yazi', f: function () { sor('Yeni ad', o.ad).then(function (a) { if (a && a !== o.ad) api('POST', '/api/tasi', { kaynak: o.yol, hedef: j.yol, yeni_ad: a }).then(function () { dosyalarCiz(j.yol); }).catch(hataGoster); }); } } : null,
      !ro ? { ad: (yollar.length > 1 ? yollar.length + ' öğeyi ' : '') + 'Taşı…', ikon: 'dosya', f: function () { klasorSec('Nereye taşınsın?', j.yol).then(function (h_) { if (h_ === null) return; yollar.reduce(function (z, y) { return z.then(function () { return api('POST', '/api/tasi', { kaynak: y, hedef: h_ }); }); }, Promise.resolve()).then(function () { bildir('Taşındı.'); dosyalarCiz(j.yol); }).catch(hataGoster); }); } } : null,
      { ad: (yollar.length > 1 ? yollar.length + ' öğeyi ' : '') + 'Kopyala…', ikon: 'dosya', f: function () { klasorSec('Nereye kopyalansın?', j.yol).then(function (h_) { if (h_ === null) return; yollar.reduce(function (z, y) { return z.then(function () { return api('POST', '/api/kopyala', { kaynak: y, hedef: h_ }); }); }, Promise.resolve()).then(function () { bildir('Kopyalandı.'); dosyalarCiz(j.yol); }).catch(hataGoster); }); } },
      !o.klasor ? { ad: 'Bir nota ekle…', ikon: 'not', f: function () { notSec('Hangi nota eklensin? (dosya kopyalanır)', null).then(function (n) { if (!n) return; api('GET', '/api/not/' + n).then(function (k) { return api('POST', '/api/kopyala', { kaynak: o.yol, hedef: k.not.klasor }).then(function (c) { return api('POST', '/api/not/' + n + '/satir', { tur: 'dosya', yol: c.yol, dosya_ad: o.ad }); }); }).then(function () { bildir('Nota eklendi.'); }).catch(hataGoster); }); } } : null,
      '-',
      !ro ? { ad: (yollar.length > 1 ? yollar.length + ' öğeyi ' : '') + 'Sil (çöp kutusuna)', ikon: 'cop', tehlike: true, f: function () { onayla((yollar.length > 1 ? yollar.length + ' öğe' : '«' + o.ad + '»') + ' çöp kutusuna taşınsın mı? 30 gün içinde geri alınabilir.', true).then(function (e) { if (e) api('POST', '/api/sil', { yollar: yollar }).then(function () { dosyalarCiz(j.yol); }).catch(hataGoster); }); } } : null
    ]);
  }
  function topluYukle(dosyalar, klasor) {
    if (!dosyalar.length) return;
    dosyalar.reduce(function (z, f) { return z.then(function () { return yukle(f, klasor); }); }, Promise.resolve())
      .then(function () { bildir(dosyalar.length + ' dosya yüklendi.'); if (location.hash.indexOf('#dosyalar') === 0) dosyalarCiz(klasor); }).catch(hataGoster);
  }
  var surukleKatman = null;
  function surukleBirak(j) {
    if (j.salt_okunur) { icerik.ondragover = icerik.ondrop = null; return; }
    document.ondragover = function (e) { if (!/#dosyalar/.test(location.hash || '#')) return; e.preventDefault(); if (!surukleKatman) { surukleKatman = el('<div class="surukle">Bırakın: «' + h(j.yol || 'Depo') + '» klasörüne yüklenecek</div>'); document.body.appendChild(surukleKatman); } };
    document.ondragleave = function (e) { if (e.relatedTarget === null && surukleKatman) { surukleKatman.remove(); surukleKatman = null; } };
    document.ondrop = function (e) { if (!/#dosyalar/.test(location.hash || '#')) return; e.preventDefault(); if (surukleKatman) { surukleKatman.remove(); surukleKatman = null; } topluYukle(Array.from(e.dataTransfer.files || []), j.yol); };
  }
  function copCiz() {
    ustBaslik('Çöp kutusu', function () { location.hash = '#dosyalar'; });
    var sn_ = SAYFA_NO; api('GET', '/api/cop').then(function (j) { if (sn_ !== SAYFA_NO) return;      /* 1.8.4: bu arada başka sayfaya geçildiyse dokunma */
      icerik.innerHTML = '<div class="baslik-satir"><h2>Çöp kutusu</h2><span class="soluk kucuk">Silinenler 30 gün durur, sonra kendiliğinden temizlenir.</span></div>';
      if (!j.cop.length) { icerik.appendChild(el('<div class="bos">' + ikon('cop') + '<p>Çöp kutusu boş.</p></div>')); return; }
      var t = el('<div class="kart tablo-kap"><table class="tablo"><tr><th>Ne</th><th>Tür</th><th>Silinme</th><th></th></tr></table></div>');
      j.cop.forEach(function (c) {
        var r = el('<tr><td>' + h(c.ad) + (c.eski_yol ? '<div class="soluk kucuk">' + h(c.eski_yol) + '</div>' : '') + '</td><td>' + ({ dosya: 'Dosya', not: 'Not', satir: 'Satır', yazi: 'Blog yazısı' }[c.tur] || c.tur) + '</td><td>' + zamanYaz(c.zaman) + '</td><td><button class="dugme">Geri al</button></td></tr>');
        r.querySelector('button').onclick = function () { api('POST', '/api/cop/' + c.id).then(function () { bildir('Geri alındı.'); copCiz(); }).catch(hataGoster); };
        t.querySelector('table').appendChild(r);
      });
      icerik.appendChild(t);
    }).catch(hataGoster);
  }

  // ------------------------------------------------------------ BLOG
  function blogCiz() {
    ustBaslik('Blog');
    icerik.innerHTML = '<div class="baslik-satir"><h2>Blog yazıları</h2><a class="rozet mavi" href="/" target="_blank" id="siteLink">Siteyi gör ↗</a><span style="flex:1"></span><button class="dugme ana-d" id="yeniYazi">' + ikon('arti') + 'Yeni yazı</button></div><div id="yaziListe"></div>';
    $('#yeniYazi').onclick = function () { sor('Yazının başlığı', '').then(function (b) { if (b !== null) api('POST', '/api/blog', { baslik: b }).then(function (j) { location.hash = '#yazi/' + j.id; }).catch(hataGoster); }); };
    var sn_ = SAYFA_NO; api('GET', '/api/blog').then(function (j) { if (sn_ !== SAYFA_NO) return;      /* 1.8.4: bu arada başka sayfaya geçildiyse dokunma */
      var k = $('#yaziListe');
      if (!j.yazilar.length) { k.innerHTML = '<div class="bos">' + ikon('blog') + '<p>Henüz yazı yok. Bir nottaki satırları «Blogda yayımla» ile de gönderebilirsiniz.</p></div>'; return; }
      var g = el('<div class="not-izgara"></div>');
      j.yazilar.forEach(function (y) {
        var c = el('<div class="kart not-kart"><b>' + h(y.baslik) + '</b><p>' + h(y.ozet || '') + '</p><div class="alt"><span class="rozet ' + (y.durum === 'yayinda' ? 'yesil' : '') + '">' + (y.durum === 'yayinda' ? 'Yayında' : 'Taslak') + '</span><span>' + y.blok_sayisi + ' bölüm · ' + zamanYaz(y.guncelleme) + '</span></div></div>');
        c.onclick = function () { location.hash = '#yazi/' + y.id; };
        g.appendChild(c);
      });
      k.appendChild(g);
    }).catch(hataGoster);
  }
  function yaziCiz(yid) {
    ustBaslik('Blog yazısı', function () { location.hash = '#blog'; });
    var sn_ = SAYFA_NO; api('GET', '/api/blog/' + yid).then(function (j) { if (sn_ !== SAYFA_NO) return;      /* 1.8.4: bu arada başka sayfaya geçildiyse dokunma */
      var y = j.yazi, yayinda = y.durum === 'yayinda';
      icerik.innerHTML = '';
      var bas = el('<div class="kart ic" style="margin-bottom:14px"><div class="alan"><label>Başlık</label><input class="girdi" id="yBas"></div><div class="alan"><label>Kısa özet (listede görünür)</label><input class="girdi" id="yOz"></div>' +
        '<div class="dugmeler"><span class="rozet ' + (yayinda ? 'yesil' : '') + '">' + (yayinda ? 'Yayında · herkes görebilir' : 'Taslak · yalnız siz görürsünüz') + '</span><span style="flex:1"></span>' +
        (yayinda ? '<a class="dugme" target="_blank" href="/yazi/' + encodeURIComponent(y.kisa) + '">Sitede gör ↗</a>' : '') +
        '<button class="dugme ' + (yayinda ? '' : 'ana-d') + '" id="yYay">' + (yayinda ? 'Yayından kaldır' : 'Yayımla') + '</button><button class="ikon-d" id="yMenu">' + ikon('uc') + '</button></div></div>');
      icerik.appendChild(bas);
      $('#yBas').value = y.baslik; $('#yOz').value = y.ozet || '';
      ['#yBas', '#yOz'].forEach(function (s) { $(s).addEventListener('change', function () { api('PATCH', '/api/blog/' + y.id, { baslik: $('#yBas').value, ozet: $('#yOz').value }).then(function () { bildir('Kaydedildi.'); }).catch(hataGoster); }); });
      $('#yYay').onclick = function () {
        onayla(yayinda ? 'Yazı yayından kalksın mı? Siteden görünmez olur.' : 'Yazı yayımlansın mı? blog.bilgin.biz.tr adresinde herkes görebilir.').then(function (e) { if (e) api('PATCH', '/api/blog/' + y.id, { yayinda: !yayinda }).then(function () { yaziCiz(y.id); }).catch(hataGoster); });
      };
      $('#yMenu').onclick = function () { menu(this, [{ ad: 'Yazıyı sil (çöp kutusuna)', ikon: 'cop', tehlike: true, f: function () { onayla('Yazı çöp kutusuna taşınsın mı? Yayındaysa siteden de kalkar.', true).then(function (e) { if (e) api('DELETE', '/api/blog/' + y.id).then(function () { location.hash = '#blog'; }).catch(hataGoster); }); } }]); };
      var bl = el('<div></div>');
      y.bloklar.forEach(function (b) {
        var u = '/dosya?yol=' + encodeURIComponent(b.dosya || '');
        var ic = b.tur === 'yazi' ? '<textarea>' + h(b.metin) + '</textarea>' : b.tur === 'resim' ? '<img src="' + u + '" alt=""><input class="girdi" style="margin-top:6px" placeholder="Resim altı yazısı" value="' + h(b.metin) + '">' :
          b.tur === 'video' ? '<video src="' + u + '" controls preload="metadata"></video><input class="girdi" style="margin-top:6px" placeholder="Açıklama" value="' + h(b.metin) + '">' : '<div>📎 ' + h(b.dosya_ad) + '</div><input class="girdi" style="margin-top:6px" placeholder="Açıklama" value="' + h(b.metin) + '">';
        var r = el('<div class="blok"><div>' + ic + '</div><div class="yan-d"><button class="ikon-d" title="Yukarı">' + ikon('yukari') + '</button><button class="ikon-d" title="Aşağı" style="transform:rotate(180deg)">' + ikon('yukari') + '</button><button class="ikon-d" title="Sil">' + ikon('cop') + '</button></div></div>');
        var g = r.querySelector('textarea,input'); g.addEventListener('change', function () { api('PATCH', '/api/blok/' + b.id, { metin: g.value }).then(function () { bildir('Kaydedildi.'); }).catch(hataGoster); });
        var d = r.querySelectorAll('.yan-d button');
        d[0].onclick = function () { api('PATCH', '/api/blok/' + b.id, { yon: -1 }).then(function () { yaziCiz(y.id); }); };
        d[1].onclick = function () { api('PATCH', '/api/blok/' + b.id, { yon: 1 }).then(function () { yaziCiz(y.id); }); };
        d[2].onclick = function () { onayla('Bu bölüm silinsin mi?', true).then(function (e) { if (e) api('DELETE', '/api/blok/' + b.id).then(function () { yaziCiz(y.id); }); }); };
        bl.appendChild(r);
      });
      icerik.appendChild(bl);
      var ek = el('<div class="dugmeler"><button class="dugme">' + ikon('yazi') + 'Yazı bölümü ekle</button><button class="dugme">' + ikon('resim') + 'Resim / dosya ekle</button></div>');
      ek.children[0].onclick = function () { api('POST', '/api/blok', { yazi_id: y.id, tur: 'yazi', metin: '' }).then(function () { yaziCiz(y.id); }); };
      ek.children[1].onclick = function () {
        dosyaSecici(true).then(function (fs) {
          fs.reduce(function (z, f) { return z.then(function () { return yukle(f, 'Blog/' + y.kisa).then(function (yol) { var t = /^image\//.test(f.type) ? 'resim' : /^video\//.test(f.type) ? 'video' : 'dosya'; return api('POST', '/api/blok', { yazi_id: y.id, tur: t, yol: yol }); }); }); }, Promise.resolve())
            .then(function () { yaziCiz(y.id); }).catch(hataGoster);
        });
      };
      icerik.appendChild(ek);
    }).catch(function (e) { hataGoster(e); location.hash = '#blog'; });
  }

  // ------------------------------------------------------------ YEDEKLER
  var yedekZ = null;
  function yedekCiz() {
    ustBaslik('Yedekler'); clearTimeout(yedekZ);
    var sn_ = SAYFA_NO; api('GET', '/api/yedek').then(function (j) { if (sn_ !== SAYFA_NO) return;      /* 1.8.4: bu arada başka sayfaya geçildiyse dokunma */
      var y = j.yedek, s = y.son_saglam;
      icerik.innerHTML = '';
      var ust = el('<div class="ayar-izgara"></div>');
      var k1 = el('<div class="kart ic"><div class="baslik-satir"><h2>Korgun + Bilgin Depo birebir yedeği</h2></div>' +
        (s ? '<p><span class="rozet yesil">✔ Son sağlam yedek</span> <b>' + zamanYaz(s.bit) + '</b></p><p class="soluk kucuk">Boyut ' + boyutYaz(s.boyut) + '</p>' : '<p><span class="rozet sari">Henüz sağlam yedek yok</span></p>') +
        (y.calisiyor ? '<p><span class="rozet mavi">⏳ ' + h(y.calisiyor.asama) + ' (%' + y.calisiyor.yuzde + ')</span></p>' : '') +
        '<p class="soluk kucuk">Kaynak: ' + h(y.korgun_klasor) + (y.korgun_var ? '' : ' — <b style="color:var(--tehlike)">bulunamadı</b>') + '</p>' +
        '<div class="dugmeler"><button class="dugme ana-d" id="simdiYedek"' + (y.calisiyor ? ' disabled' : '') + '>Şimdi yedekle</button></div></div>');
      var k2 = el('<div class="kart ic"><div class="baslik-satir"><h2>Yedek saatleri</h2></div><p class="soluk kucuk">Her gün bu saatlerde yedek alınır. Varsayılan: günde bir, 03:00.</p><div class="cips" id="saatler"></div>' +
        '<div class="dugmeler" style="margin-top:12px"><input type="time" class="girdi" id="yeniSaat" style="width:140px"><button class="dugme" id="saatEkle">' + ikon('arti') + 'Saat ekle</button></div></div>');
      ust.appendChild(k1); ust.appendChild(k2); icerik.appendChild(ust);
      var dn = y.deneme, da = dn && dn.ayrinti || {}, dy = (da.kisiler || {})['yönetici'] || {};      /* 2.3: yedek gerçekten açılıp sayıldı mı */
      var k3 = el('<div class="kart ic"><div class="baslik-satir"><h2>Bilgin Depo yedeği açılıyor mu?</h2></div>' + (dn ? '<p><span class="rozet ' + (dn.durum === 'tamam' ? 'yesil">✔ Açıldı, sayıldı' : 'kirmizi">Sorun var') + '</span> <b>' + zamanYaz(dn.basla) + '</b></p><p class="soluk kucuk">' +
        (dn.durum === 'tamam' ? h(['not', 'not satırı', 'blog yazısı', 'hatırlatma', 'iş', 'fiş', 'dosya'].filter(function (a) { return dy[a]; }).map(function (a) { return dy[a].toLocaleString('tr-TR') + ' ' + a; }).join(' · ')) + (dy.bulunamayan_dosya ? ' · ' + dy.bulunamayan_dosya + ' ek dosya diskte bulunamadı' : '') : h((da.sorun || []).join('; '))) + '</p>' : '<p class="soluk kucuk">Henüz denenmedi. Haftada bir kendiliğinden denenir.</p>') +
        '<div class="dugmeler"><button class="dugme" id="depoDene">Şimdi dene</button></div></div>');
      ust.appendChild(k3);
      $('#depoDene').onclick = function () { var b = this; b.disabled = true; b.textContent = 'Yedek açılıp sayılıyor…'; api('POST', '/api/yedek', { islem: 'depo_dene' }).then(yedekCiz).catch(function (e) { hataGoster(e); yedekCiz(); }); };
      var saatler = y.saatler.slice();
      function saatCiz() {
        var c = $('#saatler'); c.innerHTML = '';
        saatler.forEach(function (x) { var b = el('<span class="cip">' + x + '<button title="Kaldır">×</button></span>'); b.querySelector('button').onclick = function () { if (saatler.length < 2) return bildir('En az bir saat kalmalı.', true); saatler.splice(saatler.indexOf(x), 1); kaydet(); }; c.appendChild(b); });
      }
      function kaydet() { api('POST', '/api/yedek', { islem: 'saatler', saatler: saatler }).then(function (k) { saatler = k.yedek.saatler; saatCiz(); bildir('Saatler kaydedildi.'); }).catch(hataGoster); }
      saatCiz();
      $('#saatEkle').onclick = function () { var v = $('#yeniSaat').value; if (!v) return; if (saatler.indexOf(v) < 0) saatler.push(v); kaydet(); };
      $('#simdiYedek').onclick = function () { onayla('Korgun\'un yedeği şimdi alınsın mı? Korgun durmaz; kopya düşük öncelikle yapılır.').then(function (e) { if (e) api('POST', '/api/yedek', { islem: 'simdi' }).then(function () { yedekCiz(); }).catch(hataGoster); }); };
      var t = el('<div class="kart" style="margin-top:14px"><div class="ic" style="padding:16px 18px 6px"><h2 style="font-size:16px;margin:0">Son yedekler</h2></div><div class="tablo-kap"><table class="tablo"><tr><th>Başlangıç</th><th>Bitiş</th><th>Durum</th><th>Ayrıntı</th></tr></table></div></div>');
      y.son.forEach(function (r) {
        var a = {}; try { a = JSON.parse(r.ayrinti || '{}'); } catch (e) {}
        var d = r.durum === 'tamam' ? '<span class="rozet yesil">✔ kontrol edildi</span>' : r.durum === 'calisiyor' ? '<span class="rozet mavi">sürüyor</span>' : '<span class="rozet kirmizi">hata</span>';
        var ay = r.durum === 'hata' ? h(a.hata || '') : (a.kaynak_dosya ? a.kopya_dosya + ' dosya · ' + boyutYaz(r.boyut) + ' · ' + (a.kopya_sn || 0) + ' sn' + (a.denetim && a.denetim.musteriler ? ' · ' + a.denetim.musteriler + ' müşteri' : '') + (a.depo_program ? '<div class="soluk">Bilgin Depo programı: ' + h(a.depo_program) + '</div>' : '') : '');
        t.querySelector('table').appendChild(el('<tr><td>' + zamanYaz(r.basla) + '</td><td>' + (r.bit ? saat(r.bit) : '') + '</td><td>' + d + '</td><td class="kucuk">' + ay + '</td></tr>'));
      });
      icerik.appendChild(t);
      icerik.appendChild(el('<div class="kart ic" style="margin-top:14px"><h2 style="font-size:16px;margin:0 0 8px">Laptop bozulursa</h2><p class="soluk" style="margin:0">10 TB diski başka bir Windows bilgisayara takın → <b>KORGUN-YEDEK</b> klasörü → <b>KORGUN-BASLAT.cmd</b> dosyasına çift tıklayın → «E». Ayrıntılı anlatım aynı klasördeki <b>BENI-OKU.md</b> dosyasında.</p></div>'));
      if (y.calisiyor) yedekZ = setTimeout(function () { if (location.hash === '#yedek') yedekCiz(); }, 3000);
    }).catch(hataGoster);
  }

  // ------------------------------------------------------------ AYARLAR
  function ayarlarCiz() {
    ustBaslik('Ayarlar');
    Promise.all([api('GET', '/api/durum'), api('GET', '/api/ses'), api('GET', '/api/cihazlar')]).then(function (r) {
      var d = r[0], s = r[1], c = r[2];
      icerik.innerHTML = '';
      var iz = el('<div class="ayar-izgara"></div>'); icerik.appendChild(iz);
      var uye = d.rol === 'uye';
      var disk = uye ? alanYazi(d) : d.disk ? '<div class="disk-cubuk"><i style="width:' + Math.round(d.disk.dolu / d.disk.toplam * 100) + '%"></i></div><span class="soluk kucuk">' + boyutYaz(d.disk.bos) + ' boş / ' + boyutYaz(d.disk.toplam) + '</span>' : '<span class="rozet kirmizi">disk yok</span>';
      iz.appendChild(el('<div class="kart ic"><h2 style="font-size:16px;margin:0 0 10px">Durum</h2><div class="anahtar"><span>' + (uye ? 'Alanım' : '10 TB disk') + '</span><span style="min-width:180px">' + disk + '</span></div>' +
        '<div class="anahtar"><span>Bağlantı</span><span class="rozet ' + (EV_AGI ? 'yesil' : 'mavi') + '">' + (EV_AGI ? '⚡ Ev ağı (hızlı yol)' : '🌐 İnternet') + '</span></div>' +
        (d.disk_uyari || []).map(function (u) { return '<div class="anahtar"><span>⚠ ' + h(u.ad) + '</span><span class="rozet kirmizi">%' + u.yuzde + ' dolu · ' + boyutYaz(u.bos) + ' boş</span></div>'; }).join('') +
        '<div class="anahtar"><span>Sürüm</span><span>' + h(d.surum) + '</span></div><div class="anahtar"><span>Kullanıcı</span><span>' + h(d.kul) + '</span></div>' +
        '<div class="anahtar"><span>Ev ağında kendiliğinden hızlı yola geç</span><label class="dugme-sw"><input type="checkbox" id="hizliOto"><span></span></label></div></div>'));
      var oto = true; try { oto = localStorage.getItem('depo_hizli') !== '0'; } catch (e) {}
      $('#hizliOto').checked = oto; $('#hizliOto').onchange = function () { try { localStorage.setItem('depo_hizli', this.checked ? '1' : '0'); } catch (e) {} };
      var sd = s.durum, olc = sd.son_olcum;
      var sk = el('<div class="kart ic"><h2 style="font-size:16px;margin:0 0 10px">Sesle yazma</h2>' +
        '<div class="anahtar"><span>Model</span><span>Whisper ' + h(sd.model_ad) + (sd.model_var ? '' : ' <span class="rozet kirmizi">kurulu değil</span>') + '</span></div>' +
        '<div class="anahtar"' + (uye ? ' hidden' : '') + '><span>Çalıştığı yer</span><select class="girdi" id="sesCihaz" style="width:auto"><option value="cuda">Ekran kartı (önerilen, hızlı)</option><option value="cpu">İşlemci (yavaş)</option></select></div>' +
        '<div class="anahtar"><span style="flex-shrink:0">Durum</span><span class="kucuk" style="min-width:0;overflow-wrap:anywhere">' + (sd.hata ? '<span class="rozet kirmizi" style="white-space:normal">' + h(sd.hata.slice(0, 160)) + '</span>' : sd.yuklu ? '<span class="rozet yesil">hazır (' + h(sd.cihaz) + ')</span>' : '<span class="rozet">boşta (ilk kayıtta açılır)</span>') + '</span></div>' +
        (olc ? '<div class="anahtar"><span>Son ölçüm</span><span class="kucuk">' + olc.ses_sn + ' sn ses → ' + olc.is_sn + ' sn</span></div>' : '') +
        '<div class="anahtar"' + (uye ? ' hidden' : '') + '><span>Modeli bellekte tut (🎤 hemen başlar)</span><label class="dugme-sw"><input type="checkbox" id="sesBellek"><span></span></label></div>' +
        '<div class="anahtar"><span>Sesli kaydı sakla (Ses klasörü)</span><label class="dugme-sw"><input type="checkbox" id="sesKayit"><span></span></label></div>' +
        '<div class="alan" style="margin-top:10px"><label>Sözlük (sık kullandığınız özel adlar; virgülle)</label><textarea class="girdi" id="sesSozluk" rows="2" placeholder="Korgun, İşbaşı, Firefox, Sandbox, EgemenAI"></textarea></div>' +
        '<div class="alan"><label>Düzeltmeler (her satıra bir tane: yanlış = doğru)</label><textarea class="girdi" id="sesDuzelt" rows="4" placeholder="Fireworks = Firefox"></textarea>' +
        '<p class="soluk kucuk">Ayrıca sessizlikte uydurulan «İzlediğiniz için teşekkür ederim» gibi cümleler kendiliğinden atılır.</p></div><div class="dugmeler"><button class="dugme" id="sesKaydet">Kaydet</button></div></div>');
      iz.appendChild(sk);
      $('#sesCihaz').value = s.ayar.cihaz; $('#sesSozluk').value = s.ayar.sozluk || ''; $('#sesDuzelt').value = s.ayar.duzelt || '';
      $('#sesBellek').checked = s.ayar.bellekte !== false; $('#sesKayit').checked = s.ayar.kaydet !== false;
      $('#sesKaydet').onclick = function () { api('POST', '/api/ses', { cihaz: $('#sesCihaz').value, sozluk: $('#sesSozluk').value, duzelt: $('#sesDuzelt').value, bellekte: $('#sesBellek').checked, kaydet: $('#sesKayit').checked }).then(function () { bildir('Kaydedildi. Değişiklik bir sonraki kayıtta geçerli.'); }).catch(hataGoster); };
      iz.appendChild(bildirimKarti());
      var tyk = el('<div class="kart ic" data-g="ayar-telefon"><h2 style="font-size:16px;margin:0 0 6px">Telefonu yedekle</h2><p class="soluk kucuk">iPhone\'un tamamı; Android\'in dosyaları, kişileri, mesajları 10 TB diske. Telefon Sunucu\'ya kabloyla takılır.</p><div class="dugmeler"><button class="dugme ana-d">Aç</button></div></div>'); tyk.querySelector('button').onclick = function () { location.hash = '#telefon'; }; tyk.hidden = gizli('ayar-telefon'); iz.appendChild(tyk);
      if (!uye) { iz.appendChild(guncelleKarti()); iz.appendChild(guncelleKarti(true)); }
      if (!uye) iz.appendChild(sesKimKarti());
      if (!uye) iz.appendChild(egemenKarti());
      if (!uye) iz.appendChild(tanitimKarti());
      if (!uye) iz.appendChild(ozellikKarti());
      if (!uye) iz.appendChild(kullanicilarKarti());
      var ck = el('<div class="kart ic"><h2 style="font-size:16px;margin:0 0 10px">Giriş yapılmış cihazlar</h2><div id="cihazL"></div><p class="soluk kucuk">Kaybolan telefonu buradan kaldırın; o cihaz bir daha parolasız giremez.</p></div>');
      iz.appendChild(ck);
      c.cihazlar.forEach(function (x) {
        var r = el('<div class="anahtar"><span class="kucuk">' + h((x.cihaz || 'bilinmeyen').slice(0, 70)) + (x.bu ? ' <span class="rozet mavi">bu cihaz</span>' : '') + '<br><span class="soluk">son: ' + new Date(x.son * 1000).toLocaleString('tr-TR') + '</span></span><button class="dugme tehlike">Kaldır</button></div>');
        r.querySelector('button').onclick = function () { onayla('Bu cihazın girişi kaldırılsın mı?', true).then(function (e) { if (e) api('POST', '/api/cihazlar', { belirtec: x.belirtec }).then(function () { if (x.bu) location.href = '/giris'; else ayarlarCiz(); }); }); };
        $('#cihazL').appendChild(r);
      });
      var pk = el('<div class="kart ic"><h2 style="font-size:16px;margin:0 0 10px">Parola değiştir</h2><div class="alan"><label>Şu anki parola</label><input class="girdi" type="password" id="pEski" autocomplete="current-password"></div><div class="alan"><label>Yeni parola (en az 8 karakter)</label><input class="girdi" type="password" id="pYeni" autocomplete="new-password"></div><div class="dugmeler"><button class="dugme" id="pKaydet">Değiştir</button><button class="dugme tehlike" id="cikisD">Çıkış yap</button></div></div>');
      iz.appendChild(pk);
      $('#pKaydet').onclick = function () { api('POST', '/api/parola', { eski: $('#pEski').value, yeni: $('#pYeni').value }).then(function () { bildir('Parola değişti. Bütün cihazlar bir kez yeniden girecek.'); setTimeout(function () { location.href = '/giris'; }, 1500); }).catch(hataGoster); };
      $('#cikisD').onclick = function () { api('POST', '/api/cikis').then(function () { location.href = '/giris'; }); };
      var gk = el('<div class="kart ic"><h2 style="font-size:16px;margin:0 0 4px">Düğmeleri gizle / göster</h2><p class="soluk kucuk" style="margin:0 0 8px">Kapattığınız düğme ekrandan kalkar; istediğiniz zaman yeniden açarsınız.</p><div id="gorL"></div></div>');
      iz.appendChild(gk);
      GIZLENEBILIR.forEach(function (g) {
        var r = el('<div class="anahtar"><span>' + h(g[1]) + '</span><label class="dugme-sw"><input type="checkbox"' + (gizli(g[0]) ? '' : ' checked') + '><span></span></label></div>');
        r.querySelector('input').onchange = function () {
          var l = GORUNUM.gizli.filter(function (x) { return x !== g[0]; }); if (!this.checked) l.push(g[0]); GORUNUM.gizli = l;
          api('POST', '/api/gorunum', { gorunum: GORUNUM }).then(function () { gizlilikUygula(); }).catch(hataGoster);
        };
        $('#gorL').appendChild(r);
      });
      var hk = el('<div class="kart ic"><h2 style="font-size:16px;margin:0 0 10px">Geçmiş ve çöp kutusu</h2><p class="soluk kucuk">Her değişiklik (kim, ne zaman, ne yaptı) kayıtlıdır; düzeltme ve taşımalar geri alınabilir.</p><div class="dugmeler"><button class="dugme" id="gecD">' + ikon('gecmis') + 'Geçmiş</button><button class="dugme" id="copD">' + ikon('cop') + 'Çöp kutusu</button></div></div>');
      iz.appendChild(hk);
      $('#gecD').onclick = function () { location.hash = '#gecmis'; }; $('#copD').onclick = function () { location.hash = '#cop'; };
    }).catch(hataGoster);
  }
  // ------------------------------------------------------------ 2.4.1: Asıl bilgisayarın bu diskteki alanı
  function asilDiskSatiri(yer) {      /* Ayarlar → Kullanıcılar listesinin altında; alan açılmadıysa görünmez */
    api('GET', '/api/asildisk').then(function (d) {
      if (!d.var) return;
      var r = el('<div class="anahtar"><span class="kucuk" style="min-width:0;overflow-wrap:anywhere"><b>Asıl bilgisayar</b>' + (d.istek ? ' <span class="rozet sari">doluyor</span>' : '') +
        '<br><span class="soluk">oyun ve program alanı</span><br><span class="soluk">' + (d.bagli ? Math.round(d.dolu_gb) + ' GB / ' + Math.round(d.sinir_gb) + ' GB' : 'henüz bağlanmadı') + '</span></span><button class="dugme">Düzenle</button></div>');
      r.querySelector('button').onclick = function () { location.hash = '#asildisk'; };
      yer.appendChild(r);
    }).catch(function () { });
  }
  function asilDiskCiz() {
    ustBaslik('Asıl\'ın alanı', function () { location.hash = '#ayarlar'; });
    var sn_ = SAYFA_NO;
    function goster(d) {
      if (sn_ !== SAYFA_NO) return;
      icerik.innerHTML = '';
      if (!d.var) { icerik.appendChild(el('<div class="bos"><p>Henüz açılmadı.</p></div>')); return; }
      var s = Math.round(d.sinir_gb || 0), y = d.bagli && s ? Math.min(100, Math.round(d.dolu_gb * 100 / s)) : 0;
      var k = el('<div class="kart ic"><b style="font-size:20px">' + (d.bagli ? Math.round(d.dolu_gb) + ' GB dolu' : 'Henüz bağlanmadı') + '</b><div class="disk-cubuk"><i style="width:' + y + '%"></i></div>' +
        '<p class="soluk kucuk">Sınır ' + s + ' GB. Diskte ' + Math.round(d.disk_bos_gb) + ' GB boş yer var; en çok ' + d.en_cok_gb + ' GB verilebilir.</p></div>');
      if (d.bekleyen) k.appendChild(el('<p class="kucuk"><b>' + Math.round(d.istenen_gb) + ' GB</b> olacak. Asıl bilgisayar açıkken 5 dakika içinde uygulanır.</p>'));
      if (d.hata) k.appendChild(el('<p class="kucuk" style="color:var(--kirmizi,#c0392b)">' + h(d.hata) + '</p>'));
      icerik.appendChild(k);
      function yaz(g) { return api('POST', '/api/asildisk', g).then(function (j) { bildir('Kaydedildi.'); goster(j); }).catch(function (e) { hataGoster(e); asilDiskCiz(); }); }
      var v = el('<div class="kart ic"><h2 style="font-size:16px;margin:0 0 8px">' + (d.istek ? 'Alan doluyor. Daha yer verilsin mi?' : 'Sınırı değiştir') + '</h2><div class="dugmeler" style="justify-content:flex-start;flex-wrap:wrap"></div></div>'), b = v.querySelector('.dugmeler');
      var temel = d.bekleyen ? Math.round(d.istenen_gb) : s;
      [250, 500].forEach(function (n) { if (temel + n > d.en_cok_gb) return; var t = el('<button class="dugme ana-d">' + n + ' GB daha ver</button>'); ikiDokun(t, function () { t.disabled = true; yaz({ gb: temel + n }); }); b.appendChild(t); });
      var e = el('<button class="dugme">Elle yaz</button>'); e.onclick = function () { sor('Sınır kaç GB olsun?', temel).then(function (x) { if (x) yaz({ gb: x }); }); }; b.appendChild(e);
      if (d.istek) { var y_ = el('<button class="dugme">Hayır, böyle kalsın</button>'); y_.onclick = function () { yaz({ islem: 'hayir' }); }; b.appendChild(y_); }
      icerik.appendChild(v);
    }
    api('GET', '/api/asildisk').then(goster).catch(hataGoster);
  }
  // ------------------------------------------------------------ 1.6: kullanıcılar (yalnız yönetici)
  function alanYazi(d) {
    var k = d.kullanim, s = d.kota_gb;
    if (k == null) return '<span class="soluk">hesaplanıyor…</span>';
    if (!s) return boyutYaz(k) + ' kullanılıyor <span class="soluk kucuk">(sınırsız)</span>';
    var sb = s * 1073741824, y = Math.min(100, Math.round(k / sb * 100));
    return '<div class="disk-cubuk"><i style="width:' + y + '%"></i></div><span class="soluk kucuk">' + boyutYaz(k) + ' / ' + s + ' GB</span>';
  }
  function kullanicilarKarti() {
    var k = el('<div class="kart ic"><h2 style="font-size:16px;margin:0 0 4px">Kullanıcılar</h2>' +
      '<p class="soluk kucuk" style="margin:0 0 8px">Eklediğiniz kişi kendi adı ve parolasıyla aynı adresten girer. Notları kendine özeldir (siz de göremezsiniz); dosyalarda yalnız verdiğiniz klasörü görür.</p>' +
      '<div id="kulL"><p class="soluk kucuk">Yükleniyor…</p></div><div class="dugmeler" style="justify-content:flex-start"><button class="dugme ana-d" id="kulEkle">➕ Kullanıcı ekle</button></div>' +
      '<div class="alan" style="margin-top:14px"><label>Diskte en az şu kadar boş kalsın (GB)</label>' +
      '<div style="display:flex;gap:6px;align-items:center"><input class="girdi" id="minBos" inputmode="decimal" style="width:110px"><button class="dugme" id="minBosK">Kaydet</button></div>' +
      '<p class="soluk kucuk">Disk bu kadar boşluğa inince kullanıcıların yüklemesi durur (Korgun ve Depo yedekleri dolmasın diye); sizinki durmaz. 0 = kapalı.</p></div></div>');
    function yukle() {
      api('GET', '/api/kullanicilar').then(function (j) {
        k.querySelector('#minBos').value = j.min_bos_gb;
        var l = k.querySelector('#kulL'); l.innerHTML = '';
        var uyeler = j.kullanicilar.filter(function (u) { return u.rol === 'uye'; });
        if (!uyeler.length) l.innerHTML = '<p class="soluk kucuk">Henüz kullanıcı yok.</p>';
        uyeler.forEach(function (u) {
          var alan = (u.kullanim != null ? boyutYaz(u.kullanim) : '?') + (u.kota_gb ? ' / ' + u.kota_gb + ' GB' : ' · sınırsız');
          var r = el('<div class="anahtar"><span class="kucuk" style="min-width:0;overflow-wrap:anywhere"><b>' + h(u.ad) + '</b>' + (u.durum !== 'acik' ? ' <span class="rozet kirmizi">durduruldu</span>' : '') +
            '<br><span class="soluk">📁 ' + h(u.klasor || '—') + '</span><br><span class="soluk">' + alan + (u.son ? ' · son giriş ' + h(u.son) : '') + '</span></span><button class="dugme">Düzenle</button></div>');
          r.querySelector('button').onclick = function () { kullaniciMenu(this, u, yukle); };
          l.appendChild(r);
        });
        asilDiskSatiri(l);
      }).catch(hataGoster);
    }
    k.querySelector('#kulEkle').onclick = function () { kullaniciEkle(yukle); };
    k.querySelector('#minBosK').onclick = function () { api('POST', '/api/kullanici-ayar', { min_bos_gb: k.querySelector('#minBos').value }).then(function () { bildir('Kaydedildi.'); }).catch(hataGoster); };
    yukle();
    return k;
  }
  function kullaniciEkle(sonra) {
    var kl = '';
    pencere('<h3>Kullanıcı ekle</h3><div class="alan"><label>Kullanıcı adı (boşluksuz)</label><input class="girdi" id="kuAd" autocomplete="off" autocapitalize="off"></div>' +
      '<div class="alan"><label>Parola (en az 8 karakter)</label><input class="girdi" id="kuPar" autocomplete="new-password"></div>' +
      '<div class="alan"><label>Klasörü</label><div style="display:flex;gap:6px;align-items:center"><span class="kucuk" id="kuKl" style="flex:1;min-width:0;overflow-wrap:anywhere">seçilmedi</span><button class="dugme" id="kuSec">Klasör seç</button></div>' +
      '<p class="soluk kucuk">Var olan bir klasörü seçin ya da seçtiğiniz yerde yeni klasör açın.</p></div>' +
      '<div class="alan"><label>Alan sınırı (GB) — boş bırakırsanız sınırsız</label><input class="girdi" id="kuKota" inputmode="decimal"></div>' +
      '<div class="dugmeler"><button class="dugme" data-v>Vazgeç</button><button class="dugme ana-d" data-t>Ekle</button></div>', function (p, kapat) {
        p.querySelector('#kuSec').onclick = function () {
          klasorSecYeni('Kullanıcının klasörü', 'Dosyalar').then(function (y) { if (y) { kl = y; p.querySelector('#kuKl').textContent = y; } });
        };
        p.querySelector('[data-v]').onclick = function () { kapat(null); };
        p.querySelector('[data-t]').onclick = function () {
          api('POST', '/api/kullanicilar', { ad: p.querySelector('#kuAd').value.trim(), parola: p.querySelector('#kuPar').value, klasor: kl, kota_gb: p.querySelector('#kuKota').value.trim() })
            .then(function () { kapat(true); bildir('Kullanıcı eklendi. Adresi: https://' + (location.host || '') + ' — adını ve parolasını kendisine verin.'); sonra(); }).catch(hataGoster);
        };
      });
  }
  function klasorSecYeni(baslik, baslangic) {
    // klasör seçiciye «yeni klasör aç» eklenmiş hâli (kullanıcıya klasör verirken)
    return new Promise(function (coz) {
      var su = baslangic || '';
      pencere('<h3>' + h(baslik) + '</h3><div class="yol-cubuk" id="ksYol"></div><div class="secenekler" id="ksListe"></div><div class="dugmeler"><button class="dugme" data-y>➕ Yeni klasör</button><button class="dugme" data-v>Vazgeç</button><button class="dugme ana-d" data-t>Bu klasörü ver</button></div>', function (p, kapat) {
        function ciz() {
          api('GET', '/api/dosyalar?yol=' + encodeURIComponent(su)).then(function (j) {
            p.querySelector('#ksYol').innerHTML = '<span class="soluk">Depo / ' + h(su || '') + '</span>';
            var l = p.querySelector('#ksListe'); l.innerHTML = '';
            if (su) { var u = el('<button>⬑ Üst klasör</button>'); u.onclick = function () { var a = su.split('/'); a.pop(); su = a.join('/'); ciz(); }; l.appendChild(u); }
            j.ogeler.filter(function (x) { return x.klasor; }).forEach(function (x) { var b = el('<button>📁 ' + h(x.ad) + '</button>'); b.onclick = function () { su = x.yol; ciz(); }; l.appendChild(b); });
          }).catch(hataGoster);
        }
        ciz();
        p.querySelector('[data-y]').onclick = function () {
          sor('Yeni klasörün adı', '').then(function (ad) { if (ad) api('POST', '/api/klasor', { ust: su, ad: ad }).then(function (j) { su = j.yol; ciz(); }).catch(hataGoster); });
        };
        p.querySelector('[data-v]').onclick = function () { kapat(null); };
        p.querySelector('[data-t]').onclick = function () { if (!su) { bildir('Ana sayfa verilemez; bir klasör seçin.', true); return; } kapat(su); };
      }).then(coz);
    });
  }
  function kullaniciMenu(d, u, sonra) {
    function guncelle(g, mesaj) { return api('POST', '/api/kullanici/' + u.id, g).then(function () { bildir(mesaj); sonra(); }).catch(hataGoster); }
    menu(d, [
      { ad: 'Parolasını değiştir', f: function () { sor('«' + u.ad + '» için yeni parola (en az 8 karakter)', '', 'Bütün cihazlarından çıkar; yeni parolayla yeniden girer.').then(function (v) { if (v) guncelle({ parola: v }, 'Parola değişti.'); }); } },
      { ad: 'Klasörünü değiştir', f: function () { klasorSecYeni('«' + u.ad + '» için klasör', u.klasor || 'Dosyalar').then(function (y) { if (y) guncelle({ klasor: y }, 'Klasör değişti.'); }); } },
      { ad: 'Alan sınırı', f: function () { sor('Alan sınırı (GB) — boş bırakırsanız sınırsız', u.kota_gb || '').then(function (v) { if (v !== null) guncelle({ kota_gb: v.trim() }, 'Kaydedildi.'); }); } },
      u.durum === 'acik'
        ? { ad: 'Geçici durdur', f: function () { onayla('«' + u.ad + '» bütün cihazlarından çıkarılsın ve girişi durdurulsun mu? Dosyaları ve notları silinmez.', true).then(function (e) { if (e) guncelle({ durum: 'durduruldu' }, 'Durduruldu.'); }); } }
        : { ad: 'Yeniden aç', f: function () { guncelle({ durum: 'acik' }, 'Giriş açıldı.'); } },
      { ad: 'Kullanıcıyı sil', ikon: 'cop', tehlike: true, f: function () { onayla('«' + u.ad + '» silinsin mi? Yalnız girişi kalkar; klasörü, dosyaları ve notları silinmez (arşivde kalır).', true).then(function (e) { if (e) guncelle({ islem: 'sil' }, 'Kullanıcı silindi.'); }); } }
    ]);
  }

  var ISLEM_AD = { not_olustur: 'Not oluşturuldu', not_ad: 'Not adı değişti', not_sil: 'Not silindi', satir_ekle: 'Satır eklendi', satir_duzelt: 'Satır düzeltildi', satir_sil: 'Satır silindi',
    satir_tasi: 'Satır taşındı', yazi_olustur: 'Blog yazısı oluşturuldu', yayimla: 'Yayımlandı', yayindan_kaldir: 'Yayından kaldırıldı', blok_ekle: 'Blog bölümü eklendi', tasi: 'Dosya taşındı / adı değişti',
    kopyala: 'Kopyalandı', cop: 'Çöpe taşındı', cop_geri: 'Çöpten geri alındı', yukle: 'Dosya yüklendi', klasor_ac: 'Klasör açıldı', giris: 'Giriş yapıldı', uye_ekle: 'Kullanıcı eklendi', uye_degistir: 'Kullanıcı ayarı değişti', uye_sil: 'Kullanıcı silindi', uye_min_bos: 'Disk boş yer sınırı değişti', asil_disk: 'Asıl bilgisayarın alan sınırı değişti', geri_al: 'Geri alındı', yedek_saatleri: 'Yedek saatleri değişti' };
  function gecmisCiz() {
    ustBaslik('Geçmiş', function () { history.back(); });
    var sn_ = SAYFA_NO; api('GET', '/api/gecmis').then(function (j) { if (sn_ !== SAYFA_NO) return;      /* 1.8.4: bu arada başka sayfaya geçildiyse dokunma */
      icerik.innerHTML = '<div class="baslik-satir"><h2>Son 200 işlem</h2></div>';
      var t = el('<div class="kart tablo-kap"><table class="tablo"><tr><th>Zaman</th><th>İşlem</th><th>Ne</th><th></th></tr></table></div>');
      j.gecmis.forEach(function (g) {
        var geri = g.onceki && /^satir:/.test(g.hedef || '') && (g.islem === 'satir_duzelt' || g.islem === 'satir_tasi');
        var r = el('<tr><td class="kucuk">' + zamanYaz(g.zaman) + '</td><td>' + h(ISLEM_AD[g.islem] || g.islem) + '</td><td class="kucuk soluk">' + h(g.hedef || '') + '</td><td>' + (geri ? '<button class="dugme">Geri al</button>' : '') + '</td></tr>');
        if (geri) r.querySelector('button').onclick = function () { onayla('Bu değişiklik geri alınsın mı?').then(function (e) { if (e) api('POST', '/api/geri-al/' + g.id).then(function () { bildir('Geri alındı.'); gecmisCiz(); }).catch(hataGoster); }); };
        t.querySelector('table').appendChild(r);
      });
      icerik.appendChild(t);
    }).catch(hataGoster);
  }
  function araCiz(q) {
    ustBaslik('Arama: ' + q, function () { $('#araGirdi').value = ''; location.hash = '#notlar'; });
    api('GET', '/api/ara?q=' + encodeURIComponent(q)).then(function (j) {
      icerik.innerHTML = '<div class="baslik-satir"><h2>Notlar (' + j.notlar.length + ')</h2></div>';
      var g = el('<div class="not-izgara"></div>');
      j.notlar.forEach(function (n) { var c = el('<div class="kart not-kart"><b>' + h(n.baslik) + '</b><div class="alt">' + zamanYaz(n.guncelleme) + '</div></div>'); c.onclick = function () { location.hash = '#not/' + n.id; }; g.appendChild(c); });
      icerik.appendChild(g);
      if (j.yakin && j.yakin.length) {      /* 2.1: kelimesi geçmeyen ama anlamca yakın notlar */
        icerik.appendChild(el('<div class="baslik-satir" style="margin-top:20px"><h2>Anlamca yakın</h2></div>'));
        var yl = el('<div class="kart d-liste"></div>');
        j.yakin.forEach(function (n) { var r = el('<div class="d-sat"><span class="k-ikon">' + ikon('not', ' width="18" height="18"') + '</span><span class="ad">' + h(n.baslik) + '<div class="soluk kucuk">' + h(n.parca) + '</div></span></div>'); r.onclick = function () { location.hash = '#not/' + n.id; }; yl.appendChild(r); });
        icerik.appendChild(yl);
      }
      icerik.appendChild(el('<div class="baslik-satir" style="margin-top:20px"><h2>Dosyalar (' + j.dosyalar.length + ')</h2></div>'));
      var l = el('<div class="kart d-liste"></div>');
      j.dosyalar.forEach(function (o) { var r = el('<div class="d-sat"><span class="k-ikon">' + ikon(ogeIkon(o), ' width="18" height="18"') + '</span><span class="ad">' + h(o.ad) + '<div class="soluk kucuk">' + h(o.yol) + '</div></span></div>'); r.onclick = function () { izle(o); }; l.appendChild(r); });
      icerik.appendChild(l);
    }).catch(hataGoster);
  }

  // ------------------------------------------------------------ 2.1 ARAÇLAR (Linux, sayfa takibi, anlamıyla arama)
  /* İşletme sahibi 22.12.2026: «tarayıcıdan işletim sistemine gireyim», fiyat takibi, anlamıyla arama. Sade liste; her satır tek iş. */
  var ARAC_Z = null;
  function ikiDokun(d, f) { var y = d.innerHTML, z; d.onclick = function () { if (d.dataset.emin) { clearTimeout(z); delete d.dataset.emin; d.innerHTML = y; d.classList.remove('dolu'); f(); } else { d.dataset.emin = 1; d.textContent = 'Emin misiniz?'; d.classList.add('dolu'); z = setTimeout(function () { delete d.dataset.emin; d.innerHTML = y; d.classList.remove('dolu'); }, 4000); } }; }
  function araclarCiz() {
    ustBaslik('Araçlar'); clearTimeout(ARAC_Z);
    var sn_ = SAYFA_NO;
    api('GET', '/api/arac').then(function (j) {
      if (sn_ !== SAYFA_NO) return;
      icerik.innerHTML = '';
      function satir(ik, ad, ac, sag, f) { var r = el('<div class="kart arac-sat"><span class="k-ikon">' + ikon(ik, ' width="24" height="24"') + '</span><span class="ad"><b>' + h(ad) + '</b><div class="soluk kucuk">' + h(ac) + '</div></span></div>'); if (sag) r.appendChild(sag); if (f) { r.classList.add('tikla'); r.onclick = f; } icerik.appendChild(r); return r; }
      function kurD(ne, i, mb) { var b = el('<button class="dugme ana-d">' + (i.suruyor ? h(i.satir) : i.hata ? 'Yeniden dene' : 'Kur (' + mb + ' MB)') + '</button>'); b.disabled = i.suruyor; b.onclick = function (e) { e.stopPropagation(); b.disabled = true; api('POST', '/api/arac', { kur: ne }).then(araclarCiz).catch(function (h_) { hataGoster(h_); b.disabled = false; }); }; return b; }
      var L = j.linux, A = j.anlam, yon = ROL !== 'uye';
      satir('okul', 'Öğren', 'Kişisel üniversiteniz: konuyu söyleyin, hoca anlatsın, sorsun, unutmadan tekrar ettirsin.', null, function () { location.hash = '#ogren'; });
      satir('telefon', 'Telefonu yedekle', 'iPhone ya da Android: kişiler, mesajlar, WhatsApp, fotoğraflar. Telefon Sunucu\'ya kabloyla takılır.', null, function () { location.hash = '#telefon'; });
      if (j.olcer) satir('zil', 'Sıcaklık kaydı', 'Soğuk oda, mayalama dolabı, fırın: kaydeder, sınır aşılınca haber verir.', null, function () { location.hash = '#olcer'; });
      satir('resim', 'Fişler', 'Fişi çekin, tutarını okuyup saklasın. Sonra sorun: «una bu ay ne verdim?»', null, function () { location.hash = '#fisler'; });
      satir('zil', 'Sözler', j.soz ? j.soz + ' söz bulundu. Takip edeyim mi?' : 'Notlarda verilen sözleri bulur, günü gelince hatırlatır.', j.soz ? el('<span class="rozet sari">' + j.soz + '</span>') : null, function () { location.hash = '#sozler'; });
      if (yon) satir('resim', 'Yapılanlar', 'Egemen\'in yaptığı video, oyun, uygulama ve tasarımlar.', null, function () { location.hash = '#yapilanlar'; });
      satir('kopya', 'Uygulamalarım', 'Asistanın size yaptığı küçük programlar.', null, function () { location.hash = '#uygulamalar'; });
      if (L.hazir || yon) satir('linux', 'Linux', L.is.hata ? 'Kurulamadı: ' + L.is.hata : L.hazir ? 'Bu sayfanın içinde çalışan gerçek Linux. Bozulursa sıfırlanır, bilgisayara dokunmaz.' : 'Tarayıcıda gerçek Linux. Bir kez Sunucu\'ya indirilir.',
        L.hazir ? null : kurD('linux', L.is, 80), L.hazir ? function () { location.href = '/linux/linux.html'; } : null);
      if (j.kanun) satir('not', 'Kanunlar ve haklarım', 'Anayasa ve günlük hayatta gereken kanunların resmî metni. Kira, iş, alışveriş, miras, trafik.', null, function () { location.hash = '#kanun'; });
      satir('etiket', 'Fiyat ve sayfa takibi', j.takip ? j.takip + ' sayfa takipte. Değişince telefona haber gelir.' : 'Bir ürünün fiyatı düşünce ya da sayfada beklediğiniz yazı çıkınca haber verir.', null, function () { location.hash = '#takip'; });
      satir('not', 'Çelişen notlar', j.celiski ? 'Notlarınız ' + j.celiski + ' yerde birbirini tutmuyor. Dokunup bakın.' : 'Bir notta 12, ötekinde 14 yazıyorsa haber verir. Şu an çelişki yok.', j.celiski ? el('<span class="rozet sari">' + j.celiski + '</span>') : null, function () { location.hash = '#celiski'; });
      if (yon || A.hazir) satir('ara', 'Anlamıyla arama', A.is.hata ? 'Kurulamadı: ' + A.is.hata : A.hazir ? 'Açık. Üstteki arama, kelimesi geçmese de anlamı yakın notları bulur.' : 'Notlarda kelimesi kelimesine geçmeyeni de bulur. Yazılarınız dışarı çıkmaz.', A.hazir ? el('<span class="rozet yesil">açık</span>') : kurD('anlam', A.is, 130));
      satir('kopya', '3 boyutlu dosyalar', 'Dosyalar\'da .glb ya da .stl dosyasına dokunun: döndürerek bakılır, ölçüsü yazar.', null, function () { location.hash = '#dosyalar'; });
      if (L.hazir && yon) { var yn = el('<button class="dugme kucuk">' + (L.is.suruyor ? h(L.is.satir) : 'Linux\'u güncelle') + '</button>'); yn.disabled = L.is.suruyor; yn.onclick = function () { yn.disabled = true; api('POST', '/api/arac', { kur: 'linux' }).then(araclarCiz).catch(hataGoster); }; var ay = el('<div class="arac-alt soluk kucuk"></div>'); ay.textContent = 'Linux kalıbı: ' + String(L.tarih || '').slice(0, 10).split('-').reverse().join('.') + ' '; ay.appendChild(yn); icerik.appendChild(ay); }
      if (L.is.suruyor || A.is.suruyor) ARAC_Z = setTimeout(function () { if (sn_ === SAYFA_NO) araclarCiz(); }, 1500);
    }).catch(hataGoster);
  }
  /* 2.2 Çelişen notlar: iki not alt alta (eski / yeni), dokununca not açılır. Hangisinin doğru olduğuna kullanıcı karar verir; program notlara dokunmaz. */
  function celiskiCiz() {
    ustBaslik('Çelişen notlar', function () { location.hash = '#araclar'; });
    var sn_ = SAYFA_NO;
    api('GET', '/api/celiski').then(function (j) {
      if (sn_ !== SAYFA_NO) return;
      icerik.innerHTML = '<div class="baslik-satir"><h2>' + (j.liste.length ? j.liste.length + ' çelişki' : 'Çelişki yok') + '</h2><span style="flex:1"></span><button class="dugme kucuk" id="clBil">Bildirim: ' + (j.bildirim ? 'açık' : 'kapalı') + '</button></div>';
      $('#clBil').onclick = function () { api('POST', '/api/celiski', { islem: 'bildirim', acik: !j.bildirim }).then(celiskiCiz).catch(hataGoster); };
      if (!j.liste.length) { icerik.appendChild(el('<div class="bos">' + ikon('not') + '<p>Notlarınız birbirini tutuyor. Birbirine uymayan bilgi yazarsanız burada görünür.</p></div>')); return; }
      j.liste.forEach(function (x) {
        var k = el('<div class="kart cl-kart"></div>');
        [['Eski', x.eski], ['Yeni', x.yeni]].forEach(function (p) {
          var r = el('<div class="cl-sat"><span class="cl-et">' + p[0] + '</span><span class="ad"><b>' + h(p[1].deger) + '</b> <span class="soluk kucuk">' + h(p[1].baslik) + ' · ' + zamanYaz(p[1].tarih) + '</span><div class="kucuk">' + h(p[1].cumle) + '</div></span></div>');
          r.onclick = function () { location.hash = '#not/' + p[1].id; }; k.appendChild(r);
        });
        var d = el('<button class="dugme kucuk">Sorun değil</button>'), a = el('<div class="cl-alt"></div>');
        ikiDokun(d, function () { api('POST', '/api/celiski', { islem: 'yoksay', id: x.id }).then(celiskiCiz).catch(function (e) { hataGoster(e); celiskiCiz(); }); });
        a.appendChild(d); k.appendChild(a); icerik.appendChild(k);
      });
      icerik.appendChild(el('<p class="soluk kucuk">Düzeltmek için doğru olmayan nota dokunun. Düzeltince buradan kendiliğinden düşer.</p>'));
    }).catch(hataGoster);
  }
  // ------------------------------------------------------------ 2.3 FİŞLER · UYGULAMALARIM · SÖZLER · ÖZELLİK DÜĞMELERİ
  function mdYaz(m) {      /* asistanın yazdığı sonuç: başlık, kalın, liste, tablo, kod. Önce kaçışlanır; HTML hiçbir zaman çalışmaz */
    var L = String(m || '').replace(/\r/g, '').split('\n'), o = [], i = 0, T = '\u0000';
    function ic(s) {
      var kod = [];
      s = h(s).replace(/`([^`]+)`/g, function (_, k) { kod.push(k); return T + (kod.length - 1) + T; });
      s = s.replace(/\*\*([^*]+)\*\*/g, '<b>$1</b>').replace(/(^|[\s(])\*([^*\s][^*]*)\*(?=[\s).,;:!?]|$)/g, '$1<i>$2</i>')
        .replace(/\[([^\]]+)\]\((https?:[^\s)]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>');
      return s.replace(/\u0000(\d+)\u0000/g, function (_, n) { return '<code>' + kod[+n] + '</code>'; });
    }
    while (i < L.length) {
      var s = L[i];
      if (/^\s*```/.test(s)) { var k = []; i++; while (i < L.length && !/^\s*```/.test(L[i])) k.push(L[i++]); i++; o.push('<pre class="ekip-kanit">' + h(k.join('\n')) + '</pre>'); continue; }
      if (/^\s*\|.*\|\s*$/.test(s) && i + 1 < L.length && /^\s*\|[\s:|-]+\|\s*$/.test(L[i + 1])) {
        var hc = function (x) { return x.trim().replace(/^\||\|$/g, '').split('|').map(function (y) { return y.trim(); }); }, b = hc(s), g = []; i += 2;
        while (i < L.length && /^\s*\|.*\|\s*$/.test(L[i])) g.push(hc(L[i++]));
        o.push('<div class="tablo-kap"><table class="tablo"><tr>' + b.map(function (x) { return '<th>' + ic(x) + '</th>'; }).join('') + '</tr>' + g.map(function (r) { return '<tr>' + r.map(function (x) { return '<td' + (/^-?[\d.,]+( ?(TL|₺|%|kg|km))?$/.test(x) ? ' class="sg"' : '') + '>' + ic(x) + '</td>'; }).join('') + '</tr>'; }).join('') + '</table></div>'); continue;
      }
      var bs = /^\s{0,3}(#{1,6})\s+(.*)$/.exec(s);
      if (bs) { o.push('<h4>' + ic(bs[2]) + '</h4>'); i++; continue; }
      var li = /^\s*([-*•]|\d+[.)])\s+(.*)$/.exec(s);
      if (li) { var sr = /\d/.test(li[1]), l = []; while (i < L.length && (li = /^\s*([-*•]|\d+[.)])\s+(.*)$/.exec(L[i])) && /\d/.test(li[1]) === sr) { l.push('<li>' + ic(li[2]) + '</li>'); i++; } o.push((sr ? '<ol>' : '<ul>') + l.join('') + (sr ? '</ol>' : '</ul>')); continue; }
      if (!s.trim()) { i++; continue; }
      var p = []; while (i < L.length && L[i].trim() && !/^\s*(```|\||#{1,6}\s|[-*•]\s|\d+[.)]\s)/.test(L[i])) p.push(ic(L[i++])); if (!p.length) p.push(ic(L[i++])); o.push('<p>' + p.join('<br>') + '</p>');
    }
    return o.join('');
  }
  function fisPara(k) { return k == null ? '?' : (k / 100).toLocaleString('tr-TR', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + ' TL'; }
  function gunYaz(t) { return t ? t.slice(8, 10) + '.' + t.slice(5, 7) + '.' + t.slice(0, 4) : 'tarihi yok'; }
  var FIS_Z = null;
  function fislerCiz(soru) {
    ustBaslik('Fişler', function () { location.hash = '#araclar'; }); clearTimeout(FIS_Z);
    var sn_ = SAYFA_NO;
    icerik.innerHTML = '';
    var ust = el('<div class="kart ic"><div class="dugmeler fis-ust"><label class="dugme ana-d">' + ikon('resim') + 'Fiş çek<input type="file" accept="image/*" capture="environment" hidden id="fsCek"></label>' +
      '<label class="dugme">Fotoğraf seç<input type="file" accept="image/*" multiple hidden id="fsSec"></label></div>' +
      '<div class="fis-sor"><input class="girdi" id="fsAra" placeholder="Una bu ay ne verdim?" autocomplete="off"><button class="dugme" id="fsSor">Sor</button></div><div id="fsCevap"></div></div>');
    icerik.appendChild(ust);
    var lk = el('<div id="fsL"></div>'); icerik.appendChild(lk);
    if (soru) $('#fsAra').value = soru;
    function yukle(f) {
      var l = Array.prototype.slice.call(f), n = l.length; if (!n) return;
      bildir(n > 1 ? n + ' fiş yükleniyor…' : 'Fiş yükleniyor…');
      l.reduce(function (p, x) { return p.then(function () { return fetch('/api/fis?ad=' + encodeURIComponent(x.name || 'fis.jpg'), { method: 'POST', headers: { 'X-Depo': '1' }, credentials: 'same-origin', body: x }).then(function (r) { return r.json(); }).then(function (j) { if (!j.ok) throw new Error(j.hata); }); }); }, Promise.resolve())
        .then(function () { if (sn_ === SAYFA_NO) yenile(); }).catch(function (e) { hataGoster(e); if (sn_ === SAYFA_NO) yenile(); });
    }
    $('#fsCek').onchange = $('#fsSec').onchange = function () { yukle(this.files); this.value = ''; };
    function sor() { yenile($('#fsAra').value.trim()); }
    $('#fsSor').onclick = sor; $('#fsAra').onkeydown = function (e) { if (e.key === 'Enter') { this.blur(); sor(); } };
    function satir(x) {
      var r = el('<div class="kart arac-sat tikla"><span class="ad"><b></b><div class="soluk kucuk"></div></span><span class="tk-deger"><b>' + (x.durum === 'okunuyor' ? '…' : fisPara(x.toplam != null ? x.toplam : x.tutar)) + '</b>' + (x.durum === 'bak' ? '<span class="rozet sari">bakın</span>' : '') + '</span></div>');
      r.querySelector('b').textContent = x.satici || (x.durum === 'okunuyor' ? 'Okunuyor…' : 'Satıcı okunamadı');
      r.querySelector('.soluk').textContent = gunYaz(x.tarih) + (x.neden ? ' · ' + x.neden : '');
      r.onclick = function () { location.hash = '#fis/' + x.id; };
      return r;
    }
    function yenile(q) {
      clearTimeout(FIS_Z);
      api('GET', '/api/fis' + (q ? '?q=' + encodeURIComponent(q) : '')).then(function (j) {
        if (sn_ !== SAYFA_NO) return;
        lk.innerHTML = ''; var c = $('#fsCevap'); c.innerHTML = '';
        if (!j.acik) { lk.appendChild(el('<div class="bos">' + ikon('etiket') + '<p>Fiş hafızası kapalı. Ayarlar → Egemen özellikleri\'nden açılır.</p></div>')); return; }
        if (!j.kurulu) c.appendChild(el('<p class="hata-yazi">Okuma parçası henüz kurulu değil. Sunucu\'da EGEMEN-KUR.cmd bir kez daha çalıştırılınca kurulur; o zamana kadar fişler fotoğraf olarak saklanır.</p>'));
        if (q && j.cevap) { var b = el('<div class="fis-cevap"></div>'); b.textContent = j.cevap.cevap; c.appendChild(b); j.cevap.fisler.forEach(function (x) { lk.appendChild(satir(x)); }); return; }
        if (!j.fisler.length) { lk.appendChild(el('<div class="bos">' + ikon('etiket') + '<p>' + (q ? 'Bu sözle fiş bulunamadı.' : 'Henüz fiş yok. «Fiş çek» ile fotoğrafını alın; tutarı ve tarihi kendisi okur.') + '</p></div>')); return; }
        j.fisler.forEach(function (x) { lk.appendChild(satir(x)); });
        if (j.fisler.some(function (x) { return x.durum === 'okunuyor'; })) FIS_Z = setTimeout(function () { if (sn_ === SAYFA_NO) yenile(q); }, 2500);
      }).catch(hataGoster);
    }
    yenile(soru);
  }
  function fisCiz(fid) {
    ustBaslik('Fiş', function () { location.hash = '#fisler'; });
    var sn_ = SAYFA_NO;
    api('GET', '/api/fis/' + fid).then(function (j) {
      if (sn_ !== SAYFA_NO) return;
      var x = j.fis; icerik.innerHTML = '';
      if (x.neden) icerik.appendChild(el('<div class="kart ic fis-uyari"><b>Bir bakın</b><div class="kucuk">' + h(x.neden) + '</div></div>'));
      var k = el('<div class="kart ic"><div class="alan"><label>Satıcı</label><input class="girdi" id="fsS"></div><div class="fis-iki"><div class="alan"><label>Tarih</label><input class="girdi" type="date" id="fsT"></div><div class="alan"><label>Toplam (TL)</label><input class="girdi" id="fsP" inputmode="decimal"></div></div>' +
        '<div class="fis-kalemler" id="fsK"></div><button class="dugme kucuk" id="fsKE">Kalem ekle</button><div class="dugmeler"><button class="dugme tehlike" id="fsSil">Sil</button><span class="bosluk"></span><button class="dugme ana-d" id="fsKay">Kaydet</button></div></div>');
      icerik.appendChild(k);
      var pr = function (v) { return v == null ? '' : (v / 100).toLocaleString('tr-TR', { minimumFractionDigits: 2, maximumFractionDigits: 2 }); };
      $('#fsS').value = x.satici; $('#fsT').value = x.tarih || ''; $('#fsP').value = pr(x.toplam);
      function kalem(y) { var r = el('<div class="fis-kalem"><input class="girdi" data-a placeholder="Ad"><input class="girdi" data-t inputmode="decimal" placeholder="Tutar"><button class="ikon-d" title="Kalemi çıkar">' + ikon('kapat') + '</button></div>'); r.querySelector('[data-a]').value = y.ad || ''; r.querySelector('[data-t]').value = pr(y.tutar); r.dataset.m = y.miktar || ''; r.dataset.f = pr(y.fiyat); r.querySelector('button').onclick = function () { r.remove(); }; $('#fsK').appendChild(r); return r; }
      x.kalemler.forEach(kalem);
      $('#fsKE').onclick = function () { kalem({}).querySelector('input').focus(); };
      $('#fsKay').onclick = function () {
        var l = []; $('#fsK').querySelectorAll('.fis-kalem').forEach(function (r) { if (r.querySelector('[data-a]').value.trim()) l.push({ ad: r.querySelector('[data-a]').value, tutar: r.querySelector('[data-t]').value, miktar: r.dataset.m, fiyat: r.dataset.f }); });
        api('POST', '/api/fis/' + fid, { islem: 'duzelt', satici: $('#fsS').value, tarih: $('#fsT').value, toplam: $('#fsP').value, kalemler: l }).then(function () { bildir('Kaydedildi.'); location.hash = '#fisler'; }).catch(hataGoster);
      };
      ikiDokun($('#fsSil'), function () { api('POST', '/api/fis/' + fid, { islem: 'sil' }).then(function () { bildir('Silindi. 30 gün içinde geri alınabilir.'); location.hash = '#fisler'; }).catch(hataGoster); });
      icerik.appendChild(el('<div class="kart ic"><img class="fis-resim" alt="Fişin fotoğrafı" src="/fis/' + fid + '/resim"></div>'));
    }).catch(hataGoster);
  }
  /* Uygulama kilitli kutuda (sandbox, allow-same-origin yok) açılır; kayıtlarını yalnız bu sayfa üzerinden Depo'ya yazar */
  var UY_DINLE = null;
  function uygulamaCiz(uid) {
    ustBaslik('Uygulama', function () { location.hash = '#uygulamalar'; });
    var sn_ = SAYFA_NO;
    if (UY_DINLE) { window.removeEventListener('message', UY_DINLE); UY_DINLE = null; }
    icerik.innerHTML = '<iframe class="uy-kutu" title="Uygulama" sandbox="allow-scripts allow-forms allow-modals" referrerpolicy="no-referrer" src="/uygulama/' + (+uid) + '/"></iframe>';
    var f = icerik.querySelector('iframe'), kuyruk = {}, z = null, zincir = Promise.resolve();
    function bosalt() { z = null; var k = kuyruk; kuyruk = {}; Object.keys(k).forEach(function (a) { zincir = zincir.then(function () { return api('POST', '/api/uygulama/' + uid + '/veri', k[a]); }).catch(hataGoster); }); }
    UY_DINLE = function (e) {
      if (e.source !== f.contentWindow || !e.data || e.data.depo_uygulama !== 1) return;
      if (sn_ !== SAYFA_NO) { return; }
      var d = e.data, i = String(d.islem);
      if (i === 'hata') { bildir('Uygulamada hata: ' + String(d.deger).slice(0, 160), true); return; }
      if (['yaz', 'sil', 'temizle'].indexOf(i) < 0) return;
      if (i === 'temizle') kuyruk = {};
      kuyruk[i === 'temizle' ? '\u0000' : String(d.anahtar)] = { islem: i, anahtar: String(d.anahtar == null ? '' : d.anahtar), deger: d.deger == null ? '' : String(d.deger) };
      if (!z) z = setTimeout(bosalt, 250);
    };
    window.addEventListener('message', UY_DINLE);
    window.addEventListener('pagehide', function () { if (z) { clearTimeout(z); bosalt(); } }, { once: true });
    window.addEventListener('hashchange', function () { if (z) { clearTimeout(z); bosalt(); } }, { once: true });
    api('GET', '/api/uygulama').then(function (j) { var x = j.uygulamalar.filter(function (y) { return y.id === +uid; })[0]; if (x && sn_ === SAYFA_NO) ustBaslik(x.ad, function () { location.hash = '#uygulamalar'; }); }).catch(function () {});
  }
  /* 2.5.5 Yapılanlar: Egemen'in yaptığı her şey; dokununca video oynar, sayfa / oyun çalışır, 3 boyutlu parça döner, APK iner. */
  var YAP_TUR = { hepsi: 'Hepsi', video: 'Video', sayfa: 'Oyun ve sayfa', uygulama: 'Uygulama', uc: '3 boyutlu', resim: 'Resim', belge: 'Belge', ses: 'Ses' }, YAP_S = 'hepsi';
  function yapAc(x, d) {
    var u = '/api/ekip/is/' + x.id + '/dosya/' + encodeURIComponent(d.ad);
    if (d.tur === 'uc') return izle3({ ad: d.ad, yol: d.ad }, u + '?a=1');
    if (/\.site\.zip$/i.test(d.ad)) return api('POST', '/api/ekip/is/' + x.id + '/site/' + encodeURIComponent(d.ad), {}).then(function (j) {      /* 2.6.0: çok dosyalı sayfa (Linux gibi) */
      var s = el('<div class="izleyici"><div class="ust-c"><b></b><button class="ikon-d" title="Kapat">' + ikon('kapat') + '</button></div><iframe title="Sayfa" sandbox="allow-scripts allow-forms allow-modals allow-downloads" referrerpolicy="no-referrer" style="flex:1;width:100%;min-height:0;border:0;background:#fff"></iframe></div>');
      s.querySelector('b').textContent = x.metin; s.querySelector('iframe').src = j.yol;
      function kapatS() { s.remove(); window.removeEventListener('hashchange', kapatS); }
      s.querySelector('button').onclick = kapatS; window.addEventListener('hashchange', kapatS); document.body.appendChild(s);
    }).catch(hataGoster);
    if (d.tur === 'sayfa') return api('POST', '/api/uygulama', { is_id: x.id, dosya: d.ad }).then(function (j) { location.hash = '#uygulama/' + j.id; }).catch(hataGoster);
    if (d.tur === 'uygulama' || (d.tur === 'belge' && !/\.pdf$/i.test(d.ad)) || /\.svg$/i.test(d.ad)) { location.href = u; return; }
    if (d.tur === 'belge') { window.open(u + '?ac=1', '_blank'); return; }
    var z = el('<div class="izleyici"><div class="ust-c"><b></b><a class="ikon-d" title="İndir">' + ikon('indir') + '</a><button class="ikon-d" title="Kapat">' + ikon('kapat') + '</button></div><div class="orta yap-orta"></div></div>');
    z.querySelector('b').textContent = d.ad; z.querySelector('a').href = u;
    var o = document.createElement(d.tur === 'video' ? 'video' : d.tur === 'ses' ? 'audio' : 'img'); o.src = u + '?ac=1';
    if (d.tur !== 'resim') { o.controls = true; o.playsInline = true; o.autoplay = true; }
    function kapat() { if (o.pause) o.pause(); z.remove(); window.removeEventListener('hashchange', kapat); }
    z.querySelector('.orta').appendChild(o); z.querySelector('button').onclick = kapat; window.addEventListener('hashchange', kapat); document.body.appendChild(z);
  }
  function yapilanlarCiz() {
    ustBaslik('Yapılanlar', function () { location.hash = '#ekip'; });
    var sn_ = SAYFA_NO;
    api('GET', '/api/ekip/yapilanlar').then(function (j) {
      if (sn_ !== SAYFA_NO) return;
      icerik.innerHTML = '';
      if (!j.liste.length) { icerik.appendChild(el('<div class="bos">' + ikon('kopya') + '<p>Henüz açılacak bir şey yok. Asistan\'a bir iş verin; bitince burada görünür.</p></div>')); return; }
      var var_ = {}; j.liste.forEach(function (x) { var_[x.tur] = 1; }); if (!var_[YAP_S]) YAP_S = 'hepsi';
      var c = el('<div class="cips yap-cips"></div>'), l = el('<div></div>'); icerik.appendChild(c); icerik.appendChild(l);
      function ciz() {
        c.innerHTML = ''; l.innerHTML = '';
        Object.keys(YAP_TUR).forEach(function (t) { if (t !== 'hepsi' && !var_[t]) return; var b = el('<button class="cip' + (t === YAP_S ? ' secili' : '') + '">' + YAP_TUR[t] + '</button>'); b.onclick = function () { YAP_S = t; ciz(); }; c.appendChild(b); });
        j.liste.forEach(function (x) {
          if (YAP_S !== 'hepsi' && x.tur !== YAP_S) return;
          var d = x.dosyalar[0], u = '/api/ekip/is/' + x.id + '/dosya/', r = el('<div class="kart yap-sat"><button class="yap-res"></button><div class="ad"><b></b><div class="soluk kucuk"></div><div class="yap-dug"></div></div></div>');
          var on = x.dosyalar.filter(function (y) { return y.tur === 'resim' && !/\.svg$/i.test(y.ad); })[0], k = r.querySelector('.yap-res');
          if (d.tur === 'video') { var v = document.createElement('video'); v.preload = 'metadata'; v.muted = true; v.playsInline = true; v.src = u + encodeURIComponent(d.ad) + '?ac=1#t=2'; k.appendChild(v); }
          else if (on) { var g = new Image(); g.loading = 'lazy'; g.alt = ''; g.src = u + encodeURIComponent(on.ad) + '?ac=1'; k.appendChild(g); }
          else k.innerHTML = ikon({ sayfa: 'kopya', uygulama: 'telefon', uc: 'kopya', belge: 'not', ses: 'mikrofon' }[d.tur] || 'kopya', ' width="34" height="34"');
          k.title = 'Aç'; k.onclick = function () { yapAc(x, d); };
          r.querySelector('b').textContent = x.metin.length > 95 ? x.metin.slice(0, 95) + '…' : x.metin;
          r.querySelector('.soluk').textContent = zamanYaz(x.zaman) + (x.tam ? '' : ' · eksiği var');
          var gor = {}; x.dosyalar.forEach(function (y) { if (gor[y.tur]) return; gor[y.tur] = 1; var b = el('<button class="dugme kucuk' + (y === d ? ' ana-d' : '') + '">' + ({ video: 'İzle', sayfa: 'Çalıştır', uygulama: 'Yükle', uc: 'Döndür', resim: 'Resim', belge: 'Belge', ses: 'Dinle' })[y.tur] + '</button>'); b.onclick = function () { yapAc(x, y); }; r.querySelector('.yap-dug').appendChild(b); });
          var is = el('<button class="dugme kucuk">İşi gör</button>'); is.onclick = function () { location.hash = '#ekip/' + x.id; }; r.querySelector('.yap-dug').appendChild(is);
          l.appendChild(r);
        });
      }
      ciz();
    }).catch(hataGoster);
  }
  function uygulamalarCiz() {
    ustBaslik('Uygulamalarım', function () { location.hash = '#araclar'; });
    var sn_ = SAYFA_NO;
    api('GET', '/api/uygulama').then(function (j) {
      if (sn_ !== SAYFA_NO) return;
      icerik.innerHTML = '';
      if (!j.acik || !j.uygulamalar.length) { icerik.appendChild(el('<div class="bos">' + ikon('kopya') + '<p>' + (!j.acik ? 'Kapalı. Ayarlar → Egemen özellikleri\'nden açılır.' : 'Henüz uygulama yok. Asistan\'a «ekmek maliyetini hesaplayan küçük program yap» deyin; bitince iş sayfasında «Uygulama olarak ekle» çıkar.') + '</p></div>')); return; }
      j.uygulamalar.forEach(function (x) {
        var r = el('<div class="kart arac-sat tikla"><span class="k-ikon">' + ikon('kopya', ' width="24" height="24"') + '</span><span class="ad"><b></b><div class="soluk kucuk">' + zamanYaz(x.guncelleme) + '</div></span><button class="ikon-d" title="Seçenekler">' + ikon('uc') + '</button></div>');
        r.querySelector('b').textContent = x.ad;
        r.onclick = function () { location.hash = '#uygulama/' + x.id; };
        r.querySelector('button').onclick = function (e) { e.stopPropagation(); menu(this, [
          { ad: 'Adını değiştir', ikon: 'yazi', f: function () { pencere('<h3>Uygulamanın adı</h3><input class="girdi" id="uyAd"><div class="dugmeler"><button class="dugme" data-v>Vazgeç</button><button class="dugme ana-d" data-t>Kaydet</button></div>', function (p, kapat) { p.querySelector('#uyAd').value = x.ad; p.querySelector('[data-v]').onclick = function () { kapat(null); }; p.querySelector('[data-t]').onclick = function () { api('POST', '/api/uygulama/' + x.id, { islem: 'ad', ad: p.querySelector('#uyAd').value }).then(function () { kapat(true); uygulamalarCiz(); }).catch(hataGoster); }; }); } },
          x.is_id ? { ad: 'Yapıldığı işi aç', ikon: 'simsek', f: function () { location.hash = '#ekip/' + x.is_id; } } : null,
          { ad: 'Sil', ikon: 'cop', tehlike: true, f: function () { onayla('«' + x.ad + '» silinsin mi?', true).then(function (e_) { if (e_) api('POST', '/api/uygulama/' + x.id, { islem: 'sil' }).then(uygulamalarCiz).catch(hataGoster); }); } }]); };
        icerik.appendChild(r);
      });
    }).catch(hataGoster);
  }
  function sozlerCiz() {
    ustBaslik('Sözler', function () { location.hash = '#araclar'; });
    var sn_ = SAYFA_NO;
    api('GET', '/api/sozler').then(function (j) {
      if (sn_ !== SAYFA_NO) return;
      icerik.innerHTML = '';
      if (!j.acik) { icerik.appendChild(el('<div class="bos">' + ikon('zil') + '<p>Söz takibi kapalı. Ayarlar → Egemen özellikleri\'nden açılır.</p></div>')); return; }
      if (!j.aday.length && !j.takip.length) { icerik.appendChild(el('<div class="bos">' + ikon('zil') + '<p>Bulunan söz yok. Notunuza «Ahmet teklifi cumaya yollayacak» gibi yazınca burada sorar.</p></div>')); return; }
      function bolum(ad, l, f) { if (!l.length) return; icerik.appendChild(el('<div class="baslik-satir"><h2>' + ad + '</h2></div>')); l.forEach(function (x) {
        var r = el('<div class="kart soz-kart"><b></b><div class="soluk kucuk"></div><div class="dugmeler"></div></div>');
        r.querySelector('b').textContent = (x.kim ? x.kim + ': ' : '') + x.metin;
        r.querySelector('.soluk').textContent = gunYaz(x.tarih) + (x.gecti ? ' · günü geçti' : '') + (x.kaynak ? ' · ' + x.kaynak : '');
        if (x.not_id || x.is_id) { r.querySelector('.soluk').classList.add('tikla'); r.querySelector('.soluk').onclick = function () { location.hash = x.not_id ? '#not/' + x.not_id : '#ekip/' + x.is_id; }; }
        f(x, r.querySelector('.dugmeler')); icerik.appendChild(r); }); }
      function is(x, i) { return function () { this.disabled = true; api('POST', '/api/sozler', { id: x.id, islem: i }).then(function () { if (i === 'takip') bildir(gunYaz(x.tarih) + ' sabahı hatırlatacağım.'); sozlerCiz(); }).catch(function (e) { hataGoster(e); sozlerCiz(); }); }; }
      function dg(k, ad, sinif, f) { var b = el('<button class="dugme' + sinif + '">' + ad + '</button>'); b.onclick = f; k.appendChild(b); }
      bolum('Takip edeyim mi?', j.aday, function (x, k) { dg(k, 'Geç', '', is(x, 'gec')); dg(k, 'Takip et', ' ana-d', is(x, 'takip')); });
      bolum('Takipte', j.takip, function (x, k) { dg(k, 'Bırak', '', is(x, 'gec')); dg(k, 'Oldu', ' ana-d', is(x, 'bitti')); });
    }).catch(hataGoster);
  }
  // ------------------------------------------------------------ 2.3 ÖĞREN (Kişisel Üniversite)
  var OGR_Z = null, OGR_S = null;      /* OGR_S: ekranda duran soru (hoca onu konuşsun) */
  function ogrKapali(j) { if (j.acik !== false) return false; icerik.innerHTML = '<div class="bos"><p>Kişisel Üniversite kapalı. Ayarlar → Egemen özellikleri\'nden açılır.</p></div>'; return true; }
  function cubuk(y) { return '<div class="disk-cubuk"><i style="width:' + y + '%"></i></div>'; }
  function ogrenCiz() {
    ustBaslik('Öğren', function () { location.hash = '#araclar'; }); clearTimeout(OGR_Z);
    var sn_ = SAYFA_NO;
    api('GET', '/api/ogren').then(function (j) {
      if (sn_ !== SAYFA_NO || ogrKapali(j)) return;
      icerik.innerHTML = '';
      var y = el('<div class="kart ic ogr-yeni"><h2 style="font-size:17px;margin:0 0 8px">Ne öğrenmek istersiniz?</h2><input class="girdi" id="ogK" maxlength="200" placeholder="Örnek: türev, kuantum fiziği, devre tasarımı, bağışıklık sistemi"><div class="ogr-alt"><select class="girdi" id="ogS" aria-label="Düzey">' + Object.keys(j.seviyeler).map(function (a) { return '<option value="' + a + '">' + h(j.seviyeler[a]) + '</option>'; }).join('') + '</select><button class="dugme ana-d" id="ogB">Başla</button></div></div>');
      icerik.appendChild(y);
      try { $('#ogS').value = localStorage.getItem('ogr_seviye') || 'baslangic'; } catch (e) {}
      $('#ogB').onclick = function () { var b = this, k = $('#ogK').value.trim(); if (!k) return $('#ogK').focus(); b.disabled = true; try { localStorage.setItem('ogr_seviye', $('#ogS').value); } catch (e) {} api('POST', '/api/ogren', { islem: 'yeni', konu: k, seviye: $('#ogS').value }).then(function (r) { location.hash = '#ogren/' + r.id; }).catch(function (e) { b.disabled = false; hataGoster(e); }); };
      $('#ogK').onkeydown = function (e) { if (e.key === 'Enter') $('#ogB').click(); };
      if (j.tekrar) api('GET', '/api/ogren?tekrar=1').then(function (t) {
        if (sn_ !== SAYFA_NO || !t.tekrarlar.length) return;
        var k = el('<div class="kart ic tel-kart"><h2 style="font-size:16px;margin:0 0 4px">Bugünkü tekrar</h2><p class="soluk kucuk">Unutmaya başlamadan birer soru.</p></div>');
        t.tekrarlar.slice(0, 8).forEach(function (x) { var s = el('<button class="ogr-sat"><span class="ad"><b>' + h(x.ad) + '</b><br><span class="soluk kucuk">' + h(x.ders) + '</span></span><span>›</span></button>'); s.onclick = function () { location.hash = '#ogren/kavram/' + x.id; }; k.appendChild(s); });
        if (t.tekrarlar.length > 1) { var kb = el('<div class="dugmeler"><button class="dugme ana-d">Hepsini karışık çöz</button></div>'); kb.firstChild.onclick = function () { location.hash = '#ogren/karisik'; }; k.appendChild(kb); }
        y.after(k);
      }).catch(function () {});
      j.dersler.forEach(function (d) {
        var k = el('<div class="kart ic tel-kart tikla"><div class="baslik-satir"><span class="ad" style="min-width:0"><b>' + h(d.ad) + '</b><div class="soluk kucuk">' + h(d.alan) + (d.kavram ? ' · ' + d.ogrenilen + ' / ' + d.kavram + ' kavram öğrenildi' : '') + '</div></span><span style="flex:1"></span>' + (d.durum === 'hazirlaniyor' ? '<span class="rozet mavi">hazırlanıyor</span>' : d.durum === 'hata' ? '<span class="rozet kirmizi">olmadı</span>' : d.tekrar ? '<span class="rozet sari">' + d.tekrar + ' tekrar</span>' : '') + '</div>' + cubuk(d.ilerleme) + '</div>');
        k.onclick = function () { location.hash = '#ogren/' + d.id; }; icerik.appendChild(k);
      });
      if (!j.dersler.length) icerik.appendChild(el('<div class="bos">' + ikon('okul') + '<p>Konuyu yazıp «Başla» deyin. Hoca yol haritasını çıkarır; cevaplarınızı tahminle değil hesapla notlar.</p></div>'));
      if (j.dersler.some(function (d) { return d.durum === 'hazirlaniyor'; })) OGR_Z = setTimeout(function () { if (sn_ === SAYFA_NO && !($('#ogK') && $('#ogK').value)) ogrenCiz(); }, 4000);
    }).catch(hataGoster);
  }
  function dersCiz(did) {
    ustBaslik('Ders', function () { location.hash = '#ogren'; }); clearTimeout(OGR_Z);
    var sn_ = SAYFA_NO;
    api('GET', '/api/ogren?ders=' + did).then(function (j) {
      if (sn_ !== SAYFA_NO || ogrKapali(j)) return;
      icerik.innerHTML = ''; var d = j.ders; ustBaslik(d.ad, function () { location.hash = '#ogren'; });
      if (d.durum === 'hazirlaniyor') { icerik.appendChild(el('<div class="kart ic"><p style="margin:0"><span class="rozet mavi">⏳ Hoca yol haritasını çıkarıyor…</span></p><p class="soluk kucuk">Bir iki dakika sürebilir. Sayfadan çıkabilirsiniz.</p></div>')); OGR_Z = setTimeout(function () { if (sn_ === SAYFA_NO) dersCiz(did); }, 3000); return; }
      if (d.durum === 'hata') { var hk = el('<div class="kart ic"><p><b>Hazırlanamadı.</b> ' + h(d.hata) + '</p><div class="dugmeler"><button class="dugme ana-d">Yeniden dene</button></div></div>'); hk.querySelector('button').onclick = function () { this.disabled = true; api('POST', '/api/ogren', { islem: 'yeniden', ders: did }).then(function () { dersCiz(did); }).catch(hataGoster); }; icerik.appendChild(hk); }
      j.kavramlar.forEach(function (k, i) {
        var s = el('<div class="kart ic ogr-kav tikla' + (k.id === j.siradaki ? ' simdi' : '') + '"><span class="ogr-no' + (k.ustalik >= 100 ? ' tamam' : '') + '">' + (k.ustalik >= 100 ? '✓' : i + 1) + '</span><span class="ad" style="min-width:0;flex:1"><b>' + h(k.ad) + '</b>' + (k.tekrar ? ' <span class="rozet sari">tekrar</span>' : k.kalici ? ' <span class="rozet yesil">kalıcı</span>' : k.id === j.siradaki ? ' <span class="rozet mavi">sıradaki</span>' : '') + '<div class="soluk kucuk">' + h(k.ozet) + '</div>' + (k.once.length ? '<div class="soluk kucuk">Önce: ' + h(k.once.join(', ')) + '</div>' : '') + (k.ustalik ? cubuk(k.ustalik) : '') + '</span></div>');
        s.onclick = function () { location.hash = '#ogren/kavram/' + k.id; }; icerik.appendChild(s);
      });
      var sl = el('<div class="dugmeler" style="margin-top:14px"><button class="dugme tehlike">Dersi sil</button></div>'); ikiDokun(sl.querySelector('button'), function () { api('POST', '/api/ogren', { islem: 'sil', ders: did }).then(function () { location.hash = '#ogren'; }).catch(hataGoster); }); icerik.appendChild(sl);
    }).catch(hataGoster);
  }
  function grafikKutu(kid, g) {
    var k = el('<div class="kart ic tel-kart"><h2 style="font-size:16px;margin:0 0 4px">Elle deneyin</h2>' + (g.aciklama ? '<p class="soluk kucuk">' + h(g.aciklama) + '</p>' : '') + '<div class="ogr-graf"></div><p class="kucuk ogr-form"></p><div class="ogr-kay"></div></div>'), d = {}, z = null, no = 0, sab = null;
    function cizG(p) {
      var v = p.map(function (q) { return q[1]; }).filter(function (q) { return q !== null; }).sort(function (a, b) { return a - b; }), n = v.length, a = v[Math.floor(n * .02)], b = v[Math.ceil(n * .98) - 1]; if (a === b) { a -= 1; b += 1; } var pay = (b - a) * .12; a -= pay; b += pay;
      if (sab && b - a < (sab[1] - sab[0]) * 2.6 && b - a > (sab[1] - sab[0]) * .3 && a > sab[0] - (sab[1] - sab[0]) * 1.5 && b < sab[1] + (sab[1] - sab[0]) * 1.5) { a = sab[0]; b = sab[1]; } else sab = [a, b];      /* eksen yerinde dursun ki değişim gözle görülsün */
      var X = function (x) { return (x - g.bas) / (g.bit - g.bas) * 340 + 30; }, Y = function (y) { return 190 - (y - a) / (b - a) * 180; }, yol = '', acik = false;
      p.forEach(function (q) { if (q[1] === null || q[1] < a - (b - a) || q[1] > b + (b - a)) { acik = false; return; } yol += (acik ? 'L' : 'M') + X(q[0]).toFixed(1) + ' ' + Y(q[1]).toFixed(1); acik = true; });
      var iz = '', adim = function (u) { var t = Math.pow(10, Math.floor(Math.log10(u / 5))), m = u / 5 / t; return (m > 5 ? 10 : m > 2 ? 5 : m > 1 ? 2 : 1) * t; }, sx = adim(g.bit - g.bas), sy = adim(b - a), yz = function (t) { return String(Math.round(t * 1e6) / 1e6).replace('.', ','); };
      for (var t = Math.ceil(g.bas / sx) * sx; t <= g.bit + 1e-9; t += sx) iz += '<line x1="' + X(t) + '" x2="' + X(t) + '" y1="10" y2="190" class="iz"/><text x="' + X(t) + '" y="204" text-anchor="middle">' + yz(t) + '</text>';
      for (t = Math.ceil(a / sy) * sy; t <= b; t += sy) iz += '<line x1="30" x2="370" y1="' + Y(t) + '" y2="' + Y(t) + '" class="iz"/><text x="26" y="' + (Y(t) + 3) + '" text-anchor="end">' + yz(t) + '</text>';
      k.querySelector('.ogr-graf').innerHTML = '<svg viewBox="-6 0 382 212" role="img" aria-label="Grafik">' + iz + (a < 0 && b > 0 ? '<line x1="30" x2="370" y1="' + Y(0) + '" y2="' + Y(0) + '" class="ek"/>' : '') + (g.bas < 0 && g.bit > 0 ? '<line x1="' + X(0) + '" x2="' + X(0) + '" y1="10" y2="190" class="ek"/>' : '') + '<path d="' + yol + '" class="eg"/></svg>';
    }
    function iste() { var n = ++no; api('POST', '/api/ogren', { islem: 'ciz', kavram: kid, deger: d }).then(function (j) { if (n === no) cizG(j.nokta); }).catch(function (e) { k.querySelector('.ogr-form').textContent = e.message; }); }
    k.querySelector('.ogr-form').textContent = 'y = ' + g.ifade.replace(/\*\*/g, '^').replace(/\*/g, '·');
    Object.keys(g.kaydirak || {}).forEach(function (a) {
      var v = g.kaydirak[a]; d[a] = v[2]; var s = el('<label class="ogr-kayd"><b>' + h(a) + '</b><input type="range" min="' + v[0] + '" max="' + v[1] + '" step="' + (v[1] - v[0]) / 100 + '" value="' + v[2] + '" aria-label="' + h(a) + ' değeri"><span>' + String(v[2]).replace('.', ',') + '</span></label>');
      s.querySelector('input').oninput = function () { d[a] = +this.value; s.querySelector('span').textContent = (+(+this.value).toFixed(2)).toString().replace('.', ','); clearTimeout(z); z = setTimeout(iste, 120); }; k.querySelector('.ogr-kay').appendChild(s);
    });
    iste(); return k;
  }
  function kavramCiz(kid) {
    ustBaslik('Kavram', function () { history.back(); }); clearTimeout(OGR_Z);
    var sn_ = SAYFA_NO;
    api('GET', '/api/ogren?kavram=' + kid).then(function (j) {
      if (sn_ !== SAYFA_NO || ogrKapali(j)) return;
      var k = j.kavram; ustBaslik(k.ad, function () { location.hash = '#ogren/' + j.ders.id; }); icerik.innerHTML = '';
      if (!k.anlatim) {
        var b = el('<div class="kart ic">' + (k.hata ? '<p><b>Hazırlanamadı.</b> ' + h(k.hata) + '</p><div class="dugmeler"><button class="dugme ana-d">Yeniden dene</button></div>' : '<p style="margin:0"><span class="rozet mavi">⏳ Hoca dersi ve soruları hazırlıyor…</span></p><p class="soluk kucuk">Her sorunun cevabı önce hesapla denetlenir. Bir iki dakika sürebilir.</p>') + '</div>');
        if (k.hata) b.querySelector('button').onclick = function () { this.disabled = true; api('POST', '/api/ogren', { islem: 'yeniden', kavram: kid }).then(function () { kavramCiz(kid); }).catch(hataGoster); };
        icerik.appendChild(b); if (!k.hata) OGR_Z = setTimeout(function () { if (sn_ === SAYFA_NO) kavramCiz(kid); }, 3000); return;
      }
      var tekrar = k.vade && j.cevaplar.n > 0;
      var an = el('<details class="kart ic tel-kart ogr-an"' + (tekrar ? '' : ' open') + '><summary>Ders</summary><div class="ekip-metin ekip-md">' + mdYaz(k.anlatim) + '</div></details>'); icerik.appendChild(an);
      if (k.grafik) icerik.appendChild(grafikKutu(kid, k.grafik));
      var sK = el('<div></div>'); icerik.appendChild(sK); soruKutu(sK, j.soru, k);
      var hc = el('<div class="kart ic tel-kart"><h2 style="font-size:16px;margin:0 0 6px">Hocaya sorun</h2><div class="ogr-sohbet"></div><div class="ogr-alt"><textarea class="girdi" rows="2" placeholder="Anlamadığınızı yazın. Cevabı, siz denedikten sonra anlatır."></textarea><button class="dugme ana-d">Sor</button></div></div>');
      var sh = hc.querySelector('.ogr-sohbet'), ta = hc.querySelector('textarea'), sb = hc.querySelector('button');
      function soz(r, m) { var x = el('<div class="ogr-soz ' + r + '"></div>'); if (r === 'hoca') x.innerHTML = '<div class="ekip-md">' + mdYaz(m) + '</div>'; else x.textContent = m; sh.appendChild(x); return x; }
      j.sohbet.forEach(function (x) { soz(x.rol, x.metin); });
      sb.onclick = function () { var m = ta.value.trim(); if (!m) return; ta.value = ''; soz('ogrenci', m); var b_ = soz('hoca', 'Düşünüyor…'); sb.disabled = true; api('POST', '/api/ogren', { islem: 'hoca', kavram: kid, metin: m, soru: OGR_S }).then(function (r) { b_.remove(); soz('hoca', r.cevap); }).catch(function (e) { b_.remove(); ta.value = m; hataGoster(e); }).then(function () { sb.disabled = false; }); };
      icerik.appendChild(hc);
      var ky = el('<details class="kart ic tel-kart"><summary style="font-weight:600;cursor:pointer">Kaynaklar (açık üniversite dersleri)</summary><div></div></details>'); k.kaynak.forEach(function (x) { ky.lastElementChild.appendChild(el('<div class="anahtar"><a href="' + h(x.adres) + '" target="_blank" rel="noopener noreferrer" style="overflow-wrap:anywhere">' + h(x.ad) + '</a><span class="rozet">' + (x.dil === 'tr' ? 'Türkçe' : 'İngilizce') + '</span></div>')); }); icerik.appendChild(ky);
    }).catch(hataGoster);
  }
  function karisikCiz() {
    ustBaslik('Karışık tekrar', function () { location.hash = '#ogren'; }); clearTimeout(OGR_Z);
    var sn_ = SAYFA_NO;
    api('GET', '/api/ogren?karisik=1').then(function (j) {
      if (sn_ !== SAYFA_NO || ogrKapali(j)) return;
      var l = j.sorular, i = 0; icerik.innerHTML = '';
      if (!l.length) { icerik.appendChild(el('<div class="bos">' + ikon('okul') + '<p>Bugün tekrar edilecek bir şey yok.</p></div>')); return; }
      var bas = el('<p class="soluk kucuk" style="margin:0 4px 8px"></p>'), yer = el('<div></div>'); icerik.appendChild(bas); icerik.appendChild(yer);
      (function goster() {
        if (i >= l.length) { bas.textContent = ''; yer.innerHTML = '<div class="kart ic"><p><b>Bugünkü tekrar bitti.</b></p><p class="soluk kucuk">' + l.length + ' konuyu yokladınız.</p></div>'; return; }
        var x = l[i++]; bas.textContent = i + ' / ' + l.length; soruKutu(yer, x.soru, { id: x.kavram, ustalik: x.ustalik, durum: 'hazir' }, function () { goster(); }, x.ders + ' · ' + x.ad);
      })();
    }).catch(hataGoster);
  }
  function soruKutu(yer, s, k, ileri, etiket) {
    yer.innerHTML = '';
    if (!s) { var b0 = el('<div class="kart ic tel-kart"><p style="margin:0">' + (k.durum === 'hazirlaniyor' ? '⏳ Sorular hazırlanıyor…' : k.hata ? h(k.hata) : 'Henüz soru yok.') + '</p></div>'); if (k.durum !== 'hazirlaniyor') { var yb = el('<div class="dugmeler"><button class="dugme">Soru hazırla</button></div>'); yb.firstChild.onclick = function () { this.disabled = true; api('POST', '/api/ogren', { islem: 'yeniden', kavram: k.id }).then(function () { kavramCiz(k.id); }).catch(hataGoster); }; b0.appendChild(yb); } yer.appendChild(b0); if (k.durum === 'hazirlaniyor') { var sn_ = SAYFA_NO; OGR_Z = setTimeout(function () { if (sn_ === SAYFA_NO) kavramCiz(k.id); }, 4000); } return; }
    OGR_S = s.id;
    var ip = 0, q = el('<div class="kart ic tel-kart ogr-soru"><div class="baslik-satir"><h2 style="font-size:16px">Soru</h2><span style="flex:1"></span><span class="soluk kucuk">%' + k.ustalik + '</span></div>' + cubuk(k.ustalik) + '<div class="ekip-md">' + mdYaz(s.metin) + '</div><div class="ogr-cev"></div><div class="ogr-ip"></div><div class="ogr-son"></div></div>'), cv = q.querySelector('.ogr-cev'), so = q.querySelector('.ogr-son');
    function gonder(c, b) {
      if (b) b.disabled = true;
      api('POST', '/api/ogren', { islem: 'cevap', soru: s.id, cevap: c, ipucu: ip }).then(function (r) {
        k.ustalik = r.ustalik; so.innerHTML = '';
        so.appendChild(el('<p><span class="rozet ' + (r.dogru ? 'yesil">✔ Doğru' : 'kirmizi">Olmadı') + '</span> ' + h(r.yanilgi || r.neden) + (r.birim_yok && r.dogru ? ' Birimi de yazın: ' + h(s.birim) + '.' : '') + (r.kesin ? '' : ' <span class="soluk kucuk">(kavram sorusu)</span>') + '</p>'));
        if (r.dogru) { if (r.cozum) so.appendChild(el('<details class="tel-not" style="margin:0 0 8px"><summary>Çözüm</summary><div class="ekip-md">' + mdYaz(r.cozum) + '</div></details>')); cv.querySelectorAll('button,input').forEach(function (x) { x.disabled = true; }); sonraki(r.ustalik >= 100 ? 'Bu kavram öğrenildi. Bir soru daha' : 'Sıradaki soru'); if (r.ustalik >= 100) so.insertBefore(el('<p class="kucuk">Bir sonraki tekrar: ' + zamanYaz(r.vade) + '</p>'), so.lastChild); }
        else {
          if (b) b.disabled = false;
          if (r.teshis || ileri) { var tb = el('<div class="dugmeler"></div>');
            if (r.teshis) { var nb = el('<button class="dugme">Nerede yanıldım?</button>'); nb.onclick = function () { nb.disabled = true; nb.textContent = 'Bakıyor…'; api('POST', '/api/ogren', { islem: 'teshis', soru: s.id }).then(function (t) { nb.remove(); so.insertBefore(el('<div class="ekip-md kucuk ogr-tes">' + mdYaz(t.neden) + '</div>'), tb); }).catch(function (e) { nb.disabled = false; nb.textContent = 'Nerede yanıldım?'; hataGoster(e); }); }; tb.appendChild(nb); }
            if (ileri) { var gb = el('<button class="dugme">Geç</button>'); gb.onclick = ileri; tb.appendChild(gb); }
            so.appendChild(tb); }
        }
      }).catch(function (e) { if (b) b.disabled = false; so.innerHTML = ''; so.appendChild(el('<p class="kucuk" style="color:var(--tehlike)">' + h(e.message) + '</p>')); });
    }
    function sonraki(ad) { var d = el('<div class="dugmeler"><button class="dugme ana-d">' + (ileri ? 'Sıradaki' : ad) + '</button></div>'); if (etiket) so.appendChild(el('<p class="soluk kucuk">' + h(etiket) + '</p>')); d.firstChild.onclick = ileri || function () { api('GET', '/api/ogren?kavram=' + k.id).then(function (j) { soruKutu(yer, j.soru, j.kavram); }).catch(hataGoster); }; so.appendChild(d); }
    if (s.tur === 'secim') s.secenekler.forEach(function (m, i) { var b = el('<button class="dugme ogr-sec">' + h(m) + '</button>'); b.onclick = function () { cv.querySelectorAll('button').forEach(function (x) { x.classList.remove('ana-d'); }); b.classList.add('ana-d'); gonder(String(i), null); }; cv.appendChild(b); });
    else { var g = el('<div class="ogr-alt"><input class="girdi" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" placeholder="' + (s.tur === 'sayi' ? 'Örnek: 12,5' + (s.birim ? ' ' + h(s.birim) : '') : 'Örnek: 3x² + 2x') + '"><button class="dugme ana-d">Cevapla</button></div>'); g.lastChild.onclick = function () { if (g.firstChild.value.trim()) gonder(g.firstChild.value, g.lastChild); }; g.firstChild.onkeydown = function (e) { if (e.key === 'Enter') g.lastChild.click(); }; cv.appendChild(g); }
    var dg = el('<div class="dugmeler"></div>'), ib = el('<button class="dugme">İpucu</button>'), cb = el('<button class="dugme">Çözümü göster</button>');
    ib.onclick = function () { api('POST', '/api/ogren', { islem: 'ipucu', soru: s.id, sira: ip }).then(function (r) { ip++; q.querySelector('.ogr-ip').appendChild(el('<p class="kucuk">💡 ' + h(r.ipucu) + '</p>')); if (ip >= s.ipucu_sayisi) ib.hidden = true; }).catch(hataGoster); };
    ikiDokun(cb, function () { api('POST', '/api/ogren', { islem: 'cozum', soru: s.id }).then(function (r) { dg.remove(); so.innerHTML = ''; so.appendChild(el('<div><p><b>Cevap: ' + h(r.cevap) + '</b></p><div class="ekip-md">' + mdYaz(r.cozum || '') + '</div></div>')); sonraki('Sıradaki soru'); }).catch(hataGoster); });
    if (s.ipucu_sayisi) dg.appendChild(ib); dg.appendChild(cb); q.insertBefore(dg, so); yer.appendChild(q);
  }
  // ------------------------------------------------------------ 2.4 SICAKLIK KAYDI
  function olcY(v, b) { return v === null || v === undefined ? '–' : (Math.round(v * 10) / 10).toFixed(1).replace('.', ',') + ' ' + h(b); }
  var OLC_R = { iyi: ['yesil', 'normal'], alarm: ['kirmizi', 'sınır dışı'], sustu: ['sari', 'ölçüm gelmiyor'], bekliyor: ['', 'bağlanmadı'] };
  function olcRozet(o) { var r = OLC_R[o.durum] || OLC_R.bekliyor; return '<span class="rozet ' + r[0] + '">' + r[1] + '</span>'; }
  function olcForm(o, tamam) {
    var f = el('<div class="kart ic tel-kart"><div class="alan"><label>Ad</label><input class="girdi" maxlength="40" placeholder="Soğuk oda" value="' + h(o ? o.ad : '') + '"></div><div class="ogr-alt"><div class="alan" style="flex:1"><label>En az</label><input class="girdi" inputmode="text" placeholder="0" value="' + (o && o.alt !== null ? String(o.alt).replace('.', ',') : '') + '"></div><div class="alan" style="flex:1"><label>En çok</label><input class="girdi" inputmode="text" placeholder="6" value="' + (o && o.ust !== null ? String(o.ust).replace('.', ',') : '') + '"></div></div><div class="dugmeler"><button class="dugme ana-d">' + (o ? 'Kaydet' : 'Ekle') + '</button></div></div>');
    var g = f.querySelectorAll('input'), b = f.querySelector('button');
    b.onclick = function () { b.disabled = true; api('POST', '/api/olcer', { islem: o ? 'duzelt' : 'ekle', id: o ? o.id : null, ad: g[0].value, alt: g[1].value.trim(), ust: g[2].value.trim() }).then(tamam).catch(function (e) { b.disabled = false; hataGoster(e); }); };
    return f;
  }
  function olcerCiz() {
    ustBaslik('Sıcaklık kaydı', function () { location.hash = '#araclar'; }); clearTimeout(OGR_Z);
    var sn_ = SAYFA_NO;
    api('GET', '/api/olcer').then(function (j) {
      if (sn_ !== SAYFA_NO) return;
      icerik.innerHTML = '';
      if (j.acik === false) { icerik.appendChild(el('<div class="bos"><p>Kapalı. Ayarlar → Egemen özellikleri\'nden açılır.</p></div>')); return; }
      j.olcerler.forEach(function (o) { var k = el('<div class="kart ic tel-kart tikla"><div class="baslik-satir"><span class="ad" style="min-width:0"><b>' + h(o.ad) + '</b><div class="soluk kucuk">' + (o.son_zaman ? zamanYaz(o.son_zaman) : 'Henüz ölçüm gelmedi') + '</div></span><span style="flex:1"></span>' + olcRozet(o) + '<b style="font-size:20px;white-space:nowrap">' + olcY(o.son, o.birim) + '</b></div></div>'); k.onclick = function () { location.hash = '#olcer/' + o.id; }; icerik.appendChild(k); });
      if (!j.olcerler.length) icerik.appendChild(el('<div class="bos"><p>Yeni ölçer ekleyin; karta yüklenecek hazır programı verir. Gereken: ESP32 kart, DS18B20 ölçüm ucu, 4,7 kΩ direnç.</p></div>'));
      icerik.appendChild(el('<h2 style="font-size:16px;margin:18px 4px 8px">Yeni ölçer</h2>'));
      icerik.appendChild(olcForm(null, function (r) {
        icerik.innerHTML = ''; var k = el('<div class="kart ic tel-kart"><h2 style="font-size:16px;margin:0 0 6px">Karta yüklenecek program</h2><p class="kucuk">Wi-Fi adınızı ve parolasını yazıp Arduino programıyla karta yükleyin. <b>Bu program bir daha gösterilmez</b>; kopyalayın.</p><textarea class="girdi" rows="12" readonly spellcheck="false" style="font-family:monospace;font-size:12px"></textarea><div class="dugmeler"><button class="dugme ana-d">Kopyala</button><button class="dugme">Bitti</button></div></div>');
        var t = k.querySelector('textarea'), b = k.querySelectorAll('button'); t.value = r.program; b[0].onclick = function () { t.select(); (navigator.clipboard ? navigator.clipboard.writeText(t.value) : Promise.reject()).catch(function () { document.execCommand('copy'); }).then(function () { b[0].textContent = 'Kopyalandı'; }); }; b[1].onclick = function () { location.hash = '#olcer/' + r.id; }; icerik.appendChild(k);
      }));
      OGR_Z = setTimeout(function () { if (sn_ === SAYFA_NO && j.olcerler.length && !icerik.querySelector('input:focus') && !icerik.querySelector('textarea')) olcerCiz(); }, 60000);
    }).catch(hataGoster);
  }
  function olcerAyrinti(id, saat) {
    ustBaslik('Ölçer', function () { location.hash = '#olcer'; }); clearTimeout(OGR_Z);
    var sn_ = SAYFA_NO; saat = saat || 24;
    api('GET', '/api/olcer?id=' + id + '&saat=' + saat).then(function (j) {
      if (sn_ !== SAYFA_NO || !j.olcer) return;
      var o = j.olcer, z = j.ozet; ustBaslik(o.ad, function () { location.hash = '#olcer'; }); icerik.innerHTML = '';
      var k = el('<div class="kart ic tel-kart"><div class="baslik-satir"><b style="font-size:26px">' + olcY(o.son, o.birim) + '</b><span style="flex:1"></span>' + olcRozet(o) + '</div><p class="soluk kucuk">' + (o.son_zaman ? zamanYaz(o.son_zaman) : 'Henüz ölçüm gelmedi') + '</p><div class="ogr-graf"></div><div class="dugmeler olc-sr"></div>' + (z ? '<p class="kucuk">En az <b>' + olcY(z.en_az, o.birim) + '</b> · en çok <b>' + olcY(z.en_cok, o.birim) + '</b> · ortalama <b>' + olcY(z.ortalama, o.birim) + '</b>' + (z.disarida ? '<br>' + z.disarida + ' ölçüm sınırın dışında' : '') + '</p>' : '<p class="soluk kucuk">Bu aralıkta ölçüm yok.</p>') + '</div>');
      [[24, 'Bugün'], [168, 'Hafta'], [720, 'Ay']].forEach(function (x) { var b = el('<button class="dugme kucuk' + (x[0] === saat ? ' ana-d' : '') + '">' + x[1] + '</button>'); b.onclick = function () { olcerAyrinti(id, x[0]); }; k.querySelector('.olc-sr').appendChild(b); });
      if (z) {
        var u = [z.en_az, z.en_cok].concat(o.alt !== null ? [o.alt] : [], o.ust !== null ? [o.ust] : []), a = Math.min.apply(null, u), b_ = Math.max.apply(null, u), py = (b_ - a) * .12 || 1; a -= py; b_ += py;
        var X = function (t) { return 370 + t / saat * 340; }, Y = function (v) { return 190 - (v - a) / (b_ - a) * 180; }, yol = '', on = null, bos = saat / 300 * 6;
        j.nokta.forEach(function (n) { yol += (on !== null && n[0] - on < bos ? 'L' : 'M') + X(n[0]).toFixed(1) + ' ' + Y(n[1]).toFixed(1); on = n[0]; });
        var iz = ''; [0, .25, .5, .75, 1].forEach(function (q) { var v = a + (b_ - a) * q; iz += '<line x1="30" x2="370" y1="' + Y(v) + '" y2="' + Y(v) + '" class="iz"/><text x="26" y="' + (Y(v) + 3) + '" text-anchor="end">' + v.toFixed(b_ - a < 5 ? 1 : 0).replace('.', ',') + '</text>'; });
        [o.alt, o.ust].forEach(function (v) { if (v !== null) iz += '<line x1="30" x2="370" y1="' + Y(v) + '" y2="' + Y(v) + '" stroke="var(--tehlike)" stroke-dasharray="4 4"/>'; });
        [-1, -.5, 0].forEach(function (q) { iz += '<text x="' + X(q * saat) + '" y="204" text-anchor="' + (q === -1 ? 'start' : q ? 'middle' : 'end') + '">' + (q ? (saat === 24 ? Math.round(-q * 24) + ' saat önce' : Math.round(-q * saat / 24) + ' gün önce') : 'şimdi') + '</text>'; });
        k.querySelector('.ogr-graf').innerHTML = '<svg viewBox="-6 0 382 212" role="img" aria-label="Sıcaklık grafiği">' + iz + '<path d="' + yol + '" class="eg"/></svg>';
      }
      icerik.appendChild(k);
      var d = el('<details class="kart ic tel-kart"><summary style="font-weight:600;cursor:pointer">Ayarlar</summary></details>'); d.appendChild(olcForm(o, function () { olcerAyrinti(id, saat); })); d.lastChild.className = ''; icerik.appendChild(d);
      var s = el('<div class="dugmeler"><a class="dugme" href="/api/olcer?csv=' + id + '">Dökümü indir</a><button class="dugme tehlike">Ölçeri sil</button></div>'); ikiDokun(s.querySelector('button'), function () { api('POST', '/api/olcer', { islem: 'sil', id: id }).then(function () { location.hash = '#olcer'; }).catch(hataGoster); }); icerik.appendChild(s);
      OGR_Z = setTimeout(function () { if (sn_ === SAYFA_NO && !d.open) olcerAyrinti(id, saat); }, 60000);
    }).catch(hataGoster);
  }
  // ------------------------------------------------------------ 2.3 TELEFONU YEDEKLE
  var TEL_Z = null;
  var TEL_AD = { iphone: 'iPhone', android: 'Android' };
  function sureYaz(sn) { var d = Math.max(1, Math.round(sn / 60)); return d < 60 ? d + ' dakika' : Math.floor(d / 60) + ' saat ' + (d % 60 ? d % 60 + ' dk' : ''); }
  function telSifre(baslik, yeni) {
    return pencere('<h3>' + h(baslik) + '</h3>' + (yeni ? '<p class="kucuk">Yedeği açacak bir şifre koyun ve <b>bir kâğıda yazın</b>. Unutulursa yedek bir daha açılamaz. Depo bu şifreyi saklamaz.</p><p class="soluk kucuk">Bu telefonda daha önce yedek şifresi konduysa onu yazın.</p>' : '<p class="soluk kucuk">Yedeği alırken koyduğunuz şifre.</p>') +
      '<div class="alan"><label>Yedek şifresi</label><input class="girdi" type="text" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" id="tsA"></div>' + (yeni ? '<div class="alan"><label>Bir daha yazın</label><input class="girdi" type="text" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" id="tsB"></div>' : '') +
      '<p class="kucuk" id="tsH" style="color:var(--tehlike)" hidden></p><div class="dugmeler"><button class="dugme" data-v>Vazgeç</button><button class="dugme ana-d" data-t>' + (yeni ? 'Yedeği başlat' : 'Aç') + '</button></div>', function (p, kapat) {
      p.querySelector('[data-v]').onclick = function () { kapat(null); };
      p.querySelector('[data-t]').onclick = function () {
        var a = p.querySelector('#tsA').value, b = yeni ? p.querySelector('#tsB').value : a, u = p.querySelector('#tsH');
        var m = a.length < 4 ? 'En az 4 karakter olmalı.' : a !== b ? 'İki yazdığınız aynı değil.' : '';
        if (m) { u.textContent = m; u.hidden = false; return; } kapat(a);
      };
    });
  }
  function telefonCiz() {
    ustBaslik('Telefonu yedekle', function () { location.hash = '#araclar'; }); clearTimeout(TEL_Z);
    var sn_ = SAYFA_NO, imza = '', uArk = 0;
    icerik.innerHTML = '';
    var isK = el('<div></div>'), cK = el('<div></div>'), yK = el('<div></div>'), nK = el('<div></div>');
    [isK, cK, yK, nK].forEach(function (x) { icerik.appendChild(x); });
    cK.appendChild(el('<div class="kart ic tel-kart"><p class="soluk" style="margin:0">Takılı telefonlara bakılıyor…</p></div>'));
    nK.appendChild(el('<details class="kart ic tel-not"><summary>iPhone nasıl yedeklenir?</summary><ol><li>iPhone\'u Sunucu\'ya kabloyla takın, kilidini açın.</li><li>Telefonda «Bu bilgisayara güven» sorusuna <b>Güven</b> deyip telefon şifrenizi girin.</li><li>Burada «iPhone\'u yedekle»ye basın, bir yedek şifresi koyun.</li><li>Bitene kadar kablo takılı kalsın. İlk yedek telefonun doluluğuna göre 1-4 saat sürer; sonrakiler kısadır.</li></ol><p class="soluk kucuk">Gelen: kişiler, mesajlar, WhatsApp konuşmaları, fotoğraflar, notlar, arama kayıtları, uygulama verileri, kayıtlı parolalar, sağlık. Gelmeyen: yalnız iCloud\'da duran fotoğraflar ve uygulamaların kendisi (App Store\'dan iner). Banka uygulamaları yeniden giriş ister.</p></details>'));
    nK.appendChild(el('<details class="kart ic tel-not"><summary>Android nasıl yedeklenir?</summary><ol><li>Telefonda WhatsApp → Ayarlar → Sohbetler → Sohbet yedeği → <b>Yedekle</b>.</li><li>Ayarlar → Telefon hakkında → <b>Yapı numarası</b>\'na 7 kez dokunun.</li><li>Ayarlar → Geliştirici seçenekleri → <b>USB hata ayıklama</b>\'yı açın, kabloyu takın.</li><li>Telefonda çıkan soruya <b>İzin ver</b> deyin, sonra burada düğmeye basın.</li></ol><p class="soluk kucuk">Gelen: fotoğraflar, bütün dosyalar, kişiler, SMS, aramalar, WhatsApp\'ın yedeği, uygulama kurulum dosyaları. Öteki uygulamaların iç verisini Android vermez. İş bitince USB hata ayıklamayı kapatın.</p></details>'));
    nK.appendChild(el('<details class="kart ic tel-not"><summary>Yedek yeni iPhone\'a nasıl yüklenir?</summary><ol><li>Yedeğin altındaki <b>iTunes\'a göster</b> düğmesine basın.</li><li>Yeni iPhone\'u Sunucu\'ya takın. İlk açılıştaysanız «Uygulamalar ve Veriler» ekranında <b>Mac veya PC\'den</b> seçin.</li><li>Sunucu\'da iTunes\'u açın → <b>Bu yedekten geri yükle</b> → bu telefonu seçin → yedek şifresini yazın.</li></ol><p class="soluk kucuk">Yeni telefonun iOS sürümü eskisinden geri olmamalı. İki telefon elinizdeyse en kolayı Apple\'ın «Hızlı Başlangıç»ıdır; bu yedek o zaman güvencenizdir.</p></details>'));

    function isCiz(i) {
      isK.innerHTML = '';
      if (!i) return;
      if (i.baskasi) { if (i.suruyor) isK.appendChild(el('<div class="kart ic tel-kart"><p style="margin:0">Şu an başka bir kullanıcının telefonu yedekleniyor.</p></div>')); return; }
      if (!i.suruyor) return;
      var y = Math.round(i.yuzde || 0), gec = Date.now() / 1000 - i.basla;
      var k = el('<div class="kart ic tel-kart"><div class="baslik-satir"><h2 style="font-size:17px">' + h(i.ad || TEL_AD[i.tur]) + ' yedekleniyor</h2><span style="flex:1"></span><b>%' + y + '</b></div><div class="disk-cubuk"><i style="width:' + y + '%"></i></div><p class="kucuk" style="margin:8px 0">' + h(i.asama || '') + '</p><p class="soluk kucuk" style="margin:0">' + sureYaz(gec) + ' geçti' + (y >= 3 && y < 99 ? ' · yaklaşık ' + sureYaz(gec * (100 - y) / y) + ' kaldı' : '') + ' · Bu sayfayı kapatabilirsiniz, bitince haber gelir.</p><div class="dugmeler"><button class="dugme">Durdur</button></div></div>');
      ikiDokun(k.querySelector('button'), function () { api('POST', '/api/telefon', { islem: 'durdur' }).then(tazele).catch(hataGoster); });
      isK.appendChild(k);
    }
    function cihazCiz(j) {
      cK.innerHTML = '';
      if (j.is && j.is.suruyor) return;
      var ku = j.kurulu, l = j.cihazlar || [];
      if (!ku.iphone || !ku.surucu) cK.appendChild(el('<div class="kart ic tel-kart"><p style="margin:0"><b>iPhone parçası ' + (ku.iphone ? 'çalışmıyor' : 'kurulu değil') + '.</b> ' + (ku.iphone ? 'Sunucu\'da iTunes\'u bir kez açın ya da bilgisayarı yeniden başlatın.' : 'Sunucu\'da EGEMEN-KUR.cmd dosyasını çalıştırın.') + '</p></div>'));
      if (!l.length) { cK.appendChild(el('<div class="kart ic tel-bos">' + ikon('telefon', ' width="40" height="40"') + '<p><b>Takılı telefon yok</b></p><p class="soluk kucuk">Telefonu Sunucu\'ya kabloyla takın ve kilidini açın; burada kendiliğinden görünür.</p></div>')); return; }
      l.forEach(function (c) {
        var k = el('<div class="kart ic tel-kart"><div class="baslik-satir"><span class="k-ikon">' + ikon('telefon', ' width="26" height="26"') + '</span><span class="ad" style="min-width:0"><b>' + h(c.ad) + '</b><div class="soluk kucuk">' + h([c.model, c.surum ? (c.tur === 'iphone' ? 'iOS ' : 'Android ') + c.surum : '', c.yol].filter(Boolean).join(' · ')) + '</div></span></div>' + (c.not || !c.guven ? '<p class="kucuk">' + h(c.not || 'Başlatınca telefonda «Güven» sorusu çıkar; kabul edin.') + '</p>' : '') + '<div class="dugmeler"><button class="dugme ana-d tel-ana">' + (c.tur === 'iphone' ? 'iPhone\'u yedekle' : 'Android\'i yedekle') + '</button></div></div>');
        var b = k.querySelector('button');
        function basla(s) { b.disabled = true; api('POST', '/api/telefon', { islem: 'basla', tur: c.tur, kimlik: c.kimlik, sifre: s }).then(function () { imza = ''; tazele(); }).catch(function (e) { b.disabled = false; hataGoster(e); }); }
        if (c.tur === 'iphone') b.onclick = function () { telSifre('iPhone\'u yedekle', true).then(function (s) { if (s) basla(s); }); };
        else { b.disabled = !c.guven; ikiDokun(b, function () { basla(''); }); }
        cK.appendChild(k);
      });
    }
    function yedekCizT(j) {
      yK.innerHTML = '';
      if (j.yedekler.length) yK.appendChild(el('<h2 style="font-size:16px;margin:16px 0 8px">Alınan yedekler</h2>'));
      j.yedekler.forEach(function (y) {
        if (y.durum === 'suruyor') return;
        var sa = y.ozet.sayilar || {}, ro = { tamam: 'yesil">✔ ' + (y.tur === 'iphone' ? 'Açıldı, sayıldı' : 'Tamam'), bakin: 'sari">Bakın', yarim: 'sari">Yarım', hata: 'kirmizi">Olmadı' }[y.durum] || '">' + h(y.durum);
        var k = el('<div class="kart ic tel-kart"><div class="baslik-satir"><span class="ad" style="min-width:0"><b>' + h(y.ad || TEL_AD[y.tur]) + '</b><div class="soluk kucuk">' + h([y.model, zamanYaz(y.bit || y.basla), y.boyut ? boyutYaz(y.boyut) : ''].filter(Boolean).join(' · ')) + '</div></span><span style="flex:1"></span><span class="rozet ' + ro + '</span></div>' + (y.hata ? '<p class="kucuk">' + h(y.hata) + '</p>' : '') + '<div class="tel-say"></div></div>');
        var t = k.querySelector('.tel-say');
        Object.keys(sa).forEach(function (a) { t.appendChild(el('<div class="anahtar"><span>' + h(a.charAt(0).toLocaleUpperCase('tr') + a.slice(1)) + '</span><b>' + Number(sa[a]).toLocaleString('tr-TR') + '</b></div>')); });
        (y.ozet.uyari || []).forEach(function (u) { t.appendChild(el('<p class="kucuk">⚠ ' + h(u) + '.</p>')); });
        if (y.klasor) k.appendChild(el('<p class="soluk kucuk">Yeri: ' + h(y.klasor) + '</p>'));
        if (y.benim) {
          var d = el('<div class="dugmeler"></div>');
          if (y.tur === 'iphone' && y.durum !== 'hata') {
            var a = el('<button class="dugme">Aç ve say</button>'); a.onclick = function () { telSifre('Yedeği aç ve say').then(function (s) { if (!s) return; a.disabled = true; a.textContent = 'Açılıyor…'; api('POST', '/api/telefon', { islem: 'incele', id: y.id, sifre: s }).then(function () { bildir('Yedek açıldı, sayıldı.'); imza = ''; tazele(); }).catch(function (e) { a.disabled = false; a.textContent = 'Aç ve say'; hataGoster(e); }); }); }; d.appendChild(a);
            var g = el('<button class="dugme">iTunes\'a göster</button>'); g.onclick = function () { g.disabled = true; api('POST', '/api/telefon', { islem: 'apple', id: y.id }).then(function () { bildir('Hazır. Sunucu\'da iTunes\'u açınca yedek listede görünür.'); g.disabled = false; }).catch(function (e) { g.disabled = false; hataGoster(e); }); }; d.appendChild(g);
          }
          var s = el('<button class="dugme tehlike">Sil</button>'); ikiDokun(s, function () { s.disabled = true; api('POST', '/api/telefon', { islem: 'sil', id: y.id }).then(function () { imza = ''; tazele(); }).catch(function (e) { s.disabled = false; hataGoster(e); }); }); d.appendChild(s);
          k.appendChild(d);
        }
        yK.appendChild(k);
      });
    }
    function tazele() {
      clearTimeout(TEL_Z);
      api('GET', '/api/telefon?cihaz=1').then(function (j) {
        if (sn_ !== SAYFA_NO) return;
        if (!j.acik) { icerik.innerHTML = '<div class="bos"><p>Telefon yedeği kapalı. Ayarlar → Egemen özellikleri\'nden açılır.</p></div>'; return; }
        var ac = icerik.querySelector('[data-emin]');      /* onay sorusu açıkken ekran altından değişmesin */
        if (!isK.querySelector('[data-emin]') || !(j.is && j.is.suruyor)) isCiz(j.is);
        var im = JSON.stringify([j.cihazlar, j.kurulu, j.yedekler, !!(j.is && j.is.suruyor)]);
        if (im !== imza && !ac) { imza = im; cihazCiz(j); yedekCizT(j); }
        uArk = 0; TEL_Z = setTimeout(tazele, j.is && j.is.suruyor ? 2500 : 5000);
      }).catch(function (e) { if (sn_ !== SAYFA_NO) return; if (!uArk++) hataGoster(e); TEL_Z = setTimeout(tazele, 8000); });
    }
    tazele();
  }
  // ------------------------------------------------------------ 2.3 KİMİN SESİ
  function sesKaydet(sn, sayac) {      /* sn kadar dinler, webm verir */
    return navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: true } }).then(function (a) {
      return new Promise(function (coz, red) {
        var p = [], m; try { m = new MediaRecorder(a, { audioBitsPerSecond: 64000 }); } catch (e) { a.getTracks().forEach(function (t) { t.stop(); }); return red(e); }
        m.ondataavailable = function (e) { if (e.data.size) p.push(e.data); };
        var k = sn, z = setInterval(function () { k--; sayac(k); if (k <= 0) { clearInterval(z); m.stop(); } }, 1000);
        m.onstop = function () { clearInterval(z); a.getTracks().forEach(function (t) { t.stop(); }); coz(new Blob(p, { type: 'audio/webm' })); };
        m.start(1000); sayac(k);
      });
    });
  }
  function sesKimKarti() {
    var k = el('<div class="kart ic" data-g="ayar-kim"><h2 style="font-size:16px;margin:0 0 6px">Kimin sesi?</h2><p class="soluk kucuk">Herkes bir kez kendi sesini kaydeder, Egemen konuşanı adıyla tanır. Sesin kendisi saklanmaz, dışarı gitmez. Parola yerine geçmez.</p><div id="kmL"></div><p class="kucuk" id="kmD" hidden></p><div class="dugmeler" id="kmB"></div></div>');
    function yaz(t) { var d = k.querySelector('#kmD'); d.textContent = t || ''; d.hidden = !t; }
    function gonder(ek, blob) { return fetch('/api/kisi?' + ek, { method: 'POST', body: blob || '', headers: { 'X-Depo': '1' }, credentials: 'same-origin' }).then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { if (!r.ok || !j.ok) throw new Error(j.hata || 'Olmadı.'); return j; }); }); }
    function kayit(ad, id) {
      k.querySelectorAll('button').forEach(function (b) { b.disabled = true; });
      return sesKaydet(20, function (s) { yaz('🎤 ' + ad + ' konuşsun… ' + s + ' saniye. Gününüzü anlatın, bir yazı okuyun; normal sesinizle.'); }).then(function (b) { yaz('Bakılıyor…'); return gonder('islem=kaydet&ad=' + encodeURIComponent(ad) + (id ? '&id=' + id : ''), b); }).then(function (j) { ciz(j); yaz('✔ ' + ad + ' kaydedildi.'); }).catch(function (e) { yukle(); yaz(e.name === 'NotAllowedError' ? 'Mikrofon izni verilmedi.' : e.message); });
    }
    function ciz(j) {
      var l = k.querySelector('#kmL'), b = k.querySelector('#kmB'); l.innerHTML = ''; b.innerHTML = '';
      if (!j.kurulu) { var q = el('<button class="dugme ana-d">Kur (26 MB)</button>'); q.onclick = function () { q.disabled = true; q.textContent = 'İniyor…'; gonder('islem=kur').then(ciz).catch(function (e) { yaz(e.message); yukle(); }); }; b.appendChild(q); return; }
      j.kisiler.forEach(function (x) {
        var r = el('<div class="anahtar"><span style="min-width:0;overflow-wrap:anywhere"><b>' + h(x.ad) + '</b><br><span class="soluk kucuk">' + x.ornek + ' kayıt · ' + Math.round(x.sure) + ' sn</span></span><button class="ikon-d" aria-label="' + h(x.ad) + ' menüsü">' + ikon('uc') + '</button></div>');
        r.querySelector('button').onclick = function () { menu(this, [
          { ad: 'Bir kayıt daha ekle (daha iyi tanır)', f: function () { kayit(x.ad, x.id); } },
          { ad: 'Adını değiştir', f: function () { sor('Adı', x.ad).then(function (a) { if (a) gonder('islem=ad&id=' + x.id + '&ad=' + encodeURIComponent(a)).then(ciz).catch(hataGoster); }); } },
          { ad: 'Sil', f: function () { onayla('«' + x.ad + '» sesi silinsin mi?', true).then(function (e) { if (e) gonder('islem=sil&id=' + x.id).then(ciz).catch(hataGoster); }); } }]); };
        l.appendChild(r);
      });
      var y = el('<button class="dugme ana-d">Kişi ekle</button>'); y.onclick = function () { sor('Kimin sesi?', '', 'Örnek: Kardeşim, Babam, Annem').then(function (a) { if (a) kayit(a); }); }; b.appendChild(y);
      if (j.kisiler.length) { var d = el('<button class="dugme">Dene: kim konuşuyor?</button>'); d.onclick = function () { d.disabled = true; sesKaydet(5, function (s) { yaz('🎤 Konuşun… ' + s); }).then(function (x) { return gonder('islem=dene', x); }).then(function (x) { yaz(!x.kim ? 'Yeterince ses duyulmadı.' : x.kim.ad ? 'Konuşan: ' + x.kim.ad : 'Bu sesi tanımıyorum.'); }).catch(function (e) { yaz(e.message); }).then(function () { d.disabled = false; }); }; b.appendChild(d); }
    }
    function yukle() { api('GET', '/api/kisi').then(ciz).catch(function (e) { yaz(e.message); }); }
    yukle(); k.hidden = gizli('ayar-kim');
    return k;
  }
  // ------------------------------------------------------------ 2.3 DEPO'YU TELEFONDAN GÜNCELLE
  function guncelleKarti(pc) {      // pc: Asıl bilgisayardaki yapay zekâ (2.5.2); boşsa Depo
    var Q = pc ? '?ekip=1' : '', B = pc ? '?ekip=1&bak=1' : '?bak=1';
    var k = el('<div class="kart ic"><h2 style="font-size:16px;margin:0 0 6px">' + (pc ? 'Bilgisayardaki yapay zekâ' : 'Depo sürümü') + '</h2><div id="guI"><p class="soluk kucuk">Bakılıyor…</p></div></div>'), z = null;
    function ciz(j) {
      var a = k.querySelector('#guI'), s = j.son_is; a.innerHTML = ''; clearTimeout(z);
      if (pc && !j.var) { a.appendChild(el('<p class="soluk kucuk">Asıl bilgisayar bağlı değil.</p>')); return; }
      a.appendChild(el('<div class="anahtar"><span>Kurulu</span><b>' + h(j.surum) + '</b></div>'));
      if (j.suruyor) { a.appendChild(el('<p class="kucuk"><span class="rozet mavi">⏳ ' + h(j.asama) + '</span></p>')); a.appendChild(el('<p class="soluk kucuk">' + (pc ? 'Bilgisayarın başına geçmeniz gerekmez. Sayfayı kapatabilirsiniz.' : 'Notlarınıza dokunulmaz. Sayfayı kapatabilirsiniz, bitince haber gelir.') + '</p>')); izle(); return; }
      if (j.hata) a.appendChild(el('<p class="kucuk" style="color:var(--tehlike)">' + h(j.hata) + '</p>'));
      else if (s && s.bitti) a.appendChild(el('<p class="kucuk">' + (s.tamam ? '✔ ' + h(s.hedef) + ' kuruldu · ' + zamanYaz(s.basla) : '⚠ ' + h(s.hedef) + ' kurulamadı, eski sürüm çalışıyor.') + '</p>'));
      if (pc && !j.suruyor && !j.cevrimici) { a.appendChild(el('<p class="soluk kucuk">Bilgisayar kapalı ya da uykuda. Açılınca buradan güncelleyebilirsiniz.</p>')); return; }
      if (pc && j.yeni && !j.destek) { a.appendChild(el('<p class="kucuk">Yeni sürüm var: <b>' + h(j.yeni) + '</b>. Bu seferlik bilgisayardan kurulmalı; sonrakiler buradan kurulur.</p>')); return; }
      if (j.yeni) {
        a.appendChild(el('<p><b>Yeni sürüm var: ' + h(j.yeni) + '</b></p>'));
        if (j.yenilikler.length) a.appendChild(el('<ul class="kucuk">' + j.yenilikler.map(function (x) { return '<li>' + h(x) + '</li>'; }).join('') + '</ul>'));
        var d = el('<div class="dugmeler"><button class="dugme ana-d">Güncelle</button></div>'), b = d.querySelector('button');
        ikiDokun(b, function () { b.disabled = true; api('POST', '/api/guncelle', { surum: j.yeni, ekip: !!pc }).then(ciz).catch(function (e) { b.disabled = false; hataGoster(e); }); });
        a.appendChild(d);
      } else {
        if (j.son) a.appendChild(el('<p class="soluk kucuk">' + (pc ? 'Güncel.' : 'Depo güncel.') + '</p>'));
        var y = el('<div class="dugmeler"><button class="dugme">Yeni sürüm var mı?</button></div>'); y.querySelector('button').onclick = function () { var t = this; t.disabled = true; t.textContent = 'Bakılıyor…'; bakG(); }; a.appendChild(y);
      }
    }
    function bakG() { api('GET', '/api/guncelle' + B).then(ciz).catch(function (e) { hataGoster(e); api('GET', '/api/guncelle' + Q).then(ciz).catch(function () {}); }); }
    function izle() { z = setTimeout(function () { if (!document.body.contains(k)) return; fetch('/api/guncelle' + Q, { credentials: 'same-origin' }).then(function (r) { return r.json(); }).then(function (j) { if (j.ok) ciz(j); else izle(); }).catch(izle); }, 4000); }      /* Depo kapanıp açılırken hata gösterme */
    api('GET', '/api/guncelle' + Q).then(function (j) { ciz(j); }).catch(function (e) { k.querySelector('#guI').textContent = e.message; });
    return k;
  }
  function ozellikKarti() {
    var k = el('<div class="kart ic" data-g="ayar-ozellik"><h2 style="font-size:16px;margin:0 0 6px">Egemen özellikleri</h2><p class="soluk kucuk">Kapattığınız özellik çalışmaz; bilgileri silinmez.</p><div id="ozL"></div></div>');
    function ciz(j) {
      var l = k.querySelector('#ozL'); l.innerHTML = '';
      j.liste.forEach(function (o) {
        var r = el('<div class="anahtar"><span>' + h(o.baslik) + '<br><span class="soluk kucuk">' + h(o.aciklama) + '</span></span><label class="dugme-sw"><input type="checkbox"' + (o.acik ? ' checked' : '') + ' aria-label="' + h(o.baslik) + '"><span></span></label></div>');
        r.querySelector('input').onchange = function () { var c = this; api('POST', '/api/dugme', { ad: o.ad, deger: c.checked }).then(ciz).catch(function (e) { c.checked = !c.checked; hataGoster(e); }); };
        l.appendChild(r);
        if (o.ad === 'uyku' && o.acik) {
          var s = el('<div class="anahtar"><span>Kaç dakika boş kalınca?</span><select class="girdi" style="width:auto">' + j.uyku_secenek.map(function (d) { return '<option value="' + d + '"' + (d === j.uyku_dk ? ' selected' : '') + '>' + d + ' dakika</option>'; }).join('') + '</select></div>');
          s.querySelector('select').onchange = function () { api('POST', '/api/dugme', { ad: 'uyku_dk', deger: +this.value }).then(ciz).catch(hataGoster); }; l.appendChild(s);
        }
      });
    }
    api('GET', '/api/dugme').then(ciz).catch(function (e) { k.querySelector('#ozL').textContent = e.message; });
    k.hidden = gizli('ayar-ozellik');
    return k;
  }
  /* 2.5.0 Kanunlar: sık sorulanlar (kümeli), kanun listesi, madde. Metin resmî siteden gelir; burada değiştirilmez. */
  function kanunCiz(a, b) {
    var sn_ = SAYFA_NO, geri = function (y) { return function () { location.hash = y; }; };
    clearTimeout(ARAC_Z);
    function al(q, f) { icerik.innerHTML = '<p class="soluk">Açılıyor…</p>'; api('GET', '/api/kanun' + q).then(function (j) { if (sn_ === SAYFA_NO) { icerik.innerHTML = ''; f(j); } }).catch(function (e) { if (sn_ === SAYFA_NO) { icerik.innerHTML = '<div class="bos">' + ikon('not') + '<p>' + h(e.message || e) + '</p></div>'; } }); }
    function gun(t) { var d = new Date(t * 1000); return t ? ('0' + d.getDate()).slice(-2) + '.' + ('0' + (d.getMonth() + 1)).slice(-2) + '.' + d.getFullYear() : ''; }
    function yolu(k, no) { return '#kanun/' + k + '/' + no.replace(/ /g, '-').replace(/\//g, '_'); }
    function sonBas(x) { return (x || '').split(' › ').pop(); }
    function satir(ust, alt, f, sag) { var r = el('<div class="kn-sat tikla"><span class="ad"><b>' + h(ust) + '</b>' + (alt ? '<div class="soluk kucuk">' + h(alt) + '</div>' : '') + '</span>' + (sag ? '<span class="soluk kucuk kn-sag">' + h(sag) + '</span>' : '') + '</div>'); r.onclick = f; return r; }
    function kutu(l) { var k = el('<div class="kart kn-kutu"></div>'); l.forEach(function (x) { k.appendChild(x); }); return k; }
    function metin(x) { var k = el('<div class="kart kn-metin"><b class="kn-ad">' + h(x.kisa) + ', madde ' + h(x.no) + '</b></div>'); if (x.bolum) k.appendChild(el('<div class="soluk kucuk">' + h(x.bolum) + '</div>')); if (x.baslik) k.appendChild(el('<h3>' + h(x.baslik) + '</h3>')); x.metin.split('\n').forEach(function (p) { k.appendChild(el('<p>' + h(p) + '</p>')); }); if (x.dipnot) k.appendChild(el('<details><summary>Dipnot</summary><p class="soluk kucuk">' + h(x.dipnot) + '</p></details>')); return k; }
    if (a === 'degisen') { ustBaslik('Değişen maddeler', geri('#kanun')); return al('?degisen=1', function (j) {
      if (!j.liste.length) return icerik.appendChild(el('<div class="bos">' + ikon('not') + '<p>Arşiv kurulduğundan beri değişen madde yok. Değişince telefona haber gelir.</p></div>'));
      j.liste.forEach(function (x) { var k = el('<div class="kart kn-metin"><h3>' + h(x.kisa) + ' m. ' + h(x.no) + '</h3><p class="soluk kucuk">' + h(x.tur) + ' · ' + gun(x.zaman) + '</p><details><summary>Eski ve yeni hâli</summary><p class="kucuk"><b>Eski:</b> ' + h(x.eski || 'Yoktu') + '</p><p class="kucuk"><b>Yeni:</b> ' + h(x.yeni || 'Kalktı') + '</p></details></div>'); icerik.appendChild(k); });
    }); }
    if (a === 'konu') { ustBaslik('Kanunlar', geri('#kanun')); return al('?konu=' + (+b || 0), function (j) {
      ustBaslik(j.kume, geri('#kanun')); icerik.appendChild(el('<h3 class="kn-bas" style="margin-top:0">' + h(j.ad) + '</h3>'));
      var s = el('<div class="dugmeler kn-ust"><button class="dugme ana-d">Bana sade anlat</button></div>'); s.firstChild.onclick = function () { kanunSor('Kanuna göre hakkım nedir, sade anlat: ' + j.ad); }; icerik.appendChild(s);
      icerik.appendChild(kutu(j.maddeler.map(function (x) { return satir(x.kisa + ' m. ' + x.no, sonBas(x.baslik) || x.metin.slice(0, 90) + '…', geri(yolu(x.kanun, x.no))); })));
    }); }
    if (a && b) { ustBaslik('Madde ' + b.replace(/-/g, ' ').replace('_', '/'), geri('#kanun/' + a)); return al('?no=' + (+a) + '&madde=' + encodeURIComponent(b), function (j) {
      var x = j.madde, u, alt; icerik.appendChild(metin(x));
      u = el('<div class="dugmeler kn-alt"><button class="dugme">‹ Önceki</button><button class="dugme ana-d">Sade anlat</button><button class="dugme">Sonraki ›</button></div>').querySelectorAll('button'); u[0].disabled = !x.once; u[2].disabled = !x.sonra;
      u[0].onclick = geri(yolu(x.kanun, x.once || '')); u[2].onclick = geri(yolu(x.kanun, x.sonra || '')); u[1].onclick = function () { kanunSor(x.kanun + ' sayılı kanunun ' + (/ /.test(x.no) ? x.no.split(' ')[0] + ' madde ' + x.no.split(' ')[1] : 'madde ' + x.no) + ' hükmünü sade anlat.'); }; icerik.appendChild(u[0].parentNode);
      alt = el('<p class="soluk kucuk">Resmî metin, ' + gun(x.son_bakis) + ' tarihinde denetlendi. <a target="_blank" rel="noopener noreferrer">Resmî sitede aç</a></p>'); alt.querySelector('a').href = x.adres; icerik.appendChild(alt);
    }); }
    if (a) { ustBaslik('Kanun', geri('#kanun')); return al('?no=' + (+a), function (j) {
      ustBaslik(j.kanun.kisa, geri('#kanun')); var g = el('<input class="girdi" type="search" placeholder="Bu kanunda madde no ya da başlık" autocomplete="off">'), l = el('<div></div>'); icerik.appendChild(g); icerik.appendChild(l); g.style.marginBottom = '12px';
      function ciz() { var q = g.value.trim().toLocaleLowerCase('tr'), n = 0, m = j.maddeler.filter(function (x) { return !q || x.no.toLocaleLowerCase('tr') === q || !/^\d+$/.test(q) && (x.no + ' ' + x.baslik + ' ' + x.bolum + ' ' + x.bas).toLocaleLowerCase('tr').indexOf(q) >= 0; }); l.innerHTML = '';
        if (!m.length) return l.appendChild(el('<p class="soluk">Bulunamadı. Metnin içinde aramak için Kanunlar sayfasındaki aramayı kullanın.</p>'));
        l.appendChild(kutu(m.slice(0, 120).map(function (x) { return satir('Madde ' + x.no, sonBas(x.baslik) || x.bas + '…', geri(yolu(a, x.no))); }))); if (m.length > 120) { var d = el('<button class="dugme">Kalan ' + (m.length - 120) + ' maddeyi göster</button>'); d.onclick = function () { d.remove(); l.appendChild(kutu(m.slice(120).map(function (x) { return satir('Madde ' + x.no, sonBas(x.baslik) || x.bas + '…', geri(yolu(a, x.no))); }))); }; l.appendChild(d); } }
      g.oninput = ciz; ciz();
    }); }
    ustBaslik('Kanunlar ve haklarım', geri('#araclar'));
    al('', function (j) {
      var ar = el('<div class="kn-ara"><input class="girdi" type="search" enterkeyhint="search" placeholder="Örnek: ev sahibi beni çıkarabilir mi" autocomplete="off"><button class="dugme ana-d">Ara</button></div>'), sn = el('<div></div>'), gi = ar.firstChild, var_ = j.liste.filter(function (x) { return x.sayi; }), eksik = j.liste.filter(function (x) { return !x.sayi; });
      function ara() { var q = gi.value.trim(); if (!q) { sn.innerHTML = ''; return; } api('GET', '/api/kanun?ara=' + encodeURIComponent(q)).then(function (r) { if (sn_ !== SAYFA_NO) return; sn.innerHTML = ''; if (!r.sonuc.length) return sn.appendChild(el('<p class="soluk">Bulunamadı. Başka sözle deneyin.</p>'));
        var s = el('<div class="dugmeler kn-ust"><button class="dugme ana-d">Bunu Egemen\'e sor</button></div>'); s.firstChild.onclick = function () { kanunSor((/kanun|yasa|hak/i.test(q) ? '' : 'Kanuna göre hakkım nedir: ') + q); }; sn.appendChild(s); sn.appendChild(kutu(r.sonuc.map(function (x) { return satir(x.kisa + ' m. ' + x.no, sonBas(x.baslik) || x.bas + '…', geri(yolu(x.kanun, x.no))); }))); }).catch(hataGoster); }
      if (j.durum.suruyor) icerik.appendChild(el('<div class="kart ic"><span class="rozet mavi">İniyor</span> <span class="kucuk">' + h(j.durum.satir) + '</span><p class="soluk kucuk" style="margin:6px 0 0">Sayfadan çıkabilirsiniz, sürer.</p></div>'));
      else if (!var_.length) icerik.appendChild(el('<div class="kart ic"><b>Kanunlar daha inmedi.</b><p class="soluk kucuk" style="margin:6px 0 0">' + h(j.durum.hata || 'Aşağıdaki «Şimdi güncelle» düğmesine basın; ilk indirme birkaç dakika sürer.') + '</p></div>'));
      if (var_.length) { icerik.appendChild(ar); icerik.appendChild(sn); ar.lastChild.onclick = ara; gi.onkeydown = function (e) { if (e.key === 'Enter') ara(); }; gi.oninput = function () { if (!gi.value) sn.innerHTML = ''; }; }
      if (j.konular.length) { icerik.appendChild(el('<h3 class="kn-bas">Sık sorulanlar</h3>')); var ku = {}; j.konular.forEach(function (x) { if (!ku[x.kume]) { ku[x.kume] = el('<details class="kart kn-kume"><summary>' + h(x.kume) + '</summary></details>'); icerik.appendChild(ku[x.kume]); } ku[x.kume].appendChild(satir(x.ad, '', geri('#kanun/konu/' + x.id))); }); }
      if (var_.length) { icerik.appendChild(el('<h3 class="kn-bas">Kanunlar</h3>')); icerik.appendChild(kutu(var_.map(function (x) { return satir(x.kisa, x.hata ? 'Son bakışta: ' + x.hata : '', geri('#kanun/' + x.no), x.sayi + ' madde'); }))); }
      if (eksik.length && !j.durum.suruyor && var_.length) { var ek = el('<details class="kart kn-kume"><summary>İnmeyen ' + eksik.length + ' kanun</summary></details>'); eksik.forEach(function (x) { var r = satir(x.kisa, x.hata || 'Sırada', function () { if (ROL !== 'uye') kanunPdf(x); }); ek.appendChild(r); }); icerik.appendChild(ek); }
      var son = var_.reduce(function (m, x) { return Math.min(m, x.son_bakis); }, 9e12), d = el('<div class="dugmeler kn-ust"><button class="dugme">Değişen maddeler</button></div>'); d.firstChild.onclick = geri('#kanun/degisen');
      if (ROL !== 'uye') { var g1 = el('<button class="dugme">Şimdi güncelle</button>'), g2 = el('<button class="dugme">Kanun ekle</button>'); g1.disabled = j.durum.suruyor; g1.onclick = function () { g1.disabled = true; api('POST', '/api/kanun', { islem: 'guncelle' }).then(function () { kanunCiz(); }).catch(hataGoster); }; g2.onclick = kanunEkle; d.insertBefore(g1, d.firstChild); d.appendChild(g2); }
      icerik.appendChild(d);
      icerik.appendChild(el('<p class="soluk kucuk">' + (var_.length ? 'Kaynak: mevzuat.gov.tr. Son denetim ' + gun(son) + '; üç günde bir yeniden bakılır. ' : '') + 'Bilgi içindir; önemli işlerde avukata danışın.</p>'));
      if (j.durum.suruyor) ARAC_Z = setTimeout(function () { if (sn_ === SAYFA_NO && !gi.value) kanunCiz(); }, 4000);
    });
  }
  function kanunSor(m) { location.hash = '#egemen'; setTimeout(function () { egGonder(m); }, 500); }
  function kanunEkle() { pencere('<h3>Kanun ekle</h3><div class="alan"><label>Kanunun numarası</label><input class="girdi" id="knNo" inputmode="numeric" placeholder="Örnek: 5393" autocomplete="off"></div><p class="soluk kucuk">Resmî siteden iner; bir dakika sürebilir.</p><div class="dugmeler"><button class="dugme" data-v>Vazgeç</button><button class="dugme ana-d" data-t>Ekle</button></div>', function (p, kapat) {
    p.querySelector('[data-v]').onclick = function () { kapat(null); };
    p.querySelector('[data-t]').onclick = function () { var b = this; b.disabled = true; b.textContent = 'İniyor…'; api('POST', '/api/kanun', { islem: 'ekle', no: p.querySelector('#knNo').value }).then(function () { kapat(true); kanunCiz(); }).catch(function (e) { b.disabled = false; b.textContent = 'Ekle'; hataGoster(e); }); }; }); }
  function kanunPdf(x) { pencere('<h3>' + h(x.kisa) + '</h3><p>' + h(x.hata || 'Daha inmedi; sırada.') + '</p><p class="soluk kucuk">Beklemek istemezseniz: resmî sitede açın, PDF\'i indirin, sonra buradan seçin.</p><div class="dugmeler"><a class="dugme" target="_blank" rel="noopener noreferrer">Resmî sitede aç</a><button class="dugme ana-d" data-t>PDF seç</button></div><input type="file" accept="application/pdf,.pdf" hidden>', function (p, kapat) {
    var f = p.querySelector('input'); p.querySelector('a').href = x.adres; p.querySelector('[data-t]').onclick = function () { f.click(); };
    f.onchange = function () { if (!f.files[0]) return; bildir('Okunuyor…'); fetch('/api/kanun?pdf=' + x.no, { method: 'POST', body: f.files[0], headers: { 'X-Depo': '1', 'Content-Type': 'application/pdf' }, credentials: 'same-origin' }).then(function (r) { return r.json(); }).then(function (j) { if (!j.ok) throw new Error(j.hata); kapat(true); bildir('Eklendi.'); kanunCiz(); }).catch(hataGoster); }; }); }
  function takipCiz() {
    ustBaslik('Takip', function () { location.hash = '#araclar'; });
    var sn_ = SAYFA_NO;
    api('GET', '/api/takip').then(function (j) {
      if (sn_ !== SAYFA_NO) return;
      icerik.innerHTML = '<div class="baslik-satir"><h2>Takip edilenler</h2><span style="flex:1"></span><button class="dugme ana-d" id="tkYeni">' + ikon('arti') + 'Yeni</button></div>';
      $('#tkYeni').onclick = function () { takipEkle(); };
      if (!j.takipler.length) { icerik.appendChild(el('<div class="bos">' + ikon('etiket') + '<p>Henüz takip yok. Ürün sayfasının adresini kopyalayıp «Yeni»ye basın.</p></div>')); return; }
      j.takipler.forEach(function (x) {
        var alt = x.durum !== 'acik' ? 'Durdu' + (x.hata ? ': ' + x.hata : '') : x.hata ? 'Son bakışta: ' + x.hata : 'Son bakış ' + zamanYaz(x.son_bakis) + (x.tur === 'yazi' ? ' · «' + x.aranan + '»' : '') + (x.hedef_yazi ? ' · hedef ' + x.hedef_yazi : '');
        var ok = x.tur === 'fiyat' && x.onceki && x.onceki !== x.deger ? (x.deger < x.onceki ? '<span class="rozet yesil">▼ önceki ' + h(x.onceki_yazi) + '</span>' : '<span class="rozet sari">▲ önceki ' + h(x.onceki_yazi) + '</span>') : '';
        var r = el('<div class="kart arac-sat tikla' + (x.durum !== 'acik' ? ' soluk' : '') + '"><span class="ad"><b>' + h(x.ad) + '</b><div class="soluk kucuk">' + h(alt) + '</div></span><span class="tk-deger"><b>' + h(x.yazi) + '</b>' + ok + '</span></div>');
        r.onclick = function () { takipAc(x); }; icerik.appendChild(r);
      });
    }).catch(hataGoster);
  }
  function takipEkle(adres) {
    pencere('<h3>Yeni takip</h3><div class="alan"><label>Sayfanın adresi</label><input class="girdi" id="tkAdres" type="url" inputmode="url" placeholder="https://…" autocomplete="off"></div>' +
      '<div class="alan"><label>Ne izlensin?</label><select class="girdi" id="tkTur"><option value="fiyat">Fiyatı</option><option value="yazi">Sayfada bir yazının çıkması</option></select></div>' +
      '<div class="alan" id="tkArKap" hidden><label>Aranacak yazı</label><input class="girdi" id="tkAranan" placeholder="ör. Stokta"></div><div id="tkSonuc"></div>' +
      '<div class="dugmeler"><button class="dugme" data-v>Vazgeç</button><button class="dugme ana-d" data-t>Sayfaya bak</button></div>', function (p, kapat) {
      var q = function (i) { return p.querySelector(i); }, t = q('[data-t]'), bakildi = null; if (adres) q('#tkAdres').value = adres;
      function sifir() { bakildi = null; q('#tkSonuc').innerHTML = ''; t.textContent = 'Sayfaya bak'; q('#tkArKap').hidden = q('#tkTur').value !== 'yazi'; }
      q('#tkTur').onchange = q('#tkAdres').oninput = q('#tkAranan').oninput = sifir;
      q('[data-v]').onclick = function () { kapat(null); };
      t.onclick = function () {
        var g = { adres: q('#tkAdres').value.trim(), tur: q('#tkTur').value, aranan: q('#tkAranan').value.trim() }; t.disabled = true;
        if (!bakildi) { t.textContent = 'Bakılıyor…';
          return api('POST', '/api/takip', Object.assign({ islem: 'dene' }, g)).then(function (j) {
            bakildi = j; t.disabled = false; t.textContent = 'Takip et';
            q('#tkSonuc').innerHTML = '<p>' + (g.tur === 'fiyat' ? 'Bulduğum fiyat: <b>' + h(j.yazi) + '</b>' + (j.yontem === 'yazi' ? '<br><span class="soluk kucuk">Sayfa fiyatını açıkça belirtmiyor; bu sayı bir tahmin. Doğru değilse takip etmeyin.</span>' : '') : 'Şu an sayfada <b>' + (j.var_mi ? 'var' : 'yok') + '</b>. ' + (j.var_mi ? 'Kaybolunca' : 'Çıkınca') + ' haber veririm.') + '</p>' +
              '<div class="alan"><label>Adı</label><input class="girdi" id="tkAd"></div>' + (g.tur === 'fiyat' ? '<div class="alan"><label>Yalnız bu fiyata inince haber ver (boş: her değişimde)</label><input class="girdi" id="tkHedef" inputmode="decimal"></div>' : '');
            q('#tkAd').value = j.baslik || '';
          }).catch(function (e) { t.disabled = false; t.textContent = 'Sayfaya bak'; q('#tkSonuc').innerHTML = '<p class="hata-yazi">' + h(e.message) + '</p>'; }); }
        g.ad = q('#tkAd').value; g.hedef = q('#tkHedef') ? q('#tkHedef').value : null;
        api('POST', '/api/takip', g).then(function () { kapat(true); bildir('Takibe alındı.'); takipCiz(); bildirimDurum().then(function (b) { if (!b.abone) bildir('Bu telefonda bildirim kapalı: Ayarlar → Bildirimler.', true); }); }).catch(function (e) { t.disabled = false; hataGoster(e); });
      };
    });
  }
  function takipAc(x) {
    api('GET', '/api/takip/' + x.id).then(function (j) {
      pencere('<h3>' + h(x.ad) + '</h3><p class="tk-buyuk">' + h(x.yazi) + (x.en_dusuk_yazi ? ' <span class="soluk kucuk">en düşük ' + h(x.en_dusuk_yazi) + '</span>' : '') + '</p>' +
        '<div class="tk-gec">' + j.gecmis.slice(0, 30).map(function (g, i, l) { var o = l[i + 1]; return '<div><span class="soluk">' + h(zamanYaz(g.zaman)) + '</span><b>' + (g.deger != null ? h(g.deger.toLocaleString('tr-TR', { minimumFractionDigits: 2 })) + (o && o.deger ? (g.deger < o.deger ? ' ▼' : ' ▲') : '') : h(g.metin || '')) + '</b></div>'; }).join('') + '</div>' +
        (x.tur === 'fiyat' ? '<div class="alan"><label>Hedef fiyat (boş: her değişimde haber ver)</label><input class="girdi" id="tkH" inputmode="decimal"></div>' : '') +
        '<div class="alan"><label>Ne sıklıkla bakılsın?</label><select class="girdi" id="tkS"><option value="6">6 saatte bir</option><option value="12">12 saatte bir</option><option value="24">Günde bir</option></select></div>' +
        '<div class="dugmeler tk-dug"><button class="dugme tehlike" data-sil>Sil</button><a class="dugme" target="_blank" rel="noopener noreferrer">Sayfa</a><button class="dugme" data-dur>' + (x.durum === 'acik' ? 'Durdur' : 'Sürdür') + '</button><button class="dugme ana-d" data-t>Kaydet</button></div>', function (p, kapat) {
        var q = function (i) { return p.querySelector(i); }, son = function (g) { api('POST', '/api/takip/' + x.id, g).then(function () { kapat(true); takipCiz(); }).catch(hataGoster); };
        if (/^https?:/.test(x.adres)) q('a').href = x.adres; if (q('#tkH')) q('#tkH').value = x.hedef ? x.hedef.toLocaleString('tr-TR') : ''; q('#tkS').value = x.aralik;
        q('[data-t]').onclick = function () { var g = {}; if (q('#tkH')) g.hedef = q('#tkH').value; if (+q('#tkS').value !== x.aralik) g.aralik = +q('#tkS').value; son(g); };
        q('[data-dur]').onclick = function () { son({ durum: x.durum === 'acik' ? 'durdu' : 'acik' }); };
        ikiDokun(q('[data-sil]'), function () { son({ islem: 'sil' }); });
      });
    }).catch(hataGoster);
  }

  // ------------------------------------------------------------ 1.1 HATIRLATMALAR (telefon bildirimi; titreşimsiz)
  function ikiHane(x) { return ('0' + x).slice(-2); }
  function yerelZaman(t) { return t.getFullYear() + '-' + ikiHane(t.getMonth() + 1) + '-' + ikiHane(t.getDate()) + 'T' + ikiHane(t.getHours()) + ':' + ikiHane(t.getMinutes()); }
  function hatirlatmaKur(metin, notId, satirId) {
    var simdi = new Date(), bir = new Date(simdi.getTime() + 3600e3), yarin = new Date(simdi.getFullYear(), simdi.getMonth(), simdi.getDate() + 1, 9, 0);
    pencere('<h3>⏰ Hatırlatma</h3><div class="alan"><label>Ne hatırlatılsın?</label><textarea class="girdi" rows="2" id="htMetin"></textarea></div>' +
      '<div class="alan"><label>Ne zaman?</label><input class="girdi" type="datetime-local" id="htZaman"></div>' +
      '<div class="alan"><label>Tekrar</label><select class="girdi" id="htTekrar"><option value="">Bir kez</option><option value="0,1,2,3,4,5,6">Her gün</option><option value="0,1,2,3,4">Hafta içi her gün</option><option value="h">Her hafta aynı gün</option><option value="a">Her ay aynı gün</option></select></div>' +
      '<div class="cips" id="htHizli"></div><p class="soluk kucuk">Bildirim titreşimsiz gelir. Bu telefonda bildirimler açık değilse Ayarlar → Bildirimler.</p>' +
      '<div class="dugmeler"><button class="dugme" data-v>Vazgeç</button><button class="dugme ana-d" data-t>Kur</button></div>', function (p, kapat) {
      p.querySelector('#htMetin').value = String(metin || '').slice(0, 500);
      var z = p.querySelector('#htZaman'); z.value = yerelZaman(bir);
      [['+15 dk', new Date(simdi.getTime() + 900e3)], ['+1 saat', bir], ['Akşam 18:00', new Date(simdi.getFullYear(), simdi.getMonth(), simdi.getDate() + (simdi.getHours() >= 18 ? 1 : 0), 18, 0)], ['Yarın 09:00', yarin]].forEach(function (x) {
        var b = el('<button class="cip" type="button">' + x[0] + '</button>'); b.onclick = function () { z.value = yerelZaman(x[1]); }; p.querySelector('#htHizli').appendChild(b);
      });
      p.querySelector('[data-v]').onclick = function () { kapat(null); };
      p.querySelector('[data-t]').onclick = function () {
        var tk = p.querySelector('#htTekrar').value; if (tk === 'h') tk = String((new Date(z.value).getDay() + 6) % 7); if (tk === 'a') tk = 'ay:' + new Date(z.value).getDate();
        api('POST', '/api/hatirlatma', { metin: p.querySelector('#htMetin').value, zaman: z.value, tekrar: tk || null, not_id: notId || null, satir_id: satirId || null })
          .then(function () { kapat(true); bildir('Hatırlatma kuruldu: ' + z.value.replace('T', ' ')); bildirimDurum().then(function (b) { if (!b.abone) bildir('Bu telefonda bildirim kapalı: Ayarlar → Bildirimler → «Bu cihazda aç».', true); }); }).catch(hataGoster);
      };
    });
  }
  function hatirlatmalarCiz() {
    ustBaslik('Hatırlatmalar', function () { location.hash = '#notlar'; });
    var sn_ = SAYFA_NO; api('GET', '/api/hatirlatma').then(function (j) { if (sn_ !== SAYFA_NO) return;      /* 1.8.4: bu arada başka sayfaya geçildiyse dokunma */
      icerik.innerHTML = '<div class="baslik-satir"><h2>Hatırlatmalar</h2><span style="flex:1"></span><button class="dugme ana-d" id="htYeni">' + ikon('arti') + 'Yeni</button></div>';
      $('#htYeni').onclick = function () { hatirlatmaKur('', null, null); };
      if (!j.hatirlatmalar.length) { icerik.appendChild(el('<div class="bos">' + ikon('zil') + '<p>Bekleyen hatırlatma yok. Bir notun ya da satırın menüsünden «Hatırlatma kur».</p></div>')); return; }
      var gun_ = function (z, ek) { var d_ = new Date(j.simdi.slice(0, 10) + 'T12:00'); d_.setDate(d_.getDate() + ek); return z.slice(0, 10) === yerelZaman(d_).slice(0, 10); };
      var t = el('<div></div>');      /* 2.5.0: telefonda tablo sıkışıp harfler alt alta düşüyordu → kart */
      j.hatirlatmalar.forEach(function (x) {
        var gn = gun_(x.zaman, 0) ? 'Bugün' : gun_(x.zaman, 1) ? 'Yarın' : x.zaman.slice(8, 10) + '.' + x.zaman.slice(5, 7) + '.' + x.zaman.slice(0, 4);
        var dz = x.durum === 'gonderildi' ? '<span class="rozet yesil">gönderildi ' + saat(x.gonderim) + '</span>' : (x.zaman < j.simdi ? '<span class="rozet sari">sırada</span>' : '');
        var r = el('<div class="kart hat-k" style="padding:12px 14px;margin-bottom:10px"><div style="overflow-wrap:anywhere;font-weight:600">' + h(x.metin) + '</div><div class="soluk kucuk" style="margin:4px 0 10px">' + h(gn + ' ' + x.zaman.slice(11)) + (x.tekrar_yazi ? ' · 🔁 ' + h(x.tekrar_yazi) : '') + (x.not_id ? ' · <a href="#not/' + x.not_id + '">nota git</a>' : '') + ' ' + dz + '</div>' +
          '<div style="display:flex;gap:8px;flex-wrap:wrap"><button class="dugme">Tamam</button><button class="dugme">1 saat ertele</button></div></div>');
        var b = r.querySelectorAll('button');
        if (x.tekrar_yazi) b[0].textContent = 'Kaldır';
        b[0].onclick = function () { if (x.tekrar_yazi && !b[0].dataset.e) { b[0].dataset.e = 1; b[0].textContent = 'Emin misiniz?'; setTimeout(function () { delete b[0].dataset.e; b[0].textContent = 'Kaldır'; }, 4000); return; }
          api('POST', '/api/hatirlatma/' + x.id, { durum: x.tekrar_yazi ? 'iptal' : 'tamam' }).then(hatirlatmalarCiz).catch(hataGoster); };
        b[1].onclick = function () { api('POST', '/api/hatirlatma/' + x.id, { islem: 'ertele', dakika: 60 }).then(function (k) { bildir('1 saat ertelendi: ' + k.zaman); hatirlatmalarCiz(); }).catch(hataGoster); };
        t.appendChild(r);
      });
      icerik.appendChild(t);
    }).catch(hataGoster);
  }
  function b64uBayt(s) { s = s.replace(/-/g, '+').replace(/_/g, '/'); while (s.length % 4) s += '='; var b = atob(s), a = new Uint8Array(b.length); for (var i = 0; i < b.length; i++) a[i] = b.charCodeAt(i); return a; }
  function swKayit() { return 'serviceWorker' in navigator ? navigator.serviceWorker.register('/sw.js', { scope: '/' }) : Promise.reject(new Error('Bu tarayıcı bildirimi desteklemiyor.')); }
  function bildirimDurum() {
    if (!('serviceWorker' in navigator) || !window.PushManager) return Promise.resolve({ destek: false, abone: false });
    return navigator.serviceWorker.getRegistration('/').then(function (r) { return r ? r.pushManager.getSubscription() : null; }).then(function (a) { return { destek: true, abone: !!a, izin: Notification.permission }; }).catch(function () { return { destek: true, abone: false }; });
  }
  function bildirimAc() {
    return Notification.requestPermission().then(function (iz) {
      if (iz !== 'granted') throw new Error('Bildirim izni verilmedi (tarayıcı ayarlarından açılır).');
      return Promise.all([swKayit(), api('GET', '/api/bildirim')]);
    }).then(function (x) {
      return navigator.serviceWorker.ready.then(function (r) {
        return r.pushManager.getSubscription().then(function (eski) { return eski || r.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: b64uBayt(x[1].anahtar) }); });
      });
    }).then(function (ab) { return api('POST', '/api/bildirim', { islem: 'abone', abonelik: ab.toJSON() }); });
  }
  // ------------------------------------------------------------ 1.9.1 «Asistan neler yapabilir?» (özellikler + tanıtım videoları)
  /* İşletme sahibi 21.12.2026: «Ayarlarda tanıtım düğmesini açınca nelerden yapabiliyor bu yapay zekâ, nelerden faydalanabiliyorum; tanıtım videoları
     olsun, ben anlayayım». Liste /statik/tanitim/ozellikler.json'dan gelir (yeni özellik = bir satır); durum Asıl bilgisayarın nabzından okunur. */
  function tanitimKarti() {
    var k = el('<div class="kart ic" data-g="ayar-tanitim"><h2 style="font-size:16px;margin:0 0 6px">Asistan</h2>' +
      '<div class="anahtar"><span>Onay sormadan çalışsın<br><span class="soluk kucuk">Para / satın alma yine sorulur. Yaptığı her adım iş geçmişinde yazar.</span></span>' +
      '<label class="dugme-sw"><input type="checkbox" id="ekOnaysiz"><span></span></label></div>' +
      '<p class="soluk kucuk">Neler yapabildiği, örnek cümleler ve kısa tanıtım videoları:</p>' +
      '<div class="dugmeler"><a class="dugme ana-d" href="#tanitim">Tanıtımı aç</a></div></div>');
    var sw = k.querySelector('#ekOnaysiz');
    api('GET', '/api/ekip/durum').then(function (j) { sw.checked = !!j.onaysiz; }).catch(function () {});
    sw.onchange = function () {
      var a = this.checked;
      api('POST', '/api/ekip/onaysiz', { acik: a }).then(function () { bildir(a ? 'Asistan artık onay sormadan çalışır (para / satın alma hariç).' : 'Asistan önemli adımlarda yine onay sorar.'); }).catch(hataGoster);
    };
    k.hidden = gizli('ayar-tanitim');
    return k;
  }
  function tanitimDurum(o, oz) {
    if (o.durum === 'her_zaman') return ['yesil', 'hazır'];
    if (o.durum === 'sonra') return ['', 'yakında'];
    if (!oz) return ['', 'Asıl bilgisayar kapalı'];
    var tamam = o.durum.split('|').some(function (d) {
      if (d.indexOf('mcp:') === 0) return (oz.mcp || []).indexOf(d.slice(4)) >= 0 && (d !== 'mcp:masaustu' || oz.oturumda);
      return !!oz[d];
    });
    return tamam ? ['yesil', 'hazır'] : ['kirmizi', 'kapalı / kurulmadı'];
  }
  function tanitimCiz() {
    ustBaslik('Asistan: neler yapabilir?');
    var sn_ = SAYFA_NO;
    icerik.innerHTML = '<div class="soluk kucuk" style="padding:16px">Okunuyor…</div>';
    Promise.all([api('GET', '/statik/tanitim/ozellikler.json?v=7'), api('GET', '/api/ekip/durum').catch(function () { return {}; })]).then(function (r) {
      if (sn_ !== SAYFA_NO) return;
      var t = r[0], is = (r[1].isciler || []).slice().sort(function (a, b) { return (b.son || 0) - (a.son || 0); })[0];
      var oz = is && is.bilgi && is.bilgi.ozellik, acik = is && is.cevrimici;
      icerik.innerHTML = '';
      if (oz && (oz.anayasa_eksik || []).length) icerik.appendChild(el('<div class="kart ic"><b>Temel kabiliyet eksik</b><div class="kucuk">' + h(oz.anayasa_eksik.join('; ')) + '</div></div>'));
      icerik.appendChild(el('<div class="kart ic"><p style="margin:0">Telefondan <b>Asistan</b> sayfasına yazdığınız işi Asıl bilgisayar yapar. Aşağıda yapabildikleri, örnek cümleleri ' +
        've kısa tanıtım videoları var. «Asistana yaz» örneği iş kutusuna koyar.</p><div class="anahtar"><span>Asıl bilgisayar</span><span class="rozet ' + (acik ? 'yesil">çevrimiçi' : '">kapalı / uykuda') +
        '</span></div>' + (oz ? '' : '<p class="soluk kucuk">Durumlar, Asıl bilgisayar açılınca görünür.</p>') + '</div>'));
      var vk = el('<div class="kart ic"><h2 style="font-size:16px;margin:0 0 10px">Tanıtım videoları</h2><div class="tanitim-videolar"></div></div>');
      t.videolar.forEach(function (v) {
        var d = el('<div class="tanitim-video" id="tv-' + h(v.ad) + '"><video controls playsinline preload="none" poster="/statik/tanitim/' + h(v.ad) + '.jpg?v=3" src="/statik/tanitim/' + h(v.ad) + '.mp4?v=3"></video>' +
          '<div class="kucuk">' + h(v.baslik) + '</div></div>');
        vk.querySelector('.tanitim-videolar').appendChild(d);
      });
      icerik.appendChild(vk);
      var lk = el('<div class="kart ic"><h2 style="font-size:16px;margin:0 0 4px">Yetenekler</h2></div>');
      t.ozellikler.forEach(function (o) {
        var dr = tanitimDurum(o, oz);
        var r = el('<div class="tanitim-satir"><div class="tanitim-ust"><span class="tanitim-ikon">' + h(o.ikon || '•') + '</span><b>' + h(o.baslik) + '</b><span class="bosluk"></span>' +
          '<span class="rozet ' + dr[0] + '">' + dr[1] + '</span></div><div class="soluk kucuk">' + h(o.aciklama) + '</div>' +
          (o.ornek ? '<div class="tanitim-ornek"><span class="kucuk">«' + h(o.ornek) + '»</span><button class="dugme kucuk-d" data-y>Asistana yaz</button></div>' : '') +
          (o.video ? '<a class="kucuk" href="#" data-v>▶ Videosu</a>' : '') + '</div>');
        var y = r.querySelector('[data-y]');
        if (y) y.onclick = function () { try { sessionStorage.setItem('ekip_taslak', o.ornek); } catch (e) {} location.hash = '#ekip'; };
        var vv = r.querySelector('[data-v]');
        if (vv) vv.onclick = function (e) {
          e.preventDefault();
          var hedef = document.getElementById('tv-' + o.video); if (!hedef) return;
          hedef.scrollIntoView({ behavior: 'smooth', block: 'center' });
          var vid = hedef.querySelector('video'); try { vid.play(); } catch (x) {}
        };
        lk.appendChild(r);
      });
      icerik.appendChild(lk);
    }).catch(hataGoster);
  }
  function kaydetKarti() {      /* 1.9: Bilgin Kaydet (Firefox eklentisi): indir + bağla */
    var k = el('<div class="kart ic" data-g="ayar-kaydet"><h2 style="font-size:16px;margin:0 0 6px">Bilgin Kaydet (Firefox eklentisi)</h2>' +
      '<p class="soluk kucuk">Telefondaki Firefox\'ta gezdiğiniz sayfanın seçtiğiniz kısmını (yazı ve resimleriyle) notunuza kaydeder.</p>' +
      '<div class="anahtar"><span>Eklenti dosyası</span><span id="bkDosya" class="kucuk soluk">bakılıyor…</span></div>' +
      '<div class="dugmeler"><a class="dugme" id="bkIndir" hidden>⬇ Eklentiyi indir</a><a class="dugme ana-d" href="/eklenti-bagla">Bu telefondaki eklentiyi bağla</a></div>' +
      (ROL === 'uye' ? '' : '<div class="dugmeler"><label class="dugme">⬆ İmzalı .xpi yükle<input type="file" accept=".xpi,application/x-xpinstall" id="bkYukle" hidden></label></div>') + '</div>');
    api('GET', '/api/eklenti/bilgi').then(function (j) {
      var d = k.querySelector('#bkDosya'), a = k.querySelector('#bkIndir');
      if (j.son) { d.textContent = 'Sürüm ' + j.son.surum; a.href = j.son.adres; a.hidden = false; }
      else d.textContent = 'henüz konmadı (imzalı .xpi gelince)';
    }).catch(function () {});
    var y = k.querySelector('#bkYukle');
    if (y) y.onchange = function () {
      var f = this.files[0]; if (!f) return;
      fetch('/api/eklenti/yukle', { method: 'POST', headers: { 'X-Depo': '1', 'Content-Type': 'application/x-xpinstall' }, credentials: 'same-origin', body: f })
        .then(function (r) { return r.json(); }).then(function (j) {
          if (!j.ok) throw new Error(j.hata || 'Yüklenemedi');
          bildir('Bilgin Kaydet ' + j.surum + ' yüklendi' + (j.imzali ? '.' : ' — DİKKAT: imzasız, Firefox kurmaz.'), !j.imzali);
          ayarlarCiz();
        }).catch(hataGoster);
    };
    k.hidden = gizli('ayar-kaydet');
    return k;
  }
  function bildirimKarti() {
    var k = el('<div class="kart ic"><h2 style="font-size:16px;margin:0 0 10px">Bildirimler (hatırlatmalar)</h2><div id="bdDurum" class="soluk kucuk">Okunuyor…</div>' +
      '<div class="anahtar"><span>Titreşim ve ses yok (sessiz bildirim)</span><label class="dugme-sw"><input type="checkbox" id="bdSessiz"><span></span></label></div>' +
      '<div class="dugmeler"><button class="dugme ana-d" id="bdAc">Bu cihazda aç</button><button class="dugme" id="bdDene">Deneme bildirimi</button><button class="dugme" id="bdListe">' + ikon('zil') + 'Hatırlatmalar</button></div></div>');
    function ciz() {
      Promise.all([bildirimDurum(), api('GET', '/api/bildirim')]).then(function (x) {
        var b = x[0], j = x[1];
        k.querySelector('#bdDurum').innerHTML = (b.destek ? (b.abone ? '<span class="rozet yesil">✓ Bu cihazda açık</span>' : '<span class="rozet sari">Bu cihazda kapalı</span>') : '<span class="rozet kirmizi">Bu tarayıcı desteklemiyor</span>') +
          ' · Kayıtlı cihaz: ' + j.cihazlar.length + (j.cihazlar.some(function (c) { return c.son_hata; }) ? ' <span class="rozet kirmizi">bir cihaza gönderilemedi</span>' : '');
        k.querySelector('#bdSessiz').checked = j.sessiz;
        k.querySelector('#bdAc').hidden = !b.destek || b.abone;
      }).catch(hataGoster);
    }
    k.querySelector('#bdSessiz').onchange = function () { api('POST', '/api/bildirim', { islem: 'sessiz', deger: this.checked }).then(function () { bildir('Kaydedildi.'); }).catch(hataGoster); };
    k.querySelector('#bdAc').onclick = function () { bildirimAc().then(function () { bildir('Bildirimler bu cihazda açıldı.'); ciz(); }).catch(hataGoster); };
    k.querySelector('#bdDene').onclick = function () { api('POST', '/api/bildirim', { islem: 'dene' }).then(function (j) { bildir(j.gonderilen ? j.gonderilen + ' cihaza gönderildi.' : 'Gönderilecek cihaz yok ya da gönderilemedi.', !j.gonderilen); ciz(); }).catch(hataGoster); };
    k.querySelector('#bdListe').onclick = function () { location.hash = '#hatirlatmalar'; };
    ciz();
    return k;
  }

  // ------------------------------------------------------------ 1.1 ses tanıma ısınması (Pusula §4)
  var ISINDI = 0;
  function sesIsit() { if (Date.now() - ISINDI < 240000) return; ISINDI = Date.now(); api('POST', '/api/ses/isit').catch(function () {}); }

  // ------------------------------------------------------------ bağlantı yolu rozeti (1.2: Korgun'daki gibi; sayfa yer değiştirmez)
  var EV_AGI = false, DURUM = null;
  function yolRozet(d) {
    DURUM = d || DURUM;
    EV_AGI = YL.yol === 'yerel';
    var r = $('#yolRozet'); r.dataset.g = 'yolrozet';
    r.className = 'rozet ' + (EV_AGI ? 'yesil' : 'mavi');
    r.innerHTML = EV_AGI ? '⚡ Ev ağı' : '🌐 İnternet';
    r.style.cursor = 'pointer';
    r.onclick = function () { ylDene().then(function () { bildir(YL.yol === 'yerel' ? '⚡ Ev / dükkân Wi-Fi\'si: veriler laptoptan doğrudan geliyor (en hızlı yol).' : '🌐 İnternet: veriler internet üzerinden geliyor. Ev / dükkân Wi-Fi\'sine girince kendiliğinden hızlı yola geçer.'); }); };
  }
  document.addEventListener('depo-yol', function () { yolRozet(); });
  function yolBaslat(d) {
    if (d.yerel_koken) { YL.y = d.yerel_koken; try { localStorage.setItem('depo_yerel_koken', d.yerel_koken); } catch (e) {} }
    if (d.tunel_koken && YL.y && location.origin === YL.y && d.tunel_koken !== location.origin) {      /* 1.1'den kalan: sayfa ev ağı adresinde açıksa bir kez internet adresine taşınır */
      location.replace(d.tunel_koken + '/' + location.hash); return;
    }
    yolRozet(d); ylDene();
  }
  document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'visible') { ylDene(); surumBak(); } });
  /* 1.4.1: laptopta yeni sürüm konunca telefondaki sayfa kendini yeniler (dikte, yazma ya da kaydedilmemiş iş yokken) */
  var ILK_SURUM = null;
  function surumBak() {
    fetch('/saglik', { cache: 'no-store', credentials: 'same-origin' }).then(function (r) { return r.json(); }).then(function (j) {
      if (!j || !j.surum) return;
      if (ILK_SURUM === null) { ILK_SURUM = j.surum; return; }
      if (j.surum === ILK_SURUM) return;
      var ae = document.activeElement, yaziyor = ae && (ae.isContentEditable || /INPUT|TEXTAREA/.test(ae.tagName));
      var dk_ = $('#yzCanli');
      if ((dk_ && !dk_.hidden) || yaziyor || KUYRUK_SAYI > 0 || document.querySelector('.perde') || (NOT && NOT.satirlar && NOT.satirlar.some(function (x) { return x._z; }))) return;      /* sonra yeniden denenir */
      try { if (Date.now() - Number(sessionStorage.getItem('depo_yenilendi') || 0) < 600000) return; sessionStorage.setItem('depo_yenilendi', String(Date.now())); } catch (e) {}
      location.reload();
    }).catch(function () {});
  }
  surumBak(); setInterval(surumBak, 120000);
  window.addEventListener('online', function () { ylDene(); });
  window.addEventListener('offline', function () { ylTunele(); });
  try { if (navigator.connection && navigator.connection.addEventListener) navigator.connection.addEventListener('change', function () { ylTunele(); setTimeout(ylDene, 800); }); } catch (e) {}
  setInterval(function () { if (document.visibilityState === 'visible') ylDene(); }, 60000);

  // ------------------------------------------------------------ açılış
  temaDugme();
  api('GET', '/api/gorunum').then(function (j) { GORUNUM = Object.assign({ gizli: [] }, j.gorunum || {}); gizlilikUygula(); }).catch(function () {});
  api('GET', '/api/durum').then(function (d) {
    if ((d.rol || 'yonetici') !== ROL) { ROL = d.rol; yonlendir(); }      // 1.6: üye — menüde blog / yedek yok
    if (ROL === 'uye') { $('#markaAlt').textContent = d.kul; $('#yanAlt').innerHTML = 'Alanım<br>' + alanYazi(d); }
    yolBaslat(d);
    if (d.disk_uyari && d.disk_uyari.length) bildir('⚠ ' + d.disk_uyari.map(function (u) { return u.ad + ' %' + u.yuzde + ' dolu'; }).join(' · '), true);
    bildirimDurum().then(function (b) { if (b.abone) swKayit().catch(function () {}); });      // servis çalışanı güncel kalsın
    if (d.disk) $('#yanAlt').innerHTML = '10 TB disk<div class="disk-cubuk"><i style="width:' + Math.round(d.disk.dolu / d.disk.toplam * 100) + '%"></i></div>' + boyutYaz(d.disk.bos) + ' boş';
    gizlilikUygula();
  }).catch(hataGoster);
  yonlendir();
})();
