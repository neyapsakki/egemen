"""Notlar: her not bir «akış». Satırlar saatleriyle alt alta durur: yazı, sesle yazı (ses kaydı da saklanır), dosya / resim.

Dosya satırı: hangi satırın altına eklendiği (sırası), saati ve neden eklendiği yazar. Dosya notun klasörüne okunur adla konur:
  Notlar\\2026\\12-Aralik\\<Not adı>\\2026-12-12_1140_<dosya adı>
Satır işlemleri: taşı (sıra ya da başka not), kopyala, başka nota gönder, blogda yayımla, düzelt, sil (çöp 30 gün).
Her değişiklik geçmişe yazılır (önceki hâliyle)."""
import json
import os
import shutil
import time

from . import ayar, dosya as D, vt


class Hata(Exception):
    pass


def _not_klasoru(baslik):
    t = time.localtime()
    return "/".join([ayar.KLASOR_NOT, time.strftime("%Y", t), "%02d-%s" % (t.tm_mon, ayar.AYLAR[t.tm_mon - 1]), D.temiz_ad(baslik)[:80]])


def not_listesi(arama=None, cop=False):
    if arama:
        kosul, deger_ = vt.ara_kosulu(arama)      # 2.0: SQLite FTS5 ya da PostgreSQL tam metin
        kim = [r["kimlik"] for r in vt.oku("SELECT DISTINCT kimlik FROM ara WHERE %s AND tur IN ('not', 'satir') LIMIT 400" % kosul,
                                         deger_)] if kosul else []
        if not kim:
            return []
        idler = set()
        for k in kim:
            if k.startswith("s"):
                r = vt.tek("SELECT not_id FROM satir WHERE id = ?", int(k[1:]))
                if r:
                    idler.add(r["not_id"])
            else:
                idler.add(int(k))
        if not idler:
            return []
        q = ",".join("?" * len(idler))
        return vt.oku("SELECT n.*, (SELECT COUNT(*) FROM satir s WHERE s.not_id = n.id AND s.silindi IS NULL) AS satir_sayisi "
                      "FROM not_ n WHERE n.id IN (%s) AND n.silindi IS NULL ORDER BY n.sabit DESC, n.guncelleme DESC" % q, *idler)
    return vt.oku("SELECT n.*, (SELECT COUNT(*) FROM satir s WHERE s.not_id = n.id AND s.silindi IS NULL) AS satir_sayisi, "
                  "(SELECT metin FROM satir s WHERE s.not_id = n.id AND s.silindi IS NULL AND s.metin <> '' ORDER BY s.sira DESC LIMIT 1) AS son_metin "
                  "FROM not_ n WHERE n.silindi IS NULL ORDER BY n.sabit DESC, n.guncelleme DESC")


def _fts(q):
    kel = [k.replace('"', "") for k in q.split() if k.strip()]
    return " ".join('"%s"*' % k for k in kel[:8]) or '""'


def not_olustur(baslik, kim):
    baslik = (baslik or "").strip() or time.strftime("Not %d.%m.%Y %H:%M")
    taban = kl = _not_klasoru(baslik)
    n = 2
    while os.path.exists(D.tam(kl)):
        kl = taban + " (%d)" % n
        n += 1
    tam = D.tam(kl)
    os.makedirs(tam, exist_ok=True)
    with vt.Islem() as c:
        c.execute("INSERT INTO not_ (baslik, klasor, olusturma, guncelleme) VALUES (?, ?, ?, ?)", (baslik[:200], D.rel(tam), vt.simdi(), vt.simdi()))
        nid = c.execute("SELECT last_insert_rowid()").fetchone()[0]
        vt.ara_guncelle(c, "not", nid, baslik)
        vt.gecmis_yaz(c, kim, "not_olustur", "not:%d" % nid)
    return nid


def not_al(nid):
    n = vt.tek("SELECT * FROM not_ WHERE id = ?", nid)
    if not n:
        raise Hata("Not bulunamadı.")
    n["satirlar"] = vt.oku("SELECT * FROM satir WHERE not_id = ? AND silindi IS NULL ORDER BY sira, id", nid)
    return n


