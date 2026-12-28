"""2.1 — Notlarda ANLAMIYLA arama («ekmek fiyatı ne olmuştu» → «zam yaptık» yazan not). Kelime aramasının yerine değil, yanına.

* Model: multilingual-e5-small (MIT, 118 MB, 100 dil), işlemcide çalışır; internet gerekmez, metin dışarı ÇIKMAZ. Ekran kartına ve Korgun'a dokunmaz.
* Gereken paketler (onnxruntime, tokenizers, numpy) sesli yazma ile zaten kurulu; yalnız model iner (Araçlar → «Anlamıyla arama» → Kur).
* Not değişince yalnız o notun parçaları yeniden işlenir (arka planda, düşük öncelikle). 10 dk kullanılmayınca model bellekten atılır.
* İki arama sıra numarasıyla birleştirilir (karşılıklı sıra kaynaştırma: Σ 1/(60+sıra)); kelimesi kelimesine geçen her zaman üstte kalır."""
import asyncio
import hashlib
import os
import threading
import time
import urllib.request

from . import ayar, vt

SEMA = """
CREATE TABLE IF NOT EXISTS anlam (id INTEGER PRIMARY KEY, not_id INTEGER NOT NULL, sira INTEGER NOT NULL, metin TEXT NOT NULL, vek BLOB NOT NULL);
CREATE INDEX IF NOT EXISTS anlam_not ON anlam(not_id);
CREATE TABLE IF NOT EXISTS anlam_not_ (not_id INTEGER PRIMARY KEY, damga TEXT NOT NULL);
"""
KOK_URL = "https://huggingface.co/Xenova/multilingual-e5-small/resolve/main/"
DOSYALAR = {"model.onnx": ("onnx/model_quantized.onnx", "f80102d3f2a1229f387d3c81909990d8945513e347b0eab049f7de3c6f98c193"), "tokenizer.json": ("tokenizer.json", "0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39")}
BOSALT_SN = 600
ESIK = 0.80      # e5 puanları 0,7–1,0 arasında sıkışıktır; ölçümle seçildi (testler/arac/takip_anlam_test.py)
_M = {"o": None, "t": None, "son": 0.0}
_KILIT = threading.Lock()
_TABLO = set()
_VEK = {}      # {vt dosyası: (damga, not_idler, metinler, matris)}
KUR = {"suruyor": False, "satir": "", "hata": ""}


class Hata(ValueError):
    pass


def klasor():
    return os.path.join(ayar.PROGRAM, "anlam-model")


def kurulu():
    return all(os.path.isfile(os.path.join(klasor(), a)) for a in DOSYALAR)


def tablolar():
    p = vt.dosya()
    if p in _TABLO:
        return
    with vt._KILIT:
        vt.ac_kilitsiz().executescript(SEMA)
    _TABLO.add(p)


def kur():
    """Modeli indirir, özetini denetler. Yarıda kalırsa yeniden basılır."""
    if KUR["suruyor"]:
        return
    KUR.update(suruyor=True, satir="indiriliyor", hata="")
    try:
        os.makedirs(klasor(), exist_ok=True)
        for ad, (uzak, oz) in DOSYALAR.items():
            y = os.path.join(klasor(), ad)
            if os.path.isfile(y):
                continue
            h, n = hashlib.sha256(), 0
            with urllib.request.urlopen(urllib.request.Request(KOK_URL + uzak, headers={"User-Agent": "BilginDepo/2.1"}), timeout=120) as r, open(y + ".yarim", "wb") as f:
                top = int(r.headers.get("Content-Length") or 0)
                while True:
                    b = r.read(1 << 20)
                    if not b:
                        break
                    f.write(b)
                    h.update(b)
                    n += len(b)
                    KUR["satir"] = "%d / %d MB" % (n >> 20, top >> 20)
            if h.hexdigest() != oz:
                os.remove(y + ".yarim")
                raise Hata("İnen dosyanın özeti tutmadı; silindi. Yeniden deneyin.")
            os.replace(y + ".yarim", y)
        KUR["satir"] = "hazır"
    except Exception as e:      # noqa: BLE001
        KUR["hata"] = str(e)[:200]
    finally:
        KUR["suruyor"] = False


