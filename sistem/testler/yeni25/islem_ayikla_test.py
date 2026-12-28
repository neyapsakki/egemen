"""2.6.10: sohbete komut dökümü gitmez, sonuç ve süre kalır."""
import os, sys, tempfile; os.environ["DEPO_KOK"] = tempfile.mkdtemp(); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
from depo.jarvis import islem_ayikla as f
h = 0
def d(ad, k, e=""):
    global h; h += not k; print("✔" if k else "✘", ad, "" if k else repr(e))
A = "Dosyanız hazır.\n\nÜç sayfa var."; K = "\n\n**Kayıtlı işlemler (2):**\n- komut: python -c \"x\"\n- yazıldı: E:\\a.py"; S = "\n\n— ⏱ 3 dk 32 sn · kademe 1 · 1 ajan çalıştırması · kanıt: kesin"
d("döküm gider, süre kalır", f(A + K + S) == A + "\n\n(4 dakika sürdü)", f(A + K + S)); d("yalnız süre", f(A + S.replace("3 dk 32", "0 dk 12")) == A + "\n\n(1 dakikadan kısa sürdü)", f(A + S.replace("3 dk 32", "0 dk 12")))
d("yalnız döküm", f(A + K) == A); d("olağan cevap aynen", f(A) == A and f("") == "" and f(None) is None); d("uyarı kalır", "🔎 Lütfen bakın" in f(A + "\n\n🔎 Lütfen bakın: x." + K + S)); d("boş gövde kaybolmaz", f(K + S) == K + S)
print("SONUÇ", "HATASIZ" if not h else "HATA %d" % h); sys.exit(bool(h))
