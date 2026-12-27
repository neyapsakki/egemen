"""Sesle not: Whisper large-v3-turbo, laptopun GTX 1060 ekran kartında (faster-whisper / CTranslate2, int8).

Akış (Claude uygulamasındaki gibi):
  * Telefon mikrofonu → 16 kHz tek kanal ses parçaları WebSocket ile gelir.
  * ~0,8 sn'de bir, henüz kesinleşmemiş kısım yeniden yazıya çevrilir → ekranda canlı yazı (kesinleşen + geçici kısım).
  * Kesinleşmemiş kısım 20 sn'yi aşınca, son cümle dışındakiler kesinleşir (tampon kısalır; hız sabit kalır).
  * ■ (bitir): kaydın tamamı bir kez daha, daha dikkatli (ışın araması 5, sessizlik süzgeci) okunur → metnin son hâli.
  * ✕ (iptal): o anki söylenen atılır, hiçbir şey kaydedilmez.
  * Ses kaydının kendisi Ses\\YYYY\\MM\\ altına WAV olarak saklanır (yazı yanlışsa yeniden dinlenir).

Laptopu yormamak için: tek iş parçacığı (aynı anda tek çeviri, sıradakiler bekler); model 10 dk kullanılmazsa bellekten çıkar;
işlemci tarafında en çok 2 çekirdek. Ekran kartı açılamazsa sessizce işlemciye GEÇİLMEZ: durum ekranda yazar."""
import asyncio
import concurrent.futures
import contextvars
import os
import threading
import time
import uuid
import wave

import numpy as np

from . import ayar, vt

TURBO_AD = "large-v3-turbo"


def _ana_model_sec():
    """1.8.2 (işletme sahibi 18.12.2026 01:19–01:22: «en iyi ses modeli… çok iyi anlaması ve çok atik olması lazım»): laptopta indirilmiş
    large-v3 varsa canlı yazı da son hâl de onunla yapılır. Ölçüm (bu kayıtlarla): turbo «Asjadan flash, Belli, kalma yunótma»,
    large-v3 «Aşağıdan flash belleyi kalmayı unutma»; süre farkı ~%10 (iki modelde de kodlayıcı aynı boyda, fark yalnız çözücüde).
    Tek model ekran kartında: turbo + large-v3 birlikte 4 GB karta sığmıyordu (büyük model hiç yüklenemiyordu)."""
    a = os.environ.get("DEPO_ANA_MODEL")
    if a:
        return a
    try:
        if os.path.exists(os.path.join(ayar.PROGRAM, "modeller", "faster-whisper-large-v3", ".tamam")):
            return "large-v3"
    except Exception:      # noqa: BLE001
        pass
    return TURBO_AD


MODEL_AD = _ana_model_sec()
ORNEK = 16000
CANLI_ARALIK = 0.6
KESIN_ESIK = 12.0          # 13.12: tampon kısa tutulur (hızlı konuşmada canlı yazı karışmasın)
BOSTA_CIK = 600           # yalnız «modeli bellekte tut» kapalıyken (1.1: varsayılan açık; ilk sözcük beklemesin)

# 1.1 (işletme sahibi 14.12.2026): sık karışan adlar düzeltilir (Ayarlar → Sesle yazma → Düzeltmeler; «yanlış = doğru», her satıra bir tane)
DUZELT_VARSAYILAN = "Fireworks = Firefox\nFire works = Firefox\nFirebox = Firefox\nFire Fox = Firefox\nFayırfoks = Firefox"
# Whisper sessizlikte / kayıt sonunda bazen hiç söylenmemiş YouTube kapanış cümleleri uydurur: bunlar atılır.
UYDURMA = ("izlediğiniz için teşekkür ederim", "izlediğiniz için teşekkürler", "izlediğiniz için teşekkür ederiz", "izlediğiniz için çok teşekkür ederim",
           "altyazı m.k.", "altyazı mk", "altyazılar", "abone olmayı unutmayın", "kanalıma abone olmayı unutmayın", "bir sonraki videoda görüşmek üzere",
           "videoyu beğenmeyi unutmayın", "beğenmeyi ve abone olmayı unutmayın", "dinlediğiniz için teşekkür ederim", "hoşça kalın")



class SiraliYurutucu(concurrent.futures.Executor):
    """2.9.0: tek iş parçacığı, iki sıra. Öncelikli iş (fırın programı) bekleyenlerin önüne geçer; süren iş kesilmez."""

    def __init__(self, ad):
        import itertools
        import queue
        self._q, self._no = queue.PriorityQueue(), itertools.count()
        threading.Thread(target=self._don, name=ad, daemon=True).start()

    def submit(self, fn, /, *a, **k):
        return self._koy(1, fn, a, k)

    def oncelikli(self, fn, /, *a, **k):
        return self._koy(0, fn, a, k)

    def _koy(self, sira, fn, a, k):
        f = concurrent.futures.Future()
        self._q.put((sira, next(self._no), f, fn, a, k))
        return f

    def _don(self):
        while True:
            _, _, f, fn, a, k = self._q.get()
            if f.set_running_or_notify_cancel():
                try:
                    f.set_result(fn(*a, **k))
                except BaseException as h:      # noqa: BLE001
                    f.set_exception(h)
            del f, fn, a, k      # sıra boşken son sesin bellekte kalmaması için


