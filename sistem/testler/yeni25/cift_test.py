"""2.9.3 + Depo 2.5.8: aynı anda iki iş — kullanıcının işi beklemez, Egemen'in kendi işi bırakılmaz (yol verir), ekran isteyen iş tek başına, kayıt karışmaz."""
import os, sys, tempfile, threading, time
from pathlib import Path
from types import SimpleNamespace as N
KD, KE = Path(tempfile.mkdtemp()), Path(tempfile.mkdtemp()); [(KD / x).mkdir() for x in (".sistem", "uyevt")]; (KD / ".bilgin-depo").write_text('{"kimlik":"d"}'); os.environ.update(DEPO_KOK=str(KD), DEPO_DENEME="1", DEPO_GIZLI_DOSYA=str(KD / "gizli.json"), DEPO_UYE_VT=str(KD / "uyevt"), DEPO_PG_AYAR=str(KD / "yok.json"), BILGIN_EKIP_KOK=str(KE)); R = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R), str(R / "bilgin-ekip/program")]
from depo import ayar as DA, vt, ekip as EP
vt.ac()
EP.tablolar(); EP._uyandir_arka = lambda: None
from bilgin_ekip import ayar, cikti, gelisim as G, guncelle as GU, hedef as H, isci as I, oncelik as O, surec, telegram as T, zamanli as Z
ayar.klasorleri_hazirla(); hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:1200], flush=True)
isci_ = EP.eslestir(EP.eslestirme_kodu_uret(), "Asıl", "AA:BB:CC:DD:EE:FF", "127.0.0.1", {}); ic = vt.tek("SELECT * FROM ekip_isci LIMIT 1")
class Dp:
    def al(s, yalniz=None, bekle=0, kisi=False, bak=False, haric=()): return EP.sonraki_is(ic, yalniz, kisi, bak, haric)
    def olay(s, i, m, t="adim", v=None): return bool(EP.olay_yaz(ic, i, t, m, v).get("iptal"))
    def bitir(s, i, *a): EP.bitir(ic, i, *a)
    def is_durumu(s, i): return EP.is_al(i)
    def nabiz(s, b): return EP.nabiz(ic, "2.9.3", b)
    def dosya_gonder(s, *a): pass
x = I.Isci.__new__(I.Isci); x._dur = threading.Event(); x.sohbet_ayri = True; x.model_yonet = False; x.sohbette = x.calisan = x.calisan_tur = None; x.model_durum = "hazır"; x.depo = Dp(); x.sunucu = N(birakildi=False); x.model = None; x._deneme = None
for a in ("model_ac", "_anayasa", "_saglam", "_canli_indir", "bekleyen_sonuclari_gonder", "_programi_koru", "_ekrani_izle", "_yapilanlar", "sohbet_dongusu", "_nabiz_dongusu"): setattr(x, a, lambda *a_, **k_: True)
x._hemen = lambda i: None; x._iyilestirmeler = lambda: False; x.bilgi = lambda: {"ozellik": {"cift_is": True}}; I.uyku_engelle = lambda a: None
ayar.gizli_oku = lambda *a: "x"; ayar.goc = lambda: []; I.Kilit = lambda: N(al=lambda: True); T.Kanal = lambda *a: N(baslat=lambda: False); T.is_bitti = lambda *a: None; Z.denetle = lambda d_: None
G.hemen = lambda s: False; G.uygun = lambda s: False; G.not_al = lambda i: None; H.tohum = lambda: 0; H.sira = lambda s: False; GU.suruyor = lambda: False
IZ, EN = [], []; O.EN_UZUN = 60
def is_(i, b):      # sahte motor: 12 adım; her adımdan önce modele «sorar» (Vekil gibi yol verir)
    IZ.append(("bas", i["id"], time.time())); u = 0
    for n in range(24 if "uzun" in i["metin"] else 8):
        O.yol_ver(b); EN.append((i["id"], O.var(), b.gece_denemesi)); time.sleep(.12)
        if b.iptal or b.olay("adım %d" % n): return {"durum": "iptal", "sonuc": "bırakıldı", "dogrulama": "", "dogrulama_gecti": False}
    IZ.append(("bit", i["id"], time.time(), round(getattr(b, "durakladi", 0), 1), surec.birakildi())); return {"durum": "teslim", "sonuc": "tamam %d" % i["id"], "dogrulama": "", "dogrulama_gecti": True}
