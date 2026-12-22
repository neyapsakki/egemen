"""2.3 — Konuşan kim? (işletme sahibi 22.12.2026 20.59: «benim sesimle kardeşimin, babamın, annemin sesini ayırt etsin; seslere isim veririm»).

Kişi bir kez ~20-30 saniye konuşur, sesinin sayısal özeti (256 sayı) saklanır; ses kaydının kendisi SAKLANMAZ. Sonra her konuşmada en yakın kişi bulunur.
Yalnız işlemcide, Sunucu'da çalışır; hiçbir şey dışarı gitmez. Model: WeSpeaker ResNet34-LM (CC-BY-4.0, 26 MB).
PAROLA DEĞİLDİR: ses taklit edilebilir; onay isteyen işlerde sese güvenilmez."""
import hashlib
import os
import threading
import time
import urllib.request

import numpy as np

from . import ayar, jarvis as J, vt

SEMA = """
CREATE TABLE IF NOT EXISTS kisi_sesi (id INTEGER PRIMARY KEY, ad TEXT NOT NULL, ozet TEXT NOT NULL, ornek INTEGER NOT NULL, sure REAL NOT NULL, olusturma TEXT NOT NULL, guncelleme TEXT NOT NULL);
"""
MODEL_U = "https://github.com/k2-fsa/sherpa-onnx/releases/download/speaker-recongition-models/wespeaker_en_voxceleb_resnet34_LM.onnx"
MODEL_O = "ce2c5db3fb2c438f1d58de35577c951bc27ea0d41ef74968de4a480a1a59e39b"
MODEL = os.path.join(ayar.PROGRAM, "modeller", "konusan.onnx") if not os.environ.get("DEPO_KONUSAN") else os.environ["DEPO_KONUSAN"]
HIZ = 16000
EN_AZ_SN = 1.2          # bundan kısa konuşmada kim olduğu söylenmez
ESIK = 0.50             # altında «tanımıyorum»; üstünde en yakın kişi, ikinciden ARA kadar öndeyse
ARA = 0.06
_M, _K, _TABLO = {}, threading.Lock(), set()


class Hata(Exception):
    pass


def kurulu():
    return os.path.isfile(MODEL)


def kur():
    if kurulu():
        return True
    os.makedirs(os.path.dirname(MODEL), exist_ok=True)
    y = MODEL + ".yeni"
    r = urllib.request.Request(MODEL_U, headers={"User-Agent": "BilginDepo"})
    with urllib.request.urlopen(r, timeout=120) as c, open(y, "wb") as f:
        h = hashlib.sha256()
        while True:
            b = c.read(1 << 20)
            if not b:
                break
            h.update(b)
            f.write(b)
    if h.hexdigest() != MODEL_O:
        os.remove(y)
        raise Hata("İnen model beklenenle aynı değil; kullanılmadı.")
    os.replace(y, MODEL)
    return True


def tablolar():
    p = vt.dosya()
    if p not in _TABLO:
        with vt._KILIT:
            vt.ac_kilitsiz().executescript(SEMA)
        _TABLO.add(p)


# ------------------------------------------------------------------ sesten 256 sayı
def _suzgec():
    """Kaldi'nin 80 mel süzgeci (20 Hz – 8 kHz, 512'lik FFT)."""
    mel = lambda f: 1127.0 * np.log(1.0 + f / 700.0)      # noqa: E731
    d = (mel(8000.0) - mel(20.0)) / 81
    m = mel(np.arange(256) * HIZ / 512.0)
    s = mel(20.0) + np.arange(80)[:, None] * d
    return np.maximum(0.0, np.minimum((m - s) / d, (s + 2 * d - m) / d)).astype(np.float32)


def fbank(x):
    """x: float32 (−1..1), 16 kHz → (T, 80). Kaldi ile aynı: 25/10 ms, ön vurgu 0,97, povey penceresi, güç tayfı, log; ortalama çıkarılır."""
    x = np.asarray(x, dtype=np.float32) * 32768.0
    if len(x) < 400:
        return np.zeros((0, 80), dtype=np.float32)
    n = 1 + (len(x) - 400) // 160
    c = np.lib.stride_tricks.sliding_window_view(x, 400)[::160][:n].astype(np.float64)
    c = c - c.mean(axis=1, keepdims=True)
    c = np.concatenate([c[:, :1] * (1 - 0.97), c[:, 1:] - 0.97 * c[:, :-1]], axis=1)
    pen = (0.5 - 0.5 * np.cos(2 * np.pi * np.arange(400) / 399)) ** 0.85
    g = np.abs(np.fft.rfft(c * pen, 512)) ** 2
    if "s" not in _M:
        _M["s"] = _suzgec()
    f = np.log(np.maximum(g[:, :256] @ _M["s"].T, 1.1920929e-07)).astype(np.float32)
    return f - f.mean(axis=0, keepdims=True)


def konusma(x):
    """Sessiz parçalar atılır (yalnız konuşma karşılaştırılsın)."""
    x = np.asarray(x, dtype=np.float32)
    n = len(x) // 320
    if n < 5:
        return x[:0]
    e = 10 * np.log10(np.mean(x[:n * 320].reshape(n, 320) ** 2, axis=1) + 1e-10)
    es = max(np.percentile(e, 95) - 28, -58)
    v = e > es
    v = np.convolve(v, np.ones(9), "same") > 0
    return x[:n * 320].reshape(n, 320)[v].reshape(-1)


def ozet(x):
    """Birim uzunlukta 256 sayı."""
    if not kurulu():
        raise Hata("Ses tanıma parçası kurulu değil.")
    with _K:
        if "o" not in _M:
            import onnxruntime as o
            s = o.SessionOptions()
            s.intra_op_num_threads = 2
            _M["o"] = o.InferenceSession(MODEL, s, providers=["CPUExecutionProvider"])
        _M["t"] = time.time()
        v = _M["o"].run(None, {"feats": fbank(x)[None]})[0][0]
    return v / (np.linalg.norm(v) + 1e-9)


