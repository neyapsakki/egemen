"""2.5.9 — Bilgin Ekip'i telefondan güncelleme (işletme sahibi 24.12.2026 10.31: «Ben bilgisayar başına geçemem, uzakta olacağım»).

Depo'daki «Güncelle» düğmesinin Asıl bilgisayar için olanı; aynı kurallarla (depo/guncelle.py):
* Yalnız işletme sahibi, telefonda iki dokunuşla başlatır. Kendiliğinden hiçbir şey kurulmaz; yapay zekâ bu isteği açamaz (istek yalnız Depo'nun nabız cevabında, yönetici düğmesiyle gelir).
* Kaynak SABİTTİR: github.com/neyapsakki/egemen. Adres istekten değiştirilemez; eski sürüme bu yoldan dönülmez.
* sistem/surum.json her dosyanın SHA256 özetini taşır; tek dosya bile tutmazsa kurulum başlamaz.
* Kurulumu, elle çift tıklanan paketin aynısı olan egemen-kur.ps1 yapar (deneme, yedek, anayasa denetimi, açılmazsa eskisine dönüş).
Windows'un izin penceresi çıkmaz çünkü Ekip'in görevi kurulumda sizin onayınızla yönetici yetkisiyle kaydedildi; hiçbir izin penceresine program basmaz."""
import hashlib
import json
import logging
import os
import re
import shutil
import subprocess
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

from . import SURUM, ayar

log = logging.getLogger("ekip.guncelle")
DEPO_AD = "neyapsakki/egemen"
DENEME = os.environ.get("BILGIN_GUNCELLE_API") if os.environ.get("BILGIN_DENEME") == "1" else None
API_KOK = DENEME or "https://api.github.com/repos/" + DEPO_AD
HAM_KOK = DENEME or "https://raw.githubusercontent.com/" + DEPO_AD
YOL = re.compile(r"^(?:ekip/[A-Za-z0-9_./-]+|egemen-kur\.ps1)$")
_D = {"asama": "", "hata": "", "suruyor": False}
_KILIT = threading.Lock()
GOREV = "BilginEkipGuncelle"


class Hata(Exception):
    pass


def _kl(*a):
    return os.path.join(str(ayar.KOK), "guncelle", *a)


def _json(p):
    try:
        with open(p, encoding="utf-8-sig") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _s(v):
    return tuple(int(x) for x in re.findall(r"\d+", str(v))[:4])


def _al(u, sinir=60 << 20, accept=None):
    r = urllib.request.Request(u, headers=dict({"User-Agent": "BilginEkip"}, **({"Accept": accept} if accept else {})))
    try:
        with urllib.request.urlopen(r, timeout=60) as y:
            b = y.read(sinir + 1)
    except urllib.error.HTTPError as h:
        raise Hata("GitHub cevap vermedi (%d)." % h.code) from None
    except (urllib.error.URLError, OSError) as h:
        raise Hata("İnternete ulaşılamadı: %s" % str(getattr(h, "reason", h))[:100]) from None
    if len(b) > sinir:
        raise Hata("Dosya beklenenden büyük.")
    return b


