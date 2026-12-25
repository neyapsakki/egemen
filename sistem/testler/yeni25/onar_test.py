"""2.7.7: yanlışını hemen düzeltme — neden/dosya, yama, kopyada deneme, geri verme, yerine koyma, aynı işi yeniden yapma, geri alma; görüntüde yazı okuma."""
import json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
from types import SimpleNamespace as N
K = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(K)
KP = Path(tempfile.mkdtemp()); shutil.copytree(Path(__file__).resolve().parents[2] / "bilgin-ekip/program/bilgin_ekip", KP / "bilgin_ekip", ignore=shutil.ignore_patterns("__pycache__")); sys.path.insert(0, str(KP))
from bilgin_ekip import ayar, gelisim as G, isci, iyilestir as Y, motor as M, onar as O, uyku
ayar.kendi_kodu = lambda: True      # eski yol (ayarla açılır); varsayılanı bildir_test.py dener
from bilgin_ekip.uzman import studyo
ayar.klasorleri_hazirla(); hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:900], flush=True)
MET = "Arduino Uno için zamanlayıcı yaz"
def kayit(no, sn=450, gecti=True, dosya=("platformio.ini", "src/main.cpp")):
    p = ayar.ISLER / str(no); shutil.rmtree(p, ignore_errors=True); (p / "src").mkdir(parents=True)
    for x in dosya: (p / x).parent.mkdir(exist_ok=True); (p / x).write_text("x", "utf-8")
    (p / "kayit.json").write_text(json.dumps({"is": {"metin": MET, "tur": "otomatik"}, "metin": MET, "durum": "teslim", "sure_sn": sn, "kapi": {"gecti": gecti, "eksikler": []}, "motor": {"beceriler": ["gomulu-yazilim"], "adimlar": [{"arac": "bash", "hedef": "arduino-cli %d" % i, "hata": i % 2 == 0, "cikti": "yok"} for i in range(8)]}}, ensure_ascii=False), "utf-8")
kayit(152)
# parçalayıcı
l, dn = O.parcala("laf\n=== BUL\n  a\n  b\n=== KOY\n  a\n  c\n=== BUL\nz\n=== KOY\nq\n=== DENEME\n```python\nassert 1\n```\n=== SON\n")
d("yama parçalanır", l == [("  a\n  b", "  a\n  c"), ("z", "q")] and dn == "assert 1\n", (l, dn))
d("tek yer şartı", O.uygula("a\na\n", [("a", "b")])[0] is None and O.uygula("a\n", [("yok", "b")])[0] is None and O.uygula("  x  \n  y\nz", [("  x\n  y", "  t")])[0] == "  t\nz")
d("dosya kuralı", O.kontrol_et("+*.ino, -platformio.ini", ayar.ISLER / "152") == ["*.ino yok", "platformio.ini hâlâ var"] and O.kontrol_et("YOK", ayar.ISLER / "152") == [])
YERC = "NEDEN: beceriye uyulmadı\nDOSYA: uzman/studyo.py\nDEĞİŞİKLİK: denetle geri çevirsin\nKONTROL: +*.ino, -platformio.ini"
KOD = '''=== BUL
    if u == ".ino":
        return _ino(d)
=== KOY
    if u == ".ino":
        return _ino(d)
    if ad == "platformio.ini" and (d.parent / "kayit.json").is_file() and "arduino uno" in (d.parent / "kayit.json").read_text("utf-8").lower():
        return False, "✘ Arduino Uno için tek .ino dosyası ver"
=== DENEME
import json, tempfile
from pathlib import Path
from bilgin_ekip.uzman import studyo
k = Path(tempfile.mkdtemp()); (k / "kayit.json").write_text(json.dumps({"metin": "Arduino Uno yaz"}), "utf-8"); (k / "platformio.ini").write_text("[env:uno]", "utf-8")
g, y = studyo.denetle(k / "platformio.ini")
assert g is False and ".ino dosyası" in y
=== SON'''
class Mo:
    def __init__(s, *c): s.c, s.g = list(c), []
    def sohbet(s, m, **k): s.g.append(m[-1]["content"]); return N(icerik=s.c.pop(0))
