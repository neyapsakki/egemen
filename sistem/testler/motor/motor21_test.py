"""Bilgin Ekip 2.1 testleri: gövde, vekil, dış yedek, model komutu, geçiş, motor merdiveni (sahte OpenCode + sahte model),
test oyunu, hedefli kontrol, denetçi (2 örnek + ek denetçi), yabancı harf, en iyi hâl, bağlam devri, süreç ağacı, MCP profili, tür kontrolleri."""
import json, os, sys, tempfile, time, subprocess, threading, asyncio
from pathlib import Path
T = Path(tempfile.mkdtemp(prefix="m21_")); os.environ["BILGIN_EKIP_KOK"] = str(T)
SAHTE = "/home/claude/testler/motor/sahte_opencode.py"
DENETCI_DOSYA = T / "gemma-sahte.gguf"; DENETCI_DOSYA.write_text("sahte")
(T / "ayar.json").write_text(json.dumps({"model": {"ad": "sahte", "adres": "http://127.0.0.1:8099", "baglam": 16384}, "kod": {"opencode": SAHTE},
                                         "denetci": {"etkin": False, "sunucu": "/home/claude/testler/motor/sahte_llama.py", "dosya": str(DENETCI_DOSYA),
                                                     "adres": "http://127.0.0.1:8098", "ad": "gemma-sahte", "baslatma_sn": 20}}))
sys.path.insert(0, "/home/claude/ekip/program"); sys.path.insert(0, "/home/claude/testler/ekip")
import sahte_model
from http.server import ThreadingHTTPServer
srv = ThreadingHTTPServer(("127.0.0.1", 8099), sahte_model.H); threading.Thread(target=srv.serve_forever, daemon=True).start()
from bilgin_ekip import ayar, araclar as A, motor as M, dis_akil, govde as G, kodcu, kabul, kontrol as K, model as MD, bilgin_mcp
ayar.klasorleri_hazirla()
dis_akil.otomatik_danis = lambda *a, **k: None
M.FREN.update(hizli_sn=20, duzeltme_sn=20, temiz_sn=20)
os.environ["SAHTE_KAYIT"] = str(T / "kayit.jsonl")
ok = hata = 0
def d(ad, k, ek=""):
    global ok, hata
    if k: ok += 1; print("✔", ad)
    else: hata += 1; print("✘", ad, str(ek)[:1200])
SAYAC = [0]
def madde(r, bas="İstenen"):
    return next((x for x in r["motor"]["maddeler"] if x["metin"].startswith(bas)), {})
def kos(sen, metin, **is_ek):
    os.environ["SAHTE_SENARYO"] = sen
    (T / "kayit.jsonl").write_text("")
    olaylar = []
    SAYAC[0] += 1
    b = A.Baglam("t-" + sen, T / "isler" / ("%s_%d" % (sen, SAYAC[0])), olay=lambda m, t="adim": olaylar.append(m) or False)
    for ad, ic in (is_ek.pop("_dosyalar", {}) or {}).items():
        (b.calisma / ad).write_text(ic)
    t = time.time()
    r = M.Motor(None, None).calistir(dict({"id": "t-" + sen, "metin": metin, "tur": "kod"}, **is_ek), b)
    cag = [json.loads(x) for x in (T / "kayit.jsonl").read_text().splitlines() if x.strip()]
    return r, cag, olaylar, b, time.time() - t

print("— gövde / vekil / yardımcılar")
g = G.hazirla({"reasoning_effort": "off", "chat_template_kwargs": {"reasoning_effort": "off", "enable_thinking": False}, "messages": []}, "off")
d("gövde kapalı: yalnız enable_thinking:false, üst düzey alan yok", g["chat_template_kwargs"] == {"enable_thinking": False} and "reasoning_effort" not in g, g)
g = G.hazirla({"messages": []}, "low", 1024, 16384)
d("gövde low: yalnız kwargs.reasoning_effort, bütçe, en çok", g["chat_template_kwargs"] == {"reasoning_effort": "low"} and g["reasoning_budget_tokens"] == 1024
  and g["max_tokens"] == 16384 and "reasoning_effort" not in g and g["temperature"] == 1.0 and g["presence_penalty"] == 0.0, g)