x._asil_is = is_; x.nabiz = lambda: I.Isci.nabiz(x)
E = EP.is_ekle("uzun deneme işi: tablo hazırla", "otomatik", "Gece denemesi 1"); threading.Thread(target=x.calis, daemon=True).start()
def bek(i, sn=30, dur=("teslim", "iptal", "cevap", "basarisiz")):
    t = time.time()
    while time.time() - t < sn and EP.is_al(i)["durum"] not in dur: time.sleep(.05)
    return EP.is_al(i)["durum"]
bek(E, 5, ("calisiyor",)); time.sleep(.6); x.nabiz(); d("Depo ikinci işi biliyor", x.cift_is and x._mesgul)
t = time.time(); K1 = EP.is_ekle("yarınki ekmek siparişini yazıya dök", "otomatik", "Furkan"); s1 = bek(K1); g1 = time.time() - t
b1 = next(z for z in IZ if z[:2] == ("bas", K1)); d("kullanıcının işi %.1f sn'de başladı" % (b1[2] - t), s1 == "teslim" and b1[2] - t < 2.5, (s1, IZ))
d("kendi işi bırakılmadı, sürdü ve bitti", bek(E) == "teslim", IZ); bE = next(z for z in IZ if z[:2] == ("bit", E)); d("yol verdi: aynı anda modele sormadı", not [z for z in EN if z[0] == E and z[1]] and bE[3] >= .7, (bE, len(EN)))
d("bittiğinde kayıtlar temiz", x.ikinci is None and not O.var() and not surec.ISLER, (x.ikinci, surec.ISLER))
E2 = EP.is_ekle("uzun ikinci deneme işi", "otomatik", "Gece denemesi 2"); bek(E2, 5, ("calisiyor",)); time.sleep(.5); K2 = EP.is_ekle("ekrandaki pencereleri düzenle", "otomatik", "Furkan"); s2 = bek(K2)
d("ekran isteyen iş tek başına: deneme bırakılır", s2 == "teslim" and EP.is_al(E2)["durum"] in ("iptal", "bekliyor", "basarisiz"), (s2, EP.is_al(E2)["durum"], IZ))
K3 = EP.is_ekle("uzun rapor yaz", "otomatik", "Furkan"); bek(K3, 5, ("calisiyor",)); time.sleep(.4); K4 = EP.is_ekle("kısa mektup yaz", "otomatik", "Furkan"); s4 = bek(K4); d("kullanıcının iki işi birlikte yürür", s4 == "teslim" and EP.is_al(K3)["durum"] == "calisiyor", (s4, EP.is_al(K3)["durum"]))
K5 = EP.is_ekle("kısa liste yaz", "otomatik", "Furkan"); bek(K5, 5, ("calisiyor",)); time.sleep(.2); EP.iptal(K5, "Furkan"); d("biri bırakılınca öteki sürer", bek(K5, 8) == "iptal" and bek(K3) == "teslim", (EP.is_al(K5)["durum"], EP.is_al(K3)["durum"]))
class B: iptal = False
b1, b2 = B(), B(); surec.ISLER[:] = [b1, b2]; b2.iptal = True; surec.BU.b = b1; a = surec.birakildi(); surec.BU.b = b2; c = surec.birakildi(); surec.BU.b = None; d("dış program yalnız kendi işiyle kapanır", not a and c)
x._dur.set(); time.sleep(.7)
y = "".join("satır %d\n" % i for i in range(1300)); mk = lambda k: {"messages": [{"role": "assistant", "tool_calls": [{"id": "1", "function": {"name": "bash", "arguments": __import__("json").dumps({"command": k})}}]}, {"role": "tool", "tool_call_id": "1", "content": y}]}
for k, u in (("[Console]::OutputEncoding=[Text.Encoding]::UTF8; Get-Content \"E:\\a\\b.kt\"", 0), ("$f=\"E:\\a.kt\"; Get-Content $f -Raw", 0), ("cat a.py", 0), ("Get-Content a.txt; python -m pytest", 1), ("npm test", 1), ("gradle.bat assembleDebug; Get-Content log.txt", 1)): d("okuma kırpılmaz: " + k[-40:] if not u else "uzun çıktı özetlenir: " + k[:30], cikti.mesajlari_kisalt(mk(k), str(KE / "c")) == u)
print("HATASIZ" if not hata else "HATA %d" % hata); os._exit(bool(hata))