_YURUTUCU = SiraliYurutucu("whisper")
_DURUM = {"model": None, "cihaz": None, "hata": "", "son": 0.0, "yukleniyor": False, "yukleme_sn": None, "son_olcum": None}
_KILIT = threading.Lock()


def _hdd_model():
    return os.path.join(ayar.kok() or ayar.PROGRAM, ayar.KLASOR_SISTEM, "modeller", "faster-whisper-" + MODEL_AD)


def _ssd_model():
    return os.path.join(ayar.PROGRAM, "modeller", "faster-whisper-" + MODEL_AD)


def model_klasoru():
    """1.3.1: model laptopun kendi diskinde (SSD) varsa oradan okunur — 10 TB diskten ilk yükleme 97 sn sürüyordu (15.12 ölçümü)."""
    k = os.environ.get("DEPO_MODEL")
    if k:
        return k
    if os.path.exists(os.path.join(_ssd_model(), ".tamam")):
        return _ssd_model()
    return _hdd_model()


def modeli_ssdye_al():
    """Modeli bir kez 10 TB diskten laptopun kendi diskine kopyalar (yalnız C:'de kopyadan sonra en az 15 GB boş kalacaksa). Kopya bitince
    «.tamam» işareti yazılır; yarım kalan kopya kullanılmaz. Kaynağa dokunulmaz."""
    import shutil as _sh
    if os.environ.get("DEPO_MODEL") or os.path.exists(os.path.join(_ssd_model(), ".tamam")) or not os.path.isdir(_hdd_model()):
        return
    boy = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(_hdd_model()) for f in fs)
    bos = _sh.disk_usage(ayar.PROGRAM).free
    ayar.olcum("ses", "laptop diski boş", "%.1f GB" % (bos / 1e9), "model %.2f GB" % (boy / 1e9))
    if bos - boy < 15e9:
        ayar.olcum("ses", "model laptop diskine kopyalanmadı (yer az)")
        return
    gec = _ssd_model() + ".yeni"
    _sh.rmtree(gec, ignore_errors=True)
    b = time.time()
    _sh.copytree(_hdd_model(), gec)
    open(os.path.join(gec, ".tamam"), "w").write(time.strftime("%Y-%m-%d %H:%M:%S"))
    _sh.rmtree(_ssd_model(), ignore_errors=True)
    os.replace(gec, _ssd_model())
    ayar.olcum("ses", "model laptop diskine kopyalandı", "%.0f sn" % (time.time() - b), "bir sonraki açılışta oradan yüklenir")


# ---------------------------------------------------------------- 1.5: son hâl için büyük model (işletme sahibi 15.12 17:47: «indirelim»)
# Canlı yazı ve ilk son hâl hızlı modelle (turbo) aynı hızda kalır; hemen ardından büyük model (large-v3, Türkçede daha doğru) aynı
# kaydı yeniden yazar, not kullanıcı o arada değiştirmediyse sessizce yenilenir. Model bir kez C:'ye iner; ekran kartının belleği
# yetmezse ya da inemezse hiçbir şey bozulmaz, yalnız bu iyileştirme kapalı kalır (ölçüm günlüğüne yazılır).
BUYUK_AD = "large-v3"
BUYUK_KAYNAK = "Systran/faster-whisper-large-v3"
_BUYUK = {"model": None, "hata": "", "durum": "bekliyor"}
_BUYUK_KILIT = threading.Lock()
_YURUTUCU2 = concurrent.futures.ThreadPoolExecutor(max_workers=1, thread_name_prefix="whisper-buyuk")


def bellek_olcum():
    """(toplam GB, boş GB) — Windows'ta işletim sisteminden; başka yerde /proc/meminfo. Okunamazsa (None, None)."""
    try:
        if os.name == "nt":
            import ctypes

            class _M(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong), ("ullTotalPhys", ctypes.c_ulonglong),
                            ("ullAvailPhys", ctypes.c_ulonglong), ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                            ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong), ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
            m = _M()
            m.dwLength = ctypes.sizeof(_M)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
            return m.ullTotalPhys / 1e9, m.ullAvailPhys / 1e9
        d = {l.split(":")[0]: int(l.split()[1]) * 1024 for l in open("/proc/meminfo")}
        return d["MemTotal"] / 1e9, d["MemAvailable"] / 1e9
    except Exception:      # noqa: BLE001
        return None, None


def ekran_karti_olcum():
    """(ad, toplam GB, boş GB) — nvidia-smi ile; yoksa (None, None, None)."""
    import subprocess
    try:
        c = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total,memory.free", "--format=csv,noheader,nounits"],
                           capture_output=True, text=True, timeout=10, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        ad, top, bos = [x.strip() for x in c.stdout.strip().splitlines()[0].split(",")]
        return ad, float(top) / 1024, float(bos) / 1024
    except Exception:      # noqa: BLE001
        return None, None, None


BUYUK_EN_AZ_RAM = float(os.environ.get("DEPO_BUYUK_RAM", "6"))       # GB boş bellek (yüklenirken ~4,5 GB tepe; Korgun'a pay kalsın)
BUYUK_EN_AZ_GPU = float(os.environ.get("DEPO_BUYUK_GPU", "2.5"))     # GB boş ekran kartı belleği


