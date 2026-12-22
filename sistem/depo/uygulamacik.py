"""2.3 — «Uygulamalarım»: Asistanın yaptığı tek dosyalık HTML programlar telefonda dokununca açılır.

GÜVENLİK: Uygulama kilitli kutuda çalışır (tarayıcının «sandbox»ı, allow-same-origin YOK): Depo'nun oturumunu, notlarını, dosyalarını göremez, internete çıkamaz
(connect-src 'none'). Dışarıyla tek bağı, açan sayfanın verdiği küçük kayıt köprüsüdür: yalnız KENDİ kayıtlarını okur / yazar.
Uygulamaların çoğu localStorage kullanır; kilitli kutuda o çalışmadığından yerine aynı adla bizim köprümüz konur, veri Depo'da saklanır (başka telefonda da aynısı görünür)."""
import json
import os
import re

from . import ayar, vt

SEMA = """
CREATE TABLE IF NOT EXISTS uygulamacik (id INTEGER PRIMARY KEY, ad TEXT NOT NULL, dosya TEXT NOT NULL, is_id INTEGER, olusturma TEXT NOT NULL, guncelleme TEXT NOT NULL, silindi TEXT);
CREATE TABLE IF NOT EXISTS uygulamacik_veri (id INTEGER PRIMARY KEY, uygulama_id INTEGER NOT NULL, anahtar TEXT NOT NULL, deger TEXT NOT NULL, zaman TEXT NOT NULL, UNIQUE(uygulama_id, anahtar));
"""
_TABLO = set()
SINIR, VERI_SINIR, ANAHTAR_SINIR = 5 * 1024 * 1024, 2 * 1024 * 1024, 500
CSP = ("sandbox allow-scripts allow-forms allow-modals; default-src 'none'; script-src 'unsafe-inline' 'unsafe-eval' blob:; style-src 'unsafe-inline'; img-src data: blob:; font-src data:; "
       "media-src data: blob:; worker-src blob:; connect-src 'none'; form-action 'none'; base-uri 'none'; frame-src 'none'; frame-ancestors 'self'")
KOPRU = """<script>(function(){var V=__VERI__,E={},K=function(){return Object.keys(V)};
function g(i,a,d){try{parent.postMessage({depo_uygulama:1,islem:i,anahtar:a,deger:d},'*')}catch(e){}}
var S={getItem:function(a){a=String(a);return Object.prototype.hasOwnProperty.call(V,a)?V[a]:null},setItem:function(a,d){a=String(a);d=String(d);V[a]=d;g('yaz',a,d)},removeItem:function(a){a=String(a);if(a in V){delete V[a];g('sil',a)}},
clear:function(){V={};g('temizle')},key:function(i){var k=K();return i<k.length?k[i]:null},get length(){return K().length}};
var P=typeof Proxy==='function'?new Proxy(S,{get:function(t,a){return a in t?t[a]:(typeof a==='string'?(t.getItem(a)===null?undefined:t.getItem(a)):undefined)},set:function(t,a,d){t.setItem(a,d);return true},deleteProperty:function(t,a){t.removeItem(a);return true}}):S;
try{Object.defineProperty(window,'localStorage',{value:P,configurable:true})}catch(e){}
var o={};try{Object.defineProperty(window,'sessionStorage',{value:{getItem:function(a){return a in o?o[a]:null},setItem:function(a,d){o[a]=String(d)},removeItem:function(a){delete o[a]},clear:function(){o={}}},configurable:true})}catch(e){}
window.addEventListener('error',function(e){g('hata','',String(e.message||'').slice(0,300))});})();</script>"""


class Hata(Exception):
    pass


def tablolar():
    p = vt.dosya()
    if p in _TABLO:
        return
    with vt._KILIT:
        vt.ac_kilitsiz().executescript(SEMA)
    _TABLO.add(p)


def _klasor():
    u = vt.uye()
    return ayar.yol(ayar.KLASOR_SISTEM, "uygulamacik", "u%d" % u["id"] if u else "ana")


