"""2.3 — Depo'yu telefondan güncelleme (işletme sahibi 22.12.2026 20.37: «Sunucuma bağlanamıyorsun… ona da bir ayar yap»).

Nasıl çalışır: yönetici Ayarlar → «Depo sürümü» kartından bakar, iki dokunuşla onaylar. Kendiliğinden hiçbir şey kurulmaz.
* Kaynak SABİTTİR: işletmenin kendi herkese açık deposu (github.com/neyapsakki/egemen). Adres ekrandan ya da istekten değiştirilemez.
* sistem/surum.json her dosyanın SHA256 özetini taşır; tek bir dosya bile tutmazsa kurulum başlamaz. Yalnız değişen dosyalar iner.
* Kurulumu, çift tıklanan paketin aynısı olan egemen-kur.ps1 yapar (yedek, deneme, sağlık denetimi, açılmazsa eskisine dönüş).
* Yönetici izni istemez, Windows ayarına dokunmaz. Eski sürüme bu yoldan dönülmez."""
import asyncio
import hashlib
import json
import os
import re
import shutil
import subprocess
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

from . import ayar, vt

DEPO_AD = "neyapsakki/egemen"
API = os.environ.get("DEPO_GUNCELLE_API") if os.environ.get("DEPO_DENEME") == "1" else None
API_KOK = API or "https://api.github.com/repos/" + DEPO_AD
HAM_KOK = API or "https://raw.githubusercontent.com/" + DEPO_AD
YOL = re.compile(r"^(?:depo/[A-Za-z0-9_./-]+|egemen-kur\.ps1)$")
KL = os.path.join(ayar.PROGRAM, "guncelle")
_D = {"asama": "", "suruyor": False, "hata": ""}
_KILIT = threading.Lock()


class Hata(Exception):
    pass


def _al(u, sinir=200 << 20, accept=None):
    r = urllib.request.Request(u, headers=dict({"User-Agent": "BilginDepo"}, **({"Accept": accept} if accept else {})))
    try:
        with urllib.request.urlopen(r, timeout=60) as y:
            b = y.read(sinir + 1)
    except urllib.error.HTTPError as h:
        raise Hata("GitHub cevap vermedi (%d). Biraz sonra yeniden deneyin." % h.code) from None
    except (urllib.error.URLError, OSError) as h:
        raise Hata("İnternete ulaşılamadı: %s" % str(getattr(h, "reason", h))[:100]) from None
    if len(b) > sinir:
        raise Hata("Dosya beklenenden büyük.")
    return b


def _s(v):
    return tuple(int(x) for x in re.findall(r"\d+", v)[:4])


