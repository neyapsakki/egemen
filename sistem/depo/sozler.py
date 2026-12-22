"""2.3 — Söz ve tarih takibi: notlarda («Ahmet teklifi cumaya yollayacak») ve toplantı kayıtlarında verilen sözler bulunur, ADAY olarak gösterilir.

Kullanıcı «Takip et» demeden hiçbir hatırlatma kurulmaz; «Geç» denen söz bir daha sorulmaz. Notlara dokunulmaz, yazılar dışarı çıkmaz, model kullanılmaz.
Açıldığı günden ÖNCE yazılmış eski notlar taranmaz (yüzlerce eski söz bir anda sorulmasın)."""
import asyncio
import hashlib
import time
from datetime import date

from . import ayar, bildirim as BL, dugme, soztarih as T, vt

SEMA = """
CREATE TABLE IF NOT EXISTS soz (id INTEGER PRIMARY KEY, imza TEXT NOT NULL UNIQUE, kaynak TEXT NOT NULL, not_id INTEGER, satir_id INTEGER, is_id INTEGER, kim TEXT NOT NULL DEFAULT '', metin TEXT NOT NULL,
  tarih TEXT NOT NULL, durum TEXT NOT NULL DEFAULT 'aday', hatirlatma_id INTEGER, bulundu TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS soz_durum ON soz(durum, tarih);
"""
_TABLO, _GORULEN = set(), {}


class Hata(Exception):
    pass


def tablolar():
    p = vt.dosya()
    if p in _TABLO:
        return
    with vt._KILIT:
        vt.ac_kilitsiz().executescript(SEMA)
    _TABLO.add(p)


def _imza(metin, tarih):
    return hashlib.sha1((" ".join(T.kucuk(metin).split()) + "|" + tarih).encode("utf-8")).hexdigest()


def _ekle(c, kaynak, metin, tarih, kim="", not_id=None, satir_id=None, is_id=None):
    return c.execute("INSERT INTO soz (imza, kaynak, not_id, satir_id, is_id, kim, metin, tarih, bulundu) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT(imza) DO NOTHING",
                     (_imza(metin, tarih), kaynak, not_id, satir_id, is_id, str(kim or "")[:60], metin[:300], tarih, vt.simdi())).rowcount > 0


def tara():
    """Son bakıştan beri yazılan / değişen satırlar. Döner: yeni adaylar."""
    tablolar()
    son = vt.ayar_oku("soz_son_bakis", None)
    simdi = vt.simdi()
    if not son:      # ilk açılış: yalnız bugün yazılanlardan başla
        son = simdi[:10] + " 00:00:00"
    # şu an yazılmakta olan satır (son 45 sn) bekler; yarım cümleden söz çıkmasın
    sinir = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(time.time() - 45))
    yeni = []
    L = vt.oku("SELECT s.id, s.not_id, s.metin, s.guncelleme FROM satir s JOIN not_ n ON n.id = s.not_id WHERE s.silindi IS NULL AND n.silindi IS NULL AND s.metin <> '' AND s.guncelleme > ? AND s.guncelleme <= ? ORDER BY s.guncelleme LIMIT 500", son, sinir)
    if not L and son >= sinir:
        return []
    with vt.Islem() as c:
        for r in L:
            g = date.fromisoformat(r["guncelleme"][:10])
            B = T.sozler(r["metin"], g)
            im = {_imza(b["metin"], b["tarih"]) for b in B}
            for x in c.execute("SELECT id, imza FROM soz WHERE satir_id = ? AND durum = 'aday'", (r["id"],)).fetchall():      # satır düzeltildiyse eski aday düşer
                if x["imza"] not in im:
                    c.execute("DELETE FROM soz WHERE id = ?", (x["id"],))
            for b in B:
                if b["tarih"] >= date.today().isoformat() and _ekle(c, "not", b["metin"], b["tarih"], not_id=r["not_id"], satir_id=r["id"]):
                    yeni.append(b)
        vt.ayar_yaz(c, "soz_son_bakis", max(L[-1]["guncelleme"], son) if len(L) == 500 else max(sinir, son))
    return yeni


