"""PlatformIO'yu, indirmeleri kaldığı yerden sürecek biçimde çalıştırır (2.9.20, iş 234).

PlatformIO'nun kendi indiricisi kaldığı yerden süremiyor: yavaş hatta 400 MB'lık ESP32 derleyicisi 14. dakikada kopuyor, her seferinde baştan başlıyordu.
Burada büyük dosya 8 MB'lık parçalarla, birkaç koldan iner; biten parça bir daha inmez. Özet denetimi PlatformIO'nun verdiği özetle aynen yapılır.
Kullanım: python pio_surdur.py run -d proje"""
import hashlib
import json
import os
import sys
import threading
import time

PARCA, KOL = 8 << 20, 6


def _ozet(y, tur):
    h = hashlib.new(tur)
    with open(y, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def indir(url, hedef, ozet=None, oturum=None):
    """Döner: hedef. Yarım kalırsa hedef.yarim + hedef.parca durur, sonraki çağrı oradan sürer."""
    import requests
    s = oturum or requests.Session()
    r = s.get(url, headers={"Range": "bytes=0-0"}, stream=True, timeout=60, allow_redirects=True)
    boy = int((r.headers.get("Content-Range") or "/0").rsplit("/", 1)[-1] or 0) if r.status_code == 206 else 0
    r.close()
    y, d = hedef + ".yarim", hedef + ".parca"
    if not boy:      # sunucu parçalı indirme bilmiyor: düz, baştan
        with s.get(url, stream=True, timeout=120) as r:
            r.raise_for_status()
            with open(y, "wb") as f:
                for b in r.iter_content(1 << 16):
                    f.write(b)
    else:
        try:
            with open(d, encoding="utf-8") as f:
                k = json.load(f)
            bitti = set(k["bitti"]) if k["url"] == url and k["boy"] == boy and os.path.getsize(y) == boy else set()
        except (OSError, ValueError, KeyError):
            bitti = set()
        if not bitti:
            with open(y, "wb") as f:
                f.truncate(boy)
        sira, kilit, hata = [i for i in range((boy + PARCA - 1) // PARCA) if i not in bitti], threading.Lock(), []

        def kol():
            while not hata:
                with kilit:
                    if not sira:
                        return
                    i = sira.pop(0)
                a, b, son = i * PARCA, min(boy, (i + 1) * PARCA) - 1, None
                for dn in range(12):
                    try:
                        with requests.get(url, headers={"Range": "bytes=%d-%d" % (a, b)}, stream=True, timeout=(30, 60)) as r:
                            if r.status_code != 206:
                                raise OSError("sunucu %d dedi" % r.status_code)
                            n = 0
                            with open(y, "r+b") as f:
                                f.seek(a)
                                for x in r.iter_content(1 << 16):
                                    f.write(x)
                                    n += len(x)
                        if n != b - a + 1:
                            raise OSError("parça yarım")
                        break
                    except (OSError, requests.RequestException) as e:
                        son = e
                        time.sleep(min(30, 1 + dn * 3))
                else:
                    hata.append(son)
                    return
                with kilit:
                    bitti.add(i)
                    with open(d + ".yeni", "w", encoding="utf-8") as f:
                        json.dump({"url": url, "boy": boy, "bitti": sorted(bitti)}, f)
                    os.replace(d + ".yeni", d)
        l = [threading.Thread(target=kol, daemon=True) for _ in range(min(KOL, len(sira)))]
        for t in l:
            t.start()
        for t in l:
            t.join()
        if hata:
            raise OSError("indirme yarım kaldı (%d / %d parça); sonra kaldığı yerden sürer: %s" % (len(bitti), (boy + PARCA - 1) // PARCA, hata[0]))
    tur = {32: "md5", 40: "sha1", 64: "sha256"}.get(len(ozet or ""))
    if tur and _ozet(y, tur).lower() != ozet.lower():
        for x in (y, d):
            if os.path.exists(x):
                os.remove(x)
        raise OSError("inen dosya bozuk (özet tutmadı)")
    os.replace(y, hedef)
    if os.path.exists(d):
        os.remove(d)
    return hedef


def tak():
    from platformio.package.lockfile import LockFile
    from platformio.package.manager._download import PackageManagerDownloadMixin as P

    def download(self, url, checksum=None):
        y = self.compute_download_path(url, checksum or "")
        if not os.path.isfile(y):
            with LockFile(y):
                if not os.path.isfile(y):
                    indir(url, y, checksum)
        self.set_download_utime(y)
        return y
    P.download = download


if __name__ == "__main__":
    tak()
    from platformio.__main__ import main
    sys.argv = ["platformio"] + sys.argv[1:]
    sys.exit(main())
