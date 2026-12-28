"""2.4.1 — Asıl bilgisayarın bu diskte kullandığı alan (oyun, program). İşletme sahibi 23.12.2026: «yer ayırma; var olan diski kullansın,
sınırı olsun, dolunca Depo'dan benden istesin; kullanıcılara verdiğim alan sınırı gibi».

* Veri diskinin kökündeki «ASIL-DISKI» klasöründe tek bir disk dosyası durur; doldukça büyür, baştan yer kaplamaz.
* Asıl bilgisayar «durum.json» yazar (dolu / sınır); Depo «sinir.json» yazar (istenen sınır). Asıl en geç 5 dakikada uygular; açık program kapanmaz.
* Depo o klasörde başka hiçbir şeye dokunmaz. Klasör yoksa bölüm görünmez."""
import asyncio
import json
import os
import shutil
import threading
import time

from . import ayar, vt

AD = "ASIL-DISKI"
TAVAN = 8000      # GB: disk dosyasının en çok alabileceği
ORAN, AZ = 0.90, 20      # %90 dolunca ya da 20 GB'tan az kalınca sorulur
UYAR = "asil_disk_uyari"
_YAZ = threading.Lock()


class Hata(Exception):
    pass


def klasor():
    k = os.environ.get("DEPO_ASIL_DISK")
    if k:
        return k
    kok = ayar.kok()
    return os.path.join(os.path.dirname(os.path.abspath(kok)), AD) if kok else None


def _oku(ad):
    try:
        with open(os.path.join(klasor(), ad), encoding="utf-8-sig") as f:
            v = json.load(f)
        return v if isinstance(v, dict) else {}
    except (OSError, ValueError, TypeError):
        return {}


def _sayi(v):
    try:
        v = float(str(v).strip().replace(",", "."))
    except (TypeError, ValueError):
        return None
    return v if v == v and abs(v) < 1e9 else None


def durum():
    k = klasor()
    if not k or not os.path.isdir(k):
        return {"var": False}
    d, s = _oku("durum.json"), _oku("sinir.json")
    dolu, sinir, istenen = _sayi(d.get("dolu_gb")), _sayi(d.get("sinir_gb")), _sayi(s.get("gb"))
    from . import dosya as D
    bos = shutil.disk_usage(k).free / (1 << 30)
    en_cok = int(min(TAVAN, max(0, bos - D.min_bos_gb()) + (dolu or 0)))
    doluyor = bool(dolu is not None and sinir and (dolu >= sinir * ORAN or sinir - dolu < AZ))
    bekleyen = bool(istenen and sinir and abs(istenen - sinir) >= 1.5)
    u = vt.ayar_oku(UYAR, {}) or {}
    return {"var": True, "bagli": dolu is not None, "dolu_gb": dolu, "sinir_gb": sinir or istenen, "istenen_gb": istenen, "bekleyen": bekleyen, "doluyor": doluyor,
            "istek": doluyor and not bekleyen and not (u.get("hayir") and u.get("sinir") == sinir), "en_cok_gb": en_cok, "disk_bos_gb": round(bos), "son": d.get("zaman"), "hata": d.get("hata") or None}


def sinir_yaz(gb, kim):
    d = durum()
    if not d["var"]:
        raise Hata("Asıl bilgisayarın alanı henüz açılmadı.")
    v = _sayi(gb)
    if v is None or v < 10:
        raise Hata("Sınırı GB olarak yazın (en az 10).")
    v = int(round(v))
    if d["dolu_gb"] is not None and v < d["dolu_gb"] + 5:
        raise Hata("Şu an %d GB dolu; sınır bundan küçük olamaz." % round(d["dolu_gb"]))
    if v > d["en_cok_gb"] and v > (d["sinir_gb"] or 0):
        raise Hata("Diskte bu kadar yer yok; en çok %d GB verilebilir (yedeklere yer kalsın diye)." % d["en_cok_gb"])
    y = os.path.join(klasor(), "sinir.json")
    with _YAZ:
        for deneme in range(6):      # Asıl o anda okuyorsa Windows yerine koymaya izin vermez; biraz sonra yeniden
            try:
                with open(y + ".yeni", "w", encoding="utf-8") as f:
                    json.dump({"gb": v, "zaman": int(time.time())}, f)
                os.replace(y + ".yeni", y)
                break
            except OSError as e:
                if deneme == 5:
                    raise Hata("Sınır yazılamadı: %s" % e.strerror)
                time.sleep(0.4)
    with vt.Islem() as c:
        vt.ayar_yaz(c, UYAR, {})
        vt.gecmis_yaz(c, kim, "asil_disk", "%d GB" % v, ayrinti={"onceki_gb": d["sinir_gb"], "yeni_gb": v})
    return durum()


def hayir():
    """«Hayır, böyle kalsın»: bu sınır için bir daha sorulmaz."""
    s = durum().get("sinir_gb")
    with vt.Islem() as c:
        vt.ayar_yaz(c, UYAR, {"hayir": True, "sinir": s})
    return durum()


def denetle():
    """Doluyorsa telefona bir kez sorar; cevap gelmezse günde bir hatırlatır."""
    d = durum()
    if not d.get("istek"):
        return False
    u = vt.ayar_oku(UYAR, {}) or {}
    if u.get("sinir") == d["sinir_gb"] and time.time() - (u.get("zaman") or 0) < 86400:
        return False
    with vt.Islem() as c:
        vt.ayar_yaz(c, UYAR, {"sinir": d["sinir_gb"], "zaman": int(time.time())})
    from . import bildirim as BL
    BL.herkese({"baslik": "Asıl'ın diski doluyor", "metin": "%d GB'ın %d GB'ı doldu. Daha yer verilsin mi?" % (round(d["sinir_gb"]), round(d["dolu_gb"])), "id": None, "adres": "/#asildisk", "etiket": "asildisk"})
    return True


async def zamanlayici():
    def tur():
        with vt.ana():
            denetle()
    while True:
        await asyncio.sleep(600)
        try:
            await asyncio.to_thread(tur)
        except Exception:      # noqa: BLE001 — disk çıkmışsa sonraki turda yeniden bakılır
            pass