def _yukle():
    if _M["o"] is None:
        import onnxruntime as O
        from tokenizers import Tokenizer
        s = O.SessionOptions()
        s.intra_op_num_threads = max(1, min(4, (os.cpu_count() or 2) // 2))
        s.inter_op_num_threads = 1
        _M["o"] = O.InferenceSession(os.path.join(klasor(), "model.onnx"), s, providers=["CPUExecutionProvider"])
        t = Tokenizer.from_file(os.path.join(klasor(), "tokenizer.json"))
        t.enable_truncation(384)
        t.enable_padding()
        _M["t"] = t
    _M["son"] = time.time()
    return _M["o"], _M["t"]


def bosalt():
    with _KILIT:
        if _M["o"] is not None and time.time() - _M["son"] > BOSALT_SN:
            _M.update(o=None, t=None)
            return True
    return False


def vektor(metinler, on):
    """on: 'query: ' ya da 'passage: ' (model böyle eğitildi). Döner: birim uzunlukta (n, 384) float32."""
    import numpy as np
    cik = []
    for i in range(0, len(metinler), 8):
        with _KILIT:
            o, t = _yukle()
            k = t.encode_batch([on + m for m in metinler[i:i + 8]])
            ids = np.array([x.ids for x in k], dtype=np.int64)
            mas = np.array([x.attention_mask for x in k], dtype=np.int64)
            g = {"input_ids": ids, "attention_mask": mas}
            if any(x.name == "token_type_ids" for x in o.get_inputs()):
                g["token_type_ids"] = np.zeros_like(ids)
            y = o.run(None, g)[0]
        v = (y * mas[..., None]).sum(axis=1) / np.maximum(mas.sum(axis=1)[:, None], 1)
        cik.append((v / np.maximum(np.linalg.norm(v, axis=1)[:, None], 1e-9)).astype(np.float32))
    return np.concatenate(cik) if cik else np.zeros((0, 384), np.float32)


def parcala(baslik, satirlar, n=700):
    """Notu anlamlı parçalara böler; her parçanın başında notun adı durur (kısa satır da bağlamını taşısın)."""
    l, b = [], ""
    for s in satirlar:
        s = " ".join((s or "").split())
        while s:
            p, s = s[:n], s[n:]
            if b and len(b) + len(p) > n:
                l.append(b)
                b = ""
            b = (b + "\n" + p) if b else p
    if b:
        l.append(b)
    return ["%s\n%s" % (baslik, x) for x in l] or [baslik]


def _damga(baslik, satirlar):
    return hashlib.sha1(("\x00".join([baslik] + [s or "" for s in satirlar])).encode("utf-8")).hexdigest()


def guncelle(en_cok=40):
    """Değişen notları işler. Döner: kalan not sayısı."""
    tablolar()
    notlar = vt.oku("SELECT id, baslik FROM not_ WHERE silindi IS NULL")
    var = {r["not_id"]: r["damga"] for r in vt.oku("SELECT not_id, damga FROM anlam_not_")}
    met = {}
    for r in vt.oku("SELECT not_id, metin, neden FROM satir WHERE silindi IS NULL ORDER BY not_id, sira"):
        met.setdefault(r["not_id"], []).append((r["metin"] or "") + ((" — " + r["neden"]) if r.get("neden") and not str(r["neden"]).startswith("http") else ""))
    is_, d = [], {}
    for n in notlar:
        d[n["id"]] = _damga(n["baslik"], met.get(n["id"], []))
        if var.get(n["id"]) != d[n["id"]]:
            is_.append(n)
    sil = [i for i in var if i not in d]
    if sil:
        with vt.Islem() as c:
            for i in sil:
                c.execute("DELETE FROM anlam WHERE not_id = ?", (i,))
                c.execute("DELETE FROM anlam_not_ WHERE not_id = ?", (i,))
    for n in is_[:en_cok]:
        p = parcala(n["baslik"], met.get(n["id"], []))[:200]
        v = vektor(p, "passage: ")
        with vt.Islem() as c:      # bir notun eski parçaları yenisiyle TEK işlemde değişir
            c.execute("DELETE FROM anlam WHERE not_id = ?", (n["id"],))
            c.executemany("INSERT INTO anlam (not_id, sira, metin, vek) VALUES (?, ?, ?, ?)", [(n["id"], i, a, b.tobytes()) for i, (a, b) in enumerate(zip(p, v))])
            c.execute("INSERT INTO anlam_not_ (not_id, damga) VALUES (?, ?) ON CONFLICT(not_id) DO UPDATE SET damga = excluded.damga", (n["id"], d[n["id"]]))
    if is_ or sil:
        _VEK.pop(vt.dosya(), None)
    return max(0, len(is_) - en_cok)


def _matris():
    import numpy as np
    k = vt.dosya()
    if k not in _VEK:
        l = vt.oku("SELECT a.not_id, a.metin, a.vek FROM anlam a JOIN not_ n ON n.id = a.not_id AND n.silindi IS NULL")
        _VEK[k] = ([x["not_id"] for x in l], [x["metin"] for x in l],
                   np.frombuffer(b"".join(bytes(x["vek"]) for x in l), dtype=np.float32).reshape(-1, 384) if l else np.zeros((0, 384), np.float32))
    return _VEK[k]


def ara(q, n=6, esik=None):
    """[(not_id, puan, parça)] — not başına en iyi parça."""
    if not kurulu():
        return []
    tablolar()
    import numpy as np
    idler, metin, m = _matris()
    if not len(idler):
        return []
    p = m @ vektor([q], "query: ")[0]
    l, gor = [], set()
    alt = max(ESIK, float(p.max()) - 0.035) if esik is None else esik      # yalnız en iyiye yakın olanlar; ilgisizler listeyi doldurmasın
    for i in np.argsort(-p):
        if p[i] < alt or len(l) >= n:
            break
        if idler[i] not in gor:
            gor.add(idler[i])
            l.append((idler[i], round(float(p[i]), 4), metin[i].split("\n", 1)[-1][:240]))
    return l


def birlestir(kelime, anlamca, k=60):
    """Kelime aramasının sırası + anlam sırası → tek liste. Kelimeyle bulunan notlar önce gelir."""
    puan = {}
    for i, n in enumerate(kelime):
        puan[n] = puan.get(n, 0) + 1 / (k + i + 1) + 1
    for i, (n, _, _) in enumerate(anlamca):
        puan[n] = puan.get(n, 0) + 1 / (k + i + 1)
    return sorted(puan, key=lambda x: -puan[x])


def _tur():
    if not kurulu() or not vt.var_mi():
        return 0
    return guncelle()


def _uye_turu(u):
    with vt.baglam(u):
        return _tur()


async def zamanlayici():
    from . import kimlik as K
    while True:
        await asyncio.sleep(45)
        try:
            if ayar.kok_hazir() and kurulu():
                await asyncio.to_thread(_tur)
                for u in await asyncio.to_thread(K.acik_uyeler):
                    await asyncio.to_thread(_uye_turu, u)
            await asyncio.to_thread(bosalt)
        except Exception:      # noqa: BLE001 — sonraki turda yeniden denenir
            pass