def buyuk_klasoru():
    return os.environ.get("DEPO_BUYUK_MODEL") or os.path.join(ayar.PROGRAM, "modeller", "faster-whisper-" + BUYUK_AD)


def buyuk_indir():
    """Bir kez, C:'ye. Yarım kalan indirme kullanılmaz («.tamam» yoksa yeniden denenir). C:'de sonra en az 15 GB boş kalmalı."""
    import shutil as _sh
    k = buyuk_klasoru()
    if os.path.exists(os.path.join(k, ".tamam")):
        return True
    if os.environ.get("DEPO_BUYUK_INDIRME") == "0":
        return False
    if _sh.disk_usage(ayar.PROGRAM).free < 15e9 + 3.2e9:
        _BUYUK.update(durum="yer yok")
        ayar.olcum("ses", "büyük model indirilmedi (C:'de yer az)")
        return False
    from huggingface_hub import snapshot_download
    gec = k + ".iniyor"
    b = time.time()
    _BUYUK["durum"] = "iniyor"
    ayar.olcum("ses", "büyük model iniyor", BUYUK_KAYNAK)
    snapshot_download(BUYUK_KAYNAK, local_dir=gec, allow_patterns=["config.json", "model.bin", "tokenizer.json", "vocabulary.*", "preprocessor_config.json"])
    open(os.path.join(gec, ".tamam"), "w").write(time.strftime("%Y-%m-%d %H:%M:%S"))
    _sh.rmtree(k, ignore_errors=True)
    os.replace(gec, k)
    ayar.olcum("ses", "büyük model indi", "%.0f sn" % (time.time() - b))
    return True


def _buyuk_yukle():
    if buyuk_tek():
        return None
    with _BUYUK_KILIT:
        if _BUYUK["model"] is not None or _BUYUK["hata"]:
            return _BUYUK["model"]
        if not os.path.exists(os.path.join(buyuk_klasoru(), ".tamam")):
            return None
        if mesgul():
            _BUYUK.update(durum=OFISPC_DURUM)
            return None
        cihaz = ayarlar()["cihaz"]
        top_, bos_ = bellek_olcum()
        ad_, gtop_, gbos_ = ekran_karti_olcum() if cihaz == "cuda" else (None, None, None)
        ayar.olcum("sistem", "bellek", "toplam %s GB · boş %s GB" % (_y(top_), _y(bos_)),
                   "ekran kartı %s · toplam %s GB · boş %s GB" % (ad_ or "?", _y(gtop_), _y(gbos_)))
        if (bos_ is not None and bos_ < BUYUK_EN_AZ_RAM) or (gbos_ is not None and gbos_ < BUYUK_EN_AZ_GPU):
            _BUYUK.update(durum="kapalı (bellek az)", hata="boş bellek %s GB, ekran kartı boş %s GB" % (_y(bos_), _y(gbos_)))
            ayar.olcum("ses", "büyük model yüklenmedi: bellek az (Korgun'a pay bırakıldı)", _BUYUK["hata"])
            return None
        from faster_whisper import WhisperModel
        b = time.time()
        _BUYUK["durum"] = "yükleniyor"
        try:
            m = WhisperModel(buyuk_klasoru(), device=cihaz, compute_type="int8_float32" if cihaz == "cuda" else "int8", cpu_threads=2, num_workers=1)
            list(m.transcribe(np.zeros(ORNEK, dtype=np.float32), language="tr", beam_size=1, vad_filter=False)[0])
            _BUYUK.update(model=m, durum="hazır")
            ayar.olcum("ses", "büyük model yüklendi", "%.1f sn" % (time.time() - b), cihaz)
            return m
        except Exception as h:      # noqa: BLE001  (ör. ekran kartı belleği yetmedi) → iyileştirme kapalı, hızlı model aynen çalışır
            _BUYUK.update(model=None, hata="%s: %s" % (type(h).__name__, str(h)[:200]), durum="kapalı")
            ayar.olcum("ses", "büyük model yüklenemedi (iyileştirme kapalı)", _BUYUK["hata"])
            return None


def _y(x):
    return "?" if x is None else "%.1f" % x


def buyuk_tek():
    """Ana model zaten büyük model mi? (o zaman ayrıca ikinci kez yüklenmez, «iyileştirme» adımı gerekmez)"""
    return MODEL_AD == BUYUK_AD


def buyuk_hazir():
    return _BUYUK["model"] is not None


def _iyilestir(ses):
    m = _BUYUK["model"]
    if m is None:
        return None
    b = time.time()
    parcalar, _ = m.transcribe(ses, language="tr", task="transcribe", beam_size=5, best_of=1, vad_filter=True,
                               vad_parameters={"min_silence_duration_ms": 400}, condition_on_previous_text=True,
                               initial_prompt=_ipucu(), temperature=(0.0, 0.2, 0.4), compression_ratio_threshold=2.2, no_speech_threshold=0.6)
    kur_ = ayarlar()["duzelt"]
    p = [duzelt(x.text.strip(), kur_) for x in parcalar if not uydurma_mi(x.text)]
    metin = " ".join(t for t in p if t).strip()
    ayar.olcum("ses", "büyük model son hâl", "%.1f sn ses → %.2f sn" % (len(ses) / ORNEK, time.time() - b))
    if not metin or yabanci_mi(metin):
        return None
    return metin