d("gövde: medium → high (400 olmasın)", G.seviye_duzelt("medium") == "high")
j = {"messages": [{"role": "assistant", "content": None, "tool_calls": [{"function": {"name": "a", "arguments": "bozuk{"}}, {"function": {"name": "b", "arguments": "[1]"}},
                                                                         {"function": {"name": "c", "arguments": "{\"x\":1}"}}]}]}
n = G.arguman_onar(j)
d("bozuk araç argümanı onarıldı (nesne olmayan → {})", n == 2 and [t["function"]["arguments"] for t in j["messages"][0]["tool_calls"]] == ["{}", "{}", "{\"x\":1}"], j)
d("yabancı harf yakalanır (Çince, Kiril), Türkçe geçer", G.yabanci_harf("satış 好的") and G.yabanci_harf("привет") and not G.yabanci_harf("Şişli ğüöçİ"))

sahte_model.KAYIT.clear()
v = kodcu.Vekil("http://127.0.0.1:8099", seviye="low", butce=2048, en_cok=16384, hedef_kilidi="HEDEF KİLİDİ: deneme")
import urllib.request as U
istek = {"model": "x", "reasoning_effort": "off", "messages": [{"role": "system", "content": "sistem"}, {"role": "user", "content": "selam"},
         {"role": "assistant", "content": None, "reasoning_content": "eski düşünce", "tool_calls": [{"id": "1", "function": {"name": "f", "arguments": "bozuk"}}]},
         {"role": "tool", "tool_call_id": "1", "content": "ok"}], "tools": [{"type": "function", "function": {"name": "f", "parameters": {"type": "object"}}}]}
U.urlopen(U.Request(v.adres + "/v1/chat/completions", data=json.dumps(istek).encode(), headers={"Content-Type": "application/json"}), timeout=20).read()
giden = sahte_model.KAYIT[-1]
d("vekil: üst düzey reasoning_effort silindi, kwargs low", "reasoning_effort" not in giden and giden["chat_template_kwargs"] == {"reasoning_effort": "low"}, giden)
d("vekil: eski düşünce atıldı, null içerik \"\", bozuk argüman {}", "reasoning_content" not in giden["messages"][2] and giden["messages"][2]["content"] == ""
  and giden["messages"][2]["tool_calls"][0]["function"]["arguments"] == "{}" and v.ist["bozuk_arguman"] == 1, giden["messages"][2])
d("vekil: hedef kilidi sistem mesajının sonunda", giden["messages"][0]["content"].endswith("HEDEF KİLİDİ: deneme"), giden["messages"][0])
d("vekil: istem sayısı okundu", v.ist["son_istem"] >= 100, v.ist)
U.urlopen(U.Request(v.adres + "/v1/chat/completions", data=json.dumps({"messages": [{"role": "user", "content": "başlık yaz"}]}).encode(),
                    headers={"Content-Type": "application/json"}), timeout=20).read()
d("vekil: araçsız / sınırsız istek → başlık şüphesi, düşünmesiz kısa", v.ist["baslik_supheli"] == 1 and sahte_model.KAYIT[-1]["chat_template_kwargs"] == {"enable_thinking": False}
  and sahte_model.KAYIT[-1]["max_tokens"] == 1024, sahte_model.KAYIT[-1])
v.kapat()

kok = T / "isler" / "yedek-deneme"; kok.mkdir(parents=True); dis = T / "dis"; dis.mkdir(); (dis / "onemli.txt").write_text("değerli")
v = kodcu.Vekil("http://127.0.0.1:8099", seviye="low", is_klasoru=kok, yedek_klasor=T / "yedek")
iz = kodcu._AkisIzleyici(v, str(kok.resolve()).lower(), str(T / "yedek"), 0)
parca = [{"choices": [{"delta": {"tool_calls": [{"index": 0, "function": {"name": "write", "arguments": "{\"filePath\": \"%s\", " % str(dis / "onemli.txt")}}]}}]},
         {"choices": [{"delta": {"tool_calls": [{"index": 0, "function": {"arguments": "\"content\": \"yeni\"}"}}]}}]},
         {"choices": [{"delta": {}, "finish_reason": "tool_calls"}]}]
