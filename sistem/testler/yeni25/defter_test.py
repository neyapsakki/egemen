"""Ekip 2.9.68: HAFIZA laboratuvar defteri — kayıt kaybolmaz, gizli bilgi yazılmaz, Egemen okuyamaz."""
import json, os, sys, tempfile
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(B, "../../bilgin-ekip/program")); K = tempfile.mkdtemp(); os.environ.setdefault("BILGIN_KOK", K)
from pathlib import Path
from bilgin_ekip import defter as D, guvenlik as G
h = []
def d(ad, k, x=""): print("✔" if k else "✘", ad, "" if k else x); h.append(1) if not k else None
kok, kay = Path(K, "BilginEkip"), Path(K, "EgemenAI-kaynak"); (kok / "isler/7").mkdir(parents=True); (kok / "iyilestirme").mkdir(); (kay / "ham-soz").mkdir(parents=True)
(kok / "isler/7/kayit.json").write_text(json.dumps({"durum": "teslim", "cevap": "Yaptım. Adres 192.168.1.20:3001, şifre: 123456", "sure_sn": 120, "is": {"metin": "Bana film yap", "olusturma": "2026-12-25 10:00:00", "kim": "Telefon"}, "kapi": {"eksikler": ["ses yok"]}, "motor": {"denemeler": [1, 2]}}), "utf-8")
(kok / "iyilestirme/ANLAMA-SINAVI.json").write_text(json.dumps({"l": [{"tur": "B1", "ad": "X1", "dogru": False, "cevap": "yanlış anladı"}]}), "utf-8")
(kay / "ham-soz/anlama-b1.json").write_text(json.dumps({"tur": "B1", "l": [{"ad": "X1", "sozler": ["unutma bunu"]}]}), "utf-8")
y, o = D.derle(kok, kay); s = y.read_text("utf-8")
d("iş ve deneme yazıldı", "Bana film yap" in s and "unutma bunu" in s and "YANLIŞ" in s and "2.0 dakika · 2 deneme" in s and "ses yok" in s, s)
d("gizli bilgi maskelendi", "192.168" not in s and "123456" not in s and "[ağ adresi]" in s and "[gizli]" in s)
(kok / "isler/7/kayit.json").unlink(); (kok / "iyilestirme/ANLAMA-SINAVI.json").unlink(); D.derle(kok, kay); s = y.read_text("utf-8")
d("asıl kayıt silinse de defterde durur", "Bana film yap" in s and "unutma bunu" in s)
(kay / "HAFIZA/parca/4-islem.md").write_text("## 4. Claude\n- 21:00 deneme", "utf-8"); (kay / "HAFIZA/parca/elle.json").write_text(json.dumps({"A|B1|X1": "yanlış, haklı"}), "utf-8"); a = D.izi(kok, kay); D.derle(kok, kay)
d("Claude'un kaydı ve kararı girer", "21:00 deneme" in y.read_text("utf-8") and "yanlış, haklı" in y.read_text("utf-8"))
yok = lambda ad, **k: bool(G.arac_yasagi(ad, k, K))
d("Egemen okuyamaz", yok("read", filePath=r"E:\EgemenAI-kaynak\HAFIZA\HAFIZA.md") and yok("bash", command=r"Get-Content E:\EgemenAI-kaynak\hafiza\parca\4-islem.md") and yok("bash", command="cd E:\\EgemenAI-kaynak; type HAFIZA\\HAFIZA.md") and yok("grep", pattern="linux", path="E:/EgemenAI-kaynak/HAFIZA"))
d("olağan işler engellenmez", not yok("read", filePath=r"E:\EgemenAI-kaynak\src\App.tsx") and not yok("bash", command="python hafiza_oyunu.py") and not yok("write", filePath=r"C:\is\hafiza-karti.html", content="Hafıza oyunu: kartları eşleştir. HAFIZA OYUNU"), G.arac_yasagi("write", {"filePath": r"C:\is\hafiza-karti.html", "content": "HAFIZA OYUNU"}, K))
print("SONUÇ", "HATA %d" % len(h) if h else "HATASIZ"); sys.exit(bool(h))
