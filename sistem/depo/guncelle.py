"""2.3 — Depo'yu telefondan güncelleme (işletme sahibi 22.12.2026 20.37: «Sunucuma bağlanamıyorsun… ona da bir ayar yap»).

Nasıl çalışır: yönetici Ayarlar → «Depo sürümü» kartından bakar, iki dokunuşla onaylar. Kendiliğinden hiçbir şey kurulmaz.
* Kaynak SABİTTİR: işletmenin kendi herkese açık deposu (github.com/neyapsakki/egemen). Adres ekrandan ya da istekten değiştirilemez.
* sistem/surum.json her dosyanın SHA256 özetini taşır; tek bir dosya bile tutmazsa kurulum başlamaz. Yalnız değişen dosyalar iner.
* Kurulumu, çift tıklanan paketin aynısı olan egemen-kur.ps1 yapar (yedek, deneme, sağlık denetimi, açılmazsa eskisine dönüş).
* 2.5.2: işletme sahibi «Kendiliğinden güncellensin» anahtarını KENDİSİ açtıysa (varsayılan kapalı) onay yerine o anahtar geçer; ötekiler aynen geçerlidir.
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


_ONBELLEK = [0.0, None]


def _liste_o(sn=100):
    """2.6.36: kendiliğinden bakışta aynı turda GitHub'a bir kez sorulur (sınır saatte 60 istek); elle bakışta her zaman yeniden sorulur."""
    if not _ONBELLEK[1] or time.time() - _ONBELLEK[0] > sn:
        _ONBELLEK[:] = [time.time(), _liste()]
    return _ONBELLEK[1]


def bak(liste=None):
    sha, j = liste or _liste()
    return dict(durum(), yeni=j["depo"] if _s(j["depo"]) > _s(ayar.SURUM) else "", son=j["depo"], yenilikler=[str(x)[:200] for x in j.get("yenilikler") or []][:12])


def ekip_bak(liste=None):
    """2.5.2: Asıl bilgisayardaki Ekip için yeni sürüm var mı."""
    from . import ekip as EP
    _, j = liste or _liste()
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


# ------------------------------------------------------------------ 2.5.2: kendiliğinden (24.12.2026 10.51: «Ben hiçbir şeye basmadan otomatik güncellemeyi yap»)
BEKLE_SN = 300      # 2.6.8: 15 dakikaydı; telefon kopan bağlantıyı kendisi yeniden denediği için 5 dakika yeter (25.12: düzeltmeler gereksiz bekliyordu)
_SON_TUR = [""]      # 2.6.16: üst üste gelen Ekip sürümleri Depo sürümünü bekletmesin (25.12: Depo 10 dakikadır sıra alamadı)
SON_KULLANIM = [0.0]      # telefondan son yazma isteği: kullanılırken Depo kapatılıp açılmaz
_BOZUK = re.compile(r"geçmedi|açılmadı|açılamadı|aynı değil")


def _deneme_hakki(tur, surum, simdi, hata=""):
    """Aynı sürüm en çok 3 kez, en az 2 saat arayla denenir; bozuk olduğu görülen bir daha denenmez."""
    with vt.ana():
        v = vt.ayar_oku("oto_guncelle_kayit", {})
    k = (v if isinstance(v, dict) else {}).get(tur) or {}
    if k.get("surum") != surum:
        return True
    return not (k.get("bozuk") or _BOZUK.search(hata or "") or k.get("sayi", 0) >= 3 or simdi - k.get("t", 0) < 7200)


def _kaydet(tur, surum, simdi):
    with vt.ana():      # Islem'in içinden okunmaz: kilit kendini bekler
        v = vt.ayar_oku("oto_guncelle_kayit", {})
    v = dict(v) if isinstance(v, dict) else {}
    k = v.get(tur) or {}
    v[tur] = {"surum": surum, "t": simdi, "sayi": (k.get("sayi", 0) if k.get("surum") == surum else 0) + 1}
    with vt.ana(), vt.Islem() as c:
        vt.ayar_yaz(c, "oto_guncelle_kayit", v)