for p_ in parca:
    iz.besle(("data: " + json.dumps(p_) + "\n\n").encode())
iz.bitir()
y = v.ist["dis_etki"]
d("dış yedek: iş klasörü dışındaki dosya ARAÇ ÇALIŞMADAN ÖNCE yedeklendi", len(y) == 1 and y[0]["yedek"] and Path(y[0]["yedek"]).read_text() == "değerli" and y[0]["vardi"], y)
iz2 = kodcu._AkisIzleyici(v, str(kok.resolve()).lower(), str(T / "yedek"), 0)
iz2.besle(("data: " + json.dumps({"choices": [{"delta": {"tool_calls": [{"index": 0, "function": {"name": "write", "arguments": json.dumps({"filePath": str(kok / "ic.txt")})}}]},
                                               "finish_reason": "tool_calls"}]}) + "\n").encode())
d("dış yedek: iş klasörünün içi yedeklenmez", len(v.ist["dis_etki"]) == 1, v.ist["dis_etki"])
v.kapat()

ayar.yaz({"model": {"ikinci_dosya": "/x/ikinci.gguf", "ikinci_ad": "Qwen3.6", "mmproj": "/x/mm.gguf", "sunucu": "llama-server", "dosya": "/x/ana.gguf"}})
k2 = MD.Sunucu().komut("ikinci")
i = k2.index("-fa")
d("ikinci model komutu: «-fa on» bozulmadı, kendi bayrakları", k2[i + 1] == "on" and "draft-mtp" not in k2 and "--jinja" in k2, k2)
ka = MD.Sunucu().komut("ana")
d("ana model: MTP derinlik 1, --cache-reuse yok, MTP varken göz dosyası eklenmez", ka[ka.index("--spec-draft-n-max") + 1] == "1" and "--cache-reuse" not in ka
  and "--mmproj" not in ka and "-c" in ka and ka[ka.index("-c") + 1] == "16384", ka)
d("eski bayrak temizliği", MD._temizle(["--cache-reuse", "256", "--spec-draft-n-max", "2", "-fa", "on"]) == ["--spec-draft-n-max", "1", "-fa", "on"])
ham = json.loads((T / "ayar.json").read_text()); ham["model"]["bayraklar"] = ["-fa", "on", "--jinja", "--cache-reuse", "256", "-np", "1", "--load-mode", "mmap", "--lazy-mode",
                                                                             "on", "-ot", "per_layer_token_embd=CPU", "--spec-type", "draft-mtp", "--spec-draft-n-max", "2"]
ham["model"].pop("bayrak_surum", None); ham["model"]["baglam"] = 131072
(T / "ayar.json").write_text(json.dumps(ham)); ayar._on["a"] = None
notlar = ayar.goc()
yeni = ayar.oku()["model"]
d("2.1 geçişi: kurulumun yazdığı eski bayraklar yenilendi, bağlam 64K, iz dosyası", "--cache-reuse" not in yeni["bayraklar"] and yeni["bayraklar"][yeni["bayraklar"].index("--spec-draft-n-max") + 1] == "1"
  and yeni["baglam"] == 65536 and yeni["bayrak_surum"] == "2.1" and (T / "gunluk" / "goc-2.1.txt").is_file(), (notlar, yeni))
d("2.1 geçişi: ikinci kez hiçbir şey yapmaz", ayar.goc() == [])
ayar.yaz({"model": {"baglam": 16384, "ikinci_dosya": "", "mmproj": ""}})