def _ozet(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _liste():
    """(yayın kimliği, surum.json)"""
    sha = _al(API_KOK + "/commits/main", 200, "application/vnd.github.sha").decode("ascii", "replace").strip()
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise Hata("GitHub'dan beklenmeyen cevap geldi.")
    try:
        j = json.loads(_al("%s/%s/sistem/surum.json" % (HAM_KOK, sha), 4 << 20))
        d = j["dosyalar"]
        if not re.fullmatch(r"\d+(\.\d+){1,3}", j["depo"]) or "egemen-kur.ps1" not in d or "depo/ayar.py" not in d:
            raise ValueError
        for y, o in d.items():
            if not YOL.match(y) or ".." in y or not re.fullmatch(r"[0-9a-f]{64}", o):
                raise ValueError
    except (ValueError, KeyError, TypeError):
        raise Hata("Sürüm bilgisi okunamadı.") from None
    return sha, j


def bak():
    sha, j = _liste()
    return dict(durum(), yeni=j["depo"] if _s(j["depo"]) > _s(ayar.SURUM) else "", son=j["depo"], yenilikler=[str(x)[:200] for x in j.get("yenilikler") or []][:12])


def ekip_bak():
    """2.5.2: Asıl bilgisayardaki Ekip için yeni sürüm var mı."""
    from . import ekip as EP
    _, j = _liste()
    d = EP.guncelleme_durumu()
    son = str(j.get("ekip") or "")
    yeni = son if d["var"] and isinstance(j.get("ekip_dosyalar"), dict) and re.fullmatch(r"\d+(\.\d+){1,3}", son) and _s(son) > _s(str(d["surum"] or "0")) else ""
    return dict(d, yeni=yeni, son=son, yenilikler=[str(x)[:200] for x in j.get("yenilikler") or []][:12])


def ekip_basla(surum, kim):
    from . import ekip as EP
    _, j = _liste()
    if j.get("ekip") != surum:
        raise Hata("Bu arada başka bir sürüm yayımlandı (%s). Yeniden bakın." % j.get("ekip"))
    EP.guncelle_iste(surum, kim)


def _sonuc_yolu():
    return os.path.join(KL, "SONUC.json")


def _is_yolu():
    return os.path.join(KL, "is.json")


def _json(p):
    try:
        with open(p, encoding="utf-8-sig") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def durum():
    i, s = _json(_is_yolu()), _json(_sonuc_yolu())
    d = {"surum": ayar.SURUM, "suruyor": _D["suruyor"], "asama": _D["asama"], "hata": _D["hata"], "son_is": None}
    if i:
        bitti = bool(s) and s.get("hedef") == i["hedef"] and s.get("t", 0) >= i["t"] - 5
        d["son_is"] = {"hedef": i["hedef"], "basla": i["basla"], "bitti": bitti, "tamam": bitti and bool(s.get("tamam")) and ayar.SURUM == i["hedef"], "yazi": (s or {}).get("sonuc") or [] if bitti else []}
        if not bitti and time.time() - i["t"] < 2400:
            d.update(suruyor=True, asama=d["asama"] or "Kuruluyor. Depo bir dakika kadar kapanıp açılır…")
    return d


def basla(surum, kim):
    """surum: ekranda onaylanan sürüm; o arada başkası yayımlandıysa kurulmaz."""
    from . import telefon as TE, yedek as Y
    with _KILIT:
        if durum()["suruyor"]:
            raise Hata("Güncelleme zaten sürüyor.")
        if TE._IS.get("suruyor"):
            raise Hata("Telefon yedeği sürüyor. Bitince güncelleyin.")
        if Y.durum().get("calisiyor"):
            raise Hata("Korgun yedeği alınıyor. Bitince güncelleyin.")
        _D.update(suruyor=True, asama="Yeni sürüm iniyor…", hata="")
    try:
        sha, j = _liste()
        if j["depo"] != surum:
            raise Hata("Bu arada başka bir sürüm yayımlandı (%s). Sayfayı yenileyip yeniden bakın." % j["depo"])
        if _s(surum) <= _s(ayar.SURUM):
            raise Hata("Depo zaten güncel.")
    except BaseException as h:
        _D.update(suruyor=False, asama="", hata=str(h)[:200])
        raise
    threading.Thread(target=_calis, args=(sha, j, kim), daemon=True, name="guncelle").start()


def _hazirla(sha, j):
    """Paketi kurar: aynı dosyalar kurulu programdan alınır, değişenler iner; hepsinin özeti denetlenir."""
    pk = os.path.join(KL, "paket")
    if os.path.isdir(pk):
        shutil.rmtree(pk)
    d = j["dosyalar"]
    ins = [y for y in d if not (y.startswith("depo/") and os.path.isfile(os.path.join(ayar.PROGRAM, *y.split("/"))) and _ozet(os.path.join(ayar.PROGRAM, *y.split("/"))) == d[y])]
    if shutil.disk_usage(ayar.PROGRAM).free < 2 << 30:
        raise Hata("Sunucu'nun C: diskinde en az 2 GB boş yer gerekli.")
    n = 0
    for y, o in d.items():
        h = os.path.join(pk, *y.split("/"))
        os.makedirs(os.path.dirname(h), exist_ok=True)
        if y in ins:
            k = "sistem/kurulum/" + y if y == "egemen-kur.ps1" else "sistem/" + y
            for dn in range(3):
                try:
                    b = _al("%s/%s/%s" % (HAM_KOK, sha, urllib.parse.quote(k)))
                    break
                except Hata:
                    if dn == 2:
                        raise
                    time.sleep(3)
            if hashlib.sha256(b).hexdigest() != o:
                raise Hata("İnen dosya beklenenle aynı değil (%s). Hiçbir şey değiştirilmedi." % y)
            with open(h, "wb") as f:
                f.write(b)
            n += 1
            _D["asama"] = "Yeni sürüm iniyor (%d / %d dosya)…" % (n, len(ins))
        else:
            shutil.copyfile(os.path.join(ayar.PROGRAM, *y.split("/")), h)
            if _ozet(h) != o:
                raise Hata("Dosya kopyalanamadı (%s)." % y)
    return pk


def _calis(sha, j, kim):
    try:
        os.makedirs(KL, exist_ok=True)
        pk = _hazirla(sha, j)
        _D["asama"] = "Kuruluyor. Depo bir dakika kadar kapanıp açılır…"
        if os.path.exists(_sonuc_yolu()):
            os.remove(_sonuc_yolu())
        with open(_is_yolu(), "w", encoding="utf-8") as f:
            json.dump({"hedef": j["depo"], "onceki": ayar.SURUM, "t": time.time(), "basla": vt.simdi(), "kim": kim, "yayin": sha}, f)
        with vt.ana(), vt.Islem() as c:
            vt.gecmis_yaz(c, kim, "guncelle", j["depo"], ayrinti={"onceki": ayar.SURUM, "yayin": sha})
        a = ["powershell" if ayar.WINDOWS else "pwsh", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", os.path.join(pk, "egemen-kur.ps1"), "-Uzaktan", _sonuc_yolu()]
        with open(os.path.join(KL, "cikti.txt"), "wb") as f:
            k = dict(stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT, cwd=ayar.PROGRAM, close_fds=True)
            if ayar.WINDOWS:      # Depo kapanınca kurulum kapanmasın
                try:
                    p = subprocess.Popen(a, creationflags=0x08000000 | 0x00000200 | 0x01000000, **k)
                except OSError:
                    p = subprocess.Popen(a, creationflags=0x08000000 | 0x00000200, **k)
            else:
                p = subprocess.Popen(a, start_new_session=True, **k)
        p.wait()      # Depo yeniden açılırsa buraya dönülmez; acilis() sonucu bildirir
        if not _json(_sonuc_yolu()):
            raise Hata("Kurulum beklenmedik biçimde durdu. Depo eski sürümle çalışıyor.")
        _bildir()
        _D.update(suruyor=False, asama="")
    except Exception as h:      # noqa: BLE001
        try:
            os.remove(_is_yolu())
        except OSError:
            pass
        _D.update(suruyor=False, asama="", hata=str(h)[:300])


def _bildir():
    d = durum()["son_is"]
    isr = os.path.join(KL, "bildirildi")
    i = _json(_is_yolu())
    if not d or not d["bitti"] or not i or (os.path.exists(isr) and open(isr, encoding="utf-8").read() == str(i["t"])):
        return
    with open(isr, "w", encoding="utf-8") as f:
        f.write(str(i["t"]))
    from . import bildirim as BL
    with vt.ana():
        BL.herkese({"baslik": "Depo %s kuruldu" % d["hedef"] if d["tamam"] else "Depo güncellenemedi", "metin": "Notlarınız yerinde." if d["tamam"] else "Depo %s ile çalışmaya devam ediyor." % ayar.SURUM, "id": None, "adres": "/#ayarlar", "etiket": "guncelle"})


async def acilis():
    """Güncelleme sırasında yeniden açıldıysak sonucu bekler ve haber verir."""
    for _ in range(240):
        i = _json(_is_yolu())
        if not i or time.time() - i["t"] > 7200:
            return
        try:
            if (await asyncio.to_thread(durum))["son_is"]["bitti"]:
                await asyncio.to_thread(_bildir)
                return
        except Exception:      # noqa: BLE001
            pass
        await asyncio.sleep(10)
