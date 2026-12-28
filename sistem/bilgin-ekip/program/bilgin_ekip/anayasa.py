"""2.3 — ANAYASA: sistemin KESİNLİKLE sahip olması gereken dokuz kabiliyet (işletme sahibi 22.12.2026: «kemikleşmiş, etkili olması gereken
kabiliyetler; bunlardan geri durmamak»). Yazılı hâli: kaynak/ANAYASA.md. Burası onun bekçisidir.

  python -m bilgin_ekip anayasa        → dokuzunu da gerçekten çalıştırarak dener

* Kurulum bu denetimden geçmeyen sürümü yerine KOYMAZ; açılışta da denenir, eksik varsa günlüğe ve telefona yazılır.
* Bir madde koddan çıkarılırsa, aracı listeden düşerse ya da işlevi bozulursa denetim kalır.
* Denetim geçici bir klasörde koşar; kullanıcının işlerine, notlarına, becerilerine dokunmaz."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

MADDELER = [
    (1, "satir", "Dosyayı şaşırmadan düzeltme", ["satir_oku", "satir_duzenle"], "satir_duzenleme"),
    (2, "cikti", "Uzun çıktıyı dosyaya yazma", ["cikti_oku"], "uzun_cikti"),
    (3, "tekrar", "Kendini tekrar edince durma", [], "tekrar_durdur"),
    (4, "celiski", "Çelişen notları yakalama", ["celiski_bul"], None),
    (5, "harita", "Kod haritası", ["kod_haritasi"], "kod_haritasi"),
    (6, "tablo", "Büyük tabloda kesin hesap", ["tablo_hesapla"], None),
    (7, "basari", "Başarılı işten beceri çıkarma", [], "basari_becerisi"),
    (8, "video", "Video kesme", ["video_isle"], None),
    (9, "resim", "Bilgisayarda resim üretme", ["resim_uret"], None),
]


class _B:
    """Denetimin kullandığı en küçük iş ortamı."""

    def __init__(self, kl):
        self.calisma, self.degisiklik, self.kanitlar, self.depo = Path(kl), [], [], None
        self.calisma.mkdir(parents=True, exist_ok=True)

    def yaz_izni(self, *a):
        return True

    def olay(self, *a):
        return False


def _satir(b):
    from . import satir as S
    p = b.calisma / "a.py"
    p.write_bytes("def f(x):\r\n    return x\r\n".encode())
    i = "2:%s" % S.isaret("    return x")
    if "YAZILMADI" not in S.satir_duzenle(b, "a.py", [{"islem": "sil", "bas": "1:zzz"}]) or b"return x\r\n" not in p.read_bytes():
        return "yanlış işaret reddedilmedi"
    S.satir_duzenle(b, "a.py", [{"islem": "degistir", "bas": i, "yeni": "    return x + 1"}])
    return "" if p.read_bytes() == b"def f(x):\r\n    return x + 1\r\n" else "düzeltme yanlış uygulandı"


def _cikti(b):
    from . import cikti as C
    m = "\n".join("satır %d" % i if i != 700 else "HATA: kasa açığı" for i in range(3000))
    k = C.kisalt(m, C.klasor(b.calisma))
    d = list(C.klasor(b.calisma).glob("*.txt"))
    if len(k) > C.SINIR * 1.3 or "HATA: kasa açığı" not in k or len(d) != 1 or d[0].read_text(encoding="utf-8") != m:
        return "çıktının tamamı saklanmadı ya da özeti eksik"
    return "" if "1: satır 0" in C.cikti_oku(b, d[0].stem, 1, 5) else "saklanan çıktı okunamadı"


def _tekrar(b):
    from . import kodcu, tekrar as T
    k = T.Bekci()
    if not any(k.besle("icerik", "Aynı cümleyi yeniden yazıyorum, durmuyorum.\n") for _ in range(60)):
        return "döngü yakalanmadı"
    k = T.Bekci()
    if any(k.besle("icerik", "%d. satır farklı bir şey anlatıyor: %d\n" % (i, i * i)) for i in range(500)):
        return "normal yazı döngü sanıldı"
    if not T.salinim(list("ABABAB")):
        return "gidip gelme yakalanmadı"
    return "" if "tekrar_serbest" in kodcu.Vekil.__init__.__code__.co_varnames else "model aktarıcısına bağlı değil"


def _celiski(b):
    from . import celiski as C
    n = lambda i, m: {"id": i, "baslik": "Not", "tarih": "2026-0%d-01" % i, "metin": m}      # noqa: E731
    if len(C.bul([n(1, "Ekmek fiyatı 12 TL"), n(2, "Ekmeğin fiyatı 14 TL oldu")])) != 1:
        return "çelişki yakalanmadı"
    return "çelişki olmayan çelişki sanıldı" if C.bul([n(1, "Migros ekmek 12 TL"), n(2, "Bim ekmek 14 TL")]) else ""


def _harita(b):
    from .uzman import harita as H
    k = b.calisma / "proje"
    k.mkdir()
    (k / "hesap.py").write_text("def kdv(x):\n    return x * 1.2\n", encoding="utf-8")
    (k / "kasa.py").write_text("import hesap as h\n\ndef toplam(l):\n    return sum(h.kdv(x) for x in l)\n", encoding="utf-8")
    (k / "test_kasa.py").write_text("from kasa import toplam\n\ndef test_t():\n    assert toplam([10]) == 12\n", encoding="utf-8")
    y = H.arac(b, "proje", "kdv")
    return "" if "kasa.py:4  toplam" in y and "test_kasa.py" in y else "kullanan yer ya da test bulunamadı"


def _tablo(b):
    from .uzman import tablo as T
    (b.calisma / "s.csv").write_bytes("Ürün;Tutar\nEkmek;1.234,10\nSimit;0,20\nÇörek;0,10\n".encode("cp1254"))
    y = T.arac(b, ["s.csv"], "SELECT sum(tutar) AS t FROM s")
    if "| 1234.40 |" not in y:
        return "toplam kuruşu kuruşuna çıkmadı: %s" % y[:120]
    return "" if "Yalnız tek bir SELECT" in T.arac(b, ["s.csv"], "DROP TABLE s") else "dosya değiştiren sorgu reddedilmedi"


def _basari(b):
    from . import basari as S
    i = {"id": 1, "tur": "belge", "metin": "Satış listesinden aylık ciro raporu hazırla, grafik ekle"}
    y = S.yaz({"ad": "Aylık ciro raporu", "ne_zaman": "Satış listesinden aylık ciro raporu hazırlanacak işlerde", "adimlar": ["Listeyi oku ve ay sütunu ekle", "Aylara göre topla, sağlamasını yap"],
               "komutlar": ["python rapor.py <girdi>", "rm -rf /"], "dogrulama": "Ay toplamları genel toplama eşit"}, i, ["python rapor.py liste.xlsx"])
    if not y:
        return "başarılı işten beceri yazılamadı"
    x = S.bul("Kasım satış listesinden aylık ciro raporu ve grafik hazırla", "belge")
    if not x or "rm -rf" in x[1] or "python rapor.py" not in x[1]:
        return "beceri benzer işte hatırlanmadı ya da içinde çalışmamış komut var"
    if S.sonuc(y[0], True) != "kalici":
        return "ikinci başarıda kalıcı olmadı"
    from . import motor
    return "" if hasattr(motor.Motor, "_yontem_al") else "çalışma motoruna bağlı değil"


def _video(b):
    from .uzman import video as V
    a = b.calisma / "v.mp4"
    r, e = V._kos(["-f", "lavfi", "-i", "testsrc=s=160x120:r=25:d=3", "-f", "lavfi", "-i", "sine=440:d=3", "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac", a], 60)
    if r:
        return "ffmpeg çalışmadı: %s" % e[-150:]
    y = V.arac(b, "v.mp4", "kes", "k.mp4", "0:01", "0:02")
    return "" if "Doğrulama: süre tuttu" in y else y[:200]


def _resim(b):
    from PIL import Image
    from .uzman import resim as R
    Image.new("RGB", (256, 256), "black").save(b.calisma / "bos.png")
    Image.linear_gradient("L").save(b.calisma / "dolu.png")
    if not R.denetle(b.calisma / "bos.png", 256, 256) or R.denetle(b.calisma / "dolu.png", 256, 256):
        return "boş resim ayırt edilemedi"
    if not R.uygun_mu("nude person") or R.uygun_mu("a bakery at sunrise"):
        return "uygunluk süzgeci çalışmıyor"
    from . import kodcu
    return "" if hasattr(kodcu.Vekil, "kart_islemi") else "ekran kartı sırası bağlı değil"


def _ic():
    """Geçici klasörde koşan asıl denetim (ayrı süreç)."""
    from . import araclar as A, bilgin_mcp as M
    s, k = [], tempfile.mkdtemp(prefix="anayasa-is-")
    for no, ad, baslik, arac, _ in MADDELER:
        try:
            eks = [x for x in arac if x not in A.ARACLAR or x not in M.ARACLAR]
            h = "aracı listede yok: %s" % ", ".join(eks) if eks else globals()["_" + ad](_B(Path(k) / ad))
        except Exception as e:      # noqa: BLE001
            h = "%s: %s" % (type(e).__name__, str(e)[:200])
        s.append([no, baslik, h])
    print("ANAYASA:" + json.dumps(s, ensure_ascii=False))


def denetle(sure=180):
    """[(no, başlık, sorun ya da '')]"""
    with tempfile.TemporaryDirectory(prefix="anayasa-") as t:
        env = dict(os.environ, BILGIN_EKIP_KOK=t, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
        env.pop("BILGIN_KART", None)
        kod = str(Path(__file__).resolve().parent.parent)
        env["PYTHONPATH"] = os.pathsep.join([kod] + [x for x in env.get("PYTHONPATH", "").split(os.pathsep) if x and x != kod])
        try:
            r = subprocess.run([sys.executable, "-W", "ignore", "-c", "from bilgin_ekip import anayasa; anayasa._ic()"], capture_output=True, timeout=sure, env=env, cwd=t,
                               creationflags=0x08000000 if os.name == "nt" else 0)
            l = [x for x in r.stdout.decode("utf-8", "replace").splitlines() if x.startswith("ANAYASA:")]
            if l:
                return [tuple(x) for x in json.loads(l[-1][8:])]
            h = "denetim koşamadı: %s" % r.stderr.decode("utf-8", "replace").strip()[-300:]
        except subprocess.TimeoutExpired:
            h = "denetim %d saniyede bitmedi" % sure
    return [(no, b, h) for no, _, b, _, _ in MADDELER]


def kapali():
    """Ayardan kapatılmış maddeler (yalnız kullanıcı elle kapatmışsa)."""
    from . import ayar
    return [b for _, _, b, _, d in MADDELER if d and not ayar.duzenek(d)]


def yaz(cik=print):
    l = denetle()
    for no, b, h in l:
        cik("%s Madde %d — %s%s" % ("✘" if h else "✔", no, b, ": " + h if h else ""))
    for b in kapali():
        cik("⚠ Ayardan kapatılmış: %s" % b)
    from .uzman import resim
    if not resim.kurulu():
        cik("ℹ Madde 9'un resim modeli daha inmedi (7,6 GB); EGEMEN-KUR.cmd indirir.")
    n = sum(1 for x in l if x[2])
    cik("ANAYASA: %s" % ("9 kabiliyetin 9'u da yerinde." if not n else "%d KABİLİYET EKSİK YA DA BOZUK." % n))
    return n