def not_guncelle(nid, kim, baslik=None, sabit=None):
    n = vt.tek("SELECT * FROM not_ WHERE id = ?", nid)
    if not n:
        raise Hata("Not bulunamadı.")
    if baslik is not None and baslik.strip() and baslik.strip() != n["baslik"]:
        yeni_ad = D.temiz_ad(baslik.strip())[:80]
        ust = os.path.dirname(n["klasor"])
        yeni_kl = n["klasor"]
        if os.path.basename(n["klasor"]) != yeni_ad and not os.path.exists(D.tam(ust + "/" + yeni_ad)):
            yeni_kl = D.tasi(n["klasor"], ust, kim, yeni_ad=yeni_ad)       # klasörün adı da değişir; dosya bağları güncellenir
        with vt.Islem() as c:
            c.execute("UPDATE not_ SET baslik = ?, klasor = ?, guncelleme = ? WHERE id = ?", (baslik.strip()[:200], yeni_kl, vt.simdi(), nid))
            vt.ara_guncelle(c, "not", nid, baslik)
            vt.gecmis_yaz(c, kim, "not_ad", "not:%d" % nid, onceki=n["baslik"])
    if sabit is not None:
        with vt.Islem() as c:
            c.execute("UPDATE not_ SET sabit = ? WHERE id = ?", (1 if sabit else 0, nid))


def not_sil(nid, kim):
    with vt.Islem() as c:
        n = c.execute("SELECT * FROM not_ WHERE id = ?", (nid,)).fetchone()
        if not n:
            raise Hata("Not bulunamadı.")
        c.execute("UPDATE not_ SET silindi = ? WHERE id = ?", (vt.simdi(), nid))
        c.execute("INSERT INTO cop (zaman, tur, ad, kayit) VALUES (?, 'not', ?, ?)", (vt.simdi(), n["baslik"], json.dumps({"not_id": nid})))
        vt.gecmis_yaz(c, kim, "not_sil", "not:%d" % nid)


def _sira_sonu(c, nid):
    return (c.execute("SELECT MAX(sira) FROM satir WHERE not_id = ?", (nid,)).fetchone()[0] or 0) + 1024


def _sira_arasi(c, nid, sonra_id):
    """sonra_id satırının hemen altına yerleşecek sıra değeri; None → en alta."""
    if not sonra_id:
        return _sira_sonu(c, nid)
    r = c.execute("SELECT sira FROM satir WHERE id = ? AND not_id = ?", (sonra_id, nid)).fetchone()
    if not r:
        return _sira_sonu(c, nid)
    sonraki = c.execute("SELECT MIN(sira) FROM satir WHERE not_id = ? AND sira > ? AND silindi IS NULL", (nid, r[0])).fetchone()[0]
    return (r[0] + sonraki) / 2 if sonraki is not None else r[0] + 1024


BICIMLER = ("p", "h", "li", "todo", "kaynak")      # 1.8.5: «kaynak» = Bilgin Kaydet kaydının altındaki sayfa adı + adresi (neden alanında)


