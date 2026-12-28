"""Gerçek sesle görüşme: karşıdakinin sözlerini de Piper söyler, telefon hattı 8 kHz + hışırtı; yazıya çevirme gerçek (Whisper). Beyin sahte.
Kullanım: python gercek_ses.py [small]"""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bilgin-ekip/program")); sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from bilgin_ekip import gorusme as g
ad = sys.argv[1] if len(sys.argv) > 1 else "small"
from faster_whisper import WhisperModel
w = WhisperModel(ad, device="cpu", compute_type="int8", cpu_threads=2)
try: from piper_tts import PiperVoice
except ImportError: from piper import PiperVoice
from bilgin_ekip import medya, okunus
v = PiperVoice.load(sys.argv[2] if len(sys.argv) > 2 else str(medya._piper_model()))
def agiz(m):
    x = np.concatenate([np.frombuffer(c.audio_int16_bytes, np.int16) for c in v.synthesize(okunus.cevir(m))]); return x, v.config.sample_rate
def kulak(s, hz):
    x = g.yeniden_ornekle(s, hz, 16000).astype(np.float32) / 32768
    p, _ = w.transcribe(x, language="tr", beam_size=1, vad_filter=False, condition_on_previous_text=False, without_timestamps=True)
    return " ".join(q.text.strip() for q in p)
kulak(np.zeros(8000, np.int16), 8000)
for hz in (8000, 16000):
    r = np.random.default_rng(0)
    for soz in ("Efendim, buyurun.", "Yarın için elli ekmek yerine yetmiş ekmek alalım.", "Siz robot musunuz?", "Saat yedi buçukta getirebilir misiniz?", "Tamam, iyi günler."):
        x, h = agiz(soz); x = g.yeniden_ornekle(x, h, hz).astype(np.float32) * .5
        x = np.concatenate([np.zeros(hz // 2), x, np.zeros(hz)]) + r.normal(0, 60, hz // 2 + len(x) + hz)
        k = g.Kulak(hz); p = k.besle(np.clip(x, -32000, 32000).astype(np.int16)); t = time.time()
        y = kulak(np.concatenate(p), hz) if p else "-"
        print(hz, len(p), "%.1f sn ses, %.2f sn çevirme" % (len(x) / hz, time.time() - t), "|", soz, "→", y)