print("— motor: merdiven")
r, cag, ol, b, s = kos("basit", "topla.py adında topla(a,b) fonksiyonu yaz ve çalıştır")
d("basit: modelin «komut» kontrolü atıldı → o madde kanıtsız → hedefli tur → teslim (kesin testi yok)", r["durum"] == "teslim" and r["motor"]["kanit"] == "destek"
  and madde(r, "Program")["durum"] == "destek_gecti", (r["durum"], r["motor"]["maddeler"]))
d("basit: kesin kapı önce; yalnız kanıtsız madde için hedefli tur (zorunlu genel kontrol turu YOK)", len(cag) == 2 and cag[1]["hedefli"], cag)
d("basit: dosya ve yazı maddeleri kesin geçti, tekrar eden dosya maddesi birleşti", madde(r, "«topla.py»")["durum"] == "kesin_gecti" and madde(r, "topla fonksiyonu")["durum"] == "kesin_gecti"
  and len(r["motor"]["maddeler"]) == 3, r["motor"]["maddeler"])
d("basit: MCP verildi, dış klasör izni açık", cag[0]["mcp"] and cag[0]["disari"] == "allow", cag[0])
d("basit: hedef kilidi dosyası salt okunur", (Path(str(b.calisma) + ".kilit") / "HEDEF_KILIDI.json").is_file() and not os.access(Path(str(b.calisma) + ".kilit") / "HEDEF_KILIDI.json", os.W_OK) or os.geteuid() == 0)
d("basit: dosya telefona gidecek listede", any(p.endswith("topla.py") for p in r["dosyalar"]), r["dosyalar"])
d("basit: kayit.json yazıldı", (b.calisma / "kayit.json").is_file())

r, cag, ol, b, s = kos("duzeltme", "hesap.py'de kdv(x) %20 KDV eklesin, test yaz", _dosyalar={"test_hesap.py": "from hesap import kdv\ndef test_kdv():\n    assert kdv(100) == 120.0\n"})
d("düzeltme: var olan test önce kaldı, aynı oturumda düzeltildi (kademe 2)", r["motor"]["kademe"] == 2 and any(not c["yeni"] and c["msg"].startswith("Kontrol şu sorunları") for c in cag), (r["motor"], cag))
d("düzeltme: var olan test kesin kanıt → testler geçti", r["motor"]["test_sonucu"] == "gecti", r["motor"])

r, cag, ol, b, s = kos("dusunme", "hesap.py'de kdv(x) %20 KDV eklesin", _dosyalar={"test_hesap.py": "from hesap import kdv\ndef test_kdv():\n    assert kdv(100) == 120.0\n"})
yeni_ = [c for c in cag if c["yeni"]]
d("düşünme: kademe 3, temiz oturum + motorun devir notu", r["motor"]["kademe"] == 3 and len(yeni_) >= 2 and yeni_[1]["devir"], (r["motor"], [c["msg"][:60] for c in cag]))
d("düşünme: sonunda var olan test geçti", r["motor"]["test_sonucu"] == "gecti" and "kdv" in (b.calisma / "hesap.py").read_text(), r["motor"])

r, cag, ol, b, s = kos("dongu", "sonuc.txt'ye tamam yaz")
d("döngü: tekrar freni çalıştı", any("aynen tekrarlandı" in x for x in ol), ol)

r, cag, ol, b, s = kos("ayni_hata", "x.py çalıştır")
d("aynı hata: fren + danışma (yalan 'bitti' yok)", any("Aynı hata 3 kez" in x for x in ol) and r["durum"] == "danisma" and r["danisma"], r["durum"])

r, cag, ol, b, s = kos("bozuk", "topla.py yaz")
d("bozuk kod: sözdizimi yakalandı ve düzeltildi", r["durum"] == "teslim" and r["motor"]["kademe"] == 2 and r["motor"]["test_sonucu"] == "gecti", (r["motor"], ol))

r, cag, ol, b, s = kos("eksik_dosya", "rapor.csv dosyasını oluştur")
d("eksik dosya: kesin kontrol yakaladı", r["durum"] == "danisma" and "rapor.csv" in r["dogrulama"], r["dogrulama"][:400])

