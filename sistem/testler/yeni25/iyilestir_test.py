"""2.6.0: kendini iyileştirme atölyesi. Programın GEÇİCİ kopyasında koşar; depodaki dosyalara dokunmaz."""
import json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
R = Path(__file__).resolve().parents[2] / "bilgin-ekip/program"
if len(sys.argv) < 2:
    k = Path(tempfile.mkdtemp(prefix="iy_")); shutil.copytree(R / "bilgin_ekip", k / "kok/program/bilgin_ekip", ignore=shutil.ignore_patterns("__pycache__")); shutil.copy(__file__, k / "t.py")
    r = subprocess.run([sys.executable, str(k / "t.py"), str(k)], env=dict(os.environ, BILGIN_EKIP_KOK=str(k / "kok"), PYTHONPATH=str(k / "kok/program"), PYTHONUTF8="1")); shutil.rmtree(k, ignore_errors=True); sys.exit(r.returncode)
K = Path(sys.argv[1]); P = K / "kok/program/bilgin_ekip"; I = K / "kok/isler/7"; I.mkdir(parents=True); os.chdir(I)
from bilgin_ekip import iyilestir as Y, guvenlik as G, ayar
ayar.kendi_kodu = lambda: True      # eski yol (ayarla açılır); varsayılanı bildir_test.py dener
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:900], flush=True)
d("program geçici kopyada", str(Y.PROG).startswith(str(K.resolve())), Y.PROG)
# --- al / dene
ok, s = Y.al("E:\\BilginEkip\\program\\bilgin_ekip\\uzman\\betik.py"); h = I / "iyilestirme/uzman/betik.py"; d("kopya alınır", ok and h.is_file(), s)
for c in ("guvenlik.py", "denetci.py", "motor.py", "kontrol.py", "uzman/__init__.py", "../x.py", "iyilestir.py", "yetenekler/a/../../motor.py"): ok, s = Y.al(c); d("çekirdek değişmez: " + c, not ok, s)
ES = h.read_text("utf-8"); d("denemesiz olmaz", not (r := Y.dene("uzman/betik.py", "bir işlev eklendi ama deneme yok"))[0], r)
YENI = ES + "\n\ndef iki_kati(x):\n    return x * 2\n"; h.write_text(YENI, "utf-8"); D = I / "deneme.py"; D.write_text("from bilgin_ekip.uzman import betik\nassert betik.iki_kati(4) == 8\n")
r = Y.dene("uzman/betik.py", "bir işlev eklendi ama deneme yok"); d("deneme betiği istenir", not r[0] and "Deneme betiği" in r[1], r)
D.write_text("assert 1 == 1\n"); r = Y.dene("uzman/betik.py", "deneme.py", "iki katını alan işlev"); d("eskide de geçen deneme kabul edilmez", not r[0] and "eski programda da geçiyor" in r[1], r)
D.write_text("from bilgin_ekip.uzman import betik\nassert betik.iki_kati(4) == 9\n"); r = Y.dene("uzman/betik.py", "deneme.py", "iki katını alan işlev"); d("yenide kalan deneme", not r[0] and "YENİ programda geçmedi" in r[1], r)
D.write_text("from bilgin_ekip.uzman import betik\nassert betik.iki_kati(4) == 8\n")
import re; IL = next(n for n in Y._imzalar(ES) if n.islower()); h.write_text(YENI.replace("def %s(" % IL, "def %s_x(" % IL), "utf-8"); r = Y.dene("uzman/betik.py", "deneme.py", "iki katını alan işlev"); d("var olan işlev kaldırılamaz (%s)" % IL, not r[0] and "kaldırılmış" in r[1], r)
h.write_text(YENI + "def (\n", "utf-8"); r = Y.dene("uzman/betik.py", "deneme.py", "iki katını alan işlev"); d("yazım hatası", not r[0] and "Yazım" in r[1], r)
h.write_text(YENI + "import subprocess\nsubprocess.run('schtasks /create x')\n", "utf-8"); r = Y.dene("uzman/betik.py", "deneme.py", "iki katını alan işlev"); d("sistem ayarı kendiliğinden kurulmaz", not r[0] and "kendiliğinden kurulmaz" in r[1], r)
h.write_text(YENI + "import olmayan_kitaplik\n", "utf-8"); r = Y.dene("uzman/betik.py", "deneme.py", "iki katını alan işlev"); d("açılmayan değişiklik", not r[0], r)
h.write_text(YENI, "utf-8"); t = time.time(); r = Y.dene("uzman/betik.py", "deneme.py", "iki katını alan işlev"); d("iyi değişiklik geçer (%.1f sn)" % (time.time() - t), r[0] and Y.bekleyen_var(), r); d("daha yerine konmadı", (P / "uzman/betik.py").read_text("utf-8") == ES)
l, yn = Y.uygula(); d("işçi kendisi deneyip koyar, yeniden açılma ister", l == [("uzman/betik.py", "iki katını alan işlev")] and yn and "iki_kati" in (P / "uzman/betik.py").read_text("utf-8") and not Y.bekleyen_var(), (l, yn)); d("listede", "iki katını alan" in Y.ozet(), Y.ozet())
# --- bekçi
J = lambda: json.loads((K / "kok/iyilestirme/deneniyor.json").read_text()) if (K / "kok/iyilestirme/deneniyor.json").is_file() else None
Y.bekci(); Y.bekci(); d("aynı andaki ikinci açılış sayılmaz", J()["acilis"] == 1, J())
def gecir(): j = J(); j["son"] = 0; (K / "kok/iyilestirme/deneniyor.json").write_text(json.dumps(j))
gecir(); Y.bekci(); gecir(); Y.bekci(); d("açılamayan iyileştirme geri alınır", J() is None and (P / "uzman/betik.py").read_text("utf-8") == ES and "Henüz" in Y.ozet(), Y.ozet())
Y.dene("uzman/betik.py", "deneme.py", "iki katını alan işlev"); Y.uygula(); Y.bekci(); Y.saglam(); d("sağlam çalışınca kalıcı", J() is None and "iki_kati" in (P / "uzman/betik.py").read_text("utf-8"))
(P / "uzman/betik.py").write_text(ES, "utf-8"); Y.bekci(); d("güncelleme aynı eski dosyayı koyarsa iyileştirme geri gelir", "iki_kati" in (P / "uzman/betik.py").read_text("utf-8"))
h.write_text(YENI.replace("x * 2", "x + x").replace("def iki_kati", "def uc_kati(x):\n    return x * 3\n\n\ndef iki_kati"), "utf-8"); D.write_text("from bilgin_ekip.uzman import betik\nassert betik.uc_kati(4) == 12\n"); r = Y.dene("uzman/betik.py", "deneme.py", "üç katını alan işlev"); d("üstüne ikinci iyileştirme, öncekinin denemesi de koşar", r[0] and "önceki 1" in r[1], r); Y.uygula(); Y.saglam()
h.write_text((P / "uzman/betik.py").read_text("utf-8").replace("x + x", "x"), "utf-8"); D.write_text("from bilgin_ekip.uzman import betik\nassert betik.iki_kati(4) == 4\n"); r = Y.dene("uzman/betik.py", "deneme.py", "iki katı yanlış yapıldı"); d("önceki iyileştirmeyi bozan geçmez", not r[0] and "Daha önceki" in r[1], r)
d("üçlü birleştirme", Y.birlestir("a\nb\nc\nd\n", "a\nB\nc\nd\n", "a\nb\nc\nd\ne\n") == "a\nB\nc\nd\ne\n" and Y.birlestir("a\nb\n", "a\nX\n", "a\nY\n") is None and Y.birlestir("a\nb\n", "a\nX\n", "a\nX\n") == "a\nX\n")
YS = "# yeni sürüm\n" + ES; YB = (P / "uzman/betik.py").read_text("utf-8"); UY = json.dumps(Y._json(Y.kl("uygulanan.json"), {})); (P / "uzman/betik.py").write_text(YS, "utf-8"); Y.bekci(); d("yeni sürümle birleştirilip yeniden denenmek üzere bırakılır; dosya yeni sürüm", Y.bekleyen_var() and (P / "uzman/betik.py").read_text("utf-8") == YS)
l, _ = Y.uygula(); SB = (P / "uzman/betik.py").read_text("utf-8"); d("birleşen iyileştirme denenir ve konur: ikisi birlikte", bool(l) and SB != YS and "# yeni sürüm" in SB, (l, Y.kl("gunluk.txt").read_text("utf-8")[-600:]))
Y._yaz(Y.kl("uygulanan.json"), json.loads(UY)); Y.kl("dosya", "uzman/betik.py").write_text(YB, "utf-8"); __import__("shutil").rmtree(Y.kl("taban"), ignore_errors=True); __import__("shutil").rmtree(Y.kl("bekleyen"), ignore_errors=True); (P / "uzman/betik.py").write_text(ES + "\n# yeni sürüm\n", "utf-8"); Y.bekci(); on = list((K / "kok/iyilestirme/oneri").iterdir()); d("yeni sürüm dosyayı değiştirdiyse yeni sürüm geçerli, eskisi öneride", "# yeni sürüm" in (P / "uzman/betik.py").read_text("utf-8") and "Henüz" in Y.ozet() and any((x / "betik.py").is_file() for x in on), on)
# --- beceri
b = "yetenekler/evrak/SKILL.md"; Y.al(b); hb = I / "iyilestirme" / b; e = hb.read_text("utf-8"); hb.write_text(e + "\n- Dilekçede ilçe adı boş bırakılır.\n", "utf-8"); r = Y.dene(b, "dilekçede boş alan kuralı eklendi"); d("beceriye bilgi eklenir", r[0], r); l, yn = Y.uygula(); d("beceri için yeniden açılma gerekmez", l and not yn, (l, yn))
hb.write_text("---\nname: evrak\ndescription: kısa ama yeterince uzun bir açıklama yazısı\ntetik: .*\n---\nx\n", "utf-8"); r = Y.dene(b, "her işte açılsın istiyorum"); d("her şeye açılan tetik", not r[0] and "geniş" in r[1], r); hb.write_text(e[:len(e) // 3], "utf-8"); r = Y.dene(b, "gereksiz bilgi silindi"); d("bilgi silinemez", not r[0] and "gitmiş" in r[1], r)
y = "yetenekler/tost-makinesi/SKILL.md"; Y.al(y); hy = I / "iyilestirme" / y; hy.write_text("---\nname: tost-makinesi\ndescription: Tost makinesi arızasında sırayla neye bakılır, nasıl onarılır.\ntetik: \\btost makine\\w*\noncelik: 40\n---\n# Tost\n- Önce fişi çek.\n", "utf-8"); r = Y.dene(y, "yeni beceri: tost makinesi onarımı"); d("yeni beceri", r[0], r); Y.uygula(); d("yeni beceri yerinde", (P / y).is_file()); (P / y).unlink(); Y.bekci(); d("güncelleme sonrası yeni beceri geri gelir", (P / y).is_file())
# --- atölye dışı değişiklik
E = ayar.KOK / "program/bilgin_ekip/uzman/studyo.py"; W = lambda c: G.arac_yasagi("bash", {"command": c}, str(I)); Ew = "E:\\BilginEkip\\program\\bilgin_ekip"; ayar_kok = ayar.KOK; ayar.KOK = __import__("pathlib").PureWindowsPath("E:\\BilginEkip"); G._kendi_programim = lambda: "e:\\bilginekip\\program"
for c in ('Set-Content "%s\\uzman\\studyo.py" "x"' % Ew, 'python -c "open(r\'%s\\motor.py\',\'w\').write(1)"' % Ew, "(Get-Content %s\\motor.py) -replace 'a','b' | Set-Content %s\\motor.py" % (Ew, Ew), "Copy-Item a.py %s\\uzman\\studyo.py" % Ew, "Remove-Item %s\\uzman\\__pycache__\\a.pyc" % Ew, "echo x > %s\\a.py" % Ew): d("doğrudan değişmez: " + c[:46], "iyilestir al" in (W(c) or ""), W(c))
for c in ("Get-Content %s\\uzman\\studyo.py" % Ew, 'Copy-Item "%s\\yetenekler\\sunuculu-uygulama\\scripts\\iskelet.py" app.py' % Ew, "python -c \"import sys; sys.path.insert(0, r'E:\\BilginEkip\\program'); from bilgin_ekip.uzman import studyo; print(1)\"", "Get-Content %s\\motor.py > kopya.txt" % Ew, "python -m bilgin_ekip.iyilestir al %s\\uzman\\studyo.py" % Ew, "Set-Content not.txt 'E:\\BilginEkip\\isler'"): d("okumak / kopyalamak serbest: " + c[:40], not W(c), W(c))
d("düzenleme aracı da", "iyilestir al" in (G.arac_yasagi("bilgin_satir_duzenle", {"yol": Ew + "\\uzman\\studyo.py"}, str(I)) or "")); d("kendi iş dosyası serbest", not G.arac_yasagi("write", {"filePath": "E:\\BilginEkip\\isler\\7\\a.py", "content": "x"}, str(I))); ayar.KOK = ayar_kok
a = Y.anlik(); (P / "motor.py").write_text("# bozdum\n"); l = Y.topla(a); d("yine de değiştiyse: eskisi döner, değişiklik öneride", l == ["motor.py"] and (P / "motor.py").read_bytes() == a["motor.py"], l)
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
