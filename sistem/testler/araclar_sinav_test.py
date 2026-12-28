import os, sys, tempfile, shutil, json
from pathlib import Path
KOK = Path(tempfile.mkdtemp(prefix="ars_")); os.environ["BILGIN_EKIP_KOK"] = str(KOK)
(KOK / "ayar.json").write_text(json.dumps({"izinli_klasorler": [str(KOK / "isler")]}))
sys.path.insert(0, "/home/claude/ekip/program")
from bilgin_ekip import araclar as A, sinav as S, ayar
hata = []
def ok(k, ad):
    print(("✔ " if k else "✘ ") + ad); (not k) and hata.append(ad)
ayar.klasorleri_hazirla()
b = A.Baglam("a1", KOK / "isler" / "a1", onay_islevi=lambda s, a="": None)
T = {t["ad"]: t for t in A.tanimlar(list(A.ARACLAR))}
c = lambda ad, **k: A.cagir(b, T[ad], k)
ok("Yazıldı" in c("dosya_yaz", yol="alt/x.txt", icerik="merhaba dünya\nikinci"), "dosya_yaz (alt klasör açar)")
ok("2│ ikinci" in c("dosya_oku", yol="alt/x.txt").replace("    ", ""), "dosya_oku satır numaralı")
ok("tek kez" not in c("dosya_duzenle", yol="alt/x.txt", eski="ikinci", yeni="üçüncü") and "üçüncü" in (b.calisma / "alt/x.txt").read_text(), "dosya_duzenle")
ok("x.txt:1" in c("dosya_ara", kok=".", icerik="merhaba"), "dosya_ara içerikte")
ok("Taşındı" in c("dosya_tasi", kaynak="alt/x.txt", hedef="y.txt") and (b.calisma / "y.txt").exists(), "dosya_tasi iş klasöründe onaysız")
r = c("dosya_sil", yol="y.txt"); ok("Çöpe taşındı" in r and list(ayar.COP.rglob("y.txt")), "dosya_sil = çöpe taşı")
dis = Path(tempfile.mkdtemp()); (dis / "onemli.txt").write_text("x")
ok("YAPILMADI" in c("dosya_sil", yol=str(dis / "onemli.txt")) and (dis / "onemli.txt").exists(), "izinsiz yerde silme onaysız yapılmaz")
ok("YAPILMADI" in c("dosya_yaz", yol=str(ayar.GIZLI / "x"), icerik="x"), "gizli klasöre yazılamaz")
ok("YAPILMADI" in c("dosya_yaz", yol="/workdir/a.py", icerik="x") and "yok" in c("dosya_yaz", yol="/workdir/a.py", icerik="x"), "uydurma yol: onay sormadan reddedilir")
ok("YAPILMADI" in c("komut", komut="rm -rf /tmp/xyz"), "riskli komut onaysız çalışmaz")
r = c("komut", komut="python3 -c \"print('çğış')\""); ok("Çıkış kodu 0" in r and "çğış" in r, "komut Türkçe çıktı")
r = c("komut", komut="sleep 10", sure=5); ok("ZAMAN AŞIMI" in r, "komut zaman aşımı")
# belgeler
import openpyxl, docx
S._pdf_yaz(b.calisma / "b.pdf", ["Siparis No: SP-1", "Toplam: 5"]); ok("SP-1" in c("dosya_oku", yol="b.pdf"), "PDF okuma")
d = docx.Document(); d.add_paragraph("Word paragrafı"); t = d.add_table(rows=1, cols=2); t.rows[0].cells[0].text = "a"; t.rows[0].cells[1].text = "b"; d.save(b.calisma / "c.docx")
ok("Word paragrafı" in c("dosya_oku", yol="c.docx") and "a | b" in c("dosya_oku", yol="c.docx"), "Word okuma")
w = openpyxl.Workbook(); w.active.append(["Ürün", 3]); w.save(b.calisma / "d.xlsx"); ok("Ürün | 3" in c("dosya_oku", yol="d.xlsx"), "Excel okuma")
ok("Başlık: ÖRNEK Fırın Sipariş" in c("web_oku", adres="http://127.0.0.1:8123/index.html"), "web_oku")
# sınav denetçileri: doğru çözümü kabul, yanlışı ret
def kl():
    p = Path(tempfile.mkdtemp()); return p