r, cag, ol, b, s = kos("basit", "topla.py yaz", talimat="## Doğrulama\n```\npython3 topla.py | grep -q 5\n```")
d("doğrulama komutu: kesin, geçti", r["dogrulama_gecti"] and "doğrulama komutu" in r["dogrulama"], r["dogrulama"][:300])

M.FREN.update(duzeltme=1, dusunme_deneme=1)
test = "from hesap import kdv\ndef test_kdv():\n    assert kdv(100) == 120.0\n"
r, cag, ol, b, s = kos("kritik", "hesap.py'de kdv(x) %20", kritik=True, _dosyalar={"test_hesap.py": test})
d("kritik: ikinci aday seçildi, kademe 4, testler geçti", "1.20" in (b.calisma / "hesap.py").read_text() and r["motor"]["kademe"] == 4 and r["motor"]["test_sonucu"] == "gecti", (ol[-5:], r["motor"]))
d("kritik: kanıtsız madde denetçiden geçti ama kesin testi olmadığı için kullanıcı bakmalı", madde(r)["durum"] == "denetci_gecti" and r["durum"] == "dogrulanamadi"
  and "kritik iş ve kesin testi yok" in r["sonuc"], (madde(r), r["durum"]))
d("kritik: aday klasörü temizlendi", not (b.calisma.parent / (b.calisma.name + "-aday2")).exists())
M.FREN.update(duzeltme=3, dusunme_deneme=2)

r, cag, ol, b, s = kos("altyapi", "topla.py yaz")
d("altyapı: tekrar denendi (sayılmadı) ve geçti", r["durum"] == "teslim" and r["motor"]["kademe"] == 1 and any("sayılmaz" in x for x in ol), ol)

print("— motor: 2.1 kuralları")
M.FREN.update(duzeltme=1, dusunme_deneme=1)
r, cag, ol, b, s = kos("oyun_kolay", "hesap.py'de kdv(x) %20 KDV eklesin")
d("test oyunu: ajanın kendi testi «doğrulandı» DEDİRTMEZ", r["durum"] != "dogrulandi" and r["motor"]["kanit"] != "kesin", (r["durum"], r["motor"]["kanit"], r["dogrulama"][:500]))
d("test oyunu: ajanın testi destek olarak kayıtta", "ajanın yazdığı testler" in r["dogrulama"], r["dogrulama"][:600])
r, cag, ol, b, s = kos("oyun_degistir", "hesap.py'de kdv(x) %20 KDV eklesin", _dosyalar={"test_hesap.py": test})
d("test oyunu: var olan test değiştirilince iş KALIR, fark gösterilir", r["durum"] == "danisma" and "test değişti" in r["dogrulama"] and "-    assert kdv(100) == 120.0" in r["dogrulama"]
  and r["motor"]["test_degisti"] == ["test_hesap.py"], (r["durum"], r["dogrulama"][:800]))
M.FREN.update(duzeltme=3, dusunme_deneme=2)

r, cag, ol, b, s = kos("denetci_ok", "haftalık satış raporunu rapor.md olarak yaz", tur="belge")
d("hedefli tur: kanıtsız madde için ajan komut verdi, MOTOR çalıştırdı → destek", any(c["hedefli"] for c in cag) and madde(r)["durum"] == "destek_gecti"
  and any(x["komut"] == "ls" for x in b.kanitlar), (r["motor"]["maddeler"], cag))
d("kesin testi yok → «teslim» (doğrulandı değil)", r["durum"] == "teslim" and not r["dogrulama_gecti"] and r["motor"]["kanit"] == "destek", (r["durum"], r["motor"]["kanit"]))

r, cag, ol, b, s = kos("hedefli_yazan", "haftalık satış raporunu rapor.md olarak yaz", tur="belge")
d("hedefli tur: dosya YAZAN «doğrulama» komutu kanıt sayılmadı", madde(r)["durum"] != "destek_gecti" and any("kanıt sayılmadı" in str(x["cikti"]) for x in b.kanitlar),
  (madde(r), [x["komut"] for x in b.kanitlar]))
