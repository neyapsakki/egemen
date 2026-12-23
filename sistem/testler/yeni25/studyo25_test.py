"""2.5 stüdyo ekleri: oyun testleri (SceneTree), C# yayın, parça açığı, Vikipedi (küçük kimya dosyasıyla), kaldığı yerden indirme, fırın kiti. BILGIN_STUDYO kurulu olmalı."""
import hashlib, http.server, os, re, subprocess, sys, tempfile, threading
from pathlib import Path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program"))
from bilgin_ekip.uzman import studyo as S, vikipedi as V
sys.path.insert(0, str(S.KIT)); import firin_kit as F
ok = hata = 0
def d(ad, k, e=""):
    global ok, hata; ok += bool(k); hata += not k; print("✔" if k else "✘", ad, "" if k else str(e)[:900], flush=True)
def patlar(f, *a, **k):
    try: f(*a, **k); return False
    except (ValueError, S.Hata): return True
# fırın
R = {"un": 50000, "su": 31000, "tuz": 900, "maya": 1000}; g, s, y = F.denetle(R); d("fırıncı yüzdesi", g and y == {"un": 100, "su": 62, "tuz": 1.8, "maya": 2}, (s, y)); d("tuz 10 kat yazılınca yakalandı", not F.denetle(dict(R, tuz="9.000"))[0]); d("iki un toplamı %100", F.yuzde({"un_beyaz": 40000, "un_tam": 10000, "su": 32500})["su"] == 65)
o = F.olcekle(R, 1000, 250, fire_yuzde=2, pisme_kaybi_yuzde=12); d("1000 ekmek için malzeme; geri hesap tutuyor", abs(o["hamur_g"] - 1000 * 250 / .88 / .98) < 1 and abs(sum(o["malzeme_g"].values()) - o["hamur_g"]) < 1 and o["hamur_parca_g"] == 284.1, o); d("olmaz kayıp oranı reddedildi", patlar(F.olcekle, R, 100, 250, 60))
m = F.maliyet(o["malzeme_g"], {"un": "18,50", "su": .03, "tuz": 6, "maya": 85}, 1000, ek=1200); d("maliyet", abs(m["toplam_TL"] - (sum(o["malzeme_g"][k] / 1000 * v for k, v in {"un": 18.5, "su": .03, "tuz": 6, "maya": 85}.items()) + 1200)) < .05, m); d("fiyatı eksik malzeme sessiz geçmez", patlar(F.maliyet, o["malzeme_g"], {"un": 18}, 1000)); d("su sıcaklığı ve maya çevirme", F.su_sicakligi(26, 22, 24) == 28 and F.maya_cevir(1000) == 330)
X = [250, 251, 249, 250, 252, 248, 250, 251, 249, 250]; k = F.kontrol_grafigi(X, 250, 9); d("kontrol grafiği: olağan", k["kararli"] and k["cpk"] > 1, k); d("tek kötü gün bulundu", F.kontrol_grafigi(X + [230] + X)["disarida"] == [10]); d("yavaş kayma bulundu", F.kontrol_grafigi(X + [252, 253, 252, 253, 252, 253, 252, 253, 252])["kayma"], F.kontrol_grafigi(X + [252, 253, 252, 253, 252, 253, 252, 253, 252])); d("az ölçümle konuşmaz", patlar(F.kontrol_grafigi, [1, 2, 3]))
# kaldığı yerden indirme
VERI = os.urandom(3_000_000); KES = [2]
class H(http.server.BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def do_GET(s):
        b = int(re.search(r"=(\d+)-", s.headers.get("Range", "bytes=0-"))[1]); v = VERI[b:]; s.send_response(206); s.send_header("Content-Length", str(len(v))); s.end_headers()
        if KES[0]: KES[0] -= 1; s.wfile.write(v[:900_000]); s.connection.close(); return
        s.wfile.write(v)
sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=sv.serve_forever, daemon=True).start(); t = Path(tempfile.mkdtemp())
import time; _s = time.sleep; S.time.sleep = lambda n: None; S.indir_buyuk("http://127.0.0.1:%d/a" % sv.server_port, t / "a.bin", lambda m: None); S.time.sleep = _s; d("iki kez kopan indirme kaldığı yerden bitti, dosya aynı", hashlib.sha256((t / "a.bin").read_bytes()).digest() == hashlib.sha256(VERI).digest())
if S.godot():
    k = t / "oyun"; (k / "testler").mkdir(parents=True); (k / "project.godot").write_text('config_version=5\n[application]\nconfig/name="D"\nrun/main_scene="res://a.tscn"\nconfig/features=PackedStringArray("4.7")\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n'); (k / "puan.gd").write_text("class_name Puan\nstatic func ekle(p: int, n: int) -> int:\n\treturn p + n\n"); (k / "a.gd").write_text("extends Node2D\n"); (k / "a.tscn").write_text('[gd_scene load_steps=2 format=3]\n[ext_resource type="Script" path="res://a.gd" id="1"]\n[node name="A" type="Node2D"]\nscript = ExtResource("1")\n')
    T = "extends SceneTree\nfunc _init() -> void:\n\tvar h := 0\n\tif load(\"res://puan.gd\").ekle(2, 3) != 5: h += 1\n\tquit(h)\n"; (k / "testler/puan_test.gd").write_text(T); r = S.denetle(k / "project.godot"); d("oyunun kendi testi koştu", r[0] and "puan_test.gd" in r[1], r); (k / "puan.gd").write_text("class_name Puan\nstatic func ekle(p: int, n: int) -> int:\n\treturn p - n\n"); r = S.denetle(k / "project.godot"); d("kural bozulunca oyun kapıdan geçmedi", r[0] is False and "puan_test" in r[1], r); (k / "testler/puan_test.gd").write_text("extends SceneTree\nfunc _init() -> void:\n\tvar x = null\n\tx.yok()\n\tquit(0)\n"); (k / "puan.gd").write_text("class_name Puan\nstatic func ekle(p: int, n: int) -> int:\n\treturn p + n\n"); d("test betiği çökerse «geçti» sayılmaz", S.denetle(k / "project.godot")[0] is False)
