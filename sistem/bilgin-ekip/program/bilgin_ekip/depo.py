"""Bilgin Depo ile konuşma (yalnız dışarıya doğru bağlantı; bu bilgisayarda hiçbir kapı açılmaz).

Ev / dükkân ağındaysa doğrudan Sunucu'nun yerel adresine (hızlı yol), değilse internet adresine gider. Bağlantı koparsa
bekleyip yeniden dener; iş kaybolmaz (Depo, yarım kalan işi aynı işçiye geri verir)."""
import json
import logging
import re
import socket
import time
import urllib.error
import urllib.parse
import urllib.request
import ssl

from . import SURUM, ayar

log = logging.getLogger("ekip.depo")
ANAHTAR_DOSYA = "isci.anahtar"


_GORUNMEZ = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\ud800-\udfff]")


def temiz_yazi(v):
    """Komut çıktısından gelen görünmez denetim harfleri Depo'ya gitmez (iş 82: tek NUL yüzünden sonuç reddedildi, iş baştan 18 dakika daha koştu)."""
    if isinstance(v, str):
        return _GORUNMEZ.sub("", v)
    if isinstance(v, dict):
        return {k: temiz_yazi(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [temiz_yazi(x) for x in v]
    return v


class DepoHata(Exception):
    def __init__(self, metin, durum=0, ag=False):
        super().__init__(metin)
        self.durum, self.ag = durum, ag


class Depo:
    def __init__(self):
        self._adres = None
        self._adres_zaman = 0.0
        self._ssl = ssl.create_default_context()

    # -------------------------------------------------------------- adres seçimi
    def _saglikli(self, adres, sure=2.0):
        try:
            with urllib.request.urlopen(urllib.request.Request(adres + "/saglik"), timeout=sure, context=self._ssl) as r:
                return r.status == 200
        except Exception:      # noqa: BLE001
            return False

    def adres(self, yenile=False):
        a = ayar.oku()["depo"]
        if not yenile and self._adres and time.time() - self._adres_zaman < 120:
            return self._adres
        secim = a["internet"]
        if a.get("yerel") and self._saglikli(a["yerel"]):
            secim = a["yerel"]
        self._adres, self._adres_zaman = secim, time.time()
        return secim

    # -------------------------------------------------------------- istek
    def istek(self, yontem, yol, govde=None, anahtar=True, sure=30, deneme=3):
        son = None
        govde = temiz_yazi(govde)
        for i in range(deneme):
            adres = self.adres(yenile=i > 0)
            basliklar = {"X-Depo": "1", "User-Agent": "BilginEkip/%s" % SURUM, "Accept": "application/json"}
            if anahtar:
                k = ayar.gizli_oku(ANAHTAR_DOSYA)
                if not k:
                    raise DepoHata("Bu bilgisayar Depo'ya bağlı değil. Önce eşleştirin.", 401)
                basliklar["X-Ekip-Anahtar"] = k
            veri = None
            if govde is not None:
                veri = json.dumps(govde, ensure_ascii=False).encode("utf-8")
                basliklar["Content-Type"] = "application/json; charset=utf-8"
            try:
                with urllib.request.urlopen(urllib.request.Request(adres + yol, data=veri, headers=basliklar, method=yontem),
                                            timeout=sure, context=self._ssl) as r:
                    return json.loads(r.read().decode("utf-8") or "{}")
            except urllib.error.HTTPError as e:
                try:
                    j = json.loads(e.read().decode("utf-8") or "{}")
                except ValueError:
                    j = {}
                if e.code == 404 and yol.startswith("/api/ekip/"):
                    raise DepoHata("Depo'da Asistan bölümü yok: Sunucu'da Depo 1.9.0 kurulu mu? (C:\\BilginDepo\\GUNCELLE-1.9.0.cmd)", 404) from None
                if e.code in (502, 503, 504, 520, 521, 522, 523, 524, 530):
                    son = DepoHata(j.get("hata") or "Depo şu an cevap vermiyor (%d)." % e.code, e.code, ag=True)
                else:
                    raise DepoHata(j.get("hata") or "Depo hatası (%d)." % e.code, e.code) from None
            except (urllib.error.URLError, socket.timeout, ConnectionError, OSError) as e:
                son = DepoHata("Depo'ya ulaşılamadı: %s" % getattr(e, "reason", e), ag=True)
            time.sleep(min(10, 1.5 * (i + 1)))
        raise son

    # -------------------------------------------------------------- işçi uçları
    def eslestir(self, kod, bilgi):
        g = {"kod": str(kod).replace(" ", ""), "ad": ayar.oku()["isci_ad"], "mac": bilgi.get("mac"), "ip": bilgi.get("ip"), "bilgi": bilgi}
        j = self.istek("POST", "/api/ekip/isci/eslestir", g, anahtar=False)
        if not j.get("ok") or not j.get("anahtar"):
            raise DepoHata(j.get("hata") or "Eşleştirilemedi.")
        ayar.gizli_yaz(ANAHTAR_DOSYA, j["anahtar"])
        return True

    def nabiz(self, bilgi):
        return self.istek("POST", "/api/ekip/isci/nabiz", {"surum": SURUM, "bilgi": bilgi, "ip": bilgi.get("ip")}, sure=15, deneme=1)

    def al(self, yalniz=None, bekle=0, kisi=False, bak=False, haric=()):
        """yalniz: «sohbet» | «is» (Depo 2.4.3+; nabızda sohbet_ayri gelmişse)."""
        return self.istek("POST", "/api/ekip/isci/al", dict({"yalniz": yalniz} if yalniz else {}, **({"bekle": bekle} if bekle else {}), **({"kisi": True} if kisi else {}), **({"bak": True} if bak else {}), **({"haric": list(haric)} if haric else {})), sure=30 + bekle).get("is")

    def is_durumu(self, iid):
        return self.istek("GET", "/api/ekip/isci/is/%d" % iid).get("is") or {}

    def olay(self, iid, metin, tur="adim", veri=None):
        """İptal istendiyse True döner."""
        try:
            j = self.istek("POST", "/api/ekip/isci/is/%d" % iid, {"islem": "olay", "tur": tur, "metin": str(metin)[:3900], "veri": veri})
            return bool(j.get("iptal"))
        except DepoHata as h:
            if h.ag:
                log.warning("olay yazılamadı (bağlantı): %s", metin[:80])
                return False
            raise

    def onay_iste(self, iid, soru, ayrinti=""):
        return self.istek("POST", "/api/ekip/isci/is/%d" % iid, {"islem": "onay", "soru": soru[:990], "ayrinti": ayrinti[:3900]})["onay_id"]

    def onay_durumu(self, oid):
        return self.istek("GET", "/api/ekip/isci/onay/%d" % oid)

    def kabul_yaz(self, iid, maddeler):
        """2.1: işin kabul listesi telefondaki iş kartında görünsün (Depo 2.0.2+; eski Depo «bilinmeyen işlem» der, iş sürer)."""
        return self.istek("POST", "/api/ekip/isci/is/%d" % iid, {"islem": "kabul", "maddeler": maddeler})

    def kabul_oku(self, iid):
        """Kullanıcı listeyi telefondan düzelttiyse düzeltilmiş metin; yoksa ''."""
        return (self.istek("POST", "/api/ekip/isci/is/%d" % iid, {"islem": "kabul_oku"}) or {}).get("duzeltme") or ""

    def bitir(self, iid, durum, sonuc, dogrulama="", dogrulama_gecti=False, danisma=None, motor=None):
        return self.istek("POST", "/api/ekip/isci/is/%d" % iid, {"islem": "bitir", "durum": durum, "sonuc": sonuc[:60000],
                                                                  "dogrulama": dogrulama[:60000], "dogrulama_gecti": bool(dogrulama_gecti),
                                                                  "danisma": danisma, "motor": motor}, deneme=6)

    def dosya_gonder(self, iid, yol_):
        """İşin ürettiği dosyayı Depo'ya koyar (telefondan indirilir). En çok 15 MB."""
        import os
        k = ayar.gizli_oku(ANAHTAR_DOSYA)
        with open(yol_, "rb") as f:
            en = (45 if str(yol_).lower().endswith(".site.zip") else 15) * 1024 * 1024
            veri = f.read(en + 1)
        if len(veri) > en:
            raise DepoHata("Dosya %d MB'tan büyük; gönderilmedi." % (en >> 20))
        r = urllib.request.Request(self.adres() + "/api/ekip/isci/is/%d/dosya?ad=%s" % (iid, urllib.parse.quote(os.path.basename(yol_))), data=veri,
                                   headers={"X-Depo": "1", "X-Ekip-Anahtar": k or "", "Content-Type": "application/octet-stream",
                                            "User-Agent": "BilginEkip/%s" % SURUM}, method="POST")
        try:
            with urllib.request.urlopen(r, timeout=600 if len(veri) > 8 << 20 else 120, context=self._ssl) as c:
                return json.loads(c.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            try:
                j = json.loads(e.read().decode("utf-8") or "{}")
            except ValueError:
                j = {}
            raise DepoHata(j.get("hata") or "Dosya gönderilemedi (%d)." % e.code, e.code) from None

    def ek_indir(self, iid, ad, hedef):
        """Kullanıcının işe eklediği dosyayı indirir (akış olarak; büyük video belleği doldurmaz)."""
        import os
        k = ayar.gizli_oku(ANAHTAR_DOSYA)
        r = urllib.request.Request(self.adres() + "/api/ekip/isci/is/%d/ek/%s" % (iid, urllib.parse.quote(ad)),
                                   headers={"X-Ekip-Anahtar": k or "", "User-Agent": "BilginEkip/%s" % SURUM})
        os.makedirs(os.path.dirname(hedef), exist_ok=True)
        try:
            with urllib.request.urlopen(r, timeout=600, context=self._ssl) as c, open(hedef + ".yeni", "wb") as f:
                while True:
                    p = c.read(1 << 20)
                    if not p:
                        break
                    f.write(p)
            os.replace(hedef + ".yeni", hedef)
        except urllib.error.HTTPError as e:
            raise DepoHata("Ek indirilemedi (%d): %s" % (e.code, ad), e.code) from None
        except (urllib.error.URLError, OSError) as e:
            raise DepoHata("Ek indirilemedi: %s (%s)" % (ad, e), ag=True) from None
        return hedef

    def notlarda_ara(self, q):
        return self.istek("GET", "/api/ekip/isci/notlar?q=" + urllib.parse.quote(q)).get("notlar", [])

    def celiskiler(self):
        """2.3: Depo'nun bulduğu çelişen notlar (Depo 2.2+)."""
        return self.istek("GET", "/api/ekip/isci/celiski").get("liste", [])

    def soz_ekle(self, iid, sozler):
        """2.4: toplantıda verilen sözler telefona ADAY olarak gider (Depo 2.3+); kullanıcı onaylamadan hatırlatma kurulmaz."""
        return self.istek("POST", "/api/ekip/isci/soz", {"is_id": iid, "sozler": sozler[:30]})

    def not_oku(self, nid):
        return self.istek("GET", "/api/ekip/isci/notlar?not=%d" % int(nid)).get("not")

    def is_ekle(self, metin, tur="otomatik", kaynak="telegram"):
        return self.istek("POST", "/api/ekip/isci/is-ekle", {"metin": metin, "tur": tur, "kaynak": kaynak})["id"]

    def nota_ekle(self, onay_id, baslik, metin, not_id=None):
        return self.istek("POST", "/api/ekip/isci/nota-ekle", {"onay_id": onay_id, "baslik": baslik, "metin": metin, "not_id": not_id})
