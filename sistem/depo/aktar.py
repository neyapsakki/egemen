"""1.1 — notları dışarı ver (panoya / .md / PDF için yazdırma sayfası) ve «gelen kutusu»ndan içeri al.

* Dışarı: seçilen notlar tek bir Markdown metni olur (başlık, satırlar saatleriyle; dosya satırı adıyla). PDF: aynı içerik yazdırma
  sayfasında açılır, telefonun / bilgisayarın «PDF olarak kaydet»i kullanılır (ek paket gerekmez).
* İçeri (işletme sahibi 14.12.2026: «istek notlarımı Depo'ya al»): C:\\BilginDepo\\gelen\\ klasörüne konan .md / .txt dosyası açılışta (ve
  her 5 dakikada) bir not olur; dosya «gelen\\alindi\\» altına taşınır (silinmez). Aynı dosya iki kez alınmaz (içeriğinin özetine bakılır)."""
import hashlib
import html
import os
import shutil
import time

from . import ayar, notlar as N, vt

GELEN = os.path.join(ayar.PROGRAM, "gelen")


def _blok_md(x):
    """1.4: notun bir paragrafı Markdown olarak (saatsiz, belge gibi)."""
    if x["tur"] == "dosya":
        return "📎 %s%s" % (x["dosya_ad"] or "dosya", (" — " + x["neden"]) if x["neden"] else "")
    m = (x["metin"] or "").replace("\r", "").strip()
    b = x.get("bicim") or "p"
    if b == "h":
        return "## " + m.replace("\n", " ")
    if b == "kaynak":      # 1.8.5: Bilgin Kaydet kaydının kaynağı
        return "🔗 Kaynak: %s%s · %s" % (m.replace("\n", " "), (" — " + x["neden"]) if x.get("neden") and x["neden"] != m else "", (x.get("olusturma") or "")[:16])
    if b == "li":
        return "- " + m.replace("\n", "\n  ")
    if b == "todo":
        return "- [%s] %s" % ("x" if x.get("tamam") else " ", m.replace("\n", "\n  "))
    return m


def _bloklari_birlestir(bloklar):
    out, onceki = [], None
    for x in bloklar:
        md = _blok_md(x)
        if not md:
            continue
        liste = (x.get("bicim") or "p") in ("li", "todo") and x["tur"] != "dosya"
        if out:
            out.append("\n" if (liste and onceki) else "\n\n")
        out.append(md)
        onceki = liste
    return "".join(out)


def ogeleri_coz(ogeler):
    """«n12» (bütün not), «s45» (notun bir paragrafı) ya da sayı (not) → sıralı liste."""
    l = []
    for o in ogeler:
        o = str(o).strip()
        if not o:
            continue
        if o[0] in "ns" and o[1:].isdigit():
            l.append((o[0], int(o[1:])))
        elif o.isdigit():
            l.append(("n", int(o)))
        else:
            raise N.Hata("Seçim geçersiz.")
    if not l:
        raise N.Hata("Not seçilmedi.")
    return l


def notlar_md(ogeler):
    """Seçilen notlar ve paragraflar, SEÇİLDİKLERİ SIRAYLA tek Markdown metni. Not: başlığıyla; paragraf: tek başına."""
    parca, bloklar = [], []

    def bosalt():
        if bloklar:
            parca.append(_bloklari_birlestir(bloklar))
            del bloklar[:]
    for tur, kim in ogeleri_coz(ogeler):
        if tur == "n":
            bosalt()
            n = N.not_al(kim)
            if n.get("silindi"):
                continue
            ic = _bloklari_birlestir(n["satirlar"])
            parca.append("# " + n["baslik"] + ("\n\n" + ic if ic else ""))
        else:
            x = vt.tek("SELECT * FROM satir WHERE id = ? AND silindi IS NULL", kim)
            if x:
                bloklar.append(x)
    bosalt()
    if not parca:
        raise N.Hata("Not seçilmedi.")
    return "\n\n---\n\n".join(p.strip() for p in parca) + "\n"


def dosya_adi(idler):
    l = ogeleri_coz(idler)
    if len(l) == 1 and l[0][0] == "n":
        try:
            b = N.not_al(l[0][1])["baslik"]
        except N.Hata:
            b = "not"
    else:
        b = "notlar-%d-parca" % len(l)
    from . import dosya as D
    return D.temiz_ad(b)[:60] + time.strftime("_%d-%m_%H%M")


