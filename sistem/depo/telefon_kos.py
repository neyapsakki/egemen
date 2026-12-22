"""Telefon yedeği — iPhone tarafı. Depo'nun içinde DEĞİL, ayrı bir Python ortamında (telefon-ortami) ayrı süreç olarak çalışır; pymobiledevice3'ü (GPL-3.0) kullanır.
Girdi: stdin'de tek satır JSON {"is": "liste" | "yedekle" | "incele", …}. Çıktı: satır satır JSON. Parola yalnız stdin'den gelir; ekrana, günlüğe, komut satırına yazılmaz."""
import asyncio
import json
import os
import plistlib
import sqlite3
import sys
import tempfile
import time
from pathlib import Path

sys.path[:] = [y for y in sys.path if os.path.abspath(y or ".") != os.path.dirname(os.path.abspath(__file__))]      # Depo'nun kendi dosyaları (video.py, ses.py…) kütüphanelerin yerine geçmesin

WA = {"WhatsApp": "AppDomainGroup-group.net.whatsapp.WhatsApp.shared", "WhatsApp Business": "AppDomainGroup-group.net.whatsapp.WhatsAppSMB.shared"}


def yaz(**k):
    sys.stdout.write(json.dumps(k, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def hata_yazisi(h):
    """Kütüphanenin hatası → kullanıcının anlayacağı söz."""
    a, m = type(h).__name__, str(h)
    if a in ("ConnectionFailedToUsbmuxdError", "MuxException"):
        return "Apple bağlantı hizmeti çalışmıyor. Sunucu'da iTunes kurulu ve açılmış olmalı."
    if a in ("NoDeviceConnectedError", "DeviceNotFoundError", "ConnectionFailedError", "BadDevError", "NotConnectedError"):
        return "iPhone görünmüyor. Kabloyu takın, telefonun kilidini açın."
    if a in ("NotTrustedError", "UserDeniedPairingError", "PairingDialogResponsePendingError", "NotPairedError", "PairingError", "InvalidHostIDError", "FatalPairingError"):
        return "Telefonda «Bu bilgisayara güven» sorusuna «Güven» deyip şifrenizi girin, sonra yeniden deneyin."
    if a in ("PasswordRequiredError", "PasscodeRequiredError", "PasswordProtectedError"):
        return "Telefonun kilidini açın ve açık tutun, sonra yeniden deneyin."
    if a in ("BackupPasswordIsRequired",):
        return "Bu yedek şifreli; yedek şifresini yazın."
    if a in ("InvalidBackupPasswordError", "InvalidUnwrap", "InvalidPassword"):
        return "Yedek şifresi yanlış."
    if a in ("NotEnoughDiskSpaceError",) or getattr(h, "errno", None) == 28:
        return "Diskte yer kalmadı."
    if a in ("ConnectionTerminatedError", "ConnectionResetError", "ConnectionAbortedError", "StreamClosedError", "IncompleteReadError", "BrokenPipeError"):
        return "Telefonla bağlantı koptu (kablo oynadı ya da telefon kilitlendi). Yeniden başlatınca kaldığı yerden sürer."
    if "MBErrorDomain/208" in m or "locked" in m.lower():
        return "Telefon kilitli. Kilidini açın ve yeniden deneyin."
    if "MBErrorDomain/105" in m:
        return "Diskte yer yetmiyor."
    return "%s: %s" % (a, m[:300])


# ------------------------------------------------------------------ bağlı telefonlar
async def _bilgi(serial, eslestir=False, sure=None):
    from pymobiledevice3.lockdown import create_using_usbmux
    return await create_using_usbmux(serial=serial, autopair=eslestir, pair_timeout=sure)


async def liste():
    from pymobiledevice3.usbmux import list_devices
    l, gor = [], set()
    for d in await list_devices():
        if d.serial in gor:
            continue
        gor.add(d.serial)
        x = {"kimlik": d.serial, "yol": "kablosuz" if d.connection_type == "Network" else "kablo", "ad": "iPhone", "guven": False}
        try:
            c = await _bilgi(d.serial)
            v = c.all_values
            x.update(ad=v.get("DeviceName") or "iPhone", model=v.get("ProductType") or "", surum=v.get("ProductVersion") or "", guven=bool(getattr(c, "paired", False)))
            await c.close()
        except Exception as h:      # noqa: BLE001 — kilitli / güvenilmemiş telefon da listede görünsün
            x["not"] = hata_yazisi(h)
        l.append(x)
    yaz(tur="liste", cihazlar=l)


# ------------------------------------------------------------------ yedek alma
async def yedekle(g):
    from pymobiledevice3.services.mobilebackup2 import Mobilebackup2Service
    kl = Path(g["klasor"])
    kl.mkdir(parents=True, exist_ok=True)
    yaz(tur="asama", metin="Telefonda «Güven» sorusu çıkarsa kabul edip şifrenizi girin…")
    c = await _bilgi(g["kimlik"], True, 120)
    v = c.all_values
    yaz(tur="cihaz", ad=v.get("DeviceName") or "iPhone", model=v.get("ProductType") or "", surum=v.get("ProductVersion") or "")
    try:
        d = await c.get_value(domain="com.apple.disk_usage")
        dolu = int(d.get("TotalDataCapacity") or 0) - int(d.get("TotalDataAvailable") or d.get("AmountDataAvailable") or 0)
        import shutil
        bos = shutil.disk_usage(kl).free
        yaz(tur="yer", dolu=dolu, bos=bos)
        if dolu > 0 and bos < dolu * 1.05:
            raise OSError(28, "yer yok")
    except OSError:
        raise
    except Exception:      # noqa: BLE001 — bazı sürümler bu bilgiyi vermez
        pass
    try:      # sonraki yedekler aynı ağda kablosuz görülebilsin
        await c.set_value(True, "com.apple.mobile.wireless_lockdown", "EnableWifiConnections")
    except Exception:      # noqa: BLE001
        pass
    async with Mobilebackup2Service(c) as b:
        sifreli = await b.get_will_encrypt()
        if not sifreli:
            if len(g.get("sifre") or "") < 4:
                raise ValueError("Yedek şifresi en az 4 karakter olmalı. Şifresiz yedekte parolalar ve sağlık verisi gelmez.")
            yaz(tur="asama", metin="Yedek şifresi telefona yazılıyor; telefon şifrenizi isterse girin…")
            await b.change_password(str(kl), new=g["sifre"])
        yaz(tur="sifreli", onceden=bool(sifreli))
        yaz(tur="asama", metin="Yedek alınıyor. Telefon şifrenizi isterse girin; kablo takılı kalsın.")
        son = [0.0]

        def ilerle(y):
            if time.time() - son[0] > 1:
                son[0] = time.time()
                yaz(tur="yuzde", yuzde=round(float(y), 1))
        await b.backup(full=False, backup_directory=str(kl), progress_callback=ilerle)
    yaz(tur="alindi", klasor=str(kl / g["kimlik"]))


# ------------------------------------------------------------------ yedeği gerçekten açıp sayma
def _coz(b, girdi, hedef):
    """Tek dosyayı belleğe almadan çözer (WhatsApp veritabanı gigabaytlarca olabilir)."""
    kaynak = b.path / girdi.file_id[:2] / girdi.file_id
    if not b.is_encrypted:
        import shutil
        shutil.copyfile(kaynak, hedef)
        return
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    from cryptography.hazmat.primitives.keywrap import aes_key_unwrap
    k = girdi.encryption_key
    anahtar = aes_key_unwrap(b.keybag.get_key(int.from_bytes(k[:4], "little")), k[4:])
    c = Cipher(algorithms.AES(anahtar), modes.CBC(b"\0" * 16)).decryptor()
    n = 0
    with open(kaynak, "rb") as f, open(hedef, "wb") as y:
        while True:
            p = f.read(1 << 20)
            if not p:
                break
            y.write(c.update(p))
            n += len(p)
        y.write(c.finalize())
        if girdi.size and girdi.size <= n:
            y.truncate(girdi.size)


def _say(b, m, domain, yol, sorgular, g):
    """Yedeğin içindeki bir SQLite veritabanını açar, sayar. Yoksa None."""
    r = m.execute("SELECT fileID FROM Files WHERE domain = ? AND relativePath = ?", (domain, yol)).fetchone()
    if not r:
        return None
    h = Path(g) / "x.db"
    for ek in ("", "-wal"):
        s = m.execute("SELECT fileID FROM Files WHERE domain = ? AND relativePath = ? AND flags = 1", (domain, yol + ek)).fetchone()
        p = Path(str(h) + ek)
        p.unlink(missing_ok=True)
        Path(str(h) + "-shm").unlink(missing_ok=True)
        if s and (b.path / s[0][:2] / s[0]).is_file():
            _coz(b, b.get_entry_by_id(s[0]), p)
    c = sqlite3.connect(h)
    try:
        if c.execute("PRAGMA quick_check(1)").fetchone()[0] != "ok":
            return "bozuk"
        cik = []
        for q in sorgular:
            try:
                cik.append(c.execute(q).fetchone()[0])
            except sqlite3.Error:
                cik.append(None)
        return cik
    except sqlite3.DatabaseError:
        return "bozuk"
    finally:
        c.close()


def incele(g):
    """pyiosbackup çözülmüş dosya listesini geçici klasörde bırakıyor; bizimkine yazdırılıp hepsi silinir."""
    with tempfile.TemporaryDirectory(prefix="tel-", dir=g.get("gecici") or None, ignore_cleanup_errors=True) as t:
        tempfile.tempdir = t
        try:
            _incele(g, t)
        finally:
            tempfile.tempdir = None


def _incele(g, t):
    from pyiosbackup import Backup
    p = Path(g["yedek"])
    for a in ("Manifest.plist", "Manifest.db", "Info.plist", "Status.plist"):
        if not (p / a).is_file():
            raise ValueError("Yedek tamamlanmamış (%s yok)." % a)
    st = plistlib.loads((p / "Status.plist").read_bytes())
    if st.get("SnapshotState") not in (None, "finished"):
        raise ValueError("Yedek yarım kalmış. Yeniden başlatınca kaldığı yerden sürer.")
    sifreli = bool(plistlib.loads((p / "Manifest.plist").read_bytes()).get("IsEncrypted"))
    b = Backup.from_path(p, g.get("sifre") or "" if sifreli else "")
    m = sqlite3.connect(str(b._manifest_db.path))
    say, eksik, bayt = {}, [], 0
    for fid, dom, yol in m.execute("SELECT fileID, domain, relativePath FROM Files WHERE flags = 1"):
        try:
            bayt += os.path.getsize(p / fid[:2] / fid)
        except OSError:
            eksik.append("%s/%s" % (dom, yol))
    n = m.execute("SELECT COUNT(*) FROM Files WHERE flags = 1").fetchone()[0]
    S = lambda q, *a: m.execute(q, a).fetchone()[0]      # noqa: E731
    say["dosya"] = n
    say["fotoğraf ve video"] = S("SELECT COUNT(*) FROM Files WHERE flags = 1 AND domain = 'CameraRollDomain' AND relativePath LIKE 'Media/DCIM/%'")
    bozuk = []
    for ad, dom, yol, q in (("kişi", "HomeDomain", "Library/AddressBook/AddressBook.sqlitedb", "SELECT COUNT(*) FROM ABPerson"),
                            ("SMS / iMessage", "HomeDomain", "Library/SMS/sms.db", "SELECT COUNT(*) FROM message"),
                            ("arama kaydı", "HomeDomain", "Library/CallHistoryDB/CallHistory.storedata", "SELECT COUNT(*) FROM ZCALLRECORD"),
                            ("not", "AppDomainGroup-group.com.apple.notes", "NoteStore.sqlite", "SELECT COUNT(*) FROM ZICCLOUDSYNCINGOBJECT WHERE ZTITLE1 IS NOT NULL")):
        r = _say(b, m, dom, yol, [q], t)
        if r == "bozuk":
            bozuk.append(ad)
        elif r and r[0] is not None:
            say[ad] = r[0]
    for ad, dom in WA.items():
        r = _say(b, m, dom, "ChatStorage.sqlite", ["SELECT COUNT(*) FROM ZWAMESSAGE", "SELECT COUNT(*) FROM ZWACHATSESSION"], t)
        if r == "bozuk":
            bozuk.append(ad)
        elif r and r[0] is not None:
            say[ad + " mesajı"], say[ad + " sohbeti"] = r[0], r[1] or 0
            say[ad + " fotoğraf ve dosyası"] = S("SELECT COUNT(*) FROM Files WHERE flags = 1 AND domain = ? AND relativePath LIKE 'Message/Media/%'", dom)
    m.close()
    b._manifest_db._conn.close()
    bil = plistlib.loads((p / "Info.plist").read_bytes())
    uyg = bil.get("Installed Applications") or []
    say["uygulama (verisi)"] = len(uyg)
    yaz(tur="incelendi", sifreli=sifreli, sayilar=say, eksik=len(eksik), eksik_ornek=eksik[:5], bozuk=bozuk, bayt=bayt, tarih=str(st.get("Date") or "")[:19], surum=str(b.ios_version),
        ad=str(bil.get("Device Name") or ""), model=str(bil.get("Product Type") or ""), uygulamalar=sorted(map(str, uyg))[:400])


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stdin.reconfigure(encoding="utf-8")
    g = json.loads(sys.stdin.readline())
    try:
        if g["is"] == "liste":
            asyncio.run(liste())
        elif g["is"] == "yedekle":
            asyncio.run(yedekle(g))
            if g.get("sifre"):
                yaz(tur="asama", metin="Yedek açılıp sayılıyor…")
                incele(dict(g, yedek=str(Path(g["klasor"]) / g["kimlik"])))
        elif g["is"] == "incele":
            incele(g)
        yaz(tur="bitti", tamam=True)
    except KeyboardInterrupt:
        yaz(tur="bitti", tamam=False, hata="Durduruldu.")
    except ValueError as h:
        yaz(tur="bitti", tamam=False, hata=str(h)[:300])
    except BaseException as h:      # noqa: BLE001
        while isinstance(h, BaseExceptionGroup) and h.exceptions:
            h = h.exceptions[0]
        yaz(tur="bitti", tamam=False, hata=hata_yazisi(h), teknik=("%s: %s" % (type(h).__name__, h))[:400])
        sys.exit(1)


if __name__ == "__main__":
    main()