def toplantidan(is_id, l):
    """Asıl bilgisayarın toplantı kaydından çıkardığı sözler (yönetici alanına)."""
    tablolar()
    n = 0
    with vt.Islem() as c:
        for x in l[:30]:
            try:
                t = date.fromisoformat(str(x.get("tarih") or "")).isoformat()
            except (ValueError, AttributeError):
                continue
            m = str(x.get("metin") or "").strip()
            if len(m) >= 4 and t >= date.today().isoformat():
                n += _ekle(c, "toplanti", m, t, kim=x.get("kim"), is_id=int(is_id))
    return n


def liste():
    tablolar()
    b = date.today().isoformat()
    ad = {r["id"]: r["baslik"] for r in vt.oku("SELECT id, baslik FROM not_ WHERE silindi IS NULL")}
    l = vt.oku("SELECT * FROM soz WHERE durum = 'takip' OR (durum = 'aday' AND tarih >= ?) ORDER BY tarih, id LIMIT 200", b)
    y = lambda x: {"id": x["id"], "metin": x["metin"], "kim": x["kim"], "tarih": x["tarih"], "kaynak": ad.get(x["not_id"], "") if x["kaynak"] == "not" else "Toplantı", "not_id": x["not_id"] if x["not_id"] in ad else None, "is_id": x["is_id"],
                   "gecti": x["tarih"] < b}      # noqa: E731
    return {"aday": [y(x) for x in l if x["durum"] == "aday" and (x["kaynak"] != "not" or x["not_id"] in ad)], "takip": [y(x) for x in l if x["durum"] == "takip"]}


def say():
    return len(liste()["aday"])


def cevapla(sid, islem, kim, tarih=None):
    """takip: hatırlatma kurulur (o günün sabahı 09.00) · gec: bir daha sorulmaz · bitti: söz yerine geldi, hatırlatma kalkar."""
    tablolar()
    x = vt.tek("SELECT * FROM soz WHERE id = ?", int(sid))
    if not x:
        raise Hata("Bu söz artık yok (not düzeltilmiş olabilir).")
    if islem == "takip":
        if x["durum"] == "takip":
            return x["hatirlatma_id"]
        t = str(tarih or x["tarih"])
        try:
            date.fromisoformat(t)
        except ValueError:
            raise Hata("Tarih geçersiz.") from None
        z = t + " 09:00"
        if z <= time.strftime("%Y-%m-%d %H:%M"):      # bugünün sözü: bir saat sonra
            z = time.strftime("%Y-%m-%d %H:%M", time.localtime(time.time() + 3600))
        h = BL.kur("Söz: " + ((x["kim"] + ": ") if x["kim"] else "") + x["metin"], z, kim, not_id=x["not_id"])
        with vt.Islem() as c:
            c.execute("UPDATE soz SET durum = 'takip', hatirlatma_id = ?, tarih = ? WHERE id = ?", (h, t, int(sid)))
        return h
    if islem not in ("gec", "bitti"):
        raise Hata("Bilinmeyen işlem.")
    if x["hatirlatma_id"]:
        BL.durum_yaz(x["hatirlatma_id"], "tamam" if islem == "bitti" else "iptal", kim)
    with vt.Islem() as c:
        c.execute("UPDATE soz SET durum = ? WHERE id = ?", (islem, int(sid)))


def _bildir(yeni):
    if not yeni:
        return
    try:
        BL.herkese({"baslik": "Bir söz buldum" if len(yeni) == 1 else "%d söz buldum" % len(yeni), "metin": "«%s» — takip edeyim mi?" % yeni[0]["metin"][:120], "id": None,
                    "sessiz": bool(vt.ayar_oku("bildirim_sessiz", True)), "adres": "/#sozler", "etiket": "soz"})
    except Exception:      # noqa: BLE001 — bildirim gitmese de listede durur
        pass


def bir_tur():
    if vt.var_mi() and dugme.acik("soz"):
        tablolar()
        BL.tablolar()
        _bildir(tara())


def _uye_turu(u):
    with vt.baglam(u):
        bir_tur()


async def zamanlayici():
    from . import fis, kimlik as K
    while True:
        await asyncio.sleep(60)
        try:
            if ayar.kok_hazir():
                await asyncio.to_thread(bir_tur)
                for u in await asyncio.to_thread(K.acik_uyeler):
                    try:
                        await asyncio.to_thread(_uye_turu, u)
                    except Exception:      # noqa: BLE001
                        pass
                await asyncio.to_thread(fis.bosalt)
        except Exception:      # noqa: BLE001 — sonraki turda yeniden denenir
            pass
