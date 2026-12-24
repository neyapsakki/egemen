"""Kanun arşivi, sunucu bölümü: sayfa kapısı, sohbet, telefon, iş eki. Önce: arac/sunucu.sh basla [pg]. (Deneme Depo'sunun arşivi /tmp/dt/kanun-arsivi.db)"""
import json, os, re, sys, tempfile, time
from pathlib import Path
KOK = Path(tempfile.mkdtemp(prefix="kanuns_")); os.environ.update(BILGIN_EKIP_KOK=str(KOK), no_proxy="127.0.0.1,localhost", DEPO_KANUN="/tmp/dt/kanun-arsivi.db"); B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(B, "../../bilgin-ekip/program")); sys.path.insert(0, os.path.join(B, "../.."))
import httpx
from bilgin_ekip import depo as DP
from depo import kanun as K
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:900], flush=True)
(KOK / "ayar.json").write_text(json.dumps({"depo": {"internet": "http://127.0.0.1:5800", "yerel": ""}})); c = httpx.Client(base_url="http://127.0.0.1:5800", timeout=90); X = {"X-Depo": "1"}; c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"})
H = {"Authorization": "Bearer " + c.post("/api/egemen/cihaz", json={"ad": "Tel"}, headers=X).json()["anahtar"]}; g = lambda q="": c.get("/api/kanun" + q).json()
def web(m, o="k1"): return c.post("/api/jarvis/sor", json={"metin": m, "oturum": o}, headers=X).json()
j = g(); d("boş arşiv sayfası", j["ok"] and len(j["liste"]) == len(K.LISTE) and not j["konular"], str(j)[:300]); d("boşken madde sorusu dürüst", "inmedi" in web("iş kanunu madde 17")["cevap"]); d("girişsiz kapalı", httpx.get("http://127.0.0.1:5800/api/kanun").status_code in (302, 303, 401, 403) or not httpx.get("http://127.0.0.1:5800/api/kanun").json().get("ok"))
dp = DP.Depo(); dp.eslestir(c.post("/api/ekip/kod", headers=X).json()["kod"], {"mac": "aa:bb:cc:dd:ee:06", "ip": "192.168.1.62"}); dp.nabiz({"surum": "2.5.7", "bilgi": {}})
m = web("işten çıkarıldım haklarım ne")["mesaj_id"]; i = dp.al(); i = i.get("is") or i; y = json.loads(i["metin"]); d("arşiv yokken yapay zekâ uyarılır", "arşivi daha inmedi" in y["sistem"] and "dayanak" not in y, y["sistem"][-300:]); dp.bitir(i["id"], "teslim", "Kesin değil ama ihbar tazminatı olabilir.")
pdf = open(os.path.join(B, "fikstur_kanun", "is.pdf"), "rb").read(); r = c.post("/api/kanun?pdf=4857", content=pdf, headers=X).json(); d("az maddeli belge reddedilir (en az 100)", not r["ok"] and "eksik" in r["hata"], r)
def belge(no, ek):
    n = max([K.LISTE[no][3]] + [int(a) for a in ek]) + 2; return {"ust": "%s Kanun Numarası : %d" % (K.LISTE[no][1].upper(), no), "maddeler": [{"no": str(q), "baslik": ek.get(str(q), ("Dolgu", ""))[0], "bolum": "", "metin": ek.get(str(q), ("", "Dolgu hükmü."))[1], "dipnot": ""} for q in range(1, n)]}
