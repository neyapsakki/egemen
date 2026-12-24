"""Uçtan uca: iş metni → numara yakalama → arama → GERÇEK ses (karşıdaki kalınlaştırılmış Piper sesi, 8 kHz hat + hışırtı) → Whisper → (sahte beyin) → Piper → özet.
Egemen'in telefona verdiği ses de kaydedilir ve yazıya çevrilip anlaşılır mı bakılır."""
import sys, time, threading, queue, json
from pathlib import Path
K = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(K / "bilgin-ekip/program"))
import numpy as np
from bilgin_ekip import gorusme as g, okunus
H = [0]
def bak(ad, k): print(("OK   " if k else "HATA ") + ad, flush=True); H[0] += not k
from piper_tts import PiperVoice, SynthesisConfig
from faster_whisper import WhisperModel
SES = Path("/home/claude/film")
ben = o_ = PiperVoice.load(str(SES / "tr_TR-dfki-medium.onnx"))
w = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=2)
def cev(s, hz):
    p, _ = w.transcribe(g.yeniden_ornekle(s, hz, 16000).astype(np.float32) / 32768, language="tr", beam_size=1, condition_on_previous_text=False, without_timestamps=True)
    return " ".join(q.text.strip() for q in p)
def agiz(m): return np.concatenate([np.frombuffer(c.audio_int16_bytes, np.int16) for c in ben.synthesize(okunus.cevir(m), syn_config=SynthesisConfig(length_scale=1.12))]), ben.config.sample_rate
def kisi(m, hz=8000): return (g.yeniden_ornekle(np.concatenate([np.frombuffer(c.audio_int16_bytes, np.int16) for c in o_.synthesize(m)]), int(o_.config.sample_rate * .88), hz) * .5).astype(np.int16)

class Kart:
    def __init__(s, sozler):
        s.sozler, s.cik, s.c, s.g, s.son, s.giden, s.komut = [kisi(x) for x in sozler], queue.Queue(), g.Cozucu(), False, 0, [], []
        s.cik.put(g.cerceve("D", b"bagli 1"))
    def read(s, n):
        try: return s.cik.get(timeout=.05)
        except queue.Empty: return b""
    def close(s): s.g = False
    def write(s, b):
        for t, v in s.c.besle(b):
            if t == "S": s.giden.append(v); s.son = time.time()
            if t == "K":
                s.komut.append(v.decode())
                if v[:4] == b"ara ": threading.Thread(target=s.hat, daemon=True).start()
                if v == b"kapat": s.g = False; s.cik.put(g.cerceve("D", b"gorusme 0"))
    def hat(s):
        s.g = True
        for m in (b"kurulum 2", b"gorusme 1", b"hat 8000"): s.cik.put(g.cerceve("D", m))
        r, t0, i, x = np.random.default_rng(3), time.time(), 0, None
        while s.g:
            k = r.normal(0, 50, 60)
            if x is None and s.sozler and s.son and time.time() - s.son > .6: x = s.sozler.pop(0)
            if x is not None:
                k[:len(x[:60])] += x[:60]; x = x[60:]
                if not len(x): x = None; s.son = time.time() + 60
            s.cik.put(g.cerceve("S", np.clip(k, -32000, 32000).astype(np.int16).tobytes())); i += 1
            b = t0 + i * .0075 - time.time()
            if b > 0: time.sleep(b)

for m, bek in (("0532 111 22 33 numarasını ara, yarın gelemeyeceğimi söyle", "05321112233"), ("Berberi ara 0376 213 12 12 cumartesi için randevu al", "03762131212"),
               ("+90 532 111 22 33'ü arayıp siparişi sor", "+905321112233"), ("05321112233 ile konuş, yarınki teslimatı teyit et", "05321112233"),
               ("0532 111 22 33 numarasını rehbere kaydet", ""), ("Ali'yi ara", ""), ("112'yi ara yangın var de", ""), ("0532 111 22 33 ve 0533 111 22 33 numaralarını ara, sor", ""),
               ("Fatura no 5321112233 olan kaydı ara", ""), ("Şu belgede 05321112233 geçiyor mu, ara", "")):
    bak("yakalama: %s → %s" % (m, g.is_mi(m) or "-"), g.is_mi(m) == bek)

class M:
    n = 0
    def sohbet(s, m, **k):
        i = m[-1]["content"]
        if "{\"konu\"" in i: y = '{"konu": "Yarın sabahki ekmek siparişinizi teyit etmek istiyordum.", "kime": "Ahmet Bey"}'
        elif "Yalnız konuşmada" in i: s.ozet = i; y = '{"sonuc": "Siparişi yetmiş ekmeğe çıkardı.", "kesinlesen": ["Yarın 70 ekmek"], "sizden_beklenen": []}'
        else: s.n += 1; y = ["Elli ekmek olarak yazmışım, doğru mu?", "Yetmiş ekmek olarak not aldım. Teşekkür ederim, iyi günler. [BİTTİ]"][min(s.n - 1, 1)]
        return type("C", (), {"icerik": y})()
class B:
    iptal = False
    def olay(s, m, t="adim"): print("     ·", m)
k = Kart(["Efendim, buyurun.", "Yok, yetmiş ekmek olsun lütfen."]); m = M()
r = g.is_calistir({"metin": "0532 111 22 33 numarasını ara, yarınki 50 ekmeği teyit et"}, B(), m, kart=g.Kopru(k), ses=(cev, agiz), kim="Furkan Bilgin")
print(r["sonuc"])
bak("iş bitti, sayı doğru duyuldu", r["durum"] == "bitti" and "70" in m.ozet.replace("yetmiş", "70") and k.komut[0] == "ara 05321112233" and k.komut[-1] == "kapat")
y = cev(np.frombuffer(b"".join(k.giden), np.int16), 8000); print("     karşıdaki şunu duydu:", y)
bak("karşıdaki yapay zekâ olduğunu ve adını anlaşılır duydu", "yapay zek" in y.lower() and "bilgin" in y.lower())
r = g.is_calistir({"metin": "0532 111 22 33 numarasını ara, sor"}, B(), m, kart=None) if g.__dict__.update(kart_ac=lambda *a, **k: None) is None else 0
bak("kart yoksa kimse aranmaz, ne gerektiği söylenir", r["durum"] == "basarisiz" and "köprü kartı" in r["sonuc"])
print("HATA %d" % H[0] if H[0] else "HATASIZ"); sys.exit(bool(H[0]))