def yazdir_html(idler, site_ad):
    """Basit Markdown → HTML (başlık, madde, ayıraç). Açılınca yazdırma penceresi gelir; «PDF olarak kaydet» seçilir."""
    md = notlar_md(idler)
    ic, liste = [], False
    for satir in md.splitlines():
        if satir.startswith("- ") and not liste:
            ic.append("<ul>")
            liste = True
        elif not satir.startswith(("- ", "  ")) and liste:
            ic.append("</ul>")
            liste = False
        if satir.startswith("# "):
            ic.append("<h1>%s</h1>" % html.escape(satir[2:]))
        elif satir.startswith("## "):
            ic.append("<h2>%s</h2>" % html.escape(satir[3:]))
        elif satir.strip() == "---":
            ic.append('<hr class="sayfa">')
        elif satir.startswith("- [x] ") or satir.startswith("- [ ] "):
            ic.append("<li class=\"y\">%s %s" % ("☑" if satir[3] == "x" else "☐", html.escape(satir[6:])))
        elif satir.startswith("- "):
            ic.append("<li>%s" % html.escape(satir[2:]))
        elif satir.startswith("  "):
            ic.append("<br>%s" % html.escape(satir.strip()))
        elif satir.strip():
            ic.append("<p>%s</p>" % html.escape(satir))
    if liste:
        ic.append("</ul>")
    return """<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>%s</title><style>
body{font:15px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:#111;max-width:760px;margin:24px auto;padding:0 16px}
h1{font-size:22px;margin:18px 0 6px}h2{font-size:15px;color:#555;margin:16px 0 4px}ul{padding-left:18px}li{margin:4px 0;white-space:pre-wrap}
hr.sayfa{border:0;page-break-after:always;break-after:page}li.y{list-style:none;margin-left:-18px}p{margin:8px 0;white-space:pre-wrap}.ust{display:flex;gap:8px;margin-bottom:12px}.ust button{font:inherit;padding:8px 14px}
@media print{.ust{display:none}body{margin:0}}</style></head><body>
<div class="ust"><button onclick="print()">PDF olarak kaydet / yazdır</button><button onclick="history.back()">Geri</button></div>
%s<p style="color:#888;font-size:12px;margin-top:24px">%s · Bilgin Depo · %s</p>
<script>setTimeout(function(){try{print()}catch(e){}},400)</script></body></html>""" % (
        html.escape(dosya_adi(idler)), "\n".join(ic), html.escape(site_ad), time.strftime("%d.%m.%Y %H:%M"))


# ------------------------------------------------------------------ gelen kutusu
def gelen_kutusu(kim="gelen kutusu"):
    """Dönüş: alınan not sayısı."""
    if not os.path.isdir(GELEN) or not ayar.kok_hazir():
        return 0
    alinan = 0
    for ad in sorted(os.listdir(GELEN)):
        yol_ = os.path.join(GELEN, ad)
        if not os.path.isfile(yol_) or not ad.lower().endswith((".md", ".txt")) or os.path.getsize(yol_) > 2 * 1024 * 1024:
            continue
        if time.time() - os.path.getmtime(yol_) < 10:      # henüz yazılıyor olabilir
            continue
        with open(yol_, "rb") as f:
            ham = f.read()
        ozet = hashlib.sha256(ham).hexdigest()
        alindi = vt.ayar_oku("gelen_alindi", [])
        if ozet not in alindi:
            metin = ham.decode("utf-8", errors="replace").replace("\r\n", "\n")
            baslik = os.path.splitext(ad)[0][:120]
            nid = N.not_olustur(baslik, kim)
            for parca in _parcala(metin):
                N.satir_ekle(nid, kim, "yazi", parca, "Gelen kutusundan: " + ad, None, None, None, None, None)
            with vt.Islem() as c:
                vt.ayar_yaz(c, "gelen_alindi", (alindi + [ozet])[-500:])
            alinan += 1
        hedef = os.path.join(GELEN, "alindi")
        os.makedirs(hedef, exist_ok=True)
        try:
            shutil.move(yol_, os.path.join(hedef, time.strftime("%Y-%m-%d_%H%M%S_") + ad))
        except OSError:
            pass
    return alinan


def _parcala(metin, en_cok=6000):
    """Uzun metin başlıklardan bölünür: her «## » bölümü bir satır olur (notta okunur, taşınır, bloga gönderilir)."""
    bolum, su = [], []
    for satir in metin.split("\n"):
        if satir.startswith("## ") and su:
            bolum.append("\n".join(su).strip())
            su = []
        su.append(satir)
    if su:
        bolum.append("\n".join(su).strip())
    out = []
    for b in bolum:
        while len(b) > en_cok:
            k = b.rfind("\n", 0, en_cok)
            k = k if k > 0 else en_cok
            out.append(b[:k].strip())
            b = b[k:]
        if b.strip():
            out.append(b.strip())
    return out


async def gelen_dongusu():
    import asyncio
    await asyncio.sleep(15)
    while True:
        try:
            await asyncio.to_thread(gelen_kutusu)
        except Exception:      # noqa: BLE001
            pass
        await asyncio.sleep(300)