async def iyilestir(ses):
    return await asyncio.get_running_loop().run_in_executor(_YURUTUCU2, contextvars.copy_context().run, _iyilestir, ses)      # 1.6: kişinin ayarlarıyla


# ---------------------------------------------------------------- 1.5.1: OfisPC açıkken büyük model çalışmaz (işletme sahibi 15.12 22:13:
# «Office PC çalışırken çalışmasın… kapattıktan sonra ne çalışırsa çalışsın»). OfisPC (Hyper-V) açıkken Windows'ta vmwp.exe çalışır;
# 30 sn'de bir bakılır. Açılınca büyük model bellekten ve ekran kartından çıkarılır; kapanınca 1 dk sonra (bellek yeterliyse) geri yüklenir.
# Canlı yazı ve hızlı model hiç etkilenmez.
# 1.6.1 (işletme sahibi 17.12.2026 01:04: «Moonlight'a bağlanırken kasmasın… sesli notu kapatma, biraz zayıflat, işimizi görecek kadar»):
# Sunucu'ya Moonlight (Apollo) bağlıyken de aynısı: büyük model ekran kartından ve bellekten çıkar (görüntü sıkıştırmaya yer kalır);
# Depo'nun önceliği «normalin altı»na iner (işlemci önce Moonlight'a). Canlı yazı (hızlı model) çalışmaya devam eder. Bağlantı bitince
# 1 dk sonra hepsi eski hâline döner. Bağlantı Apollo'nun kendi kayıt dosyasından okunur (son «CLIENT CONNECTED» / «CLIENT DISCONNECTED»).
OFISPC_DURUM = "kapalı (OfisPC açıkken)"
OFISPC_ARALIK = float(os.environ.get("DEPO_OFISPC_ARALIK", "10"))
MOONLIGHT_LOG = os.environ.get("DEPO_MOONLIGHT_LOG") or r"C:\Program Files\Apollo\config\sunshine.log"
MOONLIGHT_BAYAT = float(os.environ.get("DEPO_MOONLIGHT_BAYAT", str(8 * 3600)))      # kayıt 8 saattir hiç yazılmadıysa (Apollo çöktü vb.) bağlı sayılmaz


def moonlight_bagli():
    try:
        st = os.stat(MOONLIGHT_LOG)
        if time.time() - st.st_mtime > MOONLIGHT_BAYAT:
            return False
        with open(MOONLIGHT_LOG, "rb") as f:
            f.seek(max(0, st.st_size - 262144))
            s = f.read().decode("utf-8", "replace")
    except OSError:
        return False
    return s.rfind("CLIENT CONNECTED") > s.rfind("CLIENT DISCONNECTED")


def mesgul():
    """Büyük model şu an çalışmasın mı? 1.8.2 (işletme sahibi 18.12.2026 01:19: «Moonlight'taki sorun tabletteymiş; artık en iyi ses
    modelini kullanabiliriz»): Moonlight bağlıyken büyük model ARTIK KAPANMAZ, Depo'nun önceliği de düşmez. Yalnız OfisPC (Hyper-V) açıkken
    kapanır. Eski davranış gerekirse: ortam değişkeni DEPO_MOONLIGHT_KAPAT=1."""
    if os.environ.get("DEPO_MOONLIGHT_KAPAT") == "1" and moonlight_bagli():
        return True
    return ofispc_acik()


_ONCELIK = {"dusuk": False}


def oncelik(dusuk):
    """Windows'ta Depo'nun işlemci önceliği: Moonlight bağlıyken «normalin altı», sonra «normal». Başka sistemde bir şey yapmaz."""
    if _ONCELIK["dusuk"] == dusuk:
        return
    _ONCELIK["dusuk"] = dusuk
    if os.name != "nt":
        return
    try:
        import ctypes
        k = ctypes.windll.kernel32
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000 if dusuk else 0x20)
        ayar.olcum("ses", "Depo önceliği: " + ("normalin altı (Moonlight bağlı)" if dusuk else "normal"))
    except Exception:      # noqa: BLE001
        pass
OFISPC_BEKLE = float(os.environ.get("DEPO_OFISPC_BEKLE", "60"))