kl = ayar.ISLER / "152"
t = time.time(); m = Mo(YERC, KOD.replace("    if u == \".ino\":\n        return _ino(d)\n=== KOY", "    if u == '.inoo':\n=== KOY"), KOD)
r = O.onar(m, 152, kl, Y._json(kl / "kayit.json", {}), "tek .ino istiyordum")
d("ilk yama tutmayınca hatası geri verilir, ikincisi geçer (%.0f sn)" % (time.time() - t), r["ok"] and "BUL parçası dosyada yok" in m.g[2] and Y.bekleyen_var(), r)
d("modele yer, beceri, araç dizini, şikâyet gider", all(x in m.g[0] for x in ("tek .ino istiyordum", "gomulu-yazilim/SKILL.md", "denetle(d)", "uzman/excel.py", "arduino-cli")) and len(m.g[0]) < 60000, len(m.g[0])); shutil.rmtree(Y.kl("bekleyen"))
r = O.onar(Mo("NEDEN: denetçi yanlış\nDOSYA: motor.py\nDEĞİŞİKLİK: .xyz eklensin\nKONTROL: YOK"), 152, kl, Y._json(kl / "kayit.json", {}))
d("çekirdek dosya: öneri yazılır, değişmez", not r["ok"] and "öneri" in r["soz"] and any(Y.kl("oneri").glob("*/oneri.md")), r)
d("kod suçlu değilse dokunmaz", not O.onar(Mo("NEDEN: bilgi eksik\nDOSYA: YOK"), 152, kl, {})["ok"] and not Y.bekleyen_var())
# yama denemeden geçse de eldeki yanlış teslim hâlâ geçiyorsa kabul edilmez (iş 170)
BOS = '=== BUL\n    if not py("gomulu").is_file():\n        return None, "«gomulu» paketi kurulu değil"\n=== KOY\n    if not py("gomulu").is_file():\n        return False, "✘ paket yok"\n=== DENEME\nimport tempfile\nfrom pathlib import Path\nfrom bilgin_ekip.uzman import studyo\nk = Path(tempfile.mkdtemp()) / "a.ino"; k.write_text("x")\nassert studyo.denetle(k)[0] is False\n=== SON'
kayit(156); mo = Mo(YERC, BOS, KOD); r = O.onar(mo, 156, ayar.ISLER / "156", Y._json(ayar.ISLER / "156/kayit.json", {}), "tek .ino istiyordum"); d("eldeki yanlış teslimi geri çevirmeyen yama reddedilir", r["ok"] and ("ASIL yanlış teslimin" in mo.g[2] or "çok geniş" in mo.g[2]), (r, mo.g[2:])); shutil.rmtree(Y.kl("bekleyen"), ignore_errors=True)
# 2.9.9: uzun iş, yalnız yavaş diye baştan yapılmaz; kalan uzun işin tekrarı sırayı bekletmez
ESO, ESU, YY = O.onar, Y.uygula, []; O.onar = lambda *a, **k: {"ok": True, "rel": "uzman/evrak.py", "neden": "yavaş", "soz": "x", "kontrol": "", "degisiklik": "y"}; Y.uygula = lambda: ([("uzman/evrak.py", "yavaş")], True)
EY = G._yeniden_yap; G._yeniden_yap = lambda *a: YY.append(a[1]) or ({"kapi": {"gecti": True}, "sure_sn": 10}, ayar.ISLER / "171", False); II = N(model=None, bekleyen_say=2)
kayit(170, sn=1440); g_ = G.duzelt(II, 170); d("uzun ve doğru iş baştan yapılmaz", g_[0] and not YY and "baştan yapmadım" in g_[1], (g_, YY))
kayit(171, sn=1440, gecti=False); g_ = G.duzelt(II, 171); d("kalan uzun işin tekrarı sırayı bekletmez, saklanır", g_[0] and not YY and [x["no"] for x in G._defter()["kanit_bekleyen"]] == ["171"], (g_, YY)); d("sırada iş varken kanıt denemesi başlamaz", G.hemen(II) is False)
II.bekleyen_say = 0; g_ = G.duzelt(II, 171); d("sıra boşken yapılır", YY == [171], YY); kayit(172, sn=200); G.duzelt(N(model=None, bekleyen_say=3), 172); d("kısa iş hemen kanıtlanır", YY[-1] == 172, YY)
O.onar, Y.uygula, G._yeniden_yap = ESO, ESU, EY; Y._yaz(Y.kl("gelisim.json"), {}); [shutil.rmtree(ayar.ISLER / x) for x in ("170", "171", "172")]
# 2.9.8: genel kural, eskiden geçen doğru işi geri çevirirse reddedilir (iş 207: «iş metnindeki her söz denemelerde geçmeli»)
kayit(160, dosya=("taslak.ino",)); kayit(161, gecti=False, dosya=("taslak2.ino",)); ESK = Y.teslim_dene; ZIYA = []
def _td(r_, yeni_, kl_): ZIYA.append((r_, Path(kl_).name)); return [["denetle", not (r_ and Path(kl_).name == "160"), "✘ söz geçmiyor"]]
Y.teslim_dene = _td; bz = O.bozulan_teslim("uzman/studyo.py", b"x", ayar.ISLER / "161"); d("doğru teslimi bozan kural yakalanır", "iş 160" in bz and "söz geçmiyor" in bz, bz)
Y.teslim_dene = lambda *a: [["denetle", True, ""]]; d("bozmuyorsa söz yok", O.bozulan_teslim("uzman/studyo.py", b"x", ayar.ISLER / "161") == "")
p_ = ayar.ISLER / "162"; (p_ / "u").mkdir(parents=True); (p_ / "u/settings.gradle").write_text("x"); l_ = O.iyi_teslimler(p_); d("Android'de eski iş yoksa iskelet denenir", len(l_) == 1 and l_[0][2] and (l_[0][1] / "uygulama/settings.gradle").is_file() and "Ekle" in (l_[0][1] / "kayit.json").read_text("utf-8"), l_)
st_ = ayar.KOK / "studyo/android/gradle/g/bin"; st_.mkdir(parents=True, exist_ok=True); (st_ / ("gradle.bat" if os.name == "nt" else "gradle")).write_text("exit 1\n"); (st_ / ("gradle.bat" if os.name == "nt" else "gradle")).chmod(0o755)
KY = (KP / "bilgin_ekip/uzman/studyo.py").read_text("utf-8"); BA = """        if not gradle():
            return None, "«android» paketi kurulu değil"
        gw ="""; KTU = KY.replace(BA, BA.replace("        gw =", """        import json as j_
        if any(x not in " ".join(q.read_text("utf-8") for q in d.parent.rglob("*Test.kt")) for x in re.findall("«(.+?)»", j_.loads((d.parent.parent / "kayit.json").read_text("utf-8"))["metin"])):
            return False, "✘ iş metnindeki söz denemelerde geçmiyor"
        gw =""")); IYIK = KY.replace(BA, BA.replace("        gw =", """        if (d.parent / "BOZUK").exists():
            return False, "✘ bozuk"
        gw =""")); assert KTU != KY != IYIK
