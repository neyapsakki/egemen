"""1.0.48: «haberleri ara» tarayıcıda «haberler» arar; arama yeri (Google, Yandex) ve tarayıcı uygulaması ayrı seçilir. /tmp/deneme.apk /tmp/grok.apk"""
p_ = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "indir_ortak.py"); __file__ = p_; exec(compile(open(p_, encoding="utf-8").read(), p_, "exec"))
from urllib.parse import unquote
def on(): return re.findall(r"topResumedActivity=.*? ([\w.]+)/", sh("dumpsys activity activities"))
def s(m, sn=15): c = soyle(m, sn); time.sleep(2); print("SNC not:", m, "→", (c or "")[:200].replace("\n", " / "), "| önde", on(), flush=True); return c or ""
def sayfa(): return unquote(next((q["t"] for q in agac_() if q["t"].startswith("SAYFA:")), "")).replace("+", " ")
try:
    adb("install", "-r", "/tmp/grok.apk"); kurulum(); yay("--es ayar sesli --ez v false"); yay("--es ayar beyin --ez v false"); ana()
    y = s("KUCUK Tarayıcımı Ornek Compose yap"); d("tarayıcı seçildi", "Ornek Compose" in y, y); y = s("Haberleri ara"); gor("haber"); p = sayfa(); d("Google'da «haberler» arandı, haber sitesi açılmadı", "google.com/search?q=haberler" in p and "news.google" not in p, p); d("yanıt", "haberler" in y and "Google'da" in y, y)
    y = s("Çankırı haberlerini ara"); p = sayfa(); d("konulu haber", "Çankırı haberleri" in p, p); y = s("Yandex'te kek tarifi ara"); gor("yandex"); p = sayfa(); d("bir kerelik Yandex", "yandex.com.tr/search" in p and "kek tarifi" in p, p); y = s("Un fiyatlarını ara"); p = sayfa(); d("sonraki yine Google", "google.com/search" in p and "un fiyat" in p.lower(), p)
    y = s("Altın fiyatlarını ara"); p = sayfa(); d("altın fiyatları tarayıcıda arandı", "google.com/search" in p and "ltın fiyat" in p, (y, p))
    y = s("Arama motorumu seç"); gor("sec"); d("seçenek sordu", "nerede yapayım" in y, y); bas2("Yandex"); time.sleep(1); y = s("Haberleri ara"); gor("yandexhaber"); p = sayfa(); d("artık Yandex'te arıyor", "yandex.com.tr/search" in p and "haberler" in p, p); y = s("Google'da un fiyatları ara"); p = sayfa(); d("Google denince Google", "google.com/search" in p, p)
    y = s("Firefox'ta kek tarifi ara"); d("olmayan tarayıcıyı söyledi", "Firefox" in y and "yok" in y, y); y = s("Chrome'da kek tarifi ara"); time.sleep(3); gor("chrome"); d("o tarayıcıda açıldı", any("chrome" in q for q in on()), on()); bas2("✕"); ana()
    ayar(); ayarda("Hangi tarayıcı uygulaması", dokun=False); x = ayarda("Nerede aransın", dokun=False); gor("ayar"); u = yz(); sh("input swipe 540 1500 540 1000 300"); time.sleep(1); gor("ayar1"); u += yz(); d("ayarda iki ayrı seçim", x and any("Hangi tarayıcı uygulaması" in q for q in u) and "Yandex" in u and "DuckDuckGo" in u, u[:40]); ayarda("Google", tam=True); time.sleep(1.5); gor("ayar2"); ana(); y = s("KUCUK Son dakika haberlerini ara"); p = sayfa(); d("ayardan Google'a döndü", "google.com/search?q=son dakika haberleri" in p, p)
except Exception: d("beklenmedik", False, traceback.format_exc()[-600:])
bitir_()