def _ozet(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def liste():
    """(yayın kimliği, sürüm, {yol: özet})"""
    sha = _al(API_KOK + "/commits/main", 200, "application/vnd.github.sha").decode("ascii", "replace").strip()
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise Hata("GitHub'dan beklenmeyen cevap geldi.")
    try:
        j = json.loads(_al("%s/%s/sistem/surum.json" % (HAM_KOK, sha), 4 << 20))
        d = dict(j["ekip_dosyalar"], **{"egemen-kur.ps1": j["dosyalar"]["egemen-kur.ps1"]})
        if not re.fullmatch(r"\d+(\.\d+){1,3}", j["ekip"]) or "ekip/program/bilgin_ekip/__init__.py" not in d:
            raise ValueError
        for y, o in d.items():
            if not YOL.match(y) or ".." in y or not re.fullmatch(r"[0-9a-f]{64}", o):
                raise ValueError
    except (ValueError, KeyError, TypeError):
        raise Hata("Sürüm bilgisi okunamadı.") from None
    return sha, j["ekip"], d


def durum():
    """Depo'ya nabızla giden kısa durum (telefon bunu gösterir)."""
    i, s = _json(_kl("is.json")), _json(_kl("SONUC.json"))
    d = {"suruyor": _D["suruyor"], "asama": _D["asama"], "hata": _D["hata"]}
    if i:
        bitti = bool(s) and s.get("t", 0) >= i["t"] - 5
        d.update(hedef=i["hedef"], bitti=bitti, tamam=bitti and SURUM == i["hedef"], t=int(i["t"]))
        if bitti and not d["tamam"] and s.get("tamam") and s.get("hedef") == i["hedef"] and time.time() - i["t"] < 3600:
            d.update(bitti=False, suruyor=True, asama="Kuruldu, yeniden açılıyor…")
        elif bitti and not d["tamam"]:
            d["hata"] = " ".join(str(x) for x in s.get("sonuc") or [])[:300] or "Kurulum bitmedi."
        elif not bitti and not _D["suruyor"] and time.time() - i["t"] < 3600:
            d.update(suruyor=True, asama="Kuruluyor…")
        elif not bitti and not _D["suruyor"]:
            d["hata"] = "Kurulumdan sonuç gelmedi; %s sürümü çalışıyor." % SURUM
    return d


def hazirla(sha, d):
    """Paketi kurar: aynı dosyalar kurulu programdan, değişenler GitHub'dan; hepsinin özeti denetlenir."""
    pk = _kl("paket")
    if os.path.isdir(pk):
        shutil.rmtree(pk)
    if shutil.disk_usage(str(ayar.KOK)).free < 6 << 30:
        raise Hata("Bilgisayarın diskinde en az 6 GB boş yer gerekli.")
    var = {y: os.path.join(str(ayar.KOK), *y.split("/")[1:]) for y in d if y.startswith("ekip/")}
    ins = [y for y in d if not (y in var and os.path.isfile(var[y]) and _ozet(var[y]) == d[y])]
    n = 0
    for y, o in d.items():
        h = os.path.join(pk, *y.split("/"))
        os.makedirs(os.path.dirname(h), exist_ok=True)
        if y in ins:
            k = "sistem/kurulum/" + y if y == "egemen-kur.ps1" else "sistem/bilgin-" + y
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
            shutil.copyfile(var[y], h)
            if _ozet(h) != o:
                raise Hata("Dosya kopyalanamadı (%s)." % y)
    return pk


def _gorev_betigi(pk):
    """Kurulum ayrı bir görevde koşar: Ekip kapanınca kurulum da kapanmasın. Yetkisi ve kullanıcısı Ekip'in kendi göreviyle AYNIDIR, fazlası değil; bitince kendini siler."""
    q = lambda s: "'" + str(s).replace("'", "''") + "'"      # noqa: E731
    arg = '-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File "%s" -UzakEkip "%s"' % (os.path.join(pk, "egemen-kur.ps1"), _kl("SONUC.json"))
    return ("$ErrorActionPreference='Stop';$g=Get-ScheduledTask -TaskName 'BilginEkip' -TaskPath '\\Bilgin\\';"
            "$a=New-ScheduledTaskAction -Execute 'powershell.exe' -Argument %s;"
            "$s=New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Hours 3);"
            # 24.12 (gerçek bilgisayar): kullanıcı adı bilgisayar adıyla aynıysa geri okunan kısa ad («frknb») bilgisayarın kendisini gösterir → «UserId: Parametre hatalı». Tam ad (BİLGİSAYAR\\kullanıcı) gerekir.
            "$n=[Security.Principal.WindowsIdentity]::GetCurrent().Name;$k=$g.Principal;"
            "if($n.Split('\\')[-1] -eq \"$($k.UserId)\".Split('\\')[-1]){$k=New-ScheduledTaskPrincipal -UserId $n -LogonType $g.Principal.LogonType -RunLevel $g.Principal.RunLevel};"
            "Register-ScheduledTask -TaskName '%s' -TaskPath '\\Bilgin\\' -Action $a -Principal $k -Settings $s -Force|Out-Null;"
            "Start-ScheduledTask -TaskName '%s' -TaskPath '\\Bilgin\\';'basladi'" % (q(arg), GOREV, GOREV))


def _calis(hedef, mesgul, yer_ac):
    try:
        _D.update(asama="Yeni sürüm iniyor…")
        sha, son, d = liste()
        if son != hedef:
            raise Hata("Bu arada başka bir sürüm yayımlandı (%s). Yeniden bakıp güncelleyin." % son)
        os.makedirs(_kl(), exist_ok=True)
        pk = hazirla(sha, d)
        t = time.time()
        while mesgul():
            _D["asama"] = "İndi. Süren iş bitince kurulacak…"
            if time.time() - t > 2700:
                raise Hata("Süren iş 45 dakikada bitmedi; bitince yeniden deneyin.")
            time.sleep(3)
        _D["asama"] = "Kuruluyor. Bilgisayardaki yapay zekâ birkaç dakika kapanıp açılır…"
        if os.path.exists(_kl("SONUC.json")):
            os.remove(_kl("SONUC.json"))
        i = {"hedef": hedef, "onceki": SURUM, "t": time.time(), "yayin": sha}
        with open(_kl("is.json"), "w", encoding="utf-8") as f:
            json.dump(i, f)
        yer_ac()
        r = subprocess.run(["powershell" if ayar.WINDOWS else "pwsh", "-NoProfile", "-Command", _gorev_betigi(pk)], capture_output=True, timeout=90, creationflags=0x08000000 if ayar.WINDOWS else 0)
        if b"basladi" not in r.stdout:
            os.remove(_kl("is.json"))
            raise Hata("Kurulum başlatılamadı: %s" % (r.stderr or r.stdout).decode("utf-8", "replace").strip()[:200])
        log.info("güncelleme başladı: %s → %s", SURUM, hedef)
        t = time.time()      # program yerine konurken bu süreç kapatılır; buraya ancak kurulum programa dokunmadan durursa varılır
        while time.time() - t < 3600 and not _json(_kl("SONUC.json")):
            time.sleep(3)
        _D.update(suruyor=False, asama="")
    except Exception as h:      # noqa: BLE001
        log.warning("güncelleme olmadı: %s", h)
        _D.update(suruyor=False, asama="", hata=str(h)[:300])


def iste(istek, mesgul, yer_ac=lambda: None):
    """istek: Depo'nun nabız cevabındaki {"surum": "2.5.10"}. mesgul: süren iş var mı. Döner: başladı mı."""
    hedef = str((istek or {}).get("surum") or "")
    if not re.fullmatch(r"\d+(\.\d+){1,3}", hedef):
        return False
    with _KILIT:
        if _D["suruyor"]:
            return False
        if _s(hedef) <= _s(SURUM):
            _D.update(hata="Bilgisayardaki sürüm zaten güncel (%s)." % SURUM)
            return False
        _D.update(suruyor=True, asama="Hazırlanıyor…", hata="")
    threading.Thread(target=_calis, args=(hedef, mesgul, yer_ac), daemon=True, name="guncelle").start()
    return True


def suruyor():
    return _D["suruyor"]