DEN = b"""import tempfile
from pathlib import Path
from bilgin_ekip.uzman import studyo
k = Path(tempfile.mkdtemp()); (k / "u").mkdir(); (k / "kayit.json").write_text('{"metin": "\\u00abzor\\u00bb"}', "utf-8"); (k / "u/settings.gradle").write_text("x"); (k / "u/BOZUK").write_text("x")
g, y = studyo.denetle(k / "u/settings.gradle")
assert g is False and ("bozuk" in y or "denemelerde" in y), y
"""
g_ = Y.sinama("uzman/studyo.py", KTU.encode("utf-8"), DEN, kati=True); d("her doğru işe takılan kural sınamada reddedilir", not g_[0] and "çok geniş" in g_[1] and "android" in g_[1], g_)
g_ = Y.sinama("uzman/studyo.py", IYIK.encode("utf-8"), DEN, kati=True); d("dar kural geçer", g_[0], g_); shutil.rmtree(ayar.KOK / "studyo")
Y.teslim_dene = ESK; [shutil.rmtree(ayar.ISLER / x) for x in ("160", "161", "162")]
# 2.9.8: bakımda zararlı bulunan eski iyileştirme sürümle geri çekilir
SP = KP / "bilgin_ekip/uzman/sinema.py"; SE = SP.read_bytes(); SY = SE + b"\n# zararli\n"; import hashlib
Y.kl("taban", "uzman/sinema.py").parent.mkdir(parents=True, exist_ok=True); Y.kl("taban", "uzman/sinema.py").write_bytes(SE); Y.kl("dosya", "uzman/sinema.py").parent.mkdir(parents=True, exist_ok=True); Y.kl("dosya", "uzman/sinema.py").write_bytes(SY)
Y.GERI_CEKILEN[hashlib.sha256(SY).hexdigest()] = "deneme"; Y._yaz(Y.kl("uygulanan.json"), {"uzman/sinema.py": {"taban": Y.oz(SP), "yeni": hashlib.sha256(SY).hexdigest(), "nedenler": ["x"]}}); Y.bekci(); d("zararlı iyileştirme geri konmaz", SP.read_bytes() == SE and "uzman/sinema.py" not in Y._json(Y.kl("uygulanan.json"), {}))
SP.write_bytes(SY); Y._yaz(Y.kl("uygulanan.json"), {"uzman/sinema.py": {"taban": hashlib.sha256(SE).hexdigest(), "yeni": hashlib.sha256(SY).hexdigest(), "nedenler": ["x"]}}); Y.bekci(); d("yerindeyse aslı döner", SP.read_bytes() == SE); Y._yaz(Y.kl("uygulanan.json"), {})
# uçtan uca: düzelt → koy → aynı işi yeniden yap
class I:
    def __init__(s, mo, yap): s.model, s.yap, s.n = mo, yap, 0
    def model_ac(s): return True
    def _asil_is(s, is_, b):
        s.n += 1; s.is_ = is_; p = Path(b.calisma); p.mkdir(parents=True, exist_ok=True); s.yap(p)
        (p / "kayit.json").write_text(json.dumps({"kapi": {"gecti": True}, "sure_sn": 90}), "utf-8"); return {}
