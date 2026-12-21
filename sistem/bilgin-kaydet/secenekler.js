/* Bilgin Kaydet — ayarlar sayfası */
'use strict';
var $ = function (s) { return document.querySelector(s); };
function msg(o) { return browser.runtime.sendMessage(o); }
function ikiDokunus(b, soru, f) {
  var asil = b.textContent, z = 0;
  b.onclick = function () {
    if (!b.dataset.emin) { b.dataset.emin = '1'; b.textContent = soru; z = setTimeout(function () { delete b.dataset.emin; b.textContent = asil; }, 4000); return; }
    clearTimeout(z); delete b.dataset.emin; b.textContent = asil; f();
  };
}
function ciz(d) {
  $('#bag').innerHTML = d.bagli ? '<span class="rozet yesil">✓ Bağlı</span> ' : '<span class="rozet kirmizi">Bağlı değil</span>';
  if (d.bagli && d.kullanici) $('#bag').appendChild(document.createTextNode(' Kullanıcı: ' + d.kullanici));
  $('#bagla').hidden = d.bagli; $('#kaldir').hidden = !d.bagli;
  $('#not').textContent = d.secili_not ? d.secili_not.baslik : 'Henüz not seçilmedi';
  $('#dugme').checked = !d.dugme_gizli;
  $('#bekleyen').textContent = d.bekleyen ? d.bekleyen + ' kayıt telefonda bekliyor (bağlantı gelince kendiliğinden gider).' : 'Bekleyen kayıt yok.';
  $('#gonder').hidden = !d.bekleyen;
  var s = $('#sorunlu'); s.innerHTML = '';
  (d.sorunlu || []).forEach(function (x) {
    var r = document.createElement('div');
    r.innerHTML = '<div><b></b> <span class="soluk"></span></div><div class="kirmizi soluk"></div><div class="dugmeler"><button>Seçili nota gönder</button><button class="tehlike">Sil</button></div>';
    r.querySelector('b').textContent = '⚠ ' + (x.sayfa || 'Sayfa');
    r.querySelector('span').textContent = '→ ' + (x.not_baslik || '') + ' · ' + new Date(x.zaman).toLocaleString('tr-TR');
    r.querySelector('.kirmizi').textContent = x.hata || '';
    var b = r.querySelectorAll('button');
    b[0].onclick = function () { msg({ tip: 'sorunlu_tasi', id: x.id }).then(function (j) { if (j && j.hata) alertYaz(j.hata); yenile(); }); };
    ikiDokunus(b[1], 'Emin misiniz? Silmek için yine dokunun', function () { msg({ tip: 'sorunlu_sil', id: x.id }).then(ciz); });
    s.appendChild(r);
  });
}
function alertYaz(m) { $('#bekleyen').textContent = m; }
function siteler() {
  browser.storage.local.get('gizli_siteler').then(function (a) {
    var l = a.gizli_siteler || [], k = $('#siteler'); k.innerHTML = '';
    l.forEach(function (site) {
      var r = document.createElement('div'); r.className = 'satir';
      r.innerHTML = '<span></span><button>Göster</button>';
      r.querySelector('span').textContent = 'Gizli: ' + site;
      r.querySelector('button').onclick = function () { browser.storage.local.set({ gizli_siteler: l.filter(function (x) { return x !== site; }) }).then(siteler); };
      k.appendChild(r);
    });
  });
}
function yenile() { msg({ tip: 'durum' }).then(ciz); siteler(); }
$('#bagla').onclick = function () { msg({ tip: 'bagla_ac' }); };
ikiDokunus($('#kaldir'), 'Emin misiniz? Kaldırmak için yine dokunun', function () { msg({ tip: 'baglanti_kaldir' }).then(ciz); });
$('#dugme').onchange = function () { msg({ tip: 'dugme', gizli: !this.checked }); };
$('#gonder').onclick = function () { this.disabled = true; var b = this; msg({ tip: 'simdi_gonder' }).then(function (d) { b.disabled = false; ciz(d); }); };
$('#surum').textContent = 'Sürüm ' + browser.runtime.getManifest().version;
browser.storage.onChanged.addListener(yenile);
yenile();
