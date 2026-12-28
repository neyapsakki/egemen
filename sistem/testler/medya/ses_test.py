import os, sys, tempfile, json, time, difflib
from pathlib import Path
KOK = Path(tempfile.mkdtemp(prefix="medya_")); os.environ["BILGIN_EKIP_KOK"] = str(KOK)
(KOK / "ayar.json").write_text(json.dumps({"medya": {"whisper": "small"}}))
sys.path.insert(0, "/home/claude/ekip/program")
from bilgin_ekip import medya, araclar as A, ayar
ayar.klasorleri_hazirla()
b = A.Baglam("m1", KOK / "isler" / "m1", olay=lambda m, t="adim": print("  " + m) or False)
metin = "Merhaba Furkan. Yarın sabah dokuzda un siparişi gelecek. Ekşi mayayı akşam besle ve fırını altıda yak."
t = time.time(); r = medya.seslendir(b, metin, "deneme ses", 1.0); print(r, "%.1f sn" % (time.time() - t))
mp3 = b.calisma / "deneme-ses.mp3"
print("mp3 var:", mp3.exists(), mp3.stat().st_size if mp3.exists() else 0, "süre:", medya.sure_sn(mp3))
t = time.time(); y = medya.yaziya_cevir(mp3, b); geri = " ".join(x[2] for x in y); print("geri yazı:", geri, "%.1f sn" % (time.time() - t))
oran = difflib.SequenceMatcher(None, metin.lower(), geri.lower()).ratio(); print("benzerlik: %.2f" % oran)
print("SONUÇ:", "HATASIZ" if mp3.exists() and oran > 0.8 else "HATA")
