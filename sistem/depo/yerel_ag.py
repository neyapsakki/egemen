"""Bilgin Depo — EV / DÜKKÂN AĞINDAN HIZLI YOL (Korgun 76.4'ün yerel_ag.py modülünün BİREBİR uyarlaması; yalnız adlar ve kapı farklı).

  · Cloudflare'de «ev-blog.bilgin.biz.tr» A kaydı laptopun ağdaki adresini gösterir (gri bulut, yalnız DNS; dışarıdan ulaşılamaz).
  · Let's Encrypt'ten «*.bilgin.biz.tr» sertifikası (DNS-01). 12 saatte bir denetlenir; bitişine 30 gün kala yenilenir.
  · Cloudflare anahtarı yalnız C:\\BilginDepo\\gizli\\cloudflare_gizli.json dosyasında durur (yalnız bilgin.biz.tr DNS düzenleme yetkili).
    Korgun'un anahtarı ve sertifikası KULLANILMAZ, OKUNMAZ.
  · Telefon ev / dükkân Wi-Fi'sindeyken yüklemeler internete çıkmadan doğrudan laptopa gider (5801)."""
import base64
import hashlib
import ipaddress
import json
import os
import socket
import threading
import time
from datetime import datetime, timezone

CF_API = "https://api.cloudflare.com/client/v4"
LE_DIZIN = "https://acme-v02.api.letsencrypt.org/directory"
YENILE_GUN = 30
IP_ARALIK = 300          # sn
SERT_ARALIK = 12 * 3600  # sn
HATA_BEKLE = 3600        # sn


def yerel_ad():
    return (os.environ.get("DEPO_YEREL_AD") or "ev-blog.bilgin.biz.tr").strip().lower()


def alan():
    return (os.environ.get("DEPO_ALAN") or "bilgin.biz.tr").strip().lower()


def tunel_ad():
    return (os.environ.get("DEPO_TUNEL_AD") or "blog.bilgin.biz.tr").strip().lower()


def kapali_mi():
    return os.environ.get("DEPO_YEREL_AG") == "0"


# ------------------------------------------------------------------ dosyalar
def _yol(veri, ad):
    return os.path.join(veri, ad)


def sert_yollari(veri):
    return _yol(veri, "yerel-sertifika.pem"), _yol(veri, "yerel-anahtar.pem")


def durum_yolu(veri):
    return _yol(veri, "yerel-ag-durum.json")


def _yaz_atomik(yol, veri_, ikili=False, gizli=False):
    gecici = yol + ".yeni"
    with open(gecici, "wb" if ikili else "w", **({} if ikili else {"encoding": "utf-8"})) as f:
        f.write(veri_)
    if gizli:
        try:
            os.chmod(gecici, 0o600)
        except OSError:
            pass
    os.replace(gecici, yol)


def anahtar_oku(veri):
    try:
        with open(_yol(veri, "cloudflare_gizli.json"), encoding="utf-8") as f:
            d = json.load(f)
        a = (d or {}).get("anahtar") if isinstance(d, dict) else None
        return a.strip() if isinstance(a, str) and a.strip() else None
    except (OSError, ValueError):
        return None


def anahtar_yaz(veri, anahtar):
    """Boş anahtar → dosya silinir. Anahtar biçimi kabaca denetlenir (Cloudflare anahtarları 40 civarı harf / rakam / - _)."""
    yol = _yol(veri, "cloudflare_gizli.json")
    if not anahtar:
        try:
            os.remove(yol)
        except OSError:
            pass
        return
    _yaz_atomik(yol, json.dumps({"anahtar": anahtar.strip(), "zaman": datetime.now().strftime("%Y-%m-%d %H:%M")}), gizli=True)