if S.dotnet():
    ad = S.csharp_iskelet(t / "u", "Fırın Sayacı"); r = S.denetle(t / "u" / (ad + ".csproj")); d("Türkçe adlı program derlendi", ad == "FirinSayaci" and r[0], r); (t / "u/Program.cs").write_text("int x = 5;\n"); d("kullanılmayan değişken uyarısı bile kapıdan geçmez", S.denetle(t / "u" / (ad + ".sln"))[0] is False)
if S.hazir("guvenlik"):
    p = t / "p"; p.mkdir(); (p / "requirements.txt").write_text("jinja2==2.4.1\n"); r = S.guvenlik(p / "requirements.txt"); d("eski parçadaki bilinen açık bulundu", r[0] is False and "jinja2" in r[1].lower(), r); (p / "requirements.txt").write_text("olmayan-paket-xyz>=1\n"); r = S.guvenlik(p / "requirements.txt"); d("denetlenemeyen parça «temiz» sayılmaz", r[0] is None, r)
if S.hazir("bilim"): d("SMILES kapısı", S.smiles_denetle(["CCO", "C1CC", "c1ccccc1"]) == ["C1CC"], S.smiles_denetle(["CCO", "C1CC"]))
Z = os.environ.get("ZIM", "/tmp/ek/chem.zim")
if Path(Z).is_file():
    if not S.py("vikipedi").is_file(): S._pip("vikipedi")
    q = V.ara("Acaba suyun kaynama noktası neden yüksekliğe göre değişir ve bu nasıl olur?", 4, zim=Z); d("cümle hâlinde soru da sonuç getirir", len(q) >= 2, q)
    i = V._kos("denetle", zim=Z); d("Vikipedi dosyası sağlam", i["saglam"] and i["madde"] > 100, i); a = V.ara("su kaynama noktası", 4, zim=Z); d("Türkçe arama", len(a) >= 2 and all(len(x[1]) > 40 for x in a), a); o = V.oku(a[0][0], zim=Z); d("madde okundu, HTML kalmadı", len(o["metin"]) > 400 and "<" not in o["metin"][:2000], o["metin"][:300]); print("  ", a[0][0], "·", a[0][1][:120]); d("olmayan madde", V.oku("qqxzzqy", zim=Z)["metin"] == "")
if "--ag" in sys.argv and S.hazir("bilim"):
    f = t / "x.py"; f.write_text("from bilim_kit import *\na = arxiv_ara('attention is all you need', 3); assert a and a[0]['id'], a\nx = arxiv_tex('1706.03762'); assert 'softmax' in x; f = formuller(x); assert f; print('TAMAM', len(a), len(x), len(f))\n"); r = S.calistir("bilim", f); d("arXiv: arama ve ham LaTeX", r[0] == 0 and "TAMAM" in r[1], r)
print("SONUÇ:", "HATASIZ" if not hata else "HATA %d" % hata, "(%d ✔)" % ok); sys.exit(bool(hata))
