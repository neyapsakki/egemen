/* Bilgin Kaydet 1.0 — sayfanın üstündeki 📝 düğmesi, not seçimi, «bir kısmını seç», önizleme / düzenleme ve kaydetme.
   İşletme sahibi 20.12.2026: «Seçtiğim yazı ve resimler birebir, birkaç tıkla gitsin; göndermeden önce istemediğim kelimeleri,
   yerleri çıkarabileyim.» Arayüz sayfanın stillerinden etkilenmesin diye kapalı gölge DOM içinde durur. */
(function () {
  'use strict';
  if (window.top !== window || window.__bilginKaydet) return;
  window.__bilginKaydet = true;

  var DEPO_SITESI = /^(blog|ev-blog)\.bilgin\.biz\.tr$/.test(location.hostname);
  var EN_COK_PARCA = 300, EN_COK_RESIM = 30;
  var BLOK = { ADDRESS: 1, ARTICLE: 1, ASIDE: 1, BLOCKQUOTE: 1, DETAILS: 1, DIALOG: 1, DD: 1, DIV: 1, DL: 1, DT: 1, FIELDSET: 1, FIGCAPTION: 1,
    FIGURE: 1, FOOTER: 1, FORM: 1, H1: 1, H2: 1, H3: 1, H4: 1, H5: 1, H6: 1, HEADER: 1, HGROUP: 1, HR: 1, LI: 1, MAIN: 1, NAV: 1, OL: 1,
    P: 1, PRE: 1, SECTION: 1, TABLE: 1, UL: 1, TR: 1, TD: 1, TH: 1, TBODY: 1, THEAD: 1, TFOOT: 1, CAPTION: 1, SUMMARY: 1 };
  var ATLA = { SCRIPT: 1, STYLE: 1, NOSCRIPT: 1, TEMPLATE: 1, SVG: 1, CANVAS: 1, BUTTON: 1, INPUT: 1, SELECT: 1, TEXTAREA: 1, OPTION: 1,
    IFRAME: 1, OBJECT: 1, EMBED: 1, AUDIO: 1, VIDEO: 1, MAP: 1, HEAD: 1, LINK: 1, META: 1 };
  var TAMAMINDA_ATLA = { NAV: 1, HEADER: 1, FOOTER: 1, ASIDE: 1, FORM: 1 };
  var SECILEBILIR = 'p,h1,h2,h3,h4,h5,h6,li,blockquote,pre,figure,table,dt,dd,figcaption';

  function msg(o) { return browser.runtime.sendMessage(o).catch(function (e) { return { hata: 'Eklenti cevap vermedi: ' + (e && e.message || e) }; }); }
  function h(t) { return String(t == null ? '' : t).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function temiz(t) { return String(t || '').replace(/[ \t\f\v\u00a0\u200b]+/g, ' ').replace(/ *\n */g, '\n').replace(/\n{3,}/g, '\n\n').trim(); }

  // ------------------------------------------------------------ arayüz kabı (sayfanın yakınlaştırmasına göre hep aynı boyda)
  var kok = document.createElement('div');
  kok.setAttribute('data-bilgin-kaydet', '');
  kok.style.cssText = 'all:initial;position:fixed;left:0;top:0;width:0;height:0;z-index:2147483646;';
  var gd = kok.attachShadow({ mode: 'closed' });
  gd.innerHTML = '<style>' + [
    ':host{all:initial}',
    '.kat{position:fixed;left:0;top:0;transform-origin:0 0;pointer-events:none;font:15px/1.45 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:#1b2430;-webkit-text-size-adjust:100%}',
    '.kat *{box-sizing:border-box}',
    '.dg{position:absolute;right:14px;bottom:96px;width:48px;height:48px;border-radius:50%;border:0;background:#1d4ed8;color:#fff;box-shadow:0 4px 14px rgba(0,0,0,.28);display:flex;align-items:center;justify-content:center;pointer-events:auto;opacity:.92;padding:0;-webkit-tap-highlight-color:transparent}',
    '.dg svg{width:24px;height:24px}',
    '.perde{position:absolute;inset:0;background:rgba(10,16,28,.42);pointer-events:auto}',
    '.sy{position:absolute;left:0;right:0;bottom:0;max-height:88%;display:flex;flex-direction:column;background:#fff;border-radius:16px 16px 0 0;box-shadow:0 -6px 24px rgba(0,0,0,.22);pointer-events:auto;padding-bottom:env(safe-area-inset-bottom,0px)}',
    '.ust{display:flex;align-items:center;gap:8px;padding:12px 14px 8px;border-bottom:1px solid #e3e7ee}',
    '.ust b{font-size:16px;flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}',
    '.ic{overflow:auto;padding:10px 14px 12px;min-height:0;flex:1}',
    '.alt{display:flex;gap:8px;padding:10px 14px 12px;border-top:1px solid #e3e7ee;flex-wrap:wrap}',
    'button{font:inherit;cursor:pointer;-webkit-tap-highlight-color:transparent}',
    '.d{border:1px solid #cfd6e1;background:#fff;color:#1b2430;border-radius:10px;padding:9px 14px;font-weight:600;min-height:42px}',
    '.d.ana{background:#1d4ed8;border-color:#1d4ed8;color:#fff}',
    '.d.genis{width:100%;text-align:left;display:flex;align-items:center;gap:10px;margin:6px 0}',
    '.d.genis small{display:block;font-weight:400;color:#5b6576;font-size:13px}',
    '.d[disabled]{opacity:.55}',
    '.x{border:0;background:transparent;color:#5b6576;width:40px;height:40px;border-radius:10px;font-size:22px;line-height:1}',
    '.esnek{flex:1}',
    '.not{display:flex;align-items:center;gap:8px;padding:10px 12px;border:1px solid #cfd6e1;border-radius:12px;margin:2px 0 8px;width:100%;background:#f6f8fb;text-align:left;color:#1b2430}',
    '.not span{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-weight:600}',
    '.not small{color:#5b6576;font-weight:400}',
    '.soluk{color:#5b6576;font-size:13px}',
    '.uyari{background:#fff7e6;border:1px solid #f0c36d;color:#6b4a00;border-radius:10px;padding:8px 10px;font-size:13px;margin:6px 0}',
    '.girdi{width:100%;border:1px solid #cfd6e1;border-radius:10px;padding:9px 11px;font:inherit;color:#1b2430;background:#fff}',
    '.liste button{display:flex;align-items:center;gap:8px;width:100%;text-align:left;background:none;border:0;border-bottom:1px solid #eef1f5;padding:11px 4px;color:#1b2430}',
    '.liste button span{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}',
    '.liste button.secili span{font-weight:700;color:#1d4ed8}',
    '.parca{border:1px solid #e3e7ee;border-radius:12px;margin:0 0 8px;background:#fff}',
    '.parca .pu{display:flex;align-items:center;gap:6px;padding:4px 4px 0 10px}',
    '.cip{border:1px solid #cfd6e1;border-radius:999px;padding:2px 10px;font-size:12px;color:#3b4555;background:#f6f8fb}',
    '.parca textarea{width:100%;border:0;resize:none;padding:4px 10px 10px;font:inherit;color:#1b2430;background:transparent;min-height:40px;overflow:hidden}',
    '.parca.h textarea{font-weight:700;font-size:17px}',
    '.parca img{display:block;max-width:100%;max-height:190px;margin:4px 10px 10px;border-radius:8px;object-fit:contain}',
    '.serit{position:absolute;left:8px;right:8px;bottom:12px;background:#10213f;color:#fff;border-radius:14px;padding:10px;display:flex;gap:8px;align-items:center;flex-wrap:wrap;pointer-events:auto;box-shadow:0 6px 20px rgba(0,0,0,.35)}',
    '.serit p{margin:0 0 4px;width:100%;font-size:13px;color:#d6def0}',
    '.serit .d{background:#1c3360;border-color:#36508a;color:#fff}',
    '.serit .d.ana{background:#22c55e;border-color:#22c55e;color:#06210f}',
    '.tost{position:absolute;left:12px;right:12px;bottom:160px;background:#10213f;color:#fff;border-radius:12px;padding:11px 14px;font-size:14px;pointer-events:auto;box-shadow:0 6px 20px rgba(0,0,0,.3)}',
    '.tost.hata{background:#9b1c1c}',
    '@media (prefers-color-scheme: dark){.sy{background:#151b24;color:#e7ebf2}.ust,.alt{border-color:#2a3342}.d{background:#1d2532;border-color:#354155;color:#e7ebf2}.d.ana{background:#3b6cf6;border-color:#3b6cf6}',
    '.not{background:#1d2532;border-color:#354155;color:#e7ebf2}.girdi{background:#0f141c;border-color:#354155;color:#e7ebf2}.liste button{color:#e7ebf2;border-color:#232c3a}',
    '.parca{background:#1a212c;border-color:#2a3342}.parca textarea{color:#e7ebf2}.cip{background:#1d2532;border-color:#354155;color:#c4ccd9}.soluk,.not small,.d.genis small{color:#9aa5b7}',
    '.uyari{background:#3a2c0b;border-color:#7a5b16;color:#f3d79b}.kat{color:#e7ebf2}}'
  ].join('') + '</style><div class="kat"></div>';
  var kat = gd.querySelector('.kat');
  var SIMGE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5M9 12h7M9 16h5"/></svg>';

  function yerlestir() {
    var v = window.visualViewport, k = 1, x = 0, y = 0, w = innerWidth, hh = innerHeight;
    if (v) { k = Math.min(4, Math.max(0.25, 1 / (v.scale || 1))); x = v.offsetLeft; y = v.offsetTop; w = v.width; hh = v.height; }
    kat.style.left = x + 'px'; kat.style.top = y + 'px';
    kat.style.width = (w / k) + 'px'; kat.style.height = (hh / k) + 'px';
    kat.style.transform = 'scale(' + k + ')';
  }
  var yz = 0;
  function yerlestirSonra() { if (!yz) yz = requestAnimationFrame(function () { yz = 0; yerlestir(); }); }
  if (window.visualViewport) { visualViewport.addEventListener('resize', yerlestirSonra); visualViewport.addEventListener('scroll', yerlestirSonra); }
  addEventListener('resize', yerlestirSonra);

  function ekle() { if (!kok.isConnected) (document.body || document.documentElement).appendChild(kok); yerlestir(); }

  // ------------------------------------------------------------ durum
  var DURUM = { bagli: false, secili_not: null, dugme_gizli: false, bekleyen: 0, sorunlu: [] };
  var gizliSiteler = [];
  var dg = null, acik = null, secimModu = null, sonSecim = null;

  function dugmeCiz() {
    var gizle = DEPO_SITESI || DURUM.dugme_gizli || gizliSiteler.indexOf(location.hostname) >= 0 || acik || secimModu;
    if (gizle) { if (dg) { dg.remove(); dg = null; } return; }
    if (dg) return;
    ekle();
    dg = document.createElement('button');
    dg.className = 'dg'; dg.title = 'Bilgin Kaydet'; dg.setAttribute('aria-label', 'Bilgin Kaydet: notuma kaydet'); dg.innerHTML = SIMGE;
    var dokundu = false;
    dg.addEventListener('touchstart', function (e) { e.preventDefault(); dokundu = true; }, { passive: false });   /* seçili yazı silinmesin */
    dg.addEventListener('touchend', function (e) { e.preventDefault(); if (dokundu) { dokundu = false; panelAc(); } }, { passive: false });
    dg.addEventListener('mousedown', function (e) { e.preventDefault(); });
    dg.addEventListener('click', function () { panelAc(); });
    kat.appendChild(dg);
  }
  function durumYenile() {
    return Promise.all([msg({ tip: 'durum' }), browser.storage.local.get('gizli_siteler')]).then(function (r) {
      if (r[0] && !r[0].hata) DURUM = r[0];
      gizliSiteler = (r[1] && r[1].gizli_siteler) || [];
      dugmeCiz();
    });
  }
  browser.storage.onChanged.addListener(function () { durumYenile(); });

  /* Seçili yazı: düğmeye dokununca seçim kaybolabilir; son seçim 10 dk saklanır. */
  document.addEventListener('selectionchange', function () {
    if (acik || secimModu) return;
    var s = document.getSelection();
    if (!s || s.isCollapsed || !s.rangeCount) return;
    var t = s.toString().trim();
    if (!t) return;
    var l = [];
    for (var i = 0; i < s.rangeCount; i++) l.push(s.getRangeAt(i).cloneRange());
    sonSecim = { araliklar: l, metin: t, zaman: Date.now() };
  });
  function seciliYazi() {
    var s = document.getSelection();
    if (s && !s.isCollapsed && s.toString().trim()) {
      var l = []; for (var i = 0; i < s.rangeCount; i++) l.push(s.getRangeAt(i).cloneRange());
      return { araliklar: l, metin: s.toString().trim() };
    }
    if (sonSecim && Date.now() - sonSecim.zaman < 600000) return sonSecim;
    return null;
  }

  // ------------------------------------------------------------ sayfadan parça çıkarma (birebir: sıra, başlık, madde, resim)
  function gizliMi(el) {
    if (!el.isConnected) return el.hidden;
    if (el.hidden || el.getAttribute('aria-hidden') === 'true') return true;
    var s = getComputedStyle(el);
    return s.display === 'none' || s.visibility === 'hidden';
  }
  function srcsetSec(ss) {
    var enIyi = null, fark = 1e9;
    String(ss || '').split(/,\s+(?=\S)/).forEach(function (p) {
      var a = p.trim().split(/\s+/), u = a[0], d = a[1] || '1x', g = /w$/.test(d) ? parseInt(d, 10) : parseFloat(d) * 800;
      if (!u) return;
      var f = Math.abs((g || 800) - 1400);
      if (f < fark) { fark = f; enIyi = u; }
    });
    return enIyi;
  }
  function resimAdresi(img) {
    var a = [img.currentSrc, img.getAttribute('src'), img.getAttribute('data-src'), img.getAttribute('data-original'), img.getAttribute('data-lazy-src'),
      img.getAttribute('data-url'), srcsetSec(img.getAttribute('srcset')), srcsetSec(img.getAttribute('data-srcset'))];
    if (img.parentNode && img.parentNode.tagName === 'PICTURE') {
      var kaynak = img.parentNode.querySelector('source[srcset]');
      if (kaynak) a.splice(2, 0, srcsetSec(kaynak.getAttribute('srcset')));
    }
    for (var i = 0; i < a.length; i++) {
      var u = a[i];
      if (!u) continue;
      if (/^data:/i.test(u) && u.length < 400) continue;        /* tembel yükleme yer tutucusu */
      try { u = new URL(u, document.baseURI).href; } catch (e) { continue; }
      if (/^(https?|data|blob):/i.test(u) && !/\.svg(\?|#|$)/i.test(u) && !/^data:image\/svg/i.test(u)) return u;
    }
    return null;
  }
  function kucukResim(img) {
    var w = img.naturalWidth || parseInt(img.getAttribute('width'), 10) || 0, hh = img.naturalHeight || parseInt(img.getAttribute('height'), 10) || 0;
    return (w && w < 48 && hh && hh < 48) || (w === 1 && hh === 1);
  }

  function parcala(kokEl, sec) {
    sec = sec || {};
    var out = [], tampon = '', bicim = 'p', resimler = {};
    function bosalt() {
      var t = temiz(tampon);
      if (t) out.push({ tur: 'yazi', bicim: bicim, metin: t });
      tampon = ''; bicim = 'p';
    }
    function resim(img) {
      if (sec.tamami && kucukResim(img)) return;
      var u = resimAdresi(img);
      if (!u || resimler[u]) return;
      resimler[u] = 1;
      bosalt();
      out.push({ tur: 'resim', src: u, aciklama: temiz(img.getAttribute('alt') || img.getAttribute('title') || '') });
    }
    function tablo(t) {
      var satirlar = [];
      t.querySelectorAll('tr').forEach(function (tr) {
        var h_ = [];
        tr.querySelectorAll('th,td').forEach(function (c) { h_.push(temiz(c.textContent).replace(/\n+/g, ' ')); });
        if (h_.join('').trim()) satirlar.push(h_.join(' | '));
      });
      if (satirlar.length) out.push({ tur: 'yazi', bicim: 'p', metin: satirlar.join('\n') });
      t.querySelectorAll('img').forEach(resim);
    }
    function gez(n) {
      if (n.nodeType === 3) { tampon += n.nodeValue; return; }
      if (n.nodeType !== 1 && n.nodeType !== 11) return;
      if (n.nodeType === 1) {
        var ad = n.tagName.toUpperCase();
        if (ATLA[ad] || n === kok) return;
        if (sec.tamami && TAMAMINDA_ATLA[ad]) return;
        if (sec.canli && gizliMi(n)) return;
        if (ad === 'BR') { tampon += '\n'; return; }
        if (ad === 'IMG') { resim(n); return; }
        if (ad === 'HR') { bosalt(); return; }
        if (/^H[1-6]$/.test(ad)) { bosalt(); var t = temiz(n.textContent); if (t) out.push({ tur: 'yazi', bicim: 'h', metin: t }); n.querySelectorAll('img').forEach(resim); return; }
        if (ad === 'PRE') { bosalt(); var p = String(n.textContent || '').replace(/\s+$/, ''); if (p.trim()) out.push({ tur: 'yazi', bicim: 'p', metin: p }); return; }
        if (ad === 'TABLE') { bosalt(); tablo(n); return; }
        if (ad === 'LI') {
          bosalt(); bicim = 'li';
          for (var c = n.firstChild; c; c = c.nextSibling) gez(c);
          bosalt(); return;
        }
        if (BLOK[ad]) {
          bosalt();
          for (var d = n.firstChild; d; d = d.nextSibling) gez(d);
          bosalt(); return;
        }
      }
      for (var e = n.firstChild; e; e = e.nextSibling) gez(e);
    }
    gez(kokEl);
    bosalt();
    return out;
  }

  function seciliYazidanParcalar(s) {
    var out = [];
    s.araliklar.forEach(function (r) {
      var kap = document.createElement('div');
      kap.appendChild(r.cloneContents());
      var l = parcala(kap, {});
      var ata = r.commonAncestorContainer.nodeType === 1 ? r.commonAncestorContainer : r.commonAncestorContainer.parentElement;
      if (l.length === 1 && l[0].tur === 'yazi' && ata) {
        if (ata.closest('h1,h2,h3,h4,h5,h6')) l[0].bicim = 'h';
        else if (ata.closest('li')) l[0].bicim = 'li';
      }
      out = out.concat(l);
    });
    return out;
  }

  function anaIcerik() {
    var adaylar = Array.prototype.slice.call(document.querySelectorAll('article, main, [role="main"], #content, .content, .post, .entry-content, .article-body'));
    var enIyi = null, puan = 0;
    adaylar.forEach(function (a) {
      if (gizliMi(a)) return;
      var p = 0;
      a.querySelectorAll('p').forEach(function (x) { p += Math.min(400, (x.textContent || '').trim().length); });
      if (p > puan) { puan = p; enIyi = a; }
    });
    if (!enIyi || puan < 300) {        /* en çok paragraf yazısı taşıyan kap */
      var sayac = new Map();
      document.querySelectorAll('p').forEach(function (x) {
        var u = (x.textContent || '').trim().length; if (u < 40) return;
        var a = x.parentElement; if (!a) return;
        sayac.set(a, (sayac.get(a) || 0) + u);
        if (a.parentElement) sayac.set(a.parentElement, (sayac.get(a.parentElement) || 0) + u / 2);
      });
      sayac.forEach(function (v, k) { if (v > puan) { puan = v; enIyi = k; } });
    }
    return enIyi || document.body;
  }

  // ------------------------------------------------------------ bildirim
  var tostZ = 0, tostEl = null;
  function tost(m, hata, sure) {
    ekle();
    if (tostEl) tostEl.remove();
    tostEl = document.createElement('div');
    tostEl.className = 'tost' + (hata ? ' hata' : '');
    tostEl.textContent = m;
    tostEl.onclick = function () { tostEl.remove(); tostEl = null; };
    kat.appendChild(tostEl);
    clearTimeout(tostZ);
    tostZ = setTimeout(function () { if (tostEl) { tostEl.remove(); tostEl = null; } }, sure || (hata ? 7000 : 3200));
  }

  // ------------------------------------------------------------ alt sayfa (panel)
  function sayfaAc(baslik, icHtml, altHtml, kur, geri) {
    kapat(true);
    ekle();
    acik = document.createElement('div');
    acik.innerHTML = '<div class="perde"></div><div class="sy" role="dialog" aria-label="Bilgin Kaydet"><div class="ust">' +
      (geri ? '<button class="x" data-geri aria-label="Geri">‹</button>' : '') + '<b></b><button class="x" data-kapat aria-label="Kapat">×</button></div>' +
      '<div class="ic">' + icHtml + '</div>' + (altHtml ? '<div class="alt">' + altHtml + '</div>' : '') + '</div>';
    acik.querySelector('.ust b').textContent = baslik;
    acik.querySelector('.perde').onclick = function () { kapat(); };
    acik.querySelector('[data-kapat]').onclick = function () { kapat(); };
    if (geri) acik.querySelector('[data-geri]').onclick = geri;
    kat.appendChild(acik);
    dugmeCiz();
    if (kur) kur(acik);
    return acik;
  }
  function kapat(sessiz) {
    if (acik) { acik.remove(); acik = null; }
    if (!sessiz) dugmeCiz();
  }

  function notSatiri() {
    var n = DURUM.secili_not;
    return '<button class="not" data-notsec><span>' + (n ? '📒 ' + h(n.baslik) : 'Not seçilmedi — dokunup seçin') + '</span><small>değiştir ›</small></button>';
  }

  function panelAc() {
    durumYenile().then(function () {
      if (!DURUM.bagli) {
        sayfaAc('Bilgin Kaydet', '<p>Bu eklenti henüz Depo\'ya bağlı değil.</p><p class="soluk">«Depo\'ya bağla»ya dokunun; açılan sayfada Depo\'ya giriş yapıp «Bağla»ya iki kez dokunun. Bir kez yapılır.</p>',
          '<button class="d ana esnek" data-bagla>Depo\'ya bağla</button>', function (a) {
            a.querySelector('[data-bagla]').onclick = function () { msg({ tip: 'bagla_ac' }); kapat(); };
          });
        return;
      }
      var s = seciliYazi();
      var ic = '<div class="soluk">Kaydedilecek not</div>' + notSatiri() +
        (s ? '<button class="d genis ana" data-yazi>✂️<span>Seçili yazıyı kaydet<small style="color:#dbe5ff">«' + h(s.metin.slice(0, 70)) + (s.metin.length > 70 ? '…' : '') + '»</small></span></button>' : '') +
        '<button class="d genis" data-kisim>👆<span>Bir kısmını seç<small>Paragraflara, resimlere dokunun; yeşil olanlar kaydedilir</small></span></button>' +
        '<button class="d genis" data-tamami>📄<span>Sayfanın tamamı<small>Önizlemede istemediklerinizi çıkarırsınız</small></span></button>' +
        '<button class="d genis" data-adres>🔗<span>Yalnız adresi kaydet<small>' + h(location.hostname) + '</small></span></button>' +
        (DURUM.bekleyen ? '<div class="uyari">📤 ' + DURUM.bekleyen + ' kayıt telefonda bekliyor; bağlantı gelince kendiliğinden gider. <button class="d" data-gonder style="min-height:32px;padding:4px 10px;margin-left:4px">Şimdi gönder</button></div>' : '') +
        (DURUM.sorunlu && DURUM.sorunlu.length ? '<div class="uyari">⚠ ' + DURUM.sorunlu.length + ' kayıt gönderilemedi. Eklenti ayarlarından bakın.</div>' : '') +
        '<p class="soluk" style="margin:10px 0 0"><button class="x" data-gizle style="width:auto;font-size:13px;height:auto;padding:4px 0;text-decoration:underline">Düğmeyi bu sitede gizle</button></p>';
      sayfaAc('Bilgin Kaydet', ic, '', function (a) {
        a.querySelector('[data-notsec]').onclick = function () { notSec(panelAc); };
        if (s) a.querySelector('[data-yazi]').onclick = function () { gerekNot(function () { onizle(seciliYazidanParcalar(s), 'Seçili yazı'); }); };
        a.querySelector('[data-kisim]').onclick = function () { gerekNot(secimBaslat); };
        a.querySelector('[data-tamami]').onclick = function () { gerekNot(function () { onizle(parcala(anaIcerik(), { canli: true, tamami: true }), 'Sayfanın tamamı'); }); };
        a.querySelector('[data-adres]').onclick = function () { gerekNot(function () { kaydet([], null); }); };
        var gn = a.querySelector('[data-gonder]');
        if (gn) gn.onclick = function () { gn.disabled = true; msg({ tip: 'simdi_gonder' }).then(function (d) { DURUM = d; tost(d.bekleyen ? 'Hâlâ bağlantı yok; ' + d.bekleyen + ' kayıt bekliyor.' : '✓ Bekleyen kayıtlar gönderildi.', !!d.bekleyen); panelAc(); }); };
        a.querySelector('[data-gizle]').onclick = function () {
          var l = gizliSiteler.concat([location.hostname]);
          browser.storage.local.set({ gizli_siteler: l }).then(function () { kapat(); tost('Düğme bu sitede gizlendi. Firefox menüsü → Eklentiler → Bilgin Kaydet ile yine açabilirsiniz; geri getirmek için eklenti ayarları.', false, 6000); });
        };
      });
    });
  }
  function gerekNot(f) {
    if (DURUM.secili_not) return f();
    notSec(function () { if (DURUM.secili_not) f(); else panelAc(); });
  }

  // ------------------------------------------------------------ not seçimi
  function notSec(sonra) {
    sayfaAc('Hangi nota kaydedilsin?', '<input class="girdi" data-ara placeholder="Notlarda ara" enterkeyhint="search">' +
      '<div class="liste" data-l><p class="soluk">Notlar getiriliyor…</p></div>',
      '<input class="girdi esnek" data-yeni placeholder="Yeni not adı" enterkeyhint="done" style="flex:1 1 160px"><button class="d ana" data-olustur>＋ Yeni not</button>',
      function (a) {
        var tum = [];
        function ciz() {
          var q = a.querySelector('[data-ara]').value.trim().toLocaleLowerCase('tr');
          var l = a.querySelector('[data-l]'); l.innerHTML = '';
          var g = tum.filter(function (n) { return !q || n.baslik.toLocaleLowerCase('tr').indexOf(q) >= 0; }).slice(0, 200);
          if (!g.length) l.innerHTML = '<p class="soluk">' + (tum.length ? 'Bulunamadı.' : 'Henüz not yok. Aşağıdan yeni not açın.') + '</p>';
          g.forEach(function (n) {
            var b = document.createElement('button');
            if (DURUM.secili_not && DURUM.secili_not.id === n.id) b.className = 'secili';
            b.innerHTML = '<span></span><small class="soluk">' + (n.sabit ? '📌 ' : '') + (n.satir_sayisi || 0) + ' satır</small>';
            b.querySelector('span').textContent = n.baslik;
            b.onclick = function () { sec(n.id, n.baslik); };
            l.appendChild(b);
          });
        }
        function sec(id, baslik) {
          msg({ tip: 'not_sec', id: id, baslik: baslik }).then(function () { DURUM.secili_not = { id: id, baslik: baslik }; sonra(); });
        }
        a.querySelector('[data-ara]').oninput = ciz;
        a.querySelector('[data-olustur]').onclick = function () {
          var ad = a.querySelector('[data-yeni]').value.trim();
          if (!ad) { a.querySelector('[data-yeni]').focus(); return tost('Yeni notun adını yazın.', true); }
          this.disabled = true; var b = this;
          msg({ tip: 'yeni_not', baslik: ad }).then(function (j) {
            b.disabled = false;
            if (!j || !j.ok) return tost((j && j.hata) || 'Not açılamadı.', true);
            sec(j.id, ad);
          });
        };
        msg({ tip: 'notlar' }).then(function (j) {
          if (!j || !j.ok) { a.querySelector('[data-l]').innerHTML = '<p class="soluk"></p>'; a.querySelector('[data-l] p').textContent = (j && j.hata) || 'Notlar getirilemedi.'; return; }
          tum = j.notlar || []; ciz();
        });
      }, sonra);
  }

  // ------------------------------------------------------------ «bir kısmını seç»: dokunulan paragraf / resim yeşil olur
  var STIL_ID = 'bilgin-kaydet-secim-stili';
  function sayfaStili(ac) {
    var s = document.getElementById(STIL_ID);
    if (ac && !s) {
      s = document.createElement('style'); s.id = STIL_ID;
      s.textContent = '.bilgin-kaydet-secili{outline:3px solid #16a34a!important;outline-offset:2px!important;background-color:rgba(22,163,74,.13)!important;border-radius:4px}' +
        'img.bilgin-kaydet-secili{opacity:.85}';
      (document.head || document.documentElement).appendChild(s);
    } else if (!ac && s) s.remove();
  }
  function secilecekOge(t) {
    if (!t || t.nodeType !== 1) t = t && t.parentElement;
    if (!t || kok.contains(t)) return null;
    if (t.tagName === 'IMG') return t.closest('figure') && (t.closest('figure').textContent || '').trim().length < 400 ? t.closest('figure') : t;
    var o = t.closest(SECILEBILIR);
    if (o) {
      if (o.tagName === 'LI' && (o.textContent || '').trim().length > 1500) o = null;
      else return o;
    }
    var e = t;
    while (e && e !== document.body && e !== document.documentElement) {
      var d = getComputedStyle(e).display;
      if ((d === 'block' || d === 'list-item' || d === 'flex' || d === 'grid' || d === 'table') && (e.textContent || '').trim()) return e;
      e = e.parentElement;
    }
    return null;
  }
  function secimBaslat() {
    kapat(true);
    sayfaStili(true);
    secimModu = { ogeler: [] };
    dugmeCiz();
    var serit = document.createElement('div');
    serit.className = 'serit';
    serit.innerHTML = '<p>Kaydetmek istediğiniz paragraflara ve resimlere dokunun (yeşil olur). Yeniden dokunursanız çıkar. Bağlantılar bu sırada açılmaz.</p>' +
      '<button class="d" data-vaz>Vazgeç</button><button class="d" data-ust disabled>Üstünü de al</button><span class="esnek"></span><button class="d ana" data-tamam disabled>Önizle (0)</button>';
    kat.appendChild(serit);
    secimModu.serit = serit;
    function sayac() {
      var n = secimModu.ogeler.length;
      serit.querySelector('[data-tamam]').textContent = 'Önizle (' + n + ')';
      serit.querySelector('[data-tamam]').disabled = !n;
      serit.querySelector('[data-ust]').disabled = !n;
    }
    function tik(e) {
      if (!secimModu) return;
      var yol = e.composedPath ? e.composedPath() : [e.target];
      if (yol.indexOf(kok) >= 0) return;
      e.preventDefault(); e.stopPropagation(); if (e.stopImmediatePropagation) e.stopImmediatePropagation();
      var o = secilecekOge(yol[0]);
      if (!o) return;
      var i = secimModu.ogeler.indexOf(o);
      if (i >= 0) { secimModu.ogeler.splice(i, 1); o.classList.remove('bilgin-kaydet-secili'); }
      else {
        /* zaten seçili bir üst öğenin içindeyse ya da içinde seçili alt öğeler varsa: birini tut */
        if (secimModu.ogeler.some(function (x) { return x.contains(o); })) return;
        secimModu.ogeler = secimModu.ogeler.filter(function (x) { if (o.contains(x)) { x.classList.remove('bilgin-kaydet-secili'); return false; } return true; });
        secimModu.ogeler.push(o); o.classList.add('bilgin-kaydet-secili');
      }
      sayac();
    }
    secimModu.tik = tik;
    addEventListener('click', tik, true);
    serit.querySelector('[data-vaz]').onclick = function () { secimBitir(); dugmeCiz(); };
    serit.querySelector('[data-ust]').onclick = function () {
      var son = secimModu.ogeler[secimModu.ogeler.length - 1];
      if (!son) return;
      var u = son.parentElement;
      while (u && u !== document.body && (u.textContent || '').trim() === (son.textContent || '').trim()) u = u.parentElement;
      if (!u || u === document.body || u === document.documentElement) return tost('Daha üstü sayfanın tamamı olur; onun için «Sayfanın tamamı»nı kullanın.');
      secimModu.ogeler = secimModu.ogeler.filter(function (x) { if (u.contains(x)) { x.classList.remove('bilgin-kaydet-secili'); return false; } return true; });
      secimModu.ogeler.push(u); u.classList.add('bilgin-kaydet-secili');
      sayac();
    };
    serit.querySelector('[data-tamam]').onclick = function () {
      var l = secimModu.ogeler.slice().sort(function (a, b) { return a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING ? -1 : 1; });
      var parcalar = [];
      l.forEach(function (o) { parcalar = parcalar.concat(o.tagName === 'IMG' ? resimParca(o) : parcala(o, { canli: true })); });
      secimBitir();
      onizle(parcalar, 'Seçtiğiniz kısımlar', secimBaslat);
    };
    sayac();
  }
  function resimParca(img) {
    var u = resimAdresi(img);
    return u ? [{ tur: 'resim', src: u, aciklama: temiz(img.getAttribute('alt') || '') }] : [];
  }
  function secimBitir() {
    if (!secimModu) return;
    removeEventListener('click', secimModu.tik, true);
    secimModu.ogeler.forEach(function (o) { o.classList.remove('bilgin-kaydet-secili'); });
    if (secimModu.serit) secimModu.serit.remove();
    secimModu = null;
    sayfaStili(false);
  }

  // ------------------------------------------------------------ önizleme / düzenleme
  var BICIM_AD = { p: 'Paragraf', h: 'Başlık', li: 'Madde' }, BICIM_SIRA = ['p', 'h', 'li'];
  function onizle(parcalar, baslik, geri) {
    parcalar = (parcalar || []).filter(function (p) { return p.tur === 'resim' || (p.metin || '').trim(); });
    var uyari = '';
    var resimSay = 0;
    parcalar = parcalar.filter(function (p) { if (p.tur !== 'resim') return true; resimSay++; return resimSay <= EN_COK_RESIM; });
    if (resimSay > EN_COK_RESIM) uyari += 'Bir kayıtta en çok ' + EN_COK_RESIM + ' resim olur; ilk ' + EN_COK_RESIM + ' resim alındı. ';
    if (parcalar.length > EN_COK_PARCA) { uyari += 'Bir kayıtta en çok ' + EN_COK_PARCA + ' parça olur; ilk ' + EN_COK_PARCA + ' parça alındı. '; parcalar = parcalar.slice(0, EN_COK_PARCA); }
    if (!parcalar.length) return tost('Kaydedilecek yazı ya da resim bulunamadı. «Bir kısmını seç» ile deneyin.', true);
    var silinen = [];
    sayfaAc(baslik + ' — önizleme', notSatiri() + '<p class="soluk" style="margin:0 0 8px">Yazıların içinde istemediğiniz kelimeleri silebilirsiniz; istemediğiniz parçayı × ile çıkarın.</p>' +
      (uyari ? '<div class="uyari">' + h(uyari) + '</div>' : '') + '<div data-l></div>',
      '<button class="d" data-md>⬇ Markdown</button><button class="d" data-geri-al hidden>↶ Geri al</button><span class="esnek"></span><button class="d ana" data-kaydet>Kaydet</button>',
      function (a) {
        var l = a.querySelector('[data-l]');
        function boyla(t) { t.style.height = 'auto'; t.style.height = (t.scrollHeight + 2) + 'px'; }
        function ciz() {
          l.innerHTML = '';
          parcalar.forEach(function (p, i) {
            var k = document.createElement('div');
            k.className = 'parca ' + (p.tur === 'resim' ? 'r' : p.bicim);
            k.innerHTML = '<div class="pu"><button class="cip" data-b></button><span class="esnek"></span><button class="x" data-sil aria-label="Bu parçayı çıkar">×</button></div>';
            var cip = k.querySelector('[data-b]');
            if (p.tur === 'resim') {
              cip.textContent = '🖼 Resim'; cip.disabled = true;
              var im = document.createElement('img'); im.src = p.src; im.alt = p.aciklama || ''; im.referrerPolicy = 'no-referrer-when-downgrade';
              k.appendChild(im);
            } else {
              cip.textContent = BICIM_AD[p.bicim] || 'Paragraf';
              cip.title = 'Dokunursanız biçim değişir (paragraf / başlık / madde)';
              cip.onclick = function () { p.bicim = BICIM_SIRA[(BICIM_SIRA.indexOf(p.bicim) + 1) % 3]; k.className = 'parca ' + p.bicim; cip.textContent = BICIM_AD[p.bicim]; };
              var t = document.createElement('textarea');
              t.value = p.metin; t.spellcheck = false;
              t.oninput = function () { p.metin = t.value; boyla(t); };
              k.appendChild(t);
              setTimeout(function () { boyla(t); }, 0);
            }
            k.querySelector('[data-sil]').onclick = function () {
              silinen.push({ i: i, p: parcalar[i] }); parcalar.splice(i, 1);
              a.querySelector('[data-geri-al]').hidden = false; ciz();
            };
            l.appendChild(k);
          });
          a.querySelector('[data-kaydet]').textContent = 'Kaydet (' + parcalar.length + ')';
          a.querySelector('[data-kaydet]').disabled = !parcalar.length;
        }
        a.querySelector('[data-geri-al]').onclick = function () {
          var s = silinen.pop(); if (!s) return;
          parcalar.splice(Math.min(s.i, parcalar.length), 0, s.p);
          this.hidden = !silinen.length; ciz();
        };
        a.querySelector('[data-md]').onclick = function () { mdIndir(parcalar); };
        a.querySelector('.not').onclick = function () { notSec(function () { onizle(parcalar, baslik, geri); }); };
        a.querySelector('[data-kaydet]').onclick = function () { kaydet(parcalar, this); };
        ciz();
      }, geri ? function () { geri(); } : panelAc);
  }

  // ------------------------------------------------------------ kaydet ve Markdown
  function blobBase64(b) {
    return new Promise(function (ok, red) { var f = new FileReader(); f.onload = function () { ok(String(f.result).split(',')[1] || ''); }; f.onerror = red; f.readAsDataURL(b); });
  }
  function gonderilecek(parcalar) {
    /* blob: resimleri yalnız sayfa açabilir: burada okunup gönderilir; ötekileri arka plan indirir */
    return Promise.all(parcalar.map(function (p) {
      if (p.tur !== 'resim') {
        var m = (p.metin || '').replace(/\r/g, '').trim();
        return Promise.resolve(m ? { bicim: p.bicim || 'p', metin: m } : null);
      }
      if (/^blob:/i.test(p.src)) {
        return fetch(p.src).then(function (r) { return r.blob(); }).then(function (b) {
          return blobBase64(b).then(function (v) { return { resim: { mime: (b.type || 'image/png').split(';')[0], veri: v, ad: 'resim' }, aciklama: p.aciklama || '' }; });
        }).catch(function () { return { bicim: 'p', metin: '[Resim alınamadı]' }; });
      }
      return Promise.resolve({ resim_src: p.src, aciklama: p.aciklama || '' });
    })).then(function (l) { return l.filter(Boolean); });
  }
  function kaydet(parcalar, dugme) {
    if (!DURUM.secili_not) return notSec(function () { kaydet(parcalar, dugme); });
    var not_ = DURUM.secili_not;
    if (dugme && dugme.tagName) { dugme.disabled = true; dugme.textContent = 'Kaydediliyor…'; }
    gonderilecek(parcalar).then(function (l) {
      return msg({ tip: 'kaydet', not_id: not_.id, not_baslik: not_.baslik, parcalar: l, kaynak: { baslik: document.title || '', adres: location.href } });
    }).then(function (j) {
      if (j && j.ok && j.bekliyor) { kapat(); tost('📤 Bağlantı yok: kayıt telefonda bekliyor, bağlantı gelince «' + not_.baslik + '» notuna kendiliğinden gider.', false, 6000); return; }
      if (j && j.ok) { kapat(); tost('✓ «' + (j.not || not_.baslik) + '» notuna kaydedildi' + (j.eklenen ? ' (' + j.eklenen + ' parça)' : ' (adres)') + '.'); return; }
      if (dugme && dugme.tagName) { dugme.disabled = false; dugme.textContent = 'Yeniden dene'; }
      tost((j && j.hata) || 'Kaydedilemedi.', true);
      if (j && j.bagsiz) durumYenile();
    });
  }
  function mdIndir(parcalar) {
    var t = new Date(), iki = function (n) { return (n < 10 ? '0' : '') + n; };
    var zaman = t.getFullYear() + '-' + iki(t.getMonth() + 1) + '-' + iki(t.getDate()) + ' ' + iki(t.getHours()) + ':' + iki(t.getMinutes());
    var md = '# ' + (document.title || location.hostname) + '\n\n' + parcalar.map(function (p) {
      if (p.tur === 'resim') return '![' + (p.aciklama || 'resim').replace(/[\[\]]/g, '') + '](' + p.src + ')';
      var m = (p.metin || '').trim();
      if (!m) return '';
      if (p.bicim === 'h') return '## ' + m.replace(/\n+/g, ' ');
      if (p.bicim === 'li') return '- ' + m.replace(/\n/g, '\n  ');
      return m;
    }).filter(Boolean).join('\n\n') + '\n\n---\n🔗 Kaynak: [' + (document.title || location.hostname).replace(/[\[\]]/g, '') + '](' + location.href + ') · ' + zaman + '\n';
    var ad = (document.title || location.hostname).replace(/[\\/:*?"<>|#%&{}$!'@+`=]+/g, ' ').replace(/\s+/g, ' ').trim().slice(0, 80) || 'sayfa';
    var a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([md], { type: 'text/markdown;charset=utf-8' }));
    a.download = ad + '.md';
    a.style.display = 'none';
    (document.body || document.documentElement).appendChild(a);
    a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 30000);
    tost('⬇ «' + a.download + '» indiriliyor.');
  }

  // ------------------------------------------------------------ başlangıç
  browser.runtime.onMessage.addListener(function (m) {
    if (m && m.tip === 'paneli_ac') { secimBitir(); panelAc(); return Promise.resolve({ ok: true }); }
    return undefined;
  });
  addEventListener('pagehide', function () { secimBitir(); });
  durumYenile();
  /* Test için (yalnız sayfa içinden, eklentinin kendi kapsamında): parçalama mantığı */
  if (window.__bilginKaydetTest) window.__bilginKaydetTest({ parcala: parcala, anaIcerik: anaIcerik, seciliYazidanParcalar: seciliYazidanParcalar, onizle: onizle, panelAc: panelAc, secimBaslat: secimBaslat, gd: gd });
})();