def ekle(html, ad, kim, is_id=None):
    """Yeni uygulama ya da aynı işin yeni sürümü (veriler kalır)."""
    tablolar()
    if isinstance(html, bytes):
        html = html.decode("utf-8", "replace")
    if not html.strip() or len(html.encode("utf-8")) > SINIR:
        raise Hata("Uygulama dosyası boş ya da çok büyük (en çok 5 MB).")
    if not re.search(r"<(html|body|script|div|main|form)\b", html, re.I):
        raise Hata("Bu dosya bir web sayfası değil.")
    m = re.search(r"<title[^>]*>(.*?)</title>", html, re.I | re.S)
    import html as H
    ad = (str(ad or "").strip() or (H.unescape(re.sub(r"\s+", " ", m.group(1))).strip() if m else "") or "Uygulama")[:60]
    os.makedirs(_klasor(), exist_ok=True)
    with vt.Islem() as c:
        e = c.execute("SELECT id FROM uygulamacik WHERE silindi IS NULL AND ad = ? ORDER BY id LIMIT 1", (ad,)).fetchone()
        if e:
            uid = e["id"]
            c.execute("UPDATE uygulamacik SET guncelleme = ?, is_id = COALESCE(?, is_id) WHERE id = ?", (vt.simdi(), is_id, uid))
        else:
            c.execute("INSERT INTO uygulamacik (ad, dosya, is_id, olusturma, guncelleme) VALUES (?, '', ?, ?, ?)", (ad, is_id, vt.simdi(), vt.simdi()))
            uid = c.execute("SELECT last_insert_rowid()").fetchone()[0]
        d = "%d.html" % uid
        p = os.path.join(_klasor(), d)
        if e and os.path.isfile(p):      # önceki sürüm bir adım geriye saklanır
            os.replace(p, p + ".onceki")
        with open(p + ".yeni", "w", encoding="utf-8") as f:
            f.write(html)
        os.replace(p + ".yeni", p)
        c.execute("UPDATE uygulamacik SET dosya = ? WHERE id = ?", (d, uid))
        vt.gecmis_yaz(c, kim, "uygulama_ekle", "uygulama:%d" % uid, ayrinti={"ad": ad})
    return uid, bool(e)


def liste():
    tablolar()
    return vt.oku("SELECT id, ad, is_id, olusturma, guncelleme FROM uygulamacik WHERE silindi IS NULL ORDER BY guncelleme DESC")


def _al(uid):
    tablolar()
    x = vt.tek("SELECT * FROM uygulamacik WHERE id = ? AND silindi IS NULL", int(uid))
    if not x:
        raise Hata("Uygulama bulunamadı.")
    return x


def ad_degistir(uid, ad, kim):
    _al(uid)
    ad = str(ad or "").strip()[:60]
    if not ad:
        raise Hata("Ad boş olamaz.")
    with vt.Islem() as c:
        c.execute("UPDATE uygulamacik SET ad = ? WHERE id = ?", (ad, int(uid)))
        vt.gecmis_yaz(c, kim, "uygulama_ad", "uygulama:%d" % int(uid), ayrinti={"ad": ad})


def sil(uid, kim, geri=False):
    tablolar()
    with vt.Islem() as c:
        c.execute("UPDATE uygulamacik SET silindi = ? WHERE id = ?", (None if geri else vt.simdi(), int(uid)))
        vt.gecmis_yaz(c, kim, "uygulama_geri" if geri else "uygulama_sil", "uygulama:%d" % int(uid))


def sayfa(uid):
    """Kutunun içinde gösterilecek HTML (köprü ve kayıtlı veriler başa konur)."""
    x = _al(uid)
    with open(os.path.join(_klasor(), os.path.basename(x["dosya"])), encoding="utf-8") as f:
        h = f.read()
    v = json.dumps(veriler(uid), ensure_ascii=False).replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    k = KOPRU.replace("__VERI__", v)
    m = re.search(r"<head\b[^>]*>", h, re.I) or re.search(r"<html\b[^>]*>", h, re.I) or re.search(r"<!doctype[^>]*>", h, re.I)
    if not re.search(r"<meta[^>]+charset", h, re.I):
        k = '<meta charset="utf-8">' + k
    return h[:m.end()] + k + h[m.end():] if m else k + h


def veriler(uid):
    return {r["anahtar"]: r["deger"] for r in vt.oku("SELECT anahtar, deger FROM uygulamacik_veri WHERE uygulama_id = ?", int(uid))}


def veri_yaz(uid, islem, anahtar="", deger=None):
    _al(uid)
    anahtar = str(anahtar or "")[:200]
    with vt.Islem() as c:
        if islem == "temizle":
            c.execute("DELETE FROM uygulamacik_veri WHERE uygulama_id = ?", (int(uid),))
        elif islem == "sil":
            c.execute("DELETE FROM uygulamacik_veri WHERE uygulama_id = ? AND anahtar = ?", (int(uid), anahtar))
        elif islem == "yaz":
            deger = str(deger if deger is not None else "")
            r = c.execute("SELECT COUNT(*) AS n, COALESCE(SUM(LENGTH(deger)), 0) AS b FROM uygulamacik_veri WHERE uygulama_id = ? AND anahtar <> ?", (int(uid), anahtar)).fetchone()
            if r["n"] >= ANAHTAR_SINIR or r["b"] + len(deger) > VERI_SINIR:
                raise Hata("Bu uygulamanın kayıt alanı doldu (2 MB).")
            c.execute("INSERT INTO uygulamacik_veri (uygulama_id, anahtar, deger, zaman) VALUES (?, ?, ?, ?) ON CONFLICT(uygulama_id, anahtar) DO UPDATE SET deger = excluded.deger, zaman = excluded.zaman",
                      (int(uid), anahtar, deger, vt.simdi()))
        else:
            raise Hata("Bilinmeyen işlem.")
