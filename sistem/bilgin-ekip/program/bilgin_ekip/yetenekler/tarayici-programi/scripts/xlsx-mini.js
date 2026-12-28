/* XLSX-MİNİ — tek dosyalık programlarda internetsiz Excel okuma / yazma (kitaplık gerekmez).
   await XLSXMini.oku(File|ArrayBuffer) → [{ad, satirlar:[[hücre…]]}]   (tarih hücresi Date, sayı Number, mantıksal Boolean, formülün son değeri)
   XLSXMini.yaz([{ad, satirlar, genislik?:[12,…], bicim?:{1:'para',2:'tarih'}}]) → Blob (.xlsx)      hücre {f:'SUM(B2:B9)', v:120} verilirse formül yazar */
var XLSXMini = (function () {
  'use strict';
  function b(v, i) { return v[i] | v[i + 1] << 8; } function d(v, i) { return (b(v, i) | b(v, i + 2) << 16) >>> 0; }
  async function zip(ab) {
    var v = new Uint8Array(ab), i = v.length - 22, o = {};
    while (i >= 0 && d(v, i) !== 0x06054b50) i--;
    if (i < 0) throw new Error('Bu bir Excel (.xlsx) dosyası değil');
    for (var n = b(v, i + 10), p = d(v, i + 16); n--;) {
      var yn = b(v, p + 10), bo = d(v, p + 20), al = b(v, p + 28), ad = new TextDecoder().decode(v.subarray(p + 46, p + 46 + al)), y = d(v, p + 42), s = y + 30 + b(v, y + 26) + b(v, y + 28);
      o[ad.replace(/^\//, '')] = [yn, v.subarray(s, s + bo)]; p += 46 + al + b(v, p + 30) + b(v, p + 32);
    }
    return async function (ad) { var x = o[ad]; if (!x) return null; if (!x[0]) return new TextDecoder().decode(x[1]);
      return new Response(new Blob([x[1]]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).text(); };
  }
  function xml(m) { return new DOMParser().parseFromString(m, 'application/xml'); }
  function tum(e, a) { return Array.from(e.getElementsByTagNameNS('*', a)); }
  function sut(r) { var n = 0, h = r.replace(/\d+/g, ''); for (var i = 0; i < h.length; i++) n = n * 26 + h.charCodeAt(i) - 64; return n - 1; }
  function harf(n) { var s = ''; for (n++; n; n = Math.floor((n - 1) / 26)) s = String.fromCharCode(65 + (n - 1) % 26) + s; return s; }
  function tarihMi(k) { return k && /[ymdhs]/i.test(k.replace(/"[^"]*"|\[[^\]]*\]|\\./g, '')) && !/general/i.test(k); }
  function tarih(n, e) { var t = Math.round((n - (e ? 24107 : 25569)) * 864e5); var u = new Date(t); return new Date(u.getUTCFullYear(), u.getUTCMonth(), u.getUTCDate(), u.getUTCHours(), u.getUTCMinutes(), u.getUTCSeconds()); }
  async function oku(k) {
    var al = await zip(k.arrayBuffer ? await k.arrayBuffer() : k), kit = xml(await al('xl/workbook.xml')), ilk = xml(await al('xl/_rels/workbook.xml.rels')), hedef = {};
    tum(ilk, 'Relationship').forEach(function (r) { hedef[r.getAttribute('Id')] = r.getAttribute('Target').replace(/^\/?(xl\/)?/, ''); });
    var pr = tum(kit, 'workbookPr')[0], e1904 = pr && /^(1|true)$/.test(pr.getAttribute('date1904') || '');
    var om = await al('xl/sharedStrings.xml'), ort = om ? tum(xml(om), 'si').map(function (s) { return tum(s, 't').filter(function (t) { return t.parentNode.localName !== 'rPh'; }).map(function (t) { return t.textContent; }).join(''); }) : [];
    var st = await al('xl/styles.xml'), tar = [];
    if (st) { st = xml(st); var oz = {}; tum(st, 'numFmt').forEach(function (n) { oz[n.getAttribute('numFmtId')] = n.getAttribute('formatCode'); });
      var cx = tum(st, 'cellXfs')[0]; if (cx) tar = tum(cx, 'xf').map(function (x) { var i = +x.getAttribute('numFmtId'); return i >= 14 && i <= 22 || i >= 45 && i <= 47 || tarihMi(oz[i]); }); }
    var l = [];
    for (var s of tum(kit, 'sheet')) {
      var ri = s.getAttributeNS('http://schemas.openxmlformats.org/officeDocument/2006/relationships', 'id') || s.getAttribute('r:id'), m = await al('xl/' + hedef[ri]); if (!m) continue;
      var sat = []; tum(xml(m), 'row').forEach(function (r, i) {
        var no = +(r.getAttribute('r') || i + 1) - 1, h = []; if (no > 1048575) return;
        tum(r, 'c').forEach(function (c, j) { var a = c.getAttribute('r'), x = a ? sut(a) : j, t = c.getAttribute('t'), v = tum(c, 'v')[0], y = v ? v.textContent : null, q;
          if (t === 's') q = ort[+y]; else if (t === 'inlineStr') q = tum(c, 't').map(function (z) { return z.textContent; }).join(''); else if (y === null) q = null; else if (t === 'b') q = y === '1';
          else if (t === 'str' || t === 'e') q = y; else if (t === 'd') q = new Date(y); else { q = +y; if (tar[+(c.getAttribute('s') || 0)]) q = tarih(q, e1904); } h[x] = q; });
        for (var z = 0; z < h.length; z++) if (h[z] === undefined) h[z] = null; sat[no] = h; });
      for (var z = 0; z < sat.length; z++) if (!sat[z]) sat[z] = [];
      l.push({ ad: s.getAttribute('name'), satirlar: sat });
    }
    return l;
  }
  var CRC = (function () { var t = []; for (var n = 0; n < 256; n++) { var c = n; for (var k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ c >>> 1 : c >>> 1; t[n] = c >>> 0; } return t; })();
  function crc(v) { var c = -1; for (var i = 0; i < v.length; i++) c = CRC[(c ^ v[i]) & 255] ^ c >>> 8; return (c ^ -1) >>> 0; }
  function kap(d_) { var par = [], mer = [], yer = 0, enc = new TextEncoder();
    function n2(x) { return [x & 255, x >> 8 & 255]; } function n4(x) { return [x & 255, x >>> 8 & 255, x >>> 16 & 255, x >>> 24 & 255]; }
    Object.keys(d_).forEach(function (ad) { var a = enc.encode(ad), v = enc.encode(d_[ad]), o = [].concat(n2(20), n2(0x800), n2(0), n2(0), n2(0x21), n4(crc(v)), n4(v.length), n4(v.length), n2(a.length), n2(0));
      par.push(new Uint8Array([80, 75, 3, 4].concat(o)), a, v); mer.push(new Uint8Array([80, 75, 1, 2, 20, 0].concat(o, n2(0), n2(0), n2(0), n4(0), n4(yer))), a); yer += 30 + a.length + v.length; });
    var mb = mer.reduce(function (t, x) { return t + x.length; }, 0), n = Object.keys(d_).length;
    return new Blob(par.concat(mer, [new Uint8Array([80, 75, 5, 6, 0, 0, 0, 0].concat(n2(n), n2(n), n4(mb), n4(yer), n2(0)))]), { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' }); }
  function k(m) { return String(m).replace(/[\x00-\x08\x0b\x0c\x0e-\x1f]/g, '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  var BIC = { genel: 0, para: 1, tarih: 2, saat: 3, yuzde: 4, sayi: 5 };
  function yaz(sayfalar) {
    var bas = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n', ns = 'http://schemas.openxmlformats.org/', d_ = {}, gor = {};
    sayfalar = sayfalar.map(function (s, i) { var a = String(s.ad || 'Sayfa' + (i + 1)).replace(/[\[\]:*?\/\\]/g, ' ').slice(0, 31).replace(/^'+|'+$/g, '') || 'Sayfa' + (i + 1), t = a, n = 2;
      while (gor[t.toLowerCase()]) t = a.slice(0, 27) + ' ' + n++; gor[t.toLowerCase()] = 1; return Object.assign({}, s, { ad: t }); });
    d_['[Content_Types].xml'] = bas + '<Types xmlns="' + ns + 'package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>' +
      sayfalar.map(function (_, i) { return '<Override PartName="/xl/worksheets/sheet' + (i + 1) + '.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'; }).join('') + '</Types>';
    d_['_rels/.rels'] = bas + '<Relationships xmlns="' + ns + 'package/2006/relationships"><Relationship Id="rId1" Type="' + ns + 'officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>';
    d_['xl/workbook.xml'] = bas + '<workbook xmlns="' + ns + 'spreadsheetml/2006/main" xmlns:r="' + ns + 'officeDocument/2006/relationships"><sheets>' + sayfalar.map(function (s, i) { return '<sheet name="' + k(s.ad) + '" sheetId="' + (i + 1) + '" r:id="rId' + (i + 1) + '"/>'; }).join('') + '</sheets><calcPr calcId="191029" fullCalcOnLoad="1"/></workbook>';
    d_['xl/_rels/workbook.xml.rels'] = bas + '<Relationships xmlns="' + ns + 'package/2006/relationships">' + sayfalar.map(function (_, i) { return '<Relationship Id="rId' + (i + 1) + '" Type="' + ns + 'officeDocument/2006/relationships/worksheet" Target="worksheets/sheet' + (i + 1) + '.xml"/>'; }).join('') + '<Relationship Id="rId' + (sayfalar.length + 1) + '" Type="' + ns + 'officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>';
    d_['xl/styles.xml'] = bas + '<styleSheet xmlns="' + ns + 'spreadsheetml/2006/main"><numFmts count="3"><numFmt numFmtId="164" formatCode="#,##0.00 &quot;₺&quot;"/><numFmt numFmtId="165" formatCode="dd\\.mm\\.yyyy"/><numFmt numFmtId="166" formatCode="dd\\.mm\\.yyyy\\ hh:mm"/></numFmts><fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font></fonts><fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FF1F3A5F"/><bgColor indexed="64"/></patternFill></fill></fills><borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="7">' +
      [0, 164, 165, 166, 10, 4].map(function (n) { return '<xf numFmtId="' + n + '" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>'; }).join('') + '<xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1"/></cellXfs></styleSheet>';
    sayfalar.forEach(function (s, i) { var en = 1;
      var g = s.satirlar.map(function (r, y) { en = Math.max(en, r.length); return '<row r="' + (y + 1) + '">' + r.map(function (h, x) { var a = harf(x) + (y + 1), b_ = BIC[(s.bicim || {})[x]] || 0, f = '';
        if (h && typeof h === 'object' && !(h instanceof Date) && h.f) { f = '<f>' + k(h.f.replace(/^=/, '')) + '</f>'; h = h.v; }
        if (y === 0 && s.baslik !== false) b_ = 6;
        if (h === null || h === undefined || h === '') return f ? '<c r="' + a + '" s="' + b_ + '">' + f + '</c>' : '';
        if (h instanceof Date) { if (isNaN(h)) return ''; var sr = (Date.UTC(h.getFullYear(), h.getMonth(), h.getDate(), h.getHours(), h.getMinutes(), h.getSeconds()) / 864e5) + 25569; return '<c r="' + a + '" s="' + (y && b_ ? b_ : sr % 1 ? 3 : 2) + '">' + f + '<v>' + sr + '</v></c>'; }
        if (typeof h === 'number') return isFinite(h) ? '<c r="' + a + '" s="' + b_ + '">' + f + '<v>' + h + '</v></c>' : '';
        if (typeof h === 'boolean') return '<c r="' + a + '" s="' + b_ + '" t="b">' + f + '<v>' + (h ? 1 : 0) + '</v></c>';
        return f ? '<c r="' + a + '" s="' + b_ + '" t="str">' + f + '<v>' + k(h) + '</v></c>' : '<c r="' + a + '" s="' + b_ + '" t="inlineStr"><is><t xml:space="preserve">' + k(String(h).slice(0, 32767)) + '</t></is></c>'; }).join('') + '</row>'; }).join('');
      var gen = '<cols>' + Array.from({ length: en }, function (_, x) { var w = (s.genislik || [])[x] || Math.min(45, Math.max(9, s.satirlar.slice(0, 200).reduce(function (m, r) { var h = r[x]; return Math.max(m, h instanceof Date ? 11 : String(h && h.f ? h.v || '' : h === null || h === undefined ? '' : h).length + 3); }, 0))); return '<col min="' + (x + 1) + '" max="' + (x + 1) + '" width="' + w + '" customWidth="1"/>'; }).join('') + '</cols>';
      d_['xl/worksheets/sheet' + (i + 1) + '.xml'] = bas + '<worksheet xmlns="' + ns + 'spreadsheetml/2006/main"><sheetViews><sheetView workbookViewId="0"' + (i ? '' : ' tabSelected="1"') + '>' + (s.baslik === false ? '' : '<pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/>') + '</sheetView></sheetViews>' + gen + '<sheetData>' + g + '</sheetData>' +
        (s.baslik === false || s.satirlar.length < 2 ? '' : '<autoFilter ref="A1:' + harf(en - 1) + s.satirlar.length + '"/>') + '</worksheet>'; });
    return kap(d_);
  }
  return { oku: oku, yaz: yaz };
})();