def satir_ekle(nid, kim, tur="yazi", metin="", neden="", sonra_id=None, dosya_=None, dosya_ad=None, boyut=None, mime=None, ses=None, bicim="p", bos_olur=False):
    if tur not in ("yazi", "ses", "dosya"):
        raise Hata("Geçersiz satır türü.")
    bicim = bicim if bicim in BICIMLER else "p"
    with vt.Islem() as c:
        if not c.execute("SELECT 1 FROM not_ WHERE id = ? AND silindi IS NULL", (nid,)).fetchone():
            raise Hata("Not bulunamadı.")
        s = _sira_arasi(c, nid, sonra_id)
        c.execute("INSERT INTO satir (not_id, sira, tur, metin, neden, dosya, dosya_ad, boyut, mime, ses, olusturma, guncelleme, bicim) "
                  "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                  (nid, s, tur, metin or "", neden or "", dosya_, dosya_ad, boyut, mime, ses, vt.simdi(), vt.simdi(), bicim))
        sid = c.execute("SELECT last_insert_rowid()").fetchone()[0]
        c.execute("UPDATE not_ SET guncelleme = ? WHERE id = ?", (vt.simdi(), nid))
        vt.ara_guncelle(c, "satir", "s%d" % sid, " ".join(x for x in (metin, neden, dosya_ad) if x))
        vt.gecmis_yaz(c, kim, "satir_ekle", "satir:%d" % sid, ayrinti={"not": nid, "tur": tur})
    return sid


def not_dosya_adi(ad):
    return time.strftime("%Y-%m-%d_%H%M_") + D.temiz_ad(ad)


def satir_guncelle(sid, kim, metin=None, neden=None, bicim=None, tamam=None):
    if bicim is not None and bicim not in BICIMLER:
        raise Hata("Geçersiz biçim.")
    with vt.Islem() as c:
        s = c.execute("SELECT * FROM satir WHERE id = ?", (sid,)).fetchone()
        if not s:
            raise Hata("Satır bulunamadı.")
        if metin is not None and metin == s["metin"] and neden is None and bicim is None and tamam is None:
            return      # değişen bir şey yok (yazarken kaydetme): geçmişe boşuna yazılmaz
        onceki = {"metin": s["metin"], "neden": s["neden"], "bicim": s["bicim"], "tamam": s["tamam"]}
        c.execute("UPDATE satir SET metin = COALESCE(?, metin), neden = COALESCE(?, neden), bicim = COALESCE(?, bicim), tamam = COALESCE(?, tamam), "
                  "guncelleme = ? WHERE id = ?", (metin, neden, bicim, None if tamam is None else (1 if tamam else 0), vt.simdi(), sid))
        y = c.execute("SELECT * FROM satir WHERE id = ?", (sid,)).fetchone()
        vt.ara_guncelle(c, "satir", "s%d" % sid, " ".join(x for x in (y["metin"], y["neden"], y["dosya_ad"]) if x))
        c.execute("UPDATE not_ SET guncelleme = ? WHERE id = ?", (vt.simdi(), s["not_id"]))
        vt.gecmis_yaz(c, kim, "satir_duzelt", "satir:%d" % sid, onceki=onceki)


def satir_sil(sid, kim):
    with vt.Islem() as c:
        s = c.execute("SELECT * FROM satir WHERE id = ?", (sid,)).fetchone()
        if not s:
            raise Hata("Satır bulunamadı.")
        c.execute("UPDATE satir SET silindi = ? WHERE id = ?", (vt.simdi(), sid))
        ad = (s["metin"] or s["dosya_ad"] or "satır")[:80]
        c.execute("INSERT INTO cop (zaman, tur, ad, kayit) VALUES (?, 'satir', ?, ?)", (vt.simdi(), ad, json.dumps({"satir_id": sid})))
        vt.ara_guncelle(c, "satir", "s%d" % sid, "")
        vt.gecmis_yaz(c, kim, "satir_sil", "satir:%d" % sid)


def satir_tasi(sid, kim, hedef_not=None, sonra_id=None, en_uste=False):
    """Aynı notta yeri değişir ya da başka nota taşınır. Dosya satırıysa dosya da o notun klasörüne taşınır."""
    s = vt.tek("SELECT * FROM satir WHERE id = ?", sid)
    if not s:
        raise Hata("Satır bulunamadı.")
    hedef_not = int(hedef_not or s["not_id"])
    yeni_dosya = s["dosya"]
    if hedef_not != s["not_id"] and s["dosya"]:
        h = vt.tek("SELECT klasor FROM not_ WHERE id = ?", hedef_not)
        if not h:
            raise Hata("Hedef not bulunamadı.")
        yeni_dosya = D.tasi(s["dosya"], h["klasor"], kim, yeni_ad=D.bos_ad(D.tam(h["klasor"]), os.path.basename(s["dosya"])))
    with vt.Islem() as c:
        if en_uste:
            mn = c.execute("SELECT MIN(sira) FROM satir WHERE not_id = ?", (hedef_not,)).fetchone()[0]
            sira = (mn or 1024) / 2
        else:
            sira = _sira_arasi(c, hedef_not, sonra_id) if sonra_id != sid else s["sira"]
        c.execute("UPDATE satir SET not_id = ?, sira = ?, guncelleme = ? WHERE id = ?", (hedef_not, sira, vt.simdi(), sid))
        if s["ses"] and hedef_not != s["not_id"]:
            pass        # ses kaydı Ses\ klasöründe kalır; bağ satır kimliğiyle
        vt.gecmis_yaz(c, kim, "satir_tasi", "satir:%d" % sid, onceki={"not": s["not_id"], "sira": s["sira"], "dosya": s["dosya"]},
                      ayrinti={"not": hedef_not, "dosya": yeni_dosya})
        c.execute("UPDATE not_ SET guncelleme = ? WHERE id IN (?, ?)", (vt.simdi(), s["not_id"], hedef_not))


def satir_kopyala(sid, kim, hedef_not, sonra_id=None):
    s = vt.tek("SELECT * FROM satir WHERE id = ?", sid)
    if not s:
        raise Hata("Satır bulunamadı.")
    yeni_dosya = None
    if s["dosya"]:
        h = vt.tek("SELECT klasor FROM not_ WHERE id = ?", int(hedef_not))
        if not h:
            raise Hata("Hedef not bulunamadı.")
        yeni_dosya = D.kopyala(s["dosya"], h["klasor"], kim)
    return satir_ekle(int(hedef_not), kim, tur=s["tur"], metin=s["metin"], neden=s["neden"], sonra_id=sonra_id, dosya_=yeni_dosya,
                      dosya_ad=s["dosya_ad"], boyut=s["boyut"], mime=s["mime"], ses=s["ses"], bicim=s.get("bicim") or "p", bos_olur=True)


def cop_geri(r, kim):
    k = json.loads(r["kayit"] or "{}")
    with vt.Islem() as c:
        if "not_id" in k:
            c.execute("UPDATE not_ SET silindi = NULL WHERE id = ?", (k["not_id"],))
        elif "satir_id" in k:
            c.execute("UPDATE satir SET silindi = NULL WHERE id = ?", (k["satir_id"],))
            s = c.execute("SELECT * FROM satir WHERE id = ?", (k["satir_id"],)).fetchone()
            if s:
                vt.ara_guncelle(c, "satir", "s%d" % s["id"], " ".join(x for x in (s["metin"], s["neden"], s["dosya_ad"]) if x))
        elif "yazi_id" in k:
            c.execute("UPDATE yazi SET silindi = NULL WHERE id = ?", (k["yazi_id"],))
        c.execute("DELETE FROM cop WHERE id = ?", (r["id"],))
        vt.gecmis_yaz(c, kim, "cop_geri", r["ad"])
    return r["ad"]


def gecmis(hedef=None, sinir=200):
    if hedef:
        return vt.oku("SELECT * FROM gecmis WHERE hedef = ? ORDER BY id DESC LIMIT ?", hedef, sinir)
    return vt.oku("SELECT * FROM gecmis ORDER BY id DESC LIMIT ?", sinir)


def geri_al(gid, kim):
    """Satır düzeltme / taşıma geri alınır (önceki hâline döner)."""
    g = vt.tek("SELECT * FROM gecmis WHERE id = ?", gid)
    if not g or not g["onceki"] or not (g["hedef"] or "").startswith("satir:"):
        raise Hata("Bu işlem geri alınamaz.")
    sid = int(g["hedef"].split(":")[1])
    o = json.loads(g["onceki"])
    if g["islem"] == "satir_duzelt":
        satir_guncelle(sid, kim, metin=o.get("metin"), neden=o.get("neden"))
    elif g["islem"] == "satir_tasi":
        s = vt.tek("SELECT * FROM satir WHERE id = ?", sid)
        if o.get("dosya") and s["dosya"] and s["dosya"] != o["dosya"]:
            D.tasi(s["dosya"], os.path.dirname(o["dosya"]), kim, yeni_ad=os.path.basename(o["dosya"]))
        with vt.Islem() as c:
            c.execute("UPDATE satir SET not_id = ?, sira = ? WHERE id = ?", (o["not"], o["sira"], sid))
            vt.gecmis_yaz(c, kim, "geri_al", g["hedef"], ayrinti={"gecmis": gid})
    else:
        raise Hata("Bu işlem geri alınamaz.")