def durum_oku(veri):
    try:
        with open(durum_yolu(veri), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


_DURUM_KILIT = threading.Lock()


def durum_guncelle(veri, **alanlar):
    with _DURUM_KILIT:
        d = durum_oku(veri)
        d.update(alanlar)
        try:
            _yaz_atomik(durum_yolu(veri), json.dumps(d, ensure_ascii=False, indent=1))
        except OSError:
            pass
        return d


def sertifika_bilgi(veri):
    """Yerel sertifika geçerli mi: (kalan_gun | None, bitiş metni). Adı kapsamıyorsa / okunamıyorsa None."""
    sert, anah = sert_yollari(veri)
    if not (os.path.exists(sert) and os.path.exists(anah)):
        return None, ""
    try:
        from cryptography import x509
        with open(sert, "rb") as f:
            c = x509.load_pem_x509_certificate(f.read())      # zincirin ilki (laptoptaki eski «cryptography» sürümleriyle de çalışır)
        adlar = [n.lower() for n in c.extensions.get_extension_for_class(x509.SubjectAlternativeName).value.get_values_for_type(x509.DNSName)]
        ad = yerel_ad()
        if ad not in adlar and ("*." + ad.split(".", 1)[1]) not in adlar:
            return None, ""
        bitis = getattr(c, "not_valid_after_utc", None) or c.not_valid_after.replace(tzinfo=timezone.utc)
        kalan = (bitis - datetime.now(timezone.utc)).total_seconds() / 86400
        return kalan, bitis.astimezone().strftime("%d.%m.%Y")
    except Exception:                  # noqa: BLE001
        return None, ""


# ------------------------------------------------------------------ yerel adres seçimi
def _ozel_mi(ip):
    try:
        a = ipaddress.ip_address(ip)
    except ValueError:
        return False
    return a.version == 4 and a.is_private and not a.is_loopback and not a.is_link_local


def yerel_adresler():
    from .guvenli_adres import adresler
    return [i for i in adresler() if _ozel_mi(i)]


def varsayilan_adres():
    try:
        u = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        u.connect(("10.255.255.255", 1))
        ip = u.getsockname()[0]
        u.close()
        return ip if _ozel_mi(ip) else None
    except OSError:
        return None


def adres_sec(kayittaki=None):
    """Varsayılan ağ kartının (Windows'ta kablo bağlıyken kablonun) adresi; okunamazsa kayıttaki adres hâlâ bu bilgisayardaysa o; yoksa ilki."""
    hepsi = yerel_adresler()
    v = varsayilan_adres()
    if v and v in hepsi:
        return v
    if kayittaki and kayittaki in hepsi:
        return kayittaki
    return hepsi[0] if hepsi else None


# ------------------------------------------------------------------ Cloudflare
class CfHata(Exception):
    pass


class Cloudflare:
    def __init__(self, anahtar, api=None):
        import httpx
        self.api = (api or os.environ.get("DEPO_CF_API") or CF_API).rstrip("/")
        self.c = httpx.Client(timeout=30, headers={"Authorization": "Bearer " + anahtar, "Content-Type": "application/json"},
                              verify=os.environ.get("DEPO_CF_CA") or True)
        self._zone = None

    def _istek(self, yontem, yol, **kw):
        try:
            r = self.c.request(yontem, self.api + yol, **kw)
        except Exception as h:         # noqa: BLE001
            raise CfHata("Cloudflare'e ulaşılamadı (%s)" % str(h)[:120]) from h
        try:
            j = r.json()
        except ValueError:
            j = {}
        if r.status_code in (401, 403):
            raise CfHata("Cloudflare anahtarı geçersiz ya da iptal edilmiş (yeni anahtar gerekli)")
        if r.status_code >= 400 or not j.get("success", False):
            hata = "; ".join(str(e.get("message", "")) for e in (j.get("errors") or []))[:200]
            raise CfHata("Cloudflare isteği başarısız (%s %s): %s" % (r.status_code, yol.split("?")[0], hata or "bilinmeyen"))
        return j.get("result")

    def zone(self):
        if self._zone is None:
            s = self._istek("GET", "/zones", params={"name": alan()})
            if not s:
                raise CfHata("Cloudflare hesabında «%s» bulunamadı (anahtarın kapsamı bu alan adını içermeli)" % alan())
            self._zone = s[0]["id"]
        return self._zone

    def kayitlar(self, tur, ad):
        return self._istek("GET", "/zones/%s/dns_records" % self.zone(), params={"type": tur, "name": ad}) or []

    def a_kaydi_ayarla(self, ad, ip):
        """Döner: (önceki ip, değişti mi)."""
        var = self.kayitlar("A", ad)
        govde = {"type": "A", "name": ad, "content": ip, "ttl": 60, "proxied": False}
        if var:
            once = var[0].get("content")
            if once == ip and not var[0].get("proxied"):
                return once, False
            self._istek("PUT", "/zones/%s/dns_records/%s" % (self.zone(), var[0]["id"]), json=govde)
            return once, True
        self._istek("POST", "/zones/%s/dns_records" % self.zone(), json=govde)
        return None, True

    def txt_ekle(self, ad, deger):
        r = self._istek("POST", "/zones/%s/dns_records" % self.zone(), json={"type": "TXT", "name": ad, "content": deger, "ttl": 60})
        return r["id"]

    def kayit_sil(self, rid):
        try:
            self._istek("DELETE", "/zones/%s/dns_records/%s" % (self.zone(), rid))
        except CfHata:
            pass


# ------------------------------------------------------------------ ACME (RFC 8555), DNS-01
def _b64(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode("ascii")


class AcmeHata(Exception):
    pass


class Acme:
    def __init__(self, hesap_anahtari, dizin=None):
        import httpx
        from cryptography.hazmat.primitives.asymmetric import ec
        self.k = hesap_anahtari
        self.dizin_url = dizin or os.environ.get("DEPO_ACME_DIZIN") or LE_DIZIN
        self.c = httpx.Client(timeout=30, verify=os.environ.get("DEPO_ACME_CA") or True, headers={"User-Agent": "bilgin-depo-acme/1.0"})
        n = self.k.public_key().public_numbers()
        self.jwk = {"crv": "P-256", "kty": "EC", "x": _b64(n.x.to_bytes(32, "big")), "y": _b64(n.y.to_bytes(32, "big"))}
        self.parmak = _b64(hashlib.sha256(json.dumps(self.jwk, sort_keys=True, separators=(",", ":")).encode()).digest())
        self.kid = None
        self.nonce = None
        self.d = self.c.get(self.dizin_url).json()
        self._ec = ec

    def _nonce(self):
        if self.nonce:
            n, self.nonce = self.nonce, None
            return n
        return self.c.head(self.d["newNonce"]).headers["Replay-Nonce"]

    def _imzala(self, url, yuk):
        from cryptography.hazmat.primitives import hashes
        from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature
        korunan = {"alg": "ES256", "nonce": self._nonce(), "url": url}
        if self.kid:
            korunan["kid"] = self.kid
        else:
            korunan["jwk"] = self.jwk
        p = _b64(json.dumps(korunan).encode())
        y = "" if yuk is None else _b64(json.dumps(yuk).encode())
        r, s = decode_dss_signature(self.k.sign(("%s.%s" % (p, y)).encode(), self._ec.ECDSA(hashes.SHA256())))
        return {"protected": p, "payload": y, "signature": _b64(r.to_bytes(32, "big") + s.to_bytes(32, "big"))}

    def post(self, url, yuk, deneme=3):
        """yuk None → POST-as-GET."""
        for _ in range(deneme):
            r = self.c.post(url, json=self._imzala(url, yuk), headers={"Content-Type": "application/jose+json"})
            if r.headers.get("Replay-Nonce"):
                self.nonce = r.headers["Replay-Nonce"]
            if r.status_code == 400 and "badNonce" in r.text:
                continue
            if r.status_code >= 400:
                try:
                    j = r.json()
                    m = j.get("detail") or j.get("type") or r.text
                except ValueError:
                    m = r.text
                raise AcmeHata("Let's Encrypt isteği reddedildi (%s): %s" % (r.status_code, str(m)[:200]))
            return r
        raise AcmeHata("Let's Encrypt: geçersiz tek kullanımlık numara (badNonce) — sonra yeniden denenecek")

    def hesap(self):
        r = self.post(self.d["newAccount"], {"termsOfServiceAgreed": True})
        self.kid = r.headers["Location"]

    def bekle(self, url, bitti, sure=180):
        son = time.time() + sure
        while True:
            j = self.post(url, None).json()
            if j.get("status") in bitti:
                return j
            if j.get("status") == "invalid":
                ayr = json.dumps(j.get("challenges") or j.get("error") or j, ensure_ascii=False)[:300]
                raise AcmeHata("Let's Encrypt doğrulaması başarısız: %s" % ayr)
            if time.time() > son:
                raise AcmeHata("Let's Encrypt %d sn içinde cevap vermedi (durum: %s)" % (sure, j.get("status")))
            time.sleep(2)


def _hesap_anahtari(veri):
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    yol = _yol(veri, "yerel-acme-hesap.pem")
    try:
        with open(yol, "rb") as f:
            return serialization.load_pem_private_key(f.read(), None)
    except (OSError, ValueError):
        k = ec.generate_private_key(ec.SECP256R1())
        _yaz_atomik(yol, k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()),
                    ikili=True, gizli=True)
        return k


def sertifika_al(veri, cf, gunluk=print):
    """*.<alan> sertifikasını alır, veri klasörüne yazar. Döner: bitiş metni."""
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.x509.oid import NameOID
    ac = Acme(_hesap_anahtari(veri))
    ac.hesap()
    joker = "*." + alan()
    r = ac.post(ac.d["newOrder"], {"identifiers": [{"type": "dns", "value": joker}]})
    siparis_url = r.headers["Location"]
    siparis = r.json()
    txt_idler = []
    try:
        for au in siparis["authorizations"]:
            a = ac.post(au, None).json()
            if a.get("status") == "valid":
                continue
            ch = [c for c in a["challenges"] if c["type"] == "dns-01"]
            if not ch:
                raise AcmeHata("Let's Encrypt DNS doğrulaması sunmadı")
            ch = ch[0]
            anahtar_yetki = ch["token"] + "." + ac.parmak
            deger = _b64(hashlib.sha256(anahtar_yetki.encode()).digest())
            txt_idler.append(cf.txt_ekle("_acme-challenge." + a["identifier"]["value"], deger))
            gunluk("Yerel ağ sertifikası: doğrulama kaydı eklendi, yayılması bekleniyor")
            time.sleep(float(os.environ.get("DEPO_ACME_BEKLE") or 20))
            ac.post(ch["url"], {})
            ac.bekle(au, ("valid",))
        yeni = ec.generate_private_key(ec.SECP256R1())
        csr = (x509.CertificateSigningRequestBuilder().subject_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, joker)]))
               .add_extension(x509.SubjectAlternativeName([x509.DNSName(joker)]), critical=False).sign(yeni, hashes.SHA256()))
        ac.post(siparis["finalize"], {"csr": _b64(csr.public_bytes(serialization.Encoding.DER))})
        s = ac.bekle(siparis_url, ("valid",))
        pem = ac.post(s["certificate"], None).text
        if "BEGIN CERTIFICATE" not in pem:
            raise AcmeHata("Let's Encrypt sertifika yerine beklenmeyen cevap verdi")
        sert, anah = sert_yollari(veri)
        _yaz_atomik(anah, yeni.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()),
                    ikili=True, gizli=True)
        _yaz_atomik(sert, pem)
        return sertifika_bilgi(veri)[1]
    finally:
        for i in txt_idler:
            cf.kayit_sil(i)