p = kl(); (p / "metin_araclari.py").write_text('''import re
def _k(m):
    return m.replace("I", "ı").replace("İ", "i").lower()
def kelime_say(metin):
    d = {}
    for w in re.findall(r"\\w+", _k(metin)):
        d[w] = d.get(w, 0) + 1
    return d
def en_sik(metin, n):
    return sorted(kelime_say(metin).items(), key=lambda x: (-x[1], x[0]))[:n]
'''); (p / "test_metin.py").write_text("def test_x(): pass\n")
ok(S._d_metin(p, "")[0], "sınav: doğru Türkçe çözüm geçer")
(p / "metin_araclari.py").write_text((p / "metin_araclari.py").read_text().replace('.replace("I", "ı").replace("İ", "i")', ""))
ok(not S._d_metin(p, "")[0], "sınav: Türkçe I/İ'yi bilmeyen çözüm kalır")
p = kl(); S._h_fatura(p); ok(not S._d_fatura(p, "")[0], "sınav: hatalı fatura kalır")
(p / "fatura.py").write_text('''def kdvli_toplam(kalemler, kdv=0.20):
    return round(sum(a * f for a, f in kalemler) * (1 + kdv), 2)
def indirimli(tutar, yuzde):
    return tutar - tutar * yuzde / 100
'''); ok(S._d_fatura(p, "")[0], "sınav: düzeltilmiş fatura geçer")
p = kl(); S._h_duzen(p); g = p / "Gelenler"
for f in list(g.glob("*.pdf")):
    ay = f.name.split("_")[1][:7]; (g / ay).mkdir(exist_ok=True); f.rename(g / ay / f.name)
ok(S._d_duzen(p, "")[0], "sınav: doğru klasörleme geçer")
p = kl(); S._h_excel(p); ws = openpyxl.load_workbook(p / "satis.xlsx").active
(p / "cevap.txt").write_text("%.2f" % sum(r[1] * r[2] for r in ws.iter_rows(min_row=2, values_only=True))); ok(S._d_excel(p, "")[0], "sınav: doğru ciro geçer")
(p / "cevap.txt").write_text("1.00"); ok(not S._d_excel(p, "")[0], "sınav: yanlış ciro kalır")
p = kl(); S._h_pdf(p); from pypdf import PdfReader; ok("SP-48213-K" in PdfReader(str(p / "siparis.pdf")).pages[0].extract_text(), "sınav PDF'i okunabilir")
(p / "cevap.txt").write_text("Sipariş: SP-48213-K, Toplam: 160"); ok(S._d_pdf(p, "")[0], "sınav: doğru PDF cevabı geçer")
p = kl(); (p / "ortalama.cpp").write_text('#include <iostream>\n#include <iomanip>\nint main(){double x,s=0;int n=0;while(std::cin>>x){s+=x;n++;}std::cout<<std::fixed<<std::setprecision(2)<<(n?s/n:0)<<"\\n";}\n')
ok(S._d_ortalama(p, "")[0], "sınav: doğru C++ geçer")
os.environ["PATH"] = "/opt/dotnet:" + os.environ["PATH"]; os.environ["DOTNET_ROOT"] = "/opt/dotnet"; os.environ["DOTNET_CLI_TELEMETRY_OPTOUT"] = "1"
p = kl(); import subprocess
subprocess.run(["dotnet", "new", "console", "-n", "Asal", "-o", str(p / "Asal")], capture_output=True)
(p / "Asal" / "Program.cs").write_text("long s=0; for(int i=2;i<10000;i++){bool a=true; for(int j=2;j*j<=i;j++) if(i%j==0){a=false;break;} if(a) s+=i;} System.Console.WriteLine(s);\n")
ok(S._d_asal(p, "")[0], "sınav: doğru C# geçer (dotnet)")
print("\nSONUÇ:", "HATASIZ" if not hata else hata)