def ofispc_acik():
    t = os.environ.get("DEPO_OFISPC_DOSYA")      # deneme: dosyada «1» → açık
    if t:
        try:
            return open(t).read().strip() == "1"
        except OSError:
            return False
    if os.name != "nt":
        return False
    import subprocess
    try:
        c = subprocess.run(["tasklist", "/FI", "IMAGENAME eq vmwp.exe", "/NH"], capture_output=True, text=True, timeout=15,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return "vmwp.exe" in c.stdout.lower()
    except Exception:      # noqa: BLE001
        return False


def _buyuk_bosalt():
    with _BUYUK_KILIT:
        m = _BUYUK["model"]
        _BUYUK.update(model=None, hata="", durum=OFISPC_DURUM)
    if m is not None:
        import gc
        del m
        gc.collect()
        ayar.olcum("ses", "büyük model kapatıldı: OfisPC açık" + (" ya da Moonlight bağlı (DEPO_MOONLIGHT_KAPAT=1)" if os.environ.get("DEPO_MOONLIGHT_KAPAT") == "1" else ""))
        return True
    return False


async def ofispc_izle():
    dongu = asyncio.get_running_loop()
    kapandi = None
    deneme = 0      # OfisPC kapandıktan sonra bellek henüz boşalmadıysa 5 dk arayla en çok 3 kez daha denenir
    while True:
        await asyncio.sleep(OFISPC_ARALIK)
        try:
            if os.environ.get("DEPO_BUYUK") == "0" or buyuk_tek():
                continue
            acik = await asyncio.to_thread(mesgul)
            oncelik(acik)
            if acik:
                kapandi, deneme = None, 0
                if _BUYUK["model"] is not None or _BUYUK["durum"] not in (OFISPC_DURUM, "iniyor"):
                    await dongu.run_in_executor(_YURUTUCU2, _buyuk_bosalt)
            elif _BUYUK["durum"] == OFISPC_DURUM or (_BUYUK["model"] is None and "bellek az" in _BUYUK["durum"] and 0 < deneme < 4):
                if kapandi is None:
                    kapandi = time.time()
                    if deneme == 0:
                        ayar.olcum("ses", "Moonlight bağlantısı bitti; büyük model 1 dk sonra geri yüklenecek")
                elif time.time() - kapandi >= (OFISPC_BEKLE if deneme == 0 else OFISPC_BEKLE * 5):
                    kapandi, deneme = None, deneme + 1
                    _BUYUK.update(hata="", durum="bekliyor")
                    await dongu.run_in_executor(_YURUTUCU2, _buyuk_yukle)
        except Exception as h:      # noqa: BLE001
            ayar.olcum("ses", "OfisPC izleme hatası", "%s: %s" % (type(h).__name__, str(h)[:200]))


def ayarlar():
    with vt.ana():      # 1.6: ekran kartı / bellekte tutma bütün Depo için ortak (yönetici ayarı); sözlük, düzeltme, kayıt kişiye özel
        cihaz, bellekte = vt.ayar_oku("ses_cihaz", "cuda"), bool(vt.ayar_oku("ses_bellekte", True))
    return {"cihaz": cihaz, "sozluk": vt.ayar_oku("ses_sozluk", ""), "model": MODEL_AD,
            "bellekte": bellekte, "kaydet": bool(vt.ayar_oku("ses_kaydet", True)),
            "duzelt": vt.ayar_oku("ses_duzelt", DUZELT_VARSAYILAN)}


def _tr_kucuk(t):
    return (t or "").replace("I", "ı").replace("İ", "i").lower()


def _sade(t):
    import re as _re
    return _re.sub(r"[^\w\s]", "", _tr_kucuk(t)).strip()


_UYDURMA_SADE = tuple(sorted({_sade(x) for x in UYDURMA}, key=len, reverse=True))


def uydurma_mi(t):
    """Parçanın TAMAMI bilinen uydurma cümle mi? (gerçek konuşmanın içinde geçen aynı sözler atılmaz; yalnız tek başına duran parça)"""
    s_ = " ".join(_sade(t).split())
    return bool(s_) and s_ in _UYDURMA_SADE


def duzelt(metin, kurallar=None):
    """«yanlış = doğru» kuralları; büyük / küçük harf fark etmez, yalnız tam sözcükler."""
    import re as _re
    if not metin:
        return metin
    for satir in str(kurallar if kurallar is not None else ayarlar()["duzelt"]).splitlines():
        if "=" not in satir:
            continue
        a, b = satir.split("=", 1)
        a, b = a.strip(), b.strip()
        if not a or not b or len(a) > 60:
            continue
        metin = _re.sub(r"(?<!\w)" + _re.escape(a) + r"(?!\w)", b, metin, flags=_re.IGNORECASE)
    return metin


def durum():
    d = dict(_DURUM)
    d.pop("model", None)
    d["yuklu"] = _DURUM["model"] is not None
    d["model_ad"] = MODEL_AD
    d["model_var"] = os.path.isdir(model_klasoru())
    d["buyuk"] = {"ad": BUYUK_AD, "durum": _BUYUK["durum"], "hata": _BUYUK["hata"]}
    return d


def _yukle():
    """1.8.2: large-v3 ekran kartına sığmaz / yüklenemezse sesle yazma durmaz, turbo ile sürer."""
    global MODEL_AD
    try:
        return _yukle1()
    except Exception:      # noqa: BLE001
        if MODEL_AD == TURBO_AD or os.environ.get("DEPO_MODEL"):
            raise
        MODEL_AD = TURBO_AD
        ayar.olcum("ses", "turbo modele geçildi (large-v3 yüklenemedi)")
        import gc
        gc.collect()
        return _yukle1()


def _yukle1():
    with _KILIT:
        if _DURUM["model"] is not None:
            _DURUM["son"] = time.time()
            return _DURUM["model"]
        from faster_whisper import WhisperModel
        a = ayarlar()
        _DURUM["yukleniyor"] = True
        b = time.time()
        try:
            if a["cihaz"] == "cuda":
                # GTX 1060 (Pascal, 6.1): yarım duyarlıklı (float16) hız yok; int8 + float32 en hızlısı
                m = WhisperModel(model_klasoru(), device="cuda", compute_type="int8_float32", cpu_threads=2, num_workers=1)
            else:
                m = WhisperModel(model_klasoru(), device="cpu", compute_type="int8", cpu_threads=2, num_workers=1)
            _DURUM.update(model=m, cihaz=a["cihaz"], hata="", son=time.time(), yukleme_sn=round(time.time() - b, 1))
            ayar.olcum("ses", "model yüklendi", "%.1f sn" % (time.time() - b), a["cihaz"])
            # 1.3: ekran kartı ilk çeviride kendini hazırlar (onlarca saniye sürebiliyordu): yükler yüklemez 1 sn sessizlik çevrilir,
            # ilk gerçek konuşma beklemez
            b2 = time.time()
            try:
                list(m.transcribe(np.zeros(ORNEK, dtype=np.float32), language="tr", beam_size=1, vad_filter=False)[0])
                ayar.olcum("ses", "ekran kartı ısındı", "%.1f sn" % (time.time() - b2))
            except Exception as h:      # noqa: BLE001
                ayar.olcum("ses", "ısınma hatası", "%s: %s" % (type(h).__name__, str(h)[:200]))
            _DURUM["isindi_sn"] = round(time.time() - b2, 1)
            return m
        except Exception as h:      # noqa: BLE001
            _DURUM.update(model=None, hata="%s: %s" % (type(h).__name__, str(h)[:300]))
            ayar.olcum("ses", "model yüklenemedi", MODEL_AD, _DURUM["hata"])
            raise
        finally:
            _DURUM["yukleniyor"] = False


def bosta_bosalt():
    if ayarlar()["bellekte"]:
        return
    with _KILIT:
        if _DURUM["model"] is not None and time.time() - _DURUM["son"] > BOSTA_CIK:
            _DURUM["model"] = None
            import gc
            gc.collect()


def _ipucu(onceki=""):
    s = ayarlar()["sozluk"].strip()
    p = "Türkçe konuşma." + (" " + s if s else "")
    if onceki:      # 13.12: canlı yazıda az önce kesinleşen cümleler; 1.8.4: notun başlığı ve son paragrafları da (bağlam → doğru anlama)
        p += " " + onceki[-300:]
    return p


# 1.4.1 (işletme sahibi 15.12 17:32: «söylediklerimi farklı dillerle yazıyor»): Türkçede olmayan harfler (İzlandaca þ ð, Lehçe ł …)
# görülürse o parça bağlamsız ve sıcaklıkla yeniden çözülür; yine yabancıysa canlı yazıda gösterilmez, kesinleşenlere girmez.
_YABANCI = set("þðæøåßñõãàèìòùáéíóúäëœÿąęłńśźżčřšžđ")


def yabanci_mi(t):
    return any(c in _YABANCI for c in (t or "").lower())


_TR_HARF_ESLE = str.maketrans({"á": "a", "à": "a", "â": "â", "ã": "a", "ä": "a", "å": "a", "é": "e", "è": "e", "ê": "e", "ë": "e", "í": "i", "ì": "i",
                                "ó": "o", "ò": "o", "õ": "o", "ú": "u", "ù": "u", "ñ": "n", "ý": "ı", "ÿ": "y", "ð": "ğ", "þ": "ş", "ß": "ss",
                                "Á": "A", "À": "A", "É": "E", "È": "E", "Í": "İ", "Ó": "O", "Ò": "O", "Ú": "U", "Ù": "U", "Ñ": "N", "Ý": "I"})


def turkce_harf(t):
    """1.8.2: Türkçede olmayan harfler en yakın Türkçe harfe çevrilir («yunótma» → «yunotma»). Eskiden aynı ses ikinci kez çözülüyordu
    (yazı ~1 sn geç geliyordu, çoğu zaman da düzelmiyordu)."""
    return (t or "").translate(_TR_HARF_ESLE)


def _cevir(ses, kesin=False, onceki=""):
    m = _yukle()
    b = time.time()
    p = _cevir1(m, ses, kesin, onceki)
    if any(yabanci_mi(t) for _, _, t in p):
        ayar.olcum("ses", "başka dil harfi", "Türkçe harfe çevrildi", "son hâl" if kesin else "canlı")
        p = [(x, y, turkce_harf(t)) for x, y, t in p]
    _DURUM["son"] = time.time()
    _DURUM["son_olcum"] = {"ses_sn": round(len(ses) / ORNEK, 1), "is_sn": round(time.time() - b, 2), "kesin": kesin}
    if time.time() - b > 3 or kesin:
        ayar.olcum("ses", "çeviri", "%.1f sn ses → %.2f sn" % (len(ses) / ORNEK, time.time() - b), ("son hâl" if kesin else "canlı") + " · " + MODEL_AD)
    return p


def _cevir1(m, ses, kesin, onceki, tekrar=False):
    # 13.12 (işletme sahibi: «hızlı konuşunca kafası karışıyor»): canlı yazıda da sessizlik süzgeci ve 3'lü ışın araması; tampon 12 sn.
    parcalar, bilgi = m.transcribe(ses, language="tr", task="transcribe", beam_size=5 if (kesin or tekrar) else 1, best_of=1,      # 1.8.2: canlı yazı açgözlü (hızlı), son hâl 5'li ışın
                                   vad_filter=True, vad_parameters={"min_silence_duration_ms": 400}, condition_on_previous_text=kesin and not tekrar,
                                   initial_prompt=_ipucu(onceki), without_timestamps=False,
                                   temperature=(0.2, 0.4, 0.6) if tekrar else ((0.0, 0.2, 0.4) if kesin else 0.0), compression_ratio_threshold=2.2, no_speech_threshold=0.6)
    kur_ = ayarlar()["duzelt"]
    return [(s.start, s.end, duzelt(s.text.strip(), kur_)) for s in parcalar if not uydurma_mi(s.text)]      # 1.1: uydurma kapanış cümleleri atılır


async def cevir(ses, kesin=False, onceki=""):
    return await asyncio.get_running_loop().run_in_executor(_YURUTUCU, contextvars.copy_context().run, _cevir, ses, kesin, onceki)      # 1.6


def yuklu():
    return _DURUM["model"] is not None


async def sessiz_isit():
    try:
        await isit()
    except Exception:      # noqa: BLE001 — durum ekranında yazar
        pass


def _cevir_yabanci(ses, ipucu):
    """Fırın programının sesi: kişinin sözlüğü ve düzeltmeleri karışmaz; süre dışında hiçbir şey kaydedilmez."""
    m = _yukle()
    uzun = len(ses) / ORNEK > 12
    parcalar, _ = m.transcribe(ses, language="tr", task="transcribe", beam_size=1 if uzun else 5, best_of=1, vad_filter=True,
                               vad_parameters={"min_silence_duration_ms": 400}, condition_on_previous_text=False,
                               initial_prompt="Türkçe konuşma." + (" " + ipucu if ipucu else ""), without_timestamps=False,
                               temperature=(0.0, 0.2, 0.4), compression_ratio_threshold=2.2, no_speech_threshold=0.6)
    metin = " ".join(t for t in (turkce_harf(p.text.strip()) for p in parcalar if not uydurma_mi(p.text)) if t).strip()
    _DURUM["son"] = time.time()
    return metin


async def cevir_oncelikli(ses, ipucu, bekleme_sn):
    """Sıranın başına geçer. [bekleme_sn] içinde sırası gelmezse vazgeçilir (asyncio.TimeoutError); başladıysa sonuna kadar beklenir."""
    f = _YURUTUCU.oncelikli(_cevir_yabanci, ses, ipucu)
    son = time.monotonic() + bekleme_sn
    w = asyncio.wrap_future(f)
    while not w.done():
        kalan = son - time.monotonic()
        if kalan <= 0 and f.cancel():      # başlamış iş iptal edilemez → sonucu beklenir
            raise asyncio.TimeoutError
        await asyncio.wait({w}, timeout=max(0.05, kalan) if kalan > 0 else 0.2)
        if f.running():
            break
    return await w


async def isit():
    """Kayıt düğmesine basılınca model önceden yüklensin (ilk sözcük beklemesin)."""
    return await asyncio.get_running_loop().run_in_executor(_YURUTUCU, _yukle)


async def ssd_kopya():
    await asyncio.sleep(180)      # açılış ve ilk yükleme bittikten sonra, düşük öncelikte
    try:
        await asyncio.to_thread(modeli_ssdye_al)
    except Exception as h:      # noqa: BLE001
        ayar.olcum("ses", "model kopyası yapılamadı", "%s: %s" % (type(h).__name__, str(h)[:200]))
    # 1.5: büyük model (son hâl iyileştirmesi) — indir (bir kez) ve belleğe al; canlı yazıyı beklemez, ayrı iş parçacığında
    if os.environ.get("DEPO_BUYUK") == "0" or buyuk_tek():
        if buyuk_tek():
            _BUYUK.update(durum="ana model zaten large-v3")
        return
    try:
        if await asyncio.to_thread(buyuk_indir):
            await asyncio.get_running_loop().run_in_executor(_YURUTUCU2, _buyuk_yukle)
    except Exception as h:      # noqa: BLE001
        _BUYUK.update(durum="kapalı", hata="%s: %s" % (type(h).__name__, str(h)[:200]))
        ayar.olcum("ses", "büyük model hazırlanamadı (iyileştirme kapalı)", _BUYUK["hata"])


async def acilista_isit(bekle=20):
    """1.1 (Pusula §4: «mobilde dikte geç başlıyor»): program açılınca model 20 sn sonra belleğe alınır ve (ayar açıksa) hiç çıkarılmaz.
    Böylece telefonda 🎤'ye basınca model diskten okunmaz (model 10 TB diskte; ilk okuma uzun sürüyordu)."""
    await asyncio.sleep(bekle)
    try:
        if ayarlar()["bellekte"] and os.path.isdir(model_klasoru()):
            await isit()
        elif not os.path.isdir(model_klasoru()):
            ayar.olcum("ses", "model klasörü yok", model_klasoru())
    except Exception:      # noqa: BLE001 — durum ekranında yazar
        pass


def ses_kaydet(ornekler_int16):
    t = time.localtime()
    from . import dosya as D      # 1.6: üyenin kaydı kendi özel alanına
    kl = os.path.join(D.tam(ayar.KLASOR_SES), time.strftime("%Y", t), time.strftime("%m", t))
    os.makedirs(kl, exist_ok=True)
    ad = time.strftime("%Y-%m-%d_%H%M%S_", t) + uuid.uuid4().hex[:6] + ".wav"
    p = os.path.join(kl, ad)
    with wave.open(p + ".yeni", "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(ORNEK)
        w.writeframes(ornekler_int16.tobytes())
    os.replace(p + ".yeni", p)
    return "/".join([ayar.KLASOR_SES, time.strftime("%Y", t), time.strftime("%m", t), ad])


def _webm_coz(ham):
    """1.8.4: telefondan sıkıştırılmış (Opus / WebM) gelen ses → 16 kHz 16 bit. Akış henüz sürüyorsa sondaki yarım parça atlanır."""
    import io
    import av
    cikti = []
    try:
        with av.open(io.BytesIO(bytes(ham)), mode="r") as c:
            rs = av.AudioResampler(format="s16", layout="mono", rate=ORNEK)
            try:
                for fr in c.decode(audio=0):
                    for f2 in rs.resample(fr):
                        cikti.append(f2.to_ndarray().reshape(-1))
            except Exception:      # noqa: BLE001 — sondaki yarım parça
                pass
            try:
                for f2 in rs.resample(None):
                    cikti.append(f2.to_ndarray().reshape(-1))
            except Exception:      # noqa: BLE001
                pass
    except Exception:      # noqa: BLE001 — henüz başlık bile gelmediyse
        pass
    return np.concatenate(cikti).astype(np.int16) if cikti else np.zeros(0, dtype=np.int16)


class Oturum:
    """Bir dikte (bir kayıt). Tamponda yalnız kesinleşmemiş kısım tutulur; bütün kayıt ayrıca saklanır.
    1.8.4 (işletme sahibi 18.12 07:51: «mobil veride çok bekliyorum»): telefon sesi sıkıştırılmış (Opus, ~32 kbit/sn) gönderebilir —
    ham 16 bit sesin (256 kbit/sn) yaklaşık sekizde biri; zayıf mobil veride yazı çok daha çabuk gelir. Eski yol (ham ses) de çalışır."""

    def __init__(self, bicim="pcm"):
        self.bicim = "webm" if bicim == "webm" else "pcm"
        self.ham = bytearray()
        self.ham_yeni = False
        self.cozulen = 0
        self.baglam = ""         # 1.8.4: notun başlığı ve son paragrafları (doğru anlaması için bağlam)
        self.butun = []          # int16 parçaları (bütün kayıt)
        self.tampon = np.zeros(0, dtype=np.float32)
        self.kesin = []          # kesinleşen cümleler
        self.gecici = ""
        self.yeni = 0
        self.son_cevir = 0.0
        self.son_ses = None

    def ekle(self, bayt):
        if self.bicim == "webm":
            self.ham.extend(bayt)
            self.ham_yeni = True
            return
        x = np.frombuffer(bayt, dtype=np.int16)
        if not len(x):
            return
        self.butun.append(x.copy())
        self.tampon = np.concatenate([self.tampon, x.astype(np.float32) / 32768.0])
        self.yeni += len(x)

    def sure(self):
        return sum(len(x) for x in self.butun) / ORNEK

    async def _coz(self):
        """webm: gelen sıkıştırılmış akış baştan çözülür, yeni çıkan kısım tampona eklenir."""
        if self.bicim != "webm" or not self.ham_yeni:
            return
        self.ham_yeni = False
        x = await asyncio.to_thread(_webm_coz, self.ham)
        if len(x) <= self.cozulen:
            return
        yeni = x[self.cozulen:]
        self.butun = [x]
        self.tampon = np.concatenate([self.tampon, yeni.astype(np.float32) / 32768.0])
        self.yeni += len(yeni)
        self.cozulen = len(x)

    def _onceki(self):
        k = " ".join(k for k in self.kesin if not yabanci_mi(k))
        return ((self.baglam + " ") if self.baglam else "") + k

    async def canli(self):
        await self._coz()
        if self.yeni < ORNEK * 0.3 or time.time() - self.son_cevir < CANLI_ARALIK:
            return None
        self.yeni = 0
        self.son_cevir = time.time()
        p = await cevir(self.tampon, onceki=self._onceki())
        if len(self.tampon) / ORNEK > KESIN_ESIK and len(p) > 1:
            kes = p[-1][0]
            self.kesin.extend(t for _, _, t in p[:-1] if t)
            self.tampon = self.tampon[int(kes * ORNEK):]
            self.gecici = p[-1][2]
        else:
            yeni_ = " ".join(t for _, _, t in p if t)
            if yeni_ or not self.gecici:      # 1.4.1: süzülen (başka dile kayan) parça yüzünden yazı bir anlık boşalıp zıplamasın
                self.gecici = yeni_
        return {"kesin": " ".join(self.kesin), "gecici": self.gecici}

    async def bitir(self, kaydet=True):
        self.ham_yeni = True
        await self._coz()
        if not self.butun:
            return {"metin": "", "ses": None, "sure": 0}
        hepsi = np.concatenate(self.butun)
        self.son_ses = hepsi.astype(np.float32) / 32768.0
        p = await cevir(self.son_ses, kesin=True, onceki=self.baglam)      # 1.8.4: son hâlde de notun bağlamı
        metin = " ".join(t for _, _, t in p if t).strip()
        yol_ = await asyncio.to_thread(ses_kaydet, hepsi) if (kaydet and ayarlar()["kaydet"]) else None      # 1.1: «sesli kaydı sakla» kapatılabilir
        return {"metin": metin, "ses": yol_, "sure": round(len(hepsi) / ORNEK, 1)}


async def bosaltici():
    while True:
        await asyncio.sleep(60)
        try:
            await asyncio.get_running_loop().run_in_executor(_YURUTUCU, bosta_bosalt)
        except Exception:      # noqa: BLE001
            pass