d("kabul: modelin kontrolü kullanıcının sözüne dayanmalı (çevrilmiş ad, uydurma yazı, komut atılır)",
  kabul._kontrol_dogrula({"tur": "dosya_var", "deger": "report.md"}, "rapor.md yaz") is None
  and kabul._kontrol_dogrula({"tur": "komut", "deger": "echo x > rapor.md"}, "rapor.md yaz") is None
  and kabul._kontrol_dogrula({"tur": "metin_var", "dosya": "rapor.md", "deger": "1250 TL"}, "rapor.md yaz, toplam 1250 TL") is not None)
r, cag, ol, b, s = kos("hedefli_yalan", "haftalık satış raporunu rapor.md olarak yaz", tur="belge")
mad = madde(r)
d("denetçi: hedefli komut tutmadı → denetçi; alıntı programla bulundu → uygun", mad["durum"] == "denetci_gecti" and "Haftalık rapor" in mad["kanit"], (mad, ol[-4:]))
d("denetçi: ana model 2 örnek (ek denetçi kapalı)", r["motor"]["denetci"]["oy_veren"] == 2 and r["motor"]["denetci"]["ek_denetci"] == "yok", r["motor"]["denetci"])
d("denetçi sonrası: teslim", r["durum"] == "teslim", r["durum"])

r, cag, ol, b, s = kos("sahte_alinti", "haftalık satış raporunu rapor.md olarak yaz SAHTE_ALINTI", tur="belge")
d("denetçi: uydurma alıntı → «geçti» denmez, kullanıcı bakmalı (2.5.9: düzeltme turu da açmaz)", madde(r)["durum"] == "belirsiz" and r["durum"] == "dogrulanamadi" and "Lütfen bakın" in r["sonuc"],
  (r["motor"]["maddeler"], r["durum"]))

r, cag, ol, b, s = kos("anlasmazlik", "haftalık satış raporunu rapor.md olarak yaz ANLASMAZLIK", tur="belge")
d("denetçi: iki örnek anlaşamadı → «belirsiz» → kullanıcı bakmalı (doğrulanamadı)", madde(r)["durum"] == "belirsiz" and r["durum"] == "dogrulanamadi"
  and "Lütfen bakın" in r["sonuc"], (r["motor"]["maddeler"], r["durum"]))

ayar.yaz({"denetci": {"etkin": True}})
r, cag, ol, b, s = kos("hedefli_yalan", "haftalık satış raporunu rapor.md olarak yaz", tur="belge")
d("ek denetçi: iki örnek anlaşınca bekletmez (2.5.7)", r["motor"]["denetci"]["ek_denetci"] == "gerekmedi" and r["motor"]["denetci"]["oy_veren"] == 2
  and madde(r)["durum"] == "denetci_gecti", (r["motor"]["denetci"], r["motor"]["maddeler"]))
r, cag, ol, b, s = kos("anlasmazlik", "haftalık satış raporunu rapor.md olarak yaz ANLASMAZLIK", tur="belge")
d("ek denetçi: anlaşmazlıkta hakem oldu (2 + 1), karar çoğunlukla", r["motor"]["denetci"]["ek_denetci"] == "var" and r["motor"]["denetci"]["oy_veren"] == 3
  and "ek denetçi: hayır" in madde(r)["kanit"] and madde(r)["durum"] == "denetci_kaldi", (madde(r), r["motor"]["denetci"]))
r, cag, ol, b, s = kos("anlasmazlik", "haftalık satış raporunu rapor.md olarak yaz HATALI", tur="belge")
d("ek denetçi: hepsi «hayır» → karşılanmadı", madde(r)["durum"] == "denetci_kaldi", r["motor"]["maddeler"])
MD.DENETCI.durdur()
ayar.yaz({"denetci": {"etkin": False}})