def _yaz(v):
    import base64
    return base64.b64encode(np.asarray(v, dtype="<f4").tobytes()).decode()


def _oku(t):
    import base64
    return np.frombuffer(base64.b64decode(t), dtype="<f4")


@J._ana
def liste():
    tablolar()
    return vt.oku("SELECT id, ad, ornek, sure, guncelleme FROM kisi_sesi ORDER BY id")


def _iki_kisi(E):
    """En uzak iki parça çevresinde ikiye bölünür; iki yarının özeti benzemiyorsa kayıtta iki kişi vardır (40 kişiyle ölçüldü: tek kişi en az 0,70; karışık en çok 0,48)."""
    if len(E) < 2:
        return False
    M = E @ E.T
    i, j = np.unravel_index(M.argmin(), M.shape)
    a = M[i] >= M[j]
    if a.all() or not a.any():
        return False
    p, r = E[a].mean(0), E[~a].mean(0)
    return float(p @ r / (np.linalg.norm(p) * np.linalg.norm(r))) < 0.58


@J._ana
def kaydet(ad, x, kim, kid=None):
    """Yeni kişi ya da var olana yeni örnek (sesi daha iyi tanınır). x: float32 16 kHz."""
    tablolar()
    ad = " ".join(str(ad or "").split())[:40]
    k = konusma(x)
    sn = len(k) / HIZ
    if sn < 8:
        raise Hata("Yeterince konuşma duyulmadı (%d saniye). En az 10 saniye, normal sesinizle konuşun." % sn)
    p = [ozet(k[i:i + 4 * HIZ]) for i in range(0, len(k) - 2 * HIZ, 4 * HIZ)]
    v = np.mean(p, axis=0)
    v /= np.linalg.norm(v)
    if _iki_kisi(np.array(p)):
        raise Hata("Kayıtta birden çok kişi konuşuyor gibi. Sessiz bir yerde yalnız bir kişi konuşsun.")
    r = vt.tek("SELECT * FROM kisi_sesi WHERE id = ?", int(kid)) if kid else vt.tek("SELECT * FROM kisi_sesi WHERE ad = ?", ad)
    if kid and not r:
        raise Hata("Kişi bulunamadı.")
    if not r and not ad:
        raise Hata("Bir isim yazın.")
    for o in vt.oku("SELECT id, ad, ozet FROM kisi_sesi"):
        if (not r or o["id"] != r["id"]) and float(_oku(o["ozet"]) @ v) > 0.6:
            raise Hata("Bu ses zaten «%s» adıyla kayıtlı görünüyor." % o["ad"])
    if r and float(_oku(r["ozet"]) @ v) < 0.35:
        raise Hata("Bu ses «%s» adıyla kayıtlı sese benzemiyor. Yeni kişi olarak ekleyin." % r["ad"])
    with vt.Islem() as c:
        if r:
            y = _oku(r["ozet"]) * r["sure"] + v * sn
            y = y / np.linalg.norm(y)
            c.execute("UPDATE kisi_sesi SET ozet = ?, ornek = ornek + 1, sure = sure + ?, guncelleme = ? WHERE id = ?", (_yaz(y), sn, vt.simdi(), r["id"]))
            i = r["id"]
        else:
            c.execute("INSERT INTO kisi_sesi (ad, ozet, ornek, sure, olusturma, guncelleme) VALUES (?, ?, 1, ?, ?, ?)", (ad, _yaz(v), sn, vt.simdi(), vt.simdi()))
            i = c.execute("SELECT last_insert_rowid()").fetchone()[0]
        vt.gecmis_yaz(c, kim, "kisi_sesi", "kisi:%d" % i, ayrinti={"ad": r["ad"] if r else ad})
    return i


@J._ana
def sil(kid, kim, ad=None):
    tablolar()
    with vt.Islem() as c:
        if ad is not None:
            ad = " ".join(str(ad).split())[:40]
            if not ad:
                raise Hata("Bir isim yazın.")
            n = c.execute("UPDATE kisi_sesi SET ad = ? WHERE id = ?", (ad, int(kid))).rowcount
        else:
            n = c.execute("DELETE FROM kisi_sesi WHERE id = ?", (int(kid),)).rowcount
        if not n:
            raise Hata("Kişi bulunamadı.")
        vt.gecmis_yaz(c, kim, "kisi_sesi_ad" if ad is not None else "kisi_sesi_sil", "kisi:%d" % int(kid))


@J._ana
def kim(x):
    """→ {ad, id, puan} · ad None: tanımadım. Kayıtlı kimse yoksa ya da konuşma çok kısaysa None döner."""
    tablolar()
    l = vt.oku("SELECT id, ad, ozet FROM kisi_sesi")
    if not l or not kurulu():
        return None
    k = konusma(x)
    if len(k) < EN_AZ_SN * HIZ:
        return None
    v = ozet(k[:12 * HIZ])
    s = sorted(((float(_oku(r["ozet"]) @ v), r["id"], r["ad"]) for r in l), reverse=True)
    es = ESIK if len(k) >= 3 * HIZ else ESIK - 0.03      # kısa konuşmada puan düşer
    if s[0][0] >= es and (len(s) == 1 or s[0][0] - s[1][0] >= ARA):
        return {"id": s[0][1], "ad": s[0][2], "puan": round(s[0][0], 2)}
    return {"id": None, "ad": None, "puan": round(s[0][0], 2)}


def bosalt():
    with _K:
        if "o" in _M and time.time() - _M.get("t", 0) > 600:
            _M.pop("o")
