/* 2.3 — Rakam, para, tarih, saat, telefon ve birimleri seslendirmeden önce Türkçe okunuşuna çevirir.
   Asıl bilgisayardaki bilgin_ekip/okunus.py ile AYNI kurallar; ikisi aynı örneklerle sınanır (testler/okunus). */
(function (kok) {
  'use strict';
  var B = ['', 'bir', 'iki', 'üç', 'dört', 'beş', 'altı', 'yedi', 'sekiz', 'dokuz'], O = ['', 'on', 'yirmi', 'otuz', 'kırk', 'elli', 'altmış', 'yetmiş', 'seksen', 'doksan'],
    G = ['', 'bin', 'milyon', 'milyar', 'trilyon'], AY = ['', 'ocak', 'şubat', 'mart', 'nisan', 'mayıs', 'haziran', 'temmuz', 'ağustos', 'eylül', 'ekim', 'kasım', 'aralık'];
  var BIRIM = { 'km/sa': 'kilometre saat', 'km/h': 'kilometre saat', km: 'kilometre', cm: 'santimetre', mm: 'milimetre', 'm²': 'metrekare', m2: 'metrekare', 'm³': 'metreküp', m3: 'metreküp', kg: 'kilogram', gr: 'gram', mg: 'miligram', lt: 'litre', ml: 'mililitre', GB: 'gigabayt', MB: 'megabayt', KB: 'kilobayt', TB: 'terabayt', kWh: 'kilovat saat', kW: 'kilovat', dk: 'dakika', sn: 'saniye', '°C': 'derece', '°': 'derece' };
  var L = ['lira', 'kuruş'], S = ['dolar', 'sent'], E = ['avro', 'sent'], PARA = { TL: L, '₺': L, TRY: L, lira: L, $: S, USD: S, '€': E, EUR: E };
  var KISA = { 'vb.': 've benzeri', 'vs.': 'vesaire', 'örn.': 'örneğin', 'Örn.': 'Örneğin', 'bkz.': 'bakınız', 'Dr.': 'Doktor', 'Av.': 'Avukat', 'Sn.': 'Sayın', 'No.': 'numara', 'Tel.': 'telefon', 'A.Ş.': 'anonim şirketi', 'Ltd.': 'limited', 'Şti.': 'şirketi', KDV: 'ka de ve', TC: 'te ce', SGK: 'se ge ka', PDF: 'pe de fe' };
  var H = 'A-Za-z0-9_çğıöşüÇĞİÖŞÜâîûÂÎÛ', EK = "(['’][a-zçğıöşü]+)?", SAYI = '\\d{1,3}(?:\\.\\d{3})+(?:,\\d+)?|\\d+(?:[.,]\\d+)?';
  function kac(s) { return s.replace(/[.*+?^${}()|[\]\\\/]/g, '\\$&'); }
  function sayi(n) {
    n = Math.trunc(Number(n)); if (n === 0) return 'sıfır'; if (n < 0) return 'eksi ' + sayi(-n);
    if (n >= 1e15) return String(n).split('').map(sayi).join(' ');
    var l = [], g = 0;
    while (n) { var u = n % 1000; n = Math.floor(n / 1000);
      if (u) { var y = Math.floor(u / 100), k = u % 100, p = []; if (y > 1) p.push(B[y]); if (y) p.push('yüz'); if (O[Math.floor(k / 10)]) p.push(O[Math.floor(k / 10)]); if (B[k % 10]) p.push(B[k % 10]);
        if (g === 1 && u === 1) p = []; if (g) p.push(G[g]); l.unshift(p.join(' ')); }
      g++; }
    return l.join(' ');
  }
  function oku(t) { t = t.trim(); var i;
    if ((i = t.indexOf(',')) >= 0) return [Number(t.slice(0, i).replace(/\./g, '') || 0), t.slice(i + 1)];
    if (/^\d{1,3}(\.\d{3})+$/.test(t)) return [Number(t.replace(/\./g, '')), ''];
    if ((i = t.indexOf('.')) >= 0) return [Number(t.slice(0, i)), t.slice(i + 1)];
    return [Number(t), '']; }
  function ondalik(t) { var a = oku(t), k = a[1]; if (!k || !k.replace(/0/g, '')) return sayi(a[0]); var s = k.match(/^0*/)[0].length; return sayi(a[0]) + ' virgül ' + Array(s + 1).join('sıfır ') + sayi(k); }
  function para(t, b) { var a = oku(t), k = a[1], c = PARA[b]; if (k && k.length > 2) return ondalik(t) + ' ' + c[0]; var n = k ? Number((k + '0').slice(0, 2)) : 0, l = []; if (a[0] || !n) l.push(sayi(a[0]) + ' ' + c[0]); if (n) l.push(sayi(n) + ' ' + c[1]); return l.join(' '); }
  function basamak(r) { var s = r.match(/^0*/)[0].length, l = Array(s).fill('sıfır'); if (s < r.length) l.push(sayi(r)); return l.join(' '); }
  function ek(x) { return (x || '').replace(/['’]/g, ''); }
  var SON = { bir: 'birinci', iki: 'ikinci', 'üç': 'üçüncü', 'dört': 'dördüncü', 'beş': 'beşinci', 'altı': 'altıncı', yedi: 'yedinci', sekiz: 'sekizinci', dokuz: 'dokuzuncu', on: 'onuncu', yirmi: 'yirminci', otuz: 'otuzuncu', 'kırk': 'kırkıncı', elli: 'ellinci', 'altmış': 'altmışıncı', 'yetmiş': 'yetmişinci', seksen: 'sekseninci', doksan: 'doksanıncı', 'sıfır': 'sıfırıncı' };
  function sira(n) { var a = sayi(n).split(' '); a[a.length - 1] = SON[a[a.length - 1]]; return a.join(' '); }
  function uzunluk(a, b) { return b.length - a.length; }
  function cevir(m) {
    m = String(m == null ? '' : m).replace(/\r/g, '').replace(/```[\s\S]*?```/g, ' ').replace(/!?\[([^\]]*)\]\([^)]*\)/g, '$1').replace(/https?:\/\/\S+/g, ' bağlantı ')
      .replace(/^[ \t]*\|?[ \t:|-]{3,}\|?[ \t]*$/gm, '').replace(/^\s{0,3}#{1,6}\s*/gm, '').replace(/^\s*[-*•·]\s+/gm, '').replace(/[*_`]{1,3}(?=\S)|(?<=\S)[*_`]{1,3}/g, '')
      .replace(/^[ \t]*\|[ \t]*|[ \t]*\|[ \t]*$/gm, '').replace(/[ \t]*\|[ \t]*/g, ', ').replace(/[\u{1F000}-\u{1FAFF}\u2600-\u27BF\uFE0F]/gu, '');
    Object.keys(KISA).forEach(function (a) { m = m.replace(new RegExp('(?<![' + H + '])' + kac(a) + (a.slice(-1) === '.' ? '' : '(?![' + H + '])'), 'g'), KISA[a]); });
    m = m.replace(/(?<![\d.,])\d{1,3}(?:[ \u00a0]\d{3})+(?=\s?(?:TL|₺|lira|adet|kg)(?![A-Za-zçğıöşü]))/g, function (x) { return x.replace(/\s/g, ''); });
    m = m.replace(/(?<![\d.,])(\+90|0)[\s(-]*([2-58]\d{2})[\s)-]*(\d{3})[\s-]*(\d{2})[\s-]*(\d{2})(['’][a-zçğıöşü]+)?(?!\d)/g, function (_, a, b, c, d, e, f) { return (a === '+90' ? 'artı doksan' : 'sıfır') + ' ' + [b, c, d, e].map(basamak).join(', ') + ek(f); });
    m = m.replace(/(?<![A-Za-z0-9_])TR\s?(\d{2}(?:\s?\d{4}){5}\s?\d{2})(?!\d)/g, function (_, a) { return 'te re ' + a.match(/\d{2}/g).map(basamak).join(', '); });
    m = m.replace(/\s?×\s?|(?<=\d)\s?x\s?(?=\d)/g, ' çarpı ').replace(new RegExp('(?<![' + H + '.,)])[-−](?=\\d)', 'g'), 'eksi ');
    m = m.replace(/(?<![\d.,])(\d{1,2})[./-](\d{1,2})[./-]((?:19|20)\d{2})(['’][a-zçğıöşü]+)?(?!\d)/g, function (t, g, a, y, e) { return +g >= 1 && +g <= 31 && +a >= 1 && +a <= 12 ? sayi(g) + ' ' + AY[+a] + ' ' + sayi(y) + ek(e) : t; });
    m = m.replace(/(?<!\d)((?:19|20)\d{2})-(\d{2})-(\d{2})(?!\d)/g, function (t, y, a, g) { return +a >= 1 && +a <= 12 ? sayi(g) + ' ' + AY[+a] + ' ' + sayi(y) : t; });
    function saat(t, s, d, e) { s = +s; d = +d; if (s > 23 || d > 59) return t; return sayi(s) + (d ? ' ' + (d < 10 ? 'sıfır ' : '') + sayi(d) : s === 0 ? ' sıfır sıfır' : '') + ek(e); }
    m = m.replace(/(?<![\d.,:])(\d{1,2}:\d{2})\s?[–-]\s?(\d{1,2}:\d{2})(?![\d:])/g, '$1 ile $2 arası').replace(/(?<![\d.,:])(\d{1,2}):(\d{2})(['’][a-zçğıöşü]+)?(?![\d:])/g, saat).replace(/(?<=saat )(\d{1,2})\.(\d{2})(['’][a-zçğıöşü]+)?(?![\d.])/gi, saat);
    m = m.replace(new RegExp('%\\s?(' + SAYI + ')' + EK, 'g'), function (_, a, e) { return 'yüzde ' + ondalik(a) + ek(e); }).replace(new RegExp('(?<![' + H + '.,])(' + SAYI + ')\\s?%', 'g'), function (_, a) { return 'yüzde ' + ondalik(a); });
    m = m.replace(new RegExp('(?<![' + H + '.,])(' + SAYI + ')\\s?(' + Object.keys(PARA).sort(uzunluk).map(kac).join('|') + ')(?![' + H + '])' + EK, 'g'), function (_, a, b, e) { return para(a, b) + ek(e); });
    m = m.replace(new RegExp('([$€₺])\\s?(' + SAYI + ')(?!\\d)', 'g'), function (_, b, a) { return para(a, b); });
    m = m.replace(new RegExp('(?<![' + H + '.,])(' + SAYI + ')\\s?(' + Object.keys(BIRIM).sort(uzunluk).map(kac).join('|') + ')(?![' + H + '])' + EK, 'g'), function (_, a, b, e) { return ondalik(a) + ' ' + BIRIM[b] + ek(e); });
    m = m.replace(/(?<![\d.,-])(\d{1,4})\s?[–-]\s?(\d{1,4})(?![\d.,-]\d|\d)/g, function (t, a, b) { return +a < +b ? sayi(a) + ' ile ' + sayi(b) + ' arası' : t; });
    m = m.replace(/(?<![\d.,\/])(\d{1,4})\/(\d{1,4})(?![\d\/])/g, '$1 bölü $2').replace(/(?<=[A-Za-zÇĞİÖŞÜçğıöşü])(?=\d)|(?<=\d)(?=[A-Za-zÇĞİÖŞÜçğıöşü])/g, ' ');
    m = m.replace(new RegExp('(?<![' + H + '.,])(\\d{1,2})\\.(?=\\s+[a-zçğıöşü])', 'g'), function (_, a) { return sira(a); });
    m = m.replace(/(?<![\d.,])(?:\d{10,}|0\d{3,})(?![\d.,]\d|\d)/g, function (r) { return r.match(/\d{1,3}/g).map(basamak).join(', '); });
    m = m.replace(new RegExp('(' + SAYI + ')' + EK, 'g'), function (_, a, e) { return ondalik(a) + ek(e); });
    return m.replace(/[ \t]{2,}/g, ' ').replace(/[ \t]+([,.;:!?])/g, '$1').replace(/^[, \t]+|[, \t]+$/gm, '').replace(/\n{2,}/g, '\n').trim();
  }
  kok.Okunus = { cevir: function (m) { try { return cevir(m); } catch (e) { return String(m || ''); } }, sayi: sayi };
})(typeof window !== 'undefined' ? window : globalThis);