K.kaydet(4857, belge(4857, {"17": ("Süreli fesih", "İş sözleşmesi feshinde bildirim süresi altı aydan az çalışan için iki haftadır."), "41": ("Fazla çalışma ücreti", "Fazla çalışma ücreti yüzde elli yükseltilir; çalışma haftada kırkbeş saattir."), "53": ("Yıllık izin", "İzin ondört gündür.")}), "x"); K.kaydet(6098, belge(6098, {"342": ("Güvence", "Kira güvence bedeli üç aylık kira bedelini aşamaz."), "344": ("Kira bedelinin belirlenmesi", "Kira bedel artışı tüketici fiyat endeksi ortalamasını geçemez.")}), "y"); K.kaydet(2709, belge(2709, {"20": ("A. Özel hayatın gizliliği", "Herkes özel hayatına saygı gösterilmesini isteme hakkına sahiptir."), "21": ("Konut dokunulmazlığı", "Kimsenin konutuna dokunulamaz; arama hâkim kararıyladır.")}), "z")
j = g(); d("dolu arşiv", sum(1 for x in j["liste"] if x["sayi"]) == 3 and len(j["konular"]) > 5, len(j["konular"])); d("konu sayfası", len(g("?konu=%d" % j["konular"][0]["id"])["maddeler"]) >= 1); d("madde sayfası", g("?no=2709&madde=20")["madde"]["sonra"] == "21"); d("kanun sayfası", g("?no=4857")["kanun"]["kisa"] == "İş Kanunu" and len(g("?no=4857")["maddeler"]) > 100); d("arama", g("?ara=fazla mesai")["sonuc"][0]["no"] == "41"); d("olmayan madde", not g("?no=2709&madde=999")["ok"])
s = web("Anayasa 20. madde"); d("sohbette madde hemen", s["beyin"] == "komut" and "saygı gösterilmesini" in s["cevap"] and "https://" in s["cevap"] and "#kanun/2709/20" in s["cevap"], s)
s = web("Kira zammı en fazla ne kadar olabilir?", "k2"); i = dp.al(); i = i.get("is") or i; y = json.loads(i["metin"]); d("soruyla resmî madde gider", "RESMÎ metin" in y["sistem"] and [6098, "344"] in y["dayanak"], y.get("dayanak")); dp.bitir(i["id"], "teslim", "Artış %25'i geçemez (Türk Borçlar Kanunu m. 344).")
c.get("/api/jarvis/durum?oturum=k2"); al = c.get("/api/jarvis/durum?oturum=k2&mesajlar=1").json()["mesajlar"][-1]["metin"]
d("cevap metinle karşılaştırıldı: dayanak + uydurma oran uyarısı", "Dayanak" in al and "%25" in al.split("Dayanak")[-1] and "güvenmeyin" in al, al[-900:])
import threading; o = {}
def tel(q): o["c"] = c2.post("/v1/chat/completions", json={"model": "egemen", "messages": [{"role": "user", "content": q}]}, headers=H).json()["choices"][0]["message"]["content"]
c2 = httpx.Client(base_url="http://127.0.0.1:5800", timeout=90); tel("iş kanunu madde 53"); d("telefonda madde", "ondört gün" in o["c"], o); t = threading.Thread(target=tel, args=("Haftada kaç saat çalışılır, kanuna göre fazla mesai nasıl ödenir?",)); t.start(); i = None
for _ in range(60):
    i = dp.al(); i = (i or {}).get("is") or (i if (i or {}).get("id") else None)
    if i: break
    time.sleep(.2)
dp.bitir(i["id"], "teslim", "Haftada 45 saati aşan çalışma fazla çalışmadır, yüzde 50 fazlası ödenir (İş Kanunu m. 41)."); t.join(60); d("telefonda kanun sorusu: dayanaklı, uyarısız", "#kanun/4857/41" in o["c"] and "⚠" not in o["c"], o)
s = web("Ev sahibinden depozitoyu geri istemek için ihtarname hazırla", "k3"); i = dp.al(); i = (i or {}).get("is") or i; d("ihtarname önce iş olur", "dayanak" not in json.loads(i["metin"])); dp.bitir(i["id"], "teslim", "[[İŞ]] Depozitonun iadesi için ihtarname hazırla"); c.get("/api/jarvis/durum?oturum=k3"); i = dp.al(); i = (i or {}).get("is") or i
e = c.get("/api/ekip/is/%d" % i["id"]).json()["is"]; d("ihtarname işine kanun maddeleri dosya olarak gider", [q["ad"] for q in e["ekler"]] == ["kanun-maddeleri.txt"] and "resmî metindir" in e["metin"], (e["metin"], e["ekler"]))
c.post("/api/ekip/is/%d/iptal" % i["id"], headers=X); r = c.post("/api/kanun", json={"islem": "ekle", "no": "abc"}, headers=X).json(); d("yanlış numara söylenir", not r["ok"] and "numarasını" in r["hata"], r); r = c.post("/api/kanun", json={"islem": "cikar", "no": 4857}, headers=X).json(); d("hazır kanun çıkarılamaz", not r["ok"])
dg = [x for x in c.get("/api/dugme").json().get("liste", []) if x["ad"] == "kanun"] if c.get("/api/dugme").status_code == 200 else None; d("aç / kapat düğmesi var", dg is None or dg and dg[0]["acik"], dg)
h = []; T = [threading.Thread(target=lambda: h.append(httpx.get("http://127.0.0.1:5800/api/kanun?ara=kira", cookies=c.cookies, timeout=60).json()["ok"])) for _ in range(50)]; t0 = time.time(); [q.start() for q in T]; [q.join() for q in T]; d("50 kişi aynı anda arar", len(h) == 50 and all(h), len(h)); print("   50 eşzamanlı arama %.1f sn" % (time.time() - t0))
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