def oto_tur(simdi=None):
    """Yeni sürüm varsa kurdurur. Önce bilgisayardaki Ekip, o bitince Depo. Döner: yapılan ("" = bir şey yok)."""
    from . import dugme, ekip as EP
    simdi = simdi or time.time()
    if not dugme.acik("oto_guncelle"):
        return ""
    e = EP.guncelleme_durumu()
    if e.get("suruyor") or durum()["suruyor"]:
        return ""
    once_depo = _SON_TUR[0] == "ekip" and simdi - SON_KULLANIM[0] >= BEKLE_SN
    _SON_TUR[0] = ""
    if e.get("var") and e.get("cevrimici") and e.get("destek") and not (once_depo and bak(_liste_o()).get("yeni")):
        b = ekip_bak(_liste_o())
        if b["yeni"] and _deneme_hakki("ekip", b["yeni"], simdi, b["hata"] if (b.get("son_is") or {}).get("hedef") == b["yeni"] else ""):
            _SON_TUR[0] = "ekip"
            _kaydet("ekip", b["yeni"], simdi)
            ekip_basla(b["yeni"], "Kendiliğinden güncelleme")
            return "ekip " + b["yeni"]
    if simdi - SON_KULLANIM[0] < BEKLE_SN:
        return ""
    b = bak(_liste_o())
    i = b.get("son_is") or {}
    if b["yeni"] and _deneme_hakki("depo", b["yeni"], simdi, "geçmedi" if i.get("hedef") == b["yeni"] and i.get("bitti") and not i.get("tamam") else ""):
        _kaydet("depo", b["yeni"], simdi)
        basla(b["yeni"], "Kendiliğinden güncelleme")
        return "depo " + b["yeni"]
    return ""


def _ekip_bildir():
    """Ekip'in güncellemesi bitince (elle ya da kendiliğinden) bir kez haber verir."""
    from . import bildirim as BL, ekip as EP
    s = EP.guncelleme_durumu().get("son_is")
    if not s:
        return False
    im = "%s|%s" % (s["hedef"], s["basla"])
    with vt.ana():
        if vt.ayar_oku("ekip_guncelle_bildirildi", "") == im:
            return False
    with vt.ana(), vt.Islem() as c:
        vt.ayar_yaz(c, "ekip_guncelle_bildirildi", im)
    with vt.ana():
        BL.herkese({"baslik": "Bilgisayardaki yapay zekâ %s oldu" % s["hedef"] if s["tamam"] else "Bilgisayardaki yapay zekâ güncellenemedi", "metin": "Her şey çalışıyor." if s["tamam"] else "Eski sürümle çalışmaya devam ediyor.",
                    "id": None, "adres": "/#ayarlar", "etiket": "guncelle"})
    return True


async def oto_dongu():
    await asyncio.sleep(120)
    son = 0.0
    while True:
        try:
            await asyncio.to_thread(_ekip_bildir)
            if time.time() - son > 110:      # 2.6.36: iki dakikada bir (önce beşti): saatte 30 istek, sınır 60. 25.12: her düzeltme 5–10 dakika bekliyordu
                son = time.time()
                await asyncio.to_thread(oto_tur)
        except Exception:      # noqa: BLE001 — internet yok, GitHub cevap vermiyor: bir sonraki turda
            pass
        await asyncio.sleep(60)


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


def telefon_kullanimi(yol: str = ""):
    """Telefon uygulamasının kullanımı «son kullanım» sayacına eklenir.

    web.py çağırır: cihaz anahtarıyla gelen /v1 yolları (v1_models, v1_sohbet, v1_egemen)
    ve ses bağlantısı ws_ses. Böylece telefon konuşurken kendiliğinden güncelleme
    (oto_tur, 900 sn = 15 dk bekletme) Depo'yu kapatıp açmaz; söz yolcusu kesilmez.
    """
    SON_KULLANIM[0] = time.time()