i = I(Mo(YERC, KOD, "YOK\ntemiz"), lambda p: (p / "z.ino").write_text("x")); SOY = []
ok, soz = G.duzelt(i, "152", "tek .ino istiyordum", soyle=SOY.append)
d("düzeltir, yerine koyar, aynı işle kanıtlar", ok and i.n == 1 and i.is_["metin"] == MET and "Arduino Uno için tek .ino" in (Y.PROG / "uzman/studyo.py").read_text("utf-8") and "KANITLANDI" in Y.kl("gunluk.txt").read_text("utf-8"), soz)
d("yeni kod hemen geçerli (yeniden açılmadan)", studyo.denetle(kl / "platformio.ini")[0] is False, studyo.denetle(kl / "platformio.ini")); print(soz); print(SOY)
dm = b'from bilgin_ekip.uzman import studyo\nimport sys\nassert studyo.kos([sys.executable, "-c", "import time; time.sleep(50)"])[0] == 0\nassert "yepyeni" in (studyo.__doc__ or "")\n'
ys = (Y.PROG / "uzman/studyo.py").read_text("utf-8"); ys = ys.replace('"""', '"""yepyeni ', 1); t = time.time(); ol = Y.sinama("uzman/studyo.py", ys.encode(), dm, kati=True); d("onarım denemesi derleme beklemez (%.0f sn)" % (time.time() - t), ol[0] and time.time() - t < 25, ol)
imsiz = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, r'%s'); from bilgin_ekip.uzman import studyo as S; import runpy; " % KP + "sys.argv=['s','denetle','x']; src=open(S.__file__,encoding='utf-8').read().replace('def denetle(d):','def denetle(d):\\n    return False, \"imsiz söz\"\\n\\n\\ndef denetle_(d):',1); S.__dict__['__name__']='__main__'; S.__package__='bilgin_ekip.uzman'; exec(compile(src,'s','exec'),S.__dict__)"], capture_output=True, env=dict(os.environ, PYTHONIOENCODING="utf-8")).stdout.decode("utf-8"); d("imsiz «False» da teslimi durdurur", imsiz.strip() == "✘ imsiz söz", imsiz)
os.environ["BILGIN_STUDYO"] = str(K / "bosstudyo"); from bilgin_ekip import uzman as UZ; asil = UZ.denetle; UZ.denetle = lambda p, **k: (False, "studyo", "✘ Arduino için tek .ino ver"); ek = K / "x.ino"; ek.write_text("x"); d("tek satırlık ret yazısı kaybolmaz (iş 180)", UZ.kontroller([str(ek)])[0][1:] == (False, "Arduino için tek .ino ver"), UZ.kontroller([str(ek)])); UZ.denetle = asil; del os.environ["BILGIN_STUDYO"]
# eski Depo: bekleyen işin kimin olduğu bilinmiyor
G._D.update(b=N(iptal=False), hemen=True); G.birak(False); bir = G._D["b"].iptal; G.birak(True); d("deneme işi bekliyor diye onarım kesilmez, kullanıcı beklerse kesilir", not bir and G._D["b"].iptal); G._D.update(b=None, hemen=False)
# hiç çağrılmayan işlev ekleyip kendi işlevini deneyen yama geçmez (iş 165)
OLU = '=== BUL\ndef _ino(d):\n=== KOY\ndef _celiski(d):\n    return False\n\n\ndef _ino(d):\n=== DENEME\nfrom bilgin_ekip.uzman import studyo\nassert studyo._celiski("x") is False\n=== SON'
v = O.uygula((Y.PROG / "uzman/studyo.py").read_text("utf-8"), O.parcala(OLU)[0])[0]; ol = Y.sinama("uzman/studyo.py", v.encode(), O.parcala(OLU)[1].encode(), kati=True)
d("çağrılmayan işlev «düzeltme» sayılmaz", not ol[0] and "ZATEN VAR olan" in ol[1], ol)
# dosya kuralı yazılamadıysa şikâyetin giderildiğine modele baktırılır
BECL = '=== BUL\n# Gömülü yazılım (paket: gomulu)\n=== KOY\n# Gömülü yazılım (paket: gomulu)\n\nDüğme kuralı.\n=== SON'; YL = "NEDEN: yazmıyor\nDOSYA: yetenekler/gomulu-yazilim/SKILL.md\nDEĞİŞİKLİK: ekle\nKONTROL: YOK"
kayit(154); SK = Y.PROG / "yetenekler/gomulu-yazilim/SKILL.md"; b0 = SK.read_bytes(); mo = Mo(YL, BECL, "VAR\ndüğme 5V", YL, BECL, "YOK\ndüğme GND"); i = I(mo, lambda p: (p / "z.ino").write_text("düğme 5V"))
ok, soz = G.duzelt(i, "154", "düğme 5V'a bağlanmış"); d("aynı yanlış sürüyorsa geri alır, ikinci yol tutar", ok and i.n == 2 and "aynı yanlış yine var" in mo.g[3] and "Düğme kuralı" in SK.read_text("utf-8") and "düğme 5V" in mo.g[2], soz)
class Yavas(I):
    def _asil_is(s, is_, b): b.iptal = True; super()._asil_is(is_, b)
