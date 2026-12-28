"""Ekip 2.9.43 — «sil, baştan yap»: denemenin izi kalkar, başkası ve öğretilen kalır, hiçbir şey yok olmaz."""
import os, sys, tempfile, json
K = tempfile.mkdtemp(); R = os.path.join(K, "BilginEkip"); os.environ["BILGIN_EKIP_KOK"] = R; O = os.path.join(K, "EgemenAI-kaynak", "ham-soz"); os.makedirs(O)
for p in ("isler/275/linux", "isler/275.kilit", "isler/264", "beceriler/basari-linux", "beceriler/basari-excel"): os.makedirs(os.path.join(R, p))
open(os.path.join(R, "isler/275/linux/a.html"), "w").write("x")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program"))
from bilgin_ekip import kenara as S, hafiza as H, dersler as D, iyilestir as I, yontem as Y
h = 0
def d(ad, k, e=""):
    global h; h += not k; print("✔" if k else "✘", ad, "" if k else repr(e)[:400])
H.kaydet({"id": 275, "metin": "Linux masaüstü kur"}, "otomatik", "danisma", "v86 yaptım"); H.kaydet({"id": 264, "metin": "un takibi Excel"}, "otomatik", "teslim", "Excel yaptım")
n1 = D.ekle("Tarayıcıda açılan sayfada harici veriyi sayfanın içine gömerek ver, çünkü yerel dosya okunmaz", is_id="275"); n2 = D.ekle("Excel formüllerinde bölme yaparken sıfırı denetle, çünkü hücre hata gösterir", is_id="264")
Y.ekle({"ad": "Gerçeğini uzaktan göster", "belirti": "Küçük cihazın gücü yetmiyor", "ilke": "Gerçeğini güçlü makinede çalıştır, cihaza yalnız görüntüsünü taşı.", "nerede": "telefonda ağır işler", "degil": "internetsiz çalışması istenenler", "kanit": "Dokununca gerçek program değişir"}, "Linux masaüstü kur")
json.dump([{"ad": "linux-1", "isler": [275, 999], "beceriler": ["basari-linux", "xlsx"]}], open(os.path.join(O, "kenara.json"), "w"))
d("işlendi, bir kez", S.adim() and not S.adim()); r = I._json(I.kl("KENARA.json"), {})["linux-1"]; C = os.path.join(R, "cop", "kenar-linux-1")
d("iş klasörü taşındı, içi duruyor", not os.path.exists(R + "/isler/275") and not os.path.exists(R + "/isler/275.kilit") and os.path.exists(C + "/275/linux/a.html"), r); d("başka iş duruyor", os.path.isdir(R + "/isler/264"))
d("hafızadan çıktı, kopyası var", H.bul("Linux masaüstü") == [] and len(H.bul("Excel")) == 1 and "v86" in open(C + "/hafiza.json", encoding="utf-8").read()); d("yalnız o işin dersi kalktı", [x["id"] for x in D.liste()] == [n2], D.liste())
d("yanlış beceri kalktı, ötekine dokunulmadı", not os.path.exists(R + "/beceriler/basari-linux") and os.path.exists(R + "/beceriler/basari-excel")); d("öğretilen yöntem KALDI", len(Y.liste()) == 1)
print("SONUÇ", "HATASIZ" if not h else "HATA %d" % h); os._exit(bool(h))