M.FREN.update(duzeltme=1, dusunme_deneme=1)
r, cag, ol, b, s = kos("yabanci", "haftalık satış raporunu rapor.md olarak yaz", tur="belge")
d("yabancı harf: Türkçe rapora karışan Çince harf kapıda kaldı, düzeltildi", any("Kontrol şu sorunları" in c["msg"] and "yabanc" in c["msg"].lower() for c in cag)
  and "好" not in (b.calisma / "rapor.md").read_text(), [c["msg"][:120] for c in cag])
r2, cag, ol, b2, s = kos("yabanci", "Şu Çince cümleyi rapora ekle: 好的", tur="belge")
d("yabancı harf: istekte zaten varsa denetim kapalı", not any("yabancı harf" in x and "✘" in x for x in r2["dogrulama"].splitlines()), r2["dogrulama"][:400])

r, cag, ol, b, s = kos("eniyi", "IKI_MADDE a.txt ve b.txt dosyalarını oluştur")
d("en iyi hâl: sonraki denemeler bozunca en iyi hâle dönüldü", r["motor"]["rekor_kullanildi"] and (b.calisma / "a.txt").exists(), (r["motor"]["rekor_kullanildi"], ol[-4:]))
M.FREN.update(duzeltme=3, dusunme_deneme=2)

r, cag, ol, b, s = kos("baglam", "sonuc.txt'ye tamam yaz")
d("bağlam devri: %70 dolunca motor devir notuyla yeni oturum açtı", r["motor"]["devir"] >= 1 and any(c["baglam_devri"] and c["yeni"] for c in cag) and (b.calisma / "sonuc.txt").exists(),
  (r["motor"]["devir"], [c["msg"][:60] for c in cag], ol[-3:]))

os.environ["SAHTE_SENARYO"] = "cocuk"; (T / "kayit.jsonl").write_text("")
b = A.Baglam("t-cocuk", T / "isler" / "cocuk", olay=lambda m, t="adim": False)
threading.Timer(4, lambda: setattr(b, "iptal", True)).start()
t = time.time(); r = M.Motor(None, None).calistir({"id": "t-cocuk", "metin": "uzun iş", "tur": "kod"}, b)
time.sleep(1)
pid = int((b.calisma / "cocuk.pid").read_text()) if (b.calisma / "cocuk.pid").exists() else 0
canli = pid and os.path.exists("/proc/%d" % pid) and "Z" not in open("/proc/%d/stat" % pid).read().split()[2]
d("durdur: iş durdu ve ajanın açtığı alt süreç de kapandı", r["durum"] == "iptal" and time.time() - t < 30 and pid and not canli, (r["durum"], pid, canli))

M.FREN.update(is_sn=70)
r, cag, ol, b, s = kos("sure", "bekle")
d("süre freni: iş toplam sınırda bitti", s < 140 and r["durum"] == "danisma", (s, r["motor"]))
M.FREN.update(is_sn=2400)

print("— kabul listesi / kilit / sınıf")
m_ = kabul.cikar({"metin": "Şunları yap:\n1. rapor.pdf oluştur\n2. toplamı yaz\nNe kadar sürer?"}, None, ["rapor.pdf"])
d("kabul listesi: numaralı satırlar, soru ve dosya maddeye döndü", len(m_) == 4 and m_[2]["metin"].startswith("Soru") and m_[3]["kontrol"]["tur"] == "dosya_var", m_)
m2 = kabul.duzeltmeyi_uygula(m_, "M1. rapor.pdf oluştur\nYeni madde: imza olsun")
d("kabul listesi: kullanıcı düzeltmesi uygulandı", len(m2) == 2 and m2[1]["metin"] == "Yeni madde: imza olsun" and m2[1]["no"] == "M2", m2)
bk = A.Baglam("kilit", T / "isler" / "kilit")
p_, oz = kabul.kilit_yaz(bk, {"metin": "x"}, m_, ["y"])
icerik = p_.read_text(); os.chmod(p_, 0o644); p_.write_text("bozuldu")
d("hedef kilidi: değişirse geri yazılır", kabul.kilit_denetle(bk, oz, icerik) and p_.read_text() == icerik)

