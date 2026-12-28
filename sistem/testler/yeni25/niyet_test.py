"""2.9.25 — niyet: ham söz işten önce anlaşılır; sırayı program tutar (sahte model)."""
import json, os, sys, tempfile
from types import SimpleNamespace as N
os.environ["BILGIN_EKIP_KOK"] = tempfile.mkdtemp()
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "bilgin-ekip", "program"))
from bilgin_ekip import niyet as T
h = 0
def k(ad, ok, *e):
    global h
    print("✔" if ok else "✘", ad, *(() if ok else e)); h += not ok
class M:
    def __init__(s, *c): s.c, s.g = list(c), []
    def sohbet(s, m, **kw): s.g.append(m); x = s.c.pop(0) if s.c else {}; return N(icerik=x if isinstance(x, str) else json.dumps(x, ensure_ascii=False))
A = {"istenen": "Un takibi istiyor", "yapacagim": ["tablo"], "yapmayacagim": [], "bitti": "kalan görünür", "bilinmeyen": []}
r = T.anla("bana un takibi yap", M(A)); k("sade söz: soru yok, tek çağrı", r["sorular"] == [] and r["istenen"] == A["istenen"], r)
m = M(A, dict(A, vazgectigi=["6.30", "7"], istenen="Sabah 8'de hatırlat")); r = T.anla("Sabah 6.30, 7 gibi, hatta 8'e hatırlat", m); k("atlanan sayı bir kez geri çevrildi", len(m.g) == 2 and "6.30" in m.g[1][1]["content"] and r["atlanan"] == [], r)
m = M(A, dict(A, yapmayacagim=["silmeyeceğim"])); r = T.anla("eski dosyaları silme sadece listele", m); k("«silme» atlanamaz", len(m.g) == 2 and r["yapmayacagim"], r)
m = M(A, A); r = T.anla("eski dosyaları silme", m); k("yine atlarsa kayda geçer, sonsuz dönmez", len(m.g) == 2 and r["atlanan"], r)
k("«elma, dolma, okuma» olumsuz sanılmaz", not [s for s in ("elma ve dolma al", "okuma listesi yap", "çalışma saatlerini yaz", "ekmek yapma saatini yaz") if T.OLUMSUZ.search(s) and "yapma" not in s])
B = dict(A, bilinmeyen=["hangi müşteriler", "renk", "nereye", "ne zaman"])
E_ = lambda s: {"sor": True, "soru": s}
r = T.anla("bana takip yap", M(B, E_("Hangi müşterileri yazayım?"), {"sor": False, "sectigim": "mavi"}, E_("Kâğıda mı basacaksın?"), E_("x?"))); k("en çok iki soru; kolay değişeni kendi seçti", len(r["sorular"]) == 2 and "mavi" in r["sectigim"], r)
r = T.anla("bana takip yap", M(dict(A, bilinmeyen=["tür"]), dict(E_("CSV mi xlsx formatı mı olsun?"), sectigim="Excel"))); k("teknik soru sorulmaz", not r["sorular"] and "Excel" in r["sectigim"], r)
r = T.anla("bana takip yap\n\n%s x\nCevabım: y" % T.CEVAP, M(dict(A, bilinmeyen=["tür"]))); k("cevaptan sonra yeniden soru sorulmaz", not r["sorular"], r)
r = T.anla("bana takip yap", M(dict(A, bilinmeyen=["kim"]), E_("Kimler?")), sorabilir=False); k("soramadığı yerde seçimini yazar", not r["sorular"] and "Kimler" in r["sectigim"][-1], r)
k("bozuk cevapta iş sürer", T.anla("bana takip yap", M("olmadı")) is None)
r = T.anla("Bana haftalık un takibi için bir Excel dosyası hazırla", M(dict(A, istenen="Un takibi istiyor. Başka ayrıntı (kaç hafta) söylemedi.", yapacagim=["Sadece bu isteği not ettim; henüz dosya oluşturmadım.", "Tabloyu hazırlayacağım"], yapmayacagim=["Henüz hiçbir şey yapmadım; dosya oluşturma işini şimdi başlatmıyorum."], bitti="ölçüt belirsiz"))); k("iş 251: durum bildirimi plana karışmaz, istemediği uydurulmaz", r["yapacagim"] == ["Tabloyu hazırlayacağım"] and r["yapmayacagim"] == [] and r["bitti"] == "" and r["istenen"] == "Un takibi istiyor.", r)
y = T.soru_yazisi({"istenen": "Un takibi istiyorsun.", "sorular": ["Kaç çeşit un var?"]}); k("telefonda görülen söz kısa", y.startswith("Şunu anladım: Un") and "bir şey soracağım" in y and len(y) < 200, y)
k("hangi işte", T.gerekli({"metin": "bana un takibi yap"}) and not T.gerekli({"metin": "SABAH BÜLTENİ: a b c"}) and not T.gerekli({"metin": "a b c", "_sinav": 1}) and not T.gerekli({"metin": "a b c", "tur": "sohbet"}))
k("yalnız telefondaki sohbet sorar", T.sorulur_mu({"kim": "Egemen · furkan"}) and T.sorulur_mu({"kim": "Gece denemesi · Egemen"}) and not T.sorulur_mu({"kim": "Zamanlanmış görev · x"}) and not T.sorulur_mu({}))
print("HATASIZ" if not h else "HATA %d" % h); os._exit(h > 0)