# ------------------------------------------------------------------ bakım
def _simdi():
    return datetime.now().strftime("%d.%m.%Y %H:%M")


def bakim(veri, zorla=False, gunluk=print, sert_yenilendi=None):
    """Bir tur: A kaydı + sertifika. Döner: durum sözlüğü. Hiçbir hata dışarı çıkmaz (durum dosyasına yazılır)."""
    if kapali_mi():
        return durum_guncelle(veri, acik=False)
    anahtar = anahtar_oku(veri)
    if not anahtar:
        return durum_guncelle(veri, anahtar=False, son_hata="", ad=yerel_ad())
    d = durum_oku(veri)
    an = time.time()
    try:
        cf = Cloudflare(anahtar)
        ip = adres_sec(d.get("kayit_ip"))
        if ip and (zorla or an - float(d.get("ip_t") or 0) >= IP_ARALIK - 5):
            once, degisti = cf.a_kaydi_ayarla(yerel_ad(), ip)
            d = durum_guncelle(veri, anahtar=True, ad=yerel_ad(), kayit_ip=ip, ip_t=an, ip_zaman=_simdi())
            if degisti:
                gunluk("Yerel ag kaydi: %s -> %s (%s)" % (once or "yok", ip, yerel_ad()))
        kalan, _ = sertifika_bilgi(veri)
        sira = an - float(d.get("sert_t") or 0) >= (HATA_BEKLE if d.get("son_hata") else SERT_ARALIK) - 5
        if (kalan is None or kalan < YENILE_GUN) and (zorla or sira or kalan is None and not d.get("son_hata")):
            durum_guncelle(veri, sert_t=an, sert_deneme=_simdi())
            bitis = sertifika_al(veri, cf, gunluk)
            gunluk("Yerel ag sertifikasi alindi (bitis %s)" % bitis)
            d = durum_guncelle(veri, sert_bitis=bitis, sert_zaman=_simdi(), son_hata="")
            if sert_yenilendi:
                try:
                    sert_yenilendi()
                except Exception as h:                             # noqa: BLE001
                    gunluk("Yerel ag: https yeniden baslatilamadi: %s" % str(h)[:150])
        elif kalan is not None:
            ek = {"son_hata": ""} if kalan >= YENILE_GUN else {}
            d = durum_guncelle(veri, sert_bitis=sertifika_bilgi(veri)[1], **ek)
        return durum_guncelle(veri, anahtar=True, ad=yerel_ad(), son_denetim=_simdi())
    except Exception as h:                                         # noqa: BLE001
        m = str(h)[:300] or h.__class__.__name__
        gunluk("Yerel ag bakimi: %s" % m)
        return durum_guncelle(veri, son_hata=m, son_hata_zaman=_simdi(), sert_t=an)