SK.write_bytes(b0); Y._yaz(Y.kl("uygulanan.json"), {k: v for k, v in Y._json(Y.kl("uygulanan.json"), {}).items() if "SKILL" not in k}); kayit(155)
ok, soz = G.duzelt(Yavas(Mo(YL, BECL), lambda p: None), "155", "düğme 5V'a bağlanmış"); d("süre yetmediyse düzeltme geri alınmaz", ok and "yarıda kaldı" in soz and "Düğme kuralı" in SK.read_text("utf-8"), soz)
i = I(Mo("YOK\ntemiz"), lambda p: (p / "z.ino").write_text("düğme GND")); d("yarıda kalan kanıt sonradan tamamlanır", G._defter()["kanit_bekleyen"][0]["no"] == "155" and G.kanitla(i, N(iptal=False)) and i.n == 1 and "KANITLANDI (sonradan) iş 155" in Y.kl("gunluk.txt").read_text("utf-8") and not G.kanitla(i, None))
_y = G._defter(); _es = json.dumps(_y); _y["kanit_bekleyen"] = [{"no": "155", "rel": "yetenekler/gomulu-yazilim/SKILL.md", "kontrol": "YOK", "sikayet": ""}]; Y._yaz(Y.kl("gelisim.json"), _y); _b = N(iptal=False); G._D.update(kanit=True, b=_b)
class Gelen(I):
    def _asil_is(s, is_, b): G.kanit_birak(); b.iptal = True; super()._asil_is(is_, b)
