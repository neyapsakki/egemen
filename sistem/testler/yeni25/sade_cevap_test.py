"""2.5.5: düzeltme turlarından sonra kullanıcıya sade sonuç yazılır; uydurma sayı / kod / hata olursa eskisi kalır."""
import os, sys, tempfile, types; os.environ["BILGIN_EKIP_KOK"] = tempfile.mkdtemp(); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program"))
from bilgin_ekip import motor
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("✔" if k else "✘", ad, "" if k else e)
M = motor.Motor(None, None); C = [""]; IST = []
class Md:
    def sohbet(s, m, **k):
        IST.append(m)
        if C[0] is None: raise RuntimeError("model yok")
        return types.SimpleNamespace(icerik=C[0])
M.model = Md(); M._uretilenler = lambda b, o: ["/x/un_takibi.xlsx", "/x/dogrula.py"]
is_ = {"metin": "Haftalık un takibi için Excel hazırla"}; K = {"gecti": True, "maddeler": [{"metin": "Geçerli Excel"}]}; E = "Yakalanan sorun cevabımda: dogrula.py üç maddeyi geçti, 214 hücre."
f = lambda n=2, p="belge", k=K, i=is_: (lambda ky: (M._sade_cevap(i, None, ky, k, E, {}), ky))({"denemeler": [1] * n, "profil": p})
C[0] = "Un takibi dosyanız hazır: un_takibi.xlsx. Her gün kullandığınız unu yazınca haftalık toplam kendiliğinden çıkar."; r, ky = f(); d("sade söz yazıldı, eskisi kayıtta", r == C[0] and ky["son_ham"] == E, r)
d("betik adı modele hazır dosya diye verilmedi", "HAZIR DOSYALAR: un_takibi.xlsx\n" in IST[-1][1]["content"], IST[-1][1]["content"][:200])
C[0] = "Dosyada 9999 satır var, hepsi hazır ve kullanıma uygun."; d("uydurma sayı: eskisi kalır", f()[0] == E)
C[0] = "```python\nprint(1)\n``` böyle çalıştırın lütfen"; d("kod içeren: eskisi kalır", f()[0] == E)
C[0] = None; d("model yoksa: eskisi kalır", f()[0] == E)
C[0] = "Dosyanız hazır, açıp kullanabilirsiniz efendim."; n = len(IST); d("tek denemede, araştırmada, sınavda dokunulmaz", all(x[0] == E for x in (f(1), f(2, "arastirma"), f(2, "belge", K, dict(is_, _sinav=True)))) and len(IST) == n); r, ky = f(2, "belge", dict(K, gecti=False, eksikler=["M3 Toplam satırı: «x» yok"])); d("kalan işte de sade söz; olmayan modele açıkça verilir", r == C[0] and "OLMAYANLAR" in IST[-1][1]["content"] and "Toplam satırı" in IST[-1][1]["content"] and "TAM bitmedi" in IST[-1][0]["content"], IST[-1])
# 2.5.7 (F1, 24.12.2026): tek .py dosyalı işte denetçiye yazılmış rapor kullanıcıya gitmesin
E = "Kontrol edildi, her madde karşılanıyor:\n\n- **M2**: Dört sayı komut satırından alınır. Kanıt: `python cuma.py 100 200 300 400`"
M._uretilenler = lambda b, o: ["/x/cuma.py", "/x/dogrula.py"]
C[0] = "Ekmek hesabı hazır: cuma.py. Dört haftanın satışını yazınca pişirilecek ekmeği söyler."; r, _ = f(1, "kod"); d("tek denemede de rapor sadeleşir, .py adı verilir", r == C[0] and "HAZIR DOSYALAR: cuma.py\n" in IST[-1][1]["content"], r)
C[0] = "```python\nprint(1)\n``` böyle çalıştırın"; r, _ = f(1, "kod"); d("model sadeleştiremezse kısa kesin söz", r.startswith("Hazır ve denendi: cuma.py.") and "M2" not in r, r)
E = "Program hazır: cuma.py. Dört sayı yazın, sonucu söyler."; n = len(IST); d("zaten sade yazıya dokunulmaz", f(1, "kod")[0] == E and len(IST) == n)
# 2.9.29: ham söz H1 — ilk seferde geçen işin uzun, teknik yazısı da sadeleşir
E = "Her şey hazır ve doğrulandı.\n\n**Ne yaptım:** Üç sayfa:\n- **Ayarlar** — adlandırılmış hücreler olarak tüm formüller buraya bağlanır, dosya içinde sabit gömülmez."; M._uretilenler = lambda b, o: ["/x/un_takibi.xlsx"]
C[0] = "Un takibi dosyanız hazır: un_takibi.xlsx. Gelen ve kullanılan unu yazınca kalan kendiliğinden çıkar."; r, ky = f(1); d("ilk seferde geçen teknik yazı sadeleşir", r == C[0] and ky["son_ham"] == E, r)
C[0] = None; d("sadeleşemezse yazı kaybolmaz", f(1)[0] == E); E = "Dosyanız hazır, açıp gelen unu yazın."; C[0] = "x" * 50; d("kısa sade yazıya dokunulmaz", f(1)[0] == E)
M._uretilenler = lambda b, o: []
E = "En çok belleği Egemen'in beyni (20 GB) ve Chrome (4 GB) kullanıyor; işlemci yüzde 12."; n = len(IST); d("kısa bilgi cevabı sayılarıyla olduğu gibi kalır", f(3, "genis")[0] == E and len(IST) == n)
E = "Kontrol: **M1** tamam. En çok bellek: llama-server 20 GB."; C[0] = "En çok belleği Egemen'in beyni kullanıyor: 20 GB."; r, _ = f(1, "genis"); d("raporlaşmış bilgi cevabı sorunun cevabıyla başlar", r == C[0] and "SORULDUYSA" in IST[-1][0]["content"], r)
M._adimlar = [{"arac": "bash", "hedef": "(Get-ChildItem Downloads).Count", "hata": False, "cikti": "134"}, {"arac": "read", "hedef": "x", "cikti": "gizli"}, {"arac": "bilgin_dosya_oku", "hedef": "a.pdf", "cikti": "Toplam 1250 TL"}]
g_, t_ = M._denetci_girdisi(types.SimpleNamespace(kanitlar=[]), {}, "134 dosya var."); d("denetçi belge aracının gerçek çıktısını görür", "Get-ChildItem" not in g_ and "hiç komut çalıştırılmadı" not in g_ and "bilgin_dosya_oku a.pdf" in g_ and "1250 TL" in t_ and "gizli" not in t_, g_)
for y_ in ("Program çalışıyor.\n\nHer madde için doğrulama komutu:\n\n**M2** (üç parametre):", "- **M2**: Dört sayı", "M3: tamam", "Kanıt: `python x.py`"): d("denetçi raporu tanındı: " + y_[:30], motor._DENETCIYE.search(y_))
for y_ in ("Motor M3 vidası 12 mm.", "Un takibi dosyanız hazır.", "BMW M5 modeli", "M2 alanı 40 metre"): d("olağan yazı rapor sanılmadı: " + y_[:30], not motor._DENETCIYE.search(y_))
Y = ["/x/test.xlsx", "/x/test4.xlsx", "/x/un_takibi.xlsx", "/x/un_takibi-gorunum-1.png", "/x/olustur.py"]
d("deneme kopyaları teslim edilmez", motor.teslimlik(Y, "un takibi") == ["/x/un_takibi.xlsx", "/x/olustur.py"] and motor.teslimlik(["/x/test.xlsx"], "") == ["/x/test.xlsx"] and "/x/test.xlsx" in motor.teslimlik(Y, "test.xlsx adında bir dosya yap"), motor.teslimlik(Y))
print("SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