def bakimci_baslat(veri, sert_yenilendi=None):
    """Ana süreçte: ilk tur 20 sn sonra, sonra her dakika (aralıklar durum dosyasından); Laptop ekranındaki «Şimdi dene» bir işaret dosyası bırakır."""
    if kapali_mi() or os.environ.get("DEPO_SINAMA") == "1":
        return None
    isaret = _yol(veri, "yerel-ag-simdi")

    def dongu():
        time.sleep(float(os.environ.get("DEPO_YEREL_ILK") or 20))
        while True:
            yb = _yol(veri, "yeniden-baslat")      # 13.12: güncelleme konunca program kendini yeniden açar (baslat.cmd döngüsü 5 sn sonra)
            if os.path.exists(yb):
                try:
                    os.remove(yb)
                except OSError:
                    pass
                os._exit(0)
            zorla = os.path.exists(isaret)
            if zorla:
                try:
                    os.remove(isaret)
                except OSError:
                    pass
            try:
                bakim(veri, zorla=zorla, sert_yenilendi=sert_yenilendi)
            except Exception:          # noqa: BLE001
                pass
            for _ in range(60):
                if os.path.exists(isaret):
                    break
                time.sleep(1)
    t = threading.Thread(target=dongu, name="yerel-ag-bakim", daemon=True)
    t.start()
    return t


def simdi_dene(veri):
    try:
        with open(_yol(veri, "yerel-ag-simdi"), "w") as f:
            f.write("1")
    except OSError:
        pass


# ------------------------------------------------------------------ işçi süreçler: «yerel yol açık mı» (30 sn önbellek)
_ACIK = {"t": 0.0, "v": None}


def yerel_adres():
    """Telefona verilecek yerel adres (https://ev.korgunekmek.com:5443) — 5443 GERÇEK sertifikayla açıksa; değilse None."""
    if kapali_mi():
        return None
    if time.time() - _ACIK["t"] < 30:
        return _ACIK["v"]
    v = None
    yol = os.environ.get("DEPO_YEREL_DURUM")
    if yol:
        try:
            with open(yol, encoding="utf-8") as f:
                d = json.load(f)
            if d.get("https") == "yerel" and d.get("port"):
                v = "https://%s:%d" % (d.get("https_ad") or yerel_ad(), int(d["port"]))
        except (OSError, ValueError, TypeError):
            v = None
    _ACIK["t"], _ACIK["v"] = time.time(), v
    return v