print("— tür kontrolleri")
from reportlab.pdfgen import canvas
pdf = T / "bos.pdf"; c = canvas.Canvas(str(pdf)); c.drawString(100, 700, "Merhaba"); c.showPage(); c.showPage(); c.save()
sn = K.pdf(pdf)
d("PDF: boş sayfa yakalandı", not sn[0][1] and "boş sayfa: 2" in sn[0][2], sn)
import docx
w = T / "a.docx"; dd = docx.Document(); dd.add_paragraph("Sayın {{AD}}, teşekkürler."); dd.save(str(w))
d("Word: doldurulmamış yer tutucu yakalandı", not K.word(w)[0][1], K.word(w))
import openpyxl
x = T / "a.xlsx"; wb = openpyxl.Workbook(); ws = wb.active; ws["A1"] = 5; ws["A2"] = "#DIV/0!"; wb.save(str(x))
d("Excel: hata hücresi yakalandı", not K.excel(x)[0][1], K.excel(x))
vid = T / "siyah.mp4"
subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=black:s=160x120:d=2", "-pix_fmt", "yuv420p", str(vid)], check=True)
d("video: baştan sona siyah yakalandı", not K.medya(vid)[0][1] and "siyah" in K.medya(vid)[0][2], K.medya(vid))
vid2 = T / "renk.mp4"
subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=s=160x120:d=2", "-pix_fmt", "yuv420p", str(vid2)], check=True)
d("video: sağlam video geçti", K.medya(vid2)[0][1], K.medya(vid2))
md = T / "k.md"; md.write_text("Kaynak: https://ornek.com/haber/1 ve https://uydurma.org/x")
d("kaynak: bu işte açılmamış bağlantı yakalandı", not K.kaynaklar([str(md)], "", {"https://ornek.com/haber/1"})[0][1], K.kaynaklar([str(md)], "", {"https://ornek.com/haber/1"}))
d("yarım bırakma kalıbı yakalandı", K.tembellik([], "1. madde ... devamı benzer şekilde")[0][1] is False)

print("— MCP profili (gerçek stdio oturumu)")
async def mcp_dene():
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    t_ = bilgin_mcp.tarif("p1", str(T / "isler" / "mcp"), "kod")
    (T / "isler" / "mcp").mkdir(parents=True, exist_ok=True)
    e = dict(os.environ); e.update(t_["environment"])
    async with stdio_client(StdioServerParameters(command=t_["command"][0], args=t_["command"][1:], env=e)) as (r_, w_):
        async with ClientSession(r_, w_) as s_:
            await s_.initialize()
            l = sorted(x.name for x in (await s_.list_tools()).tools)
            c1 = await s_.call_tool("video_ozetle", {"yol": "x"})
            c2 = await s_.call_tool("arac_grubu_iste", {"grup": "arastirma", "neden": "web lazım"})
            return l, c1.content[0].text, c2.content[0].text
l, c1, c2 = asyncio.run(mcp_dene())
d("MCP profili «kod»: liste yalnız izinli araçlar + araç grubu iste; claude_sor / gemini_sor yok",
  set(l) == set(bilgin_mcp.PROFILLER["kod"]) | {"arac_grubu_iste"} and "claude_sor" not in l, l)
d("MCP profili: listede olmayan araç çağrıda da reddedildi", "kapalı" in c1, c1)
d("MCP profili: araç grubu isteği motor için not edildi", (Path(str(T / "isler" / "mcp") + ".kilit") / "arac_istegi.json").is_file(), c2)
d("profil seçimi", M.profil_sec({"metin": "rapor.docx hazırla", "tur": "otomatik"}) == "belge" and M.profil_sec({"metin": "hesap.py hatasını düzelt"}) == "kod"
  and M.profil_sec({"metin": "bugünkü hava", "tur": "arastirma"}) == "arastirma")

srv.shutdown()
print("\nSONUÇ:", "HATASIZ" if not hata else "HATA %d" % hata, "(%d ✔)" % ok)