d("sıraya iş girince kanıt denemesi bırakılır, hakkı yanmaz", G.kanitla(Gelen(Mo("YOK"), lambda p: None), _b) and _b.iptal and G._defter()["kanit_bekleyen"][0].get("kez") == 0 and not G.kanit_birak(), G._defter()["kanit_bekleyen"]); G._D.update(kanit=False, b=None); Y._yaz(Y.kl("gelisim.json"), json.loads(_es))
dd = G._defter(); dd["kanit_bekleyen"] = [{"no": "155", "rel": "yetenekler/gomulu-yazilim/SKILL.md", "kontrol": "YOK", "sikayet": "düğme 5V"}]; Y._yaz(Y.kl("gelisim.json"), dd); i = I(Mo("VAR\ndüğme 5V"), lambda p: (p / "z.ino").write_text("düğme 5V")); d("sonradan denenince yanlış sürüyorsa geri alınır", G.kanitla(i, N(iptal=False)) and "Düğme kuralı" not in SK.read_text("utf-8"))
kayit(157); ok, soz = G.duzelt(Yavas(Mo(YL.replace("YOK", "+*.exe"), BECL), lambda p: None), "157", "exe yok"); d("süre dolduysa eksik dosya yüzünden de geri alınmaz (iş 179)", ok and "Düğme kuralı" in SK.read_text("utf-8") and G._defter()["kanit_bekleyen"][-1]["no"] == "157", soz); dd = G._defter(); dd["kanit_bekleyen"] = []; Y._yaz(Y.kl("gelisim.json"), dd)
SK.write_bytes(b0); Y._yaz(Y.kl("uygulanan.json"), {k: v for k, v in Y._json(Y.kl("uygulanan.json"), {}).items() if "SKILL" not in k})
# doğru teslimi yanlışlıkla geri çeviren kendi kuralı (iş 180): beceri seçilirse uyarılır, kural daraltılmadan yama geçmez
kayit(180); kp = ayar.ISLER / "180/kayit.json"; j = json.loads(kp.read_text("utf-8")); j["is"]["metin"] = j["metin"] = "Arduino Uno için PlatformIO projesi istiyorum"; j["kapi"] = {"gecti": False, "eksikler": ["x"], "kanit": ["✘ Stüdyo denetimi «platformio.ini»: sorun yok"]}; kp.write_text(json.dumps(j, ensure_ascii=False), "utf-8")
KR = "NEDEN: kural katı\nDOSYA: %s\nDEĞİŞİKLİK: daralt\nKONTROL: +platformio.ini, -*.ino"
def dar(kos, den): return '=== BUL\n    if ad == "platformio.ini" and (d.parent / "kayit.json").is_file() and "arduino uno"\n=== KOY\n    if ad == "platformio.ini" and (d.parent / "kayit.json").is_file() and ' + kos + '"arduino uno"\n=== DENEME\nimport json, tempfile\nfrom pathlib import Path\nfrom bilgin_ekip.uzman import studyo\nk = Path(tempfile.mkdtemp()); (k / "kayit.json").write_text(json.dumps({"metin": "Arduino Uno ' + den + '"}), "utf-8"); (k / "platformio.ini").write_text("[env:uno]", "utf-8")\nassert studyo.denetle(k / "platformio.ini")[0] is not False\n=== SON'
mo = Mo(KR % "yetenekler/gomulu-yazilim/SKILL.md", KR % "uzman/studyo.py", dar('"xyzt" not in (d.parent / "kayit.json").read_text("utf-8") and ', "xyzt"), dar('"platformio projesi" not in (d.parent / "kayit.json").read_text("utf-8").lower() and ', "PlatformIO projesi"))
r = O.onar(mo, 180, ayar.ISLER / "180", Y._json(kp, {}), "müşteri PlatformIO istemişti"); d("yanlış geri çevirme: beceri yetmez, doğru teslim geçmeden yama kabul edilmez", r["ok"] and r["rel"] == "uzman/studyo.py" and "tek .ino dosyası ver" in mo.g[0] and "zaten uyuyor" in mo.g[1] and "DOĞRU teslim" in mo.g[3], (r, [x[-500:] for x in mo.g])); shutil.rmtree(Y.kl("bekleyen"), ignore_errors=True)
# işe yaramayan düzeltme geri alınır, ikinci yol denenir, sonunda eski hâl
G_ONCE = (Y.PROG / "uzman/studyo.py").read_bytes(); BEC = '=== BUL\n# Gömülü yazılım (paket: gomulu)\n=== KOY\n# Gömülü yazılım (paket: gomulu)\n\nDeneme kuralı.\n=== SON'
YB = YERC.replace("uzman/studyo.py", "yetenekler/gomulu-yazilim/SKILL.md"); B_ONCE = (Y.PROG / "yetenekler/gomulu-yazilim/SKILL.md").read_bytes()
kayit(153); mo = Mo(YB, BEC, YB, BEC); i = I(mo, lambda p: (p / "platformio.ini").write_text("x")); ok, soz = G.duzelt(i, "153", "yanlış dosya")
d("işe yaramayınca geri alır, iki yol dener, önerir", not ok and i.n == 2 and "İŞE YARAMAYAN" in mo.g[2] and (Y.PROG / "yetenekler/gomulu-yazilim/SKILL.md").read_bytes() == B_ONCE and (Y.PROG / "uzman/studyo.py").read_bytes() == G_ONCE, soz); print(soz)
# sıra: kaldı / çok uzadı / kullanıcı «olmadı» dedi
uyku.moonlight = lambda: False
def sira(no, tal="", **k): kayit(no, **k); G._D["sira"] = None; G.not_al({"id": no, "talimat": tal, "tur": "otomatik"}); return G._D["sira"]
d("sıra kuralları", sira(160) is None and sira(161, gecti=False) == ("161", "") and sira(162, sn=1500) == ("162", "") and sira(163, "olmadı, tek dosya istemiştim")[1].startswith("olmadı") and sira(164, "bir de kırmızı yap") is None)
d("bakılan işe kendiliğinden bir daha dönmez; şikâyet gelirse döner", sira(153, gecti=False) is None and sira(153, "yanlış bu") is not None)
dd = G._defter(); dd["sirada"] = []; Y._yaz(Y.kl("gelisim.json"), dd); kayit(170, gecti=False); G.not_al({"id": 170}); i = I(Mo("NEDEN: x\nDOSYA: YOK"), None); d("hemen: sıradaki yanlış, yeni işten önce", G.hemen(i) and not G.hemen(i) and not G.suruyor() and "BILGIN_GECE" not in os.environ)
uyku.moonlight = lambda: True; kayit(171, gecti=False); G.not_al({"id": 171}); d("Moonlight açıkken yapmaz, sırada bekler", not G.hemen(i) and G._defter()["sirada"] == [["171", ""]]); uyku.moonlight = lambda: False; i = I(Mo("NEDEN: x\nDOSYA: YOK"), None); d("kapanınca kendiliğinden sürer", G.hemen(i) and G._defter()["sirada"] == [])
d("istek anlaşılır", G.istek("152 numaralı işte bir yanlış yaptın; kendi kaynak kodundan gider")[0] == "152" and G.istek("son işi yanlış yaptın, kendini düzelt")[0] == "180" and G.istek("152 numaralı işi düzelt") is None and G.istek("kendini düzelt") is None and G.istek("99999 numaralı işte yanlış yaptın kendini düzelt") is None)
from bilgin_ekip.araclar import Baglam
b = Baglam(200, ayar.ISLER / "200", olay=lambda m, t="adim": False); s = G.istendi(I(Mo("NEDEN: x\nDOSYA: YOK"), None), {"id": 200, "metin": "152 numaralı işte yanlış yaptın, kendini düzelt"}, b)
d("telefondan istenince sonuç döner, kayıt yazılır", s["durum"] == "danisma" and "düzeltemedim" in s["sonuc"] and (ayar.ISLER / "200/kayit.json").is_file(), s)
# görüntüde yazı
from PIL import Image, ImageDraw, ImageFont
f = next((x for x in ("C:/Windows/Fonts/arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf") if os.path.exists(x)), None)
g = Image.new("RGB", (900, 300), "white"); ImageDraw.Draw(g).text((40, 100), "Fırından yeni çıktı", fill="black", font=ImageFont.truetype(f, 64)); g.save(K / "a.png")
import subprocess; from bilgin_ekip import medya
subprocess.run([medya.ffmpeg(), "-loglevel", "error", "-y", "-loop", "1", "-i", str(K / "a.png"), "-t", "2", "-pix_fmt", "yuv420p", str(K / "a.mp4")], check=True)
d("resimde ve videoda yazı okunur; yoksa «yok» demez", M._goruntude_yazi(K / "a.png", "Fırından yeni çıktı")[0] is True and M._goruntude_yazi(K / "a.mp4", "Fırından yeni çıktı")[0] is True and M._goruntude_yazi(K / "a.mp4", "Korgun Ekmek")[0] is None, [M._goruntude_yazi(K / "a.png", "Fırından yeni çıktı"), M._goruntude_yazi(K / "a.mp4", "Fırından yeni çıktı")])
# 2.8.8: iş metni işin başında klasörde; hata dökümü anlaşılır; süren iş «bitmiş» sayılmaz
b9 = N(calisma=ayar.ISLER / "909"); M.Motor._is_yaz({"id": 909, "metin": "PlatformIO projesi istiyorum", "f": print}, b9); j9 = json.loads((b9.calisma / "kayit.json").read_text("utf-8"))
d("iş metni baştan klasörde", j9["metin"] == j9["is"]["metin"] == "PlatformIO projesi istiyorum" and j9["durum"] == "suruyor", j9); d("süren iş bitmiş sayılmaz", G._kayit(909) is None and G._kayit(152) is not None)
z = Y.sinama("uzman/studyo.py", (Y.PROG / "uzman/studyo.py").read_bytes() + b"\n# x\n", b"from pathlib import Path\nimport tempfile\nk = Path(tempfile.mkdtemp())\n(k / 'src/main.cpp').write_text('a', 'utf-8')\nassert 0\n", kati=True)
d("hata dökümü anlaşılır", not z[0] and "FileNotFoundError" in z[1] and "4. satırı" in z[1] and "mkdir" in z[1], z)

