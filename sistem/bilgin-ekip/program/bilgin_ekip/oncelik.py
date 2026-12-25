"""2.9.3 — Aynı anda iki iş (işletme sahibi 24.12: «Kendi işini yapsın, sıkıntı yok. Ama söylediğim zaman benim işimi de yapsın»).
Ekran kartında tek model var. Kullanıcının işi ikinci kolda hemen başlar; Egemen'in kendi çalışması bırakılmaz, yalnız modele yeni soru sormadan önce sırasını verir.
Beklediği süre kendi süre sınırından düşülür (haksız «süre doldu» olmaz). Yalnız standart kitaplık."""
import re
import threading
import time

EN_UZUN = 200      # tek soruda en çok bu kadar bekler; uzun süren iki iş de ilerler
_kilit = threading.Lock()
_on = set()      # şu an süren kullanıcı işleri (ikinci kol)


def basladi(no):
    with _kilit:
        _on.add(no)


def bitti(no):
    with _kilit:
        _on.discard(no)


def var():
    return bool(_on)


def yol_ver(b):
    """Arka plan işinin modele her sorusundan önce çağrılır."""
    if b is None or not getattr(b, "gece_denemesi", False) or not _on:
        return 0.0
    t = time.time()
    while _on and not b.iptal and time.time() - t < EN_UZUN:
        time.sleep(.1)
    s = time.time() - t
    b.durakladi = getattr(b, "durakladi", 0.0) + s
    return s


def an(b):
    """İşin kendi saati: beklediği süre sayılmaz."""
    return time.time() - getattr(b, "durakladi", 0.0)


# ikinci kolun alamayacağı işler: ekranı / fareyi ya da ekran kartını tek başına isteyenler
_TEK = re.compile(r"\b(?:ekran|masaüst|tıkla|fare|pencere|oturum|kilit|resim|görsel|fotoğraf|afiş|logo|çiz|video|film|animasyon|klip|blender|oyun|kumanda|kapat|yeniden başlat|güncelle)\w*", re.I)
_AC = re.compile(r"\b(?:programı|uygulamayı|tarayıcıyı|chrome|firefox|steam|spotify|youtube)\w*\b.{0,30}\b(?:aç|başlat|oynat)\w*", re.I)


def uygun(is_):
    """İkinci kolda (öteki iş sürerken) yapılabilir mi?"""
    from . import model_gec
    if model_gec.istek(is_.get("metin")):      # modeli değiştirmek kartı tek başına ister
        return False
    m = str(is_.get("metin") or "").replace("İ", "i").replace("I", "ı").lower()
    return (is_.get("tur") or "otomatik") not in ("bilgisayar", "medya", "video", "toplanti") and not is_.get("ekler") and not _TEK.search(m) and not _AC.search(m)
