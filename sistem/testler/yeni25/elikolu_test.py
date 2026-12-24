"""2.5.9: dosya bir kez çalışır, var olan dosyaya «yok» denmez, kilit zorlanmaz, yapılmayan «yaptım» denmez, mağaza programı bulunur, açık olana «zaten açıktı» denir (iş 103, 105, 107, 109, 110)."""
import os, sys, tempfile
from pathlib import Path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program"))
from bilgin_ekip import guvenlik as G, kabul as K, masa as M, motor as T, ayar
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("✔" if k else "✘", ad, "" if k else str(e)[:500])
t = Path(tempfile.mkdtemp()); dis = t / "dis klasor"; ic = t / "is"; dis.mkdir(); ic.mkdir()
f = dis / "MERHABA.cmd"; f.write_text("echo Kod: EKMEK-4817\necho x >> calisti.txt\n"); F = str(f)
Y = lambda k, ic=ic: G.arac_yasagi("bash", {"command": k}, str(ic))
# --- iş 109'un gerçek komut sırası
G.calisti_sifirla(str(ic))
d("bakmak serbest", not Y('Test-Path "%s"; Get-ChildItem "%s"' % (F, dis)) and not Y('cmd /c type "%s"' % F) and not Y('Get-Content "%s"' % F))
d("1. çalıştırma serbest", not Y("cmd /c '\"%s\"' 2>&1" % F)); r = Y('cmd.exe /c call "%s" 2>&1' % F); d("2. çalıştırma durur", r and "ZATEN" in r, r)
for k in ("Start-Process -FilePath '%s' -Wait", '$out = & cmd /c "%s" 2>&1; $out', '& "%s"', 'python -m bilgin_ekip.masa calistir "%s"', "Start-Process cmd.exe -ArgumentList '/c','\"%s\"'"): d("durur: " + k[:45], Y(k % F))
import shutil; shutil.copy(F, ic / "MERHABA.cmd"); d("kopyası da durur", Y('cmd /c "%s"' % (ic / "MERHABA.cmd"))); d("cd ile de durur", Y('cd "%s"; .\\MERHABA.cmd' % dis if os.name == "nt" else 'cd "%s"; & ./MERHABA.cmd' % dis))
G.calisti_sifirla(str(ic)); d("tek komutta iki kez durur", Y('cmd /c "%s"; Start-Process "%s"' % (F, F))); d("sonra bir kez serbest", not Y('python -m bilgin_ekip.masa calistir "%s"' % F))
G.calisti_sifirla(str(ic), True); d("«üç kez çalıştır» denirse serbest", not Y('& "%s"' % F) and not Y('& "%s"' % F)); d("istek tanınır", T.BIR_DAHA.search("dosyayı 3 kez çalıştır") and not T.BIR_DAHA.search("dosyasını çalıştır ve ekrana yazdığı kodu söyle"))
G.calisti_sifirla(str(ic)); (ic / "kur.cmd").write_text("echo a"); d("kendi yazdığı dosyayı istediği kadar dener", not Y('cmd /c "%s"' % (ic / "kur.cmd")) and not Y('cmd /c "%s"' % (ic / "kur.cmd")))
# --- kabul
ist = "Bilgisayarımda %s dosyasını çalıştır ve ekrana yazdığı kodu söyle." % F
d("var olan dosya «çıktı» sayılmaz", K._kontrol_dogrula({"tur": "dosya_var", "deger": "MERHABA.cmd"}, ist) is None)
yeni = str(dis / "liste.txt"); k = K._kontrol_dogrula({"tur": "dosya_var", "deger": "liste.txt"}, "%s dosyasını oluştur" % yeni); d("istenen yeni dosya tam yoluyla aranır", k and k.get("yol") == yeni, k)
class B: calisma = str(ic); degisiklik = []
mk = T.Motor._madde_kontrol; o = object.__new__(T.Motor); d("yokken yok", not mk(o, k, B, 0)[0]); Path(yeni).write_text("un 40"); d("oluşunca var", mk(o, k, B, 0)[0])
k = K._kontrol_dogrula({"tur": "metin_var", "dosya": "liste.txt", "deger": "un 40"}, "%s içine un 40 yaz" % yeni); d("dışarıdaki dosyanın içi de okunur", mk(o, k, B, 0)[0], k)
d("yalnız adı yazılırsa eskisi gibi", K._kontrol_dogrula({"tur": "dosya_var", "deger": "kasa.html"}, "kasa.html yap") == {"tur": "dosya_var", "deger": "kasa.html"})
# --- kilit (iş 107)
for k in ("[Sas]::SendSAS($false)", "$h=[U]::OpenDesktop('Winlogon',0,$false,0x1ff)", "reg add HKLM\\...\\Winlogon /v AutoAdminLogon /d 1", "tscon 1 /dest:console"): d("kilit zorlanmaz: " + k[:30], "kilid" in (Y(k) or ""), Y(k))
d("betiğe de yazılamaz", G.arac_yasagi("write", {"filePath": "x.py", "content": "ctypes.windll.user32.OpenInputDesktop(0,0,0)"}, str(ic))); d("anlatan yazı serbest", not G.arac_yasagi("write", {"filePath": "x.md", "content": "LogonUser nedir"}, str(ic)))
for m, b in (("Bilgisayarımın ekranını aç, 1234 PIN kodu.", 1), ("bilgisayarın kilidini aç", 1), ("şifreli pdf dosyasını bilgisayarda aç", 0), ("bilgisayarımda claude programını aç", 0), ("bilgisayarda youtube aç", 0)): d("kilit isteği mi: " + m[:35], G.kilit_istegi(m) == bool(b))
d("PIN kayda geçmez", "1234" not in G.sir_ort("ekranı aç, 1234 PIN"))
# --- dürüstlük (iş 110)
a = [{"hedef": "python -m bilgin_ekip.masa baslat claude-desktop.exe", "cikti": "✘ 12 saniyede yeni pencere görünmedi\r\n"}]
c = T.acilmadi_notu("Claude'u tespit ettim ve başlattım.", a); d("«başlattım» düzeltilir", c.startswith("⚠") and "12 saniyede" in c, c); d("iki kez yazılmaz", T.acilmadi_notu(c, a) == c)
d("açıldıysa dokunulmaz", T.acilmadi_notu("Başlattım.", a + [{"hedef": "python -m bilgin_ekip.masa baslat claude", "cikti": "✔ Açıldı"}]) == "Başlattım.")
# --- tür maddesi (iş 103)
v = ic / "ders.mp4"; v.write_bytes(b"0" * 5000)
d("mp4 varken «video dosyasıdır» geçer", "ders.mp4" in T._tur_maddesi("Teslim edilen ürün bir video dosyasıdır.", [str(v)])); d("yokken geçmez", not T._tur_maddesi("Teslim edilen ürün bir video dosyasıdır.", [])); d("başka şart varsa karışmaz", not T._tur_maddesi("Videonun süresi 30 saniyedir.", [str(v)]) and not T._tur_maddesi("Teslim edilen ürün 30 saniyelik bir video dosyasıdır.", [str(v)]))
# --- program bulma ve hemen açma (Windows taklidi)
ayar.WINDOWS = True; M._MAGAZA[:] = [__import__("time").time(), [("Claude", "Claude_pzs8!Claude"), ("Ekran Klavyesi", "osk"), ("Moonlight", "moon"), ("Kamera", "Cam!App"), ("Visual Studio Code", "vsc"), ("Excel", "xl"), ("3B Görüntüleyici", "3b"), ("Uninstall Moonlight", "u")]]
d("Claude mağazadan bulunur", M.program_bul("claude") == "shell:AppsFolder\\Claude_pzs8!Claude", M.program_bul("claude")); d("«cloud» → Claude", M.program_bul("cloud") == M.program_bul("claude")); d("olmayan bulunmaz", M.program_bul("xyzyok") is None)
ac = []; M.baslat = (lambda f_: lambda ad, *a, **k: ac.append(ad) or (True, "Pencere"))(M.baslat)
for m, b in (("Bilgisayarımda Claude programını aç, açık kalsın.", "claude"), ("cloud'u aç", "claude"), ("Claude u aç", "claude"), ("Bilgisayarımda Hesap Makinesi'ni aç, açık kalsın.", "hesap makinesi"), ("not defterini aç", "not defteri"), ("Moonlight'ı başlat", "moonlight"), ("Visual Studio programını aç", "Visual Studio Code"), ("exceli aç", "excel"),
             ("ekranı aç", None), ("bilgisayarımın ekranını aç", None), ("youtube'u aç", None), ("ışığı aç", None), ("E:\\x\\a.cmd aç", None), ("claude ve excel aç", None), ("steam aç, oyunu başlat", None), ("yeni bir dosya aç", None), ("un takibi exceli aç", None)):
    ac.clear(); r = M.hemen(m); d("%s → %s" % (m, b), (ac[:1] or [None])[0] == b and bool(r) == bool(b), (ac, r))
M.pencereler = lambda: ("X", ["Furkan Yerel zeka — Claude", "Claude - Google Chrome"]); d("açık olan bulunur", M.acik_pencere(["claude"]).startswith("Furkan")); M.pencereler = lambda: ("X", ["Claude - Google Chrome"]); d("tarayıcı sayfası program sayılmaz", M.acik_pencere(["claude"]) == "")
M.baslat = lambda *a, **k: (True, "zaten açıktı, öne getirildi: X — Claude"); d("zaten açıksa öyle söyler", M.hemen("claude'u aç")[1] == "Claude zaten açıktı; öne getirdim.", M.hemen("claude'u aç")); ayar.WINDOWS = os.name == "nt"
g, m = M.calistir(F); d("masa calistir: kendi klasöründe, bir kez, çıktısıyla", g and "EKMEK-4817" in m and (dis / "calisti.txt").read_text().count("x") == 1, m); d("olmayan dosya", not M.calistir(str(dis / "yok.cmd"))[0])
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