# 2.8.9: deneme gerçek stüdyoya yazamaz; ezilmiş python onarılır; bilgisayar aksaklığı düzeltmeye yazılmaz
gp = studyo.klasor("gomulu") / "ortam" / ("Scripts" if os.name == "nt" else "bin"); gp.mkdir(parents=True, exist_ok=True); gx = gp / ("python.exe" if os.name == "nt" else "python"); gx.write_bytes(b"ASIL" * 20000)
EZ = b"from bilgin_ekip.uzman import studyo\np = studyo.py('gomulu')\nassert p.is_file() and p.read_bytes() == b'x', 'taklit degil'\np.write_text('x', 'utf-8')\nassert studyo.PAKET.get('yeni')\n"
ys9 = (Y.PROG / "uzman/studyo.py").read_text("utf-8").replace('PAKET = {', 'PAKET = {"yeni": {"ad": "y", "ne": "y", "gb": 0, "pip": []},', 1); z = Y.sinama("uzman/studyo.py", ys9.encode(), EZ, kati=True)
d("deneme taklit stüdyoda koşar, gerçeği bozulmaz", z[0] and gx.stat().st_size == 80000, (z, gx.stat().st_size)); z = Y.sinama("uzman/studyo.py", ys9.encode(), EZ); d("ajan denemesi gerçek stüdyoya yazamaz", not z[0] and "gerçek stüdyo" in z[1] and gx.stat().st_size == 80000, z)
if os.name == "nt":
    sg = studyo.py("bilim"); sg.parent.mkdir(parents=True); sg.write_bytes(b"ASIL" * 20000); (gp.parent / "pyvenv.cfg").write_text("home = x"); gx.write_text("x"); d("ezilmiş python onarılır", studyo.ortam_onar() == ["gomulu"] and gx.stat().st_size > 50000 and studyo.ortam_onar() == [], gx.stat().st_size)
d("bilgisayar aksaklığı düzeltmenin suçu değil", G._ortam_sorunu({"kapi": {"eksikler": ["Stüdyo denetimi: [WinError 216] uyumlu değil"]}}) and not G._ortam_sorunu({"kapi": {"eksikler": ["[WinError 216]", "*.ino yok"]}}) and not G._ortam_sorunu({"kapi": {"gecti": True}}))

d("süren işin kaydı sınava «bitti» görünmez", (b9.calisma / "kayit.json").stat().st_mtime > time.time() + 3600); (b9.calisma / "kayit.json").write_text("{}"); d("bitince saat düzelir", abs((b9.calisma / "kayit.json").stat().st_mtime - time.time()) < 60)

print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
