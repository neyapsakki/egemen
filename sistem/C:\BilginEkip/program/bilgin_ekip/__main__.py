"""Komutlar (BilginEkip klasöründeki .cmd dosyaları bunları çağırır; elle yazmak gerekmez):

  python -m bilgin_ekip calis            işçiyi başlat (zamanlanmış görev bunu çalıştırır)
  python -m bilgin_ekip eslestir [KOD]   Depo'ya bağla (kod: Depo → Asistan → ··· → Asıl bilgisayarı bağla)
  python -m bilgin_ekip ayar-bul         bu bilgisayarda en hızlı model ayarını ölç ve kaydet
  python -m bilgin_ekip dene "iş"        Depo'suz deneme (onaylar ekrandan sorulur)
  python -m bilgin_ekip sinav [ad…]      sınav setini çalıştır, rapor yaz (Claude ile karşılaştırmak için)
  python -m bilgin_ekip durum            ayarlar, model, ekran kartı, bağlantı"""
import argparse
import json
import sys
import time

from . import SURUM, ayar


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(prog="bilgin_ekip", description="Bilgin Ekip %s" % SURUM)
    a = p.add_subparsers(dest="komut")
    a.add_parser("calis")
    e = a.add_parser("eslestir")
    e.add_argument("kod", nargs="?")
    a.add_parser("ayar-bul")
    a.add_parser("mtp-dene")      # 2.5: hızlandırıcının ileri tahmin sayısı
    d = a.add_parser("dene")
    d.add_argument("metin")
    d.add_argument("--tur", default="otomatik")
    d.add_argument("--evet", action="store_true", help="bütün onaylara evet (yalnız deneme klasöründe kullanın)")
    s = a.add_parser("sinav")
    s.add_argument("adlar", nargs="*")
    a.add_parser("durum")
    a.add_parser("gemini")
    a.add_parser("bulut-ac")
    a.add_parser("telegram-ac")
    a.add_parser("dis-akil-kur")
    a.add_parser("dis-akil-bagla")
    ma = a.add_parser("masaustu-ac")
    ma.add_argument("--python314", required=True)
    ph = a.add_parser("platform-hazirla")
    ph.add_argument("--python314", default="")
    bc = a.add_parser("beceri")
    bc.add_argument("islem", choices=["liste", "kur", "guncelle", "kaldir", "denetle", "anthropic"])
    bc.add_argument("ad", nargs="?")
    bc.add_argument("--evet", action="store_true", help="güvenilen kaynakta (anthropics) onay sorma")
    a.add_parser("medya-hazirla")
    ms = a.add_parser("mcp-sunucu")      # 2.0: OpenCode'un kendisi başlatır
    ms.add_argument("--is", dest="is_id", default="")
    ms.add_argument("--klasor", default="")
    ms.add_argument("--kisa", default="")      # 2.5: tam tarifiyle gösterilecek araçlar
    ms.add_argument("--profil", default="genis")      # 2.1: işin türüne göre araç alt kümesi
    ol = a.add_parser("olc")
    ol.add_argument("--tekrar", type=int, default=3)
    ol.add_argument("--gorevler", nargs="*")
    ol.add_argument("--kollar", nargs="*")
    ig = a.add_parser("ilk-gun")      # 2.1: gerçek donanımda ilk gün ölçümü (ILK-GUN.cmd)
    ig.add_argument("--yalniz", nargs="*")
    a.add_parser("bagla-kaldir")
    ay = a.add_parser("ayar-yaz")      # kurulum: ayarı dosyadan alır (boru ve tırnak sorunu olmasın)
    ay.add_argument("dosya")
    a.add_parser("bagli-mi")
    a.add_parser("telefon-koprusu")      # 2.5.7: ESP32 kartına yazılım yükler, telefonla eşleştirir
    a.add_parser("anayasa")      # 2.3: olmazsa olmaz dokuz kabiliyeti gerçekten çalıştırarak dener
    g = p.parse_args(argv)
    if g.komut in ("sinav", "olc", "ilk-gun", "ayar-bul", "mtp-dene"):
        ayar.pencere_donmasin()
    if g.komut == "mcp-sunucu":      # stdout MCP konuşmasına ayrılmış: günlük kurulmadan doğrudan
        from .bilgin_mcp import calistir as mcp_calistir
        mcp_calistir(g.is_id, g.klasor or ".", profil=g.profil, kisa=[x for x in g.kisa.split(",") if x] or None)
        return 0
    if g.komut == "ayar-yaz":
        from pathlib import Path
        yama = json.loads(Path(g.dosya).read_bytes().decode("utf-8").lstrip("\ufeff"))
        if not isinstance(yama, dict) or not yama:
            raise ValueError("ayar dosyası boş ya da bozuk")
        m = yama.get("model") or {}
        if "bayraklar" in m and not (isinstance(m["bayraklar"], list) and all(isinstance(x, str) for x in m["bayraklar"]) and isinstance(m.get("dosya"), str)):
            raise ValueError("model ayarı beklenen biçimde değil: %r" % m)
        ayar.yaz(yama)
        json.loads(ayar.AYAR_DOSYA.read_text(encoding="utf-8"))      # yazılan gerçekten okunabiliyor mu
        print("ayar yazıldı: %s" % ayar.AYAR_DOSYA)
        return 0
    if g.komut == "anayasa":
        from . import anayasa
        return 1 if anayasa.yaz(lambda m: print(m, flush=True)) else 0
    if g.komut == "bagli-mi":
        return 0 if ayar.gizli_oku("isci.anahtar") else 1
    ayar.klasorleri_hazirla()
    from .isci import gunluk_kur
    gunluk_kur()

    if g.komut in (None, "calis"):
        from .isci import Isci
        i = Isci()
        try:
            return i.calis()
        except KeyboardInterrupt:
            i.dur()
            return 0

    if g.komut == "eslestir":
        from .depo import Depo, DepoHata
        from .isci import Isci, ag_bilgisi
        kod = g.kod or input("Depo'daki 8 haneli kodu yazın: ").strip()
        try:
            b = ag_bilgisi()
            Depo().eslestir(kod, dict(b, surum=SURUM, bilgisayar=ayar.windows_surum()))
            print("✔ Bağlandı. Bu bilgisayar artık Depo → Asistan sayfasında görünür.")
            return 0
        except DepoHata as h:
            print("✘ Bağlanamadı: %s" % h)
            return 1

    if g.komut == "bagla-kaldir":
        ayar.gizli_sil("isci.anahtar")
        print("Bağlantı anahtarı bu bilgisayardan silindi. (Depo'dan da kaldırabilirsiniz: Asistan → ··· → Bağlantıyı kaldır)")
        return 0

    if g.komut == "mtp-dene":
        from .model import mtp_dene
        r = mtp_dene()
        print("✔ Seçilen hızlandırıcı: %s ileri tahmin (%s)" % (r["secilen"], r["neden"]) if r["ok"] else "– %s" % r["neden"])
        return 0

    if g.komut == "ayar-bul":
        from .model import ayar_bul
        r = ayar_bul()
        if r["ok"]:
            print("\n✔ Seçilen: %s — üretim %.1f / sn, okuma %.0f / sn" % (r["secilen"]["ad"], r["secilen"]["uretim_tps"], r["secilen"]["okuma_tps"]))
            return 0
        print("\n✘ Hiçbir ayar çalışmadı. Ayrıntı: %s" % (ayar.GUNLUK / "model-sunucu.log"))
        return 1

    if g.komut == "durum":
        from . import beceri, kodcu
        from .llm import Model
        from .model import Sunucu, bellek_mb, nvidia
        a_ = ayar.oku()
        print(json.dumps({"surum": SURUM, "kok": str(ayar.KOK), "bagli": bool(ayar.gizli_oku("isci.anahtar")), "model": a_["model"],
                          "danisman": a_["danisman"]["kip"], "ekran_karti": nvidia(), "bellek": bellek_mb(),
                          "model_sunucu_acik": Sunucu().calisiyor_mu(), "model_cevap": Model().hazir_mi(),
                          "kod_ajani": kodcu.yol() or "kurulu değil",
                          "hazir_araclar": {ad: ("açık" if t.get("etkin") else "kapalı") for ad, t in (a_.get("mcp", {}).get("sunucular") or {}).items()},
                          "beceri_sayisi": len(beceri.katalog()), "anayasa": ["%s: %s" % (b, h) for _, b, h in __import__("bilgin_ekip.anayasa", fromlist=["x"]).denetle() if h] or "9/9"},
                         ensure_ascii=False, indent=2))
        return 0

    if g.komut == "dene":
        from .ajan import Ekip
        from .araclar import Baglam
        from .danisman import Danisman
        from .llm import Model
        from .model import Sunucu
        sun = Sunucu()
        if not sun.hazirla("ana"):
            print("Model başlatılamadı:", sun.son_hata[-500:])
            return 1
        m = Model()

        def onay(soru, ayrinti=""):
            if g.evet:
                print("  [onay: evet] %s" % soru)
                return True
            return True if input("\n🔐 %s\n%s\nOnaylıyor musunuz? (e/h): " % (soru, ayrinti)).strip().lower().startswith("e") else None
        iid = "dene-" + time.strftime("%Y%m%d-%H%M%S")
        b = Baglam(iid, ayar.ISLER / iid, olay=lambda x, t="adim": print("  " + x) or False, onay_islevi=onay)
        r = Ekip(m, Danisman(m, sun)).calistir({"id": iid, "metin": g.metin, "tur": g.tur}, b)
        print("\n=== %s ===\n%s\n" % (r["durum"], r["sonuc"]))
        if r.get("danisma"):
            print("Danışma dosyası: %s" % (b.calisma / "DANISMA.md"))
        return 0

    if g.komut == "gemini":
        import getpass
        from . import medya
        print("YouTube özeti için Google Gemini anahtarı (aistudio.google.com/apikey adresinden ÜCRETSİZ alınır).")
        print("Yalnız ücretsiz kullanım: günde en çok %d özet. Gönderilen video bağlantısını Google işler." % ((ayar.oku().get("gemini") or {}).get("gunluk_sinir") or 20))
        print("Kapatmak için hiçbir şey yazmadan Enter'a basın.")
        k = getpass.getpass("Anahtarı yapıştırın (ekranda görünmez): ").strip()
        if not k:
            ayar.gizli_sil("gemini.anahtar")
            ayar.yaz({"gemini": {"etkin": False}})
            print("YouTube özeti KAPATILDI; anahtar silindi.")
            return 0
        try:
            l = medya._gemini("/models", None, k, 30).get("models", [])
        except Exception as e:      # noqa: BLE001
            print("✘ Anahtar doğrulanamadı: %s" % e)
            return 1
        ayar.gizli_yaz("gemini.anahtar", k)
        ayar.yaz({"gemini": {"etkin": True}})
        print("✔ Anahtar doğrulandı (%d model görünüyor), kaydedildi. YouTube özeti AÇIK." % len(l))
        return 0

    if g.komut == "telegram-ac":
        import getpass
        from . import telegram
        print("Telegram'dan iş verme. 1) Telegram'da @BotFather'a yazın, /newbot ile kendinize bir bot açın.")
        print("2) BotFather'ın verdiği jetonu (token) aşağıya yapıştırın. Ekranda görünmez. Boş bırakırsanız Telegram kanalı KAPANIR.")
        t = getpass.getpass("Bot jetonu: ").strip()
        if not t:
            ayar.yaz({"telegram": {"etkin": False, "izinli": []}})
            ayar.gizli_sil("telegram.token")
            print("Telegram kanalı kapatıldı.")
            return 0
        ayar.gizli_yaz("telegram.token", t)
        try:
            ben = telegram._cagir("getMe", {}, 20)
        except Exception as e:      # noqa: BLE001
            print("✘ Jeton çalışmadı: %s" % e)
            return 1
        kod = telegram.bagla_kodu_uret()
        ayar.yaz({"telegram": {"etkin": True}})
        print("\n✔ Bot: @%s" % ben.get("username"))
        print("3) Telefonda Telegram'da @%s botunu açın ve şunu yazın:   /bagla %s" % (ben.get("username"), kod))
        print("   (Asıl bilgisayar çalışıyorsa 1 dakika içinde «Bağlandı» cevabı gelir. Bu kod bir kez geçerlidir.)")
        return 0

    if g.komut == "bulut-ac":
        import getpass
        import urllib.request
        from . import bulut
        print("Ücretsiz bulut havuzu (FreeLLMAPI) bağlanıyor.")
        print("FreeLLMAPI panelini açın (http://127.0.0.1:3001), sağlayıcı anahtarlarınızı orada girin ve «birleşik anahtar»ı kopyalayın.")
        k = getpass.getpass("Birleşik anahtar (ekranda görünmez; boş bırakırsanız bulut KAPANIR): ").strip()
        if not k:
            ayar.yaz({"bulut": {"etkin": False}})
            ayar.gizli_sil("bulut.anahtar")
            print("Bulut kapatıldı; her iş yerel modelle yapılır.")
            return 0
        ayar.gizli_yaz("bulut.anahtar", k)
        try:
            r = urllib.request.Request(bulut.ayarlar()["adres"].rstrip("/") + "/v1/models", headers={"Authorization": "Bearer " + k})
            with urllib.request.urlopen(r, timeout=20) as c:
                n = len(json.loads(c.read().decode("utf-8")).get("data") or [])
        except Exception as e:      # noqa: BLE001
            print("✘ FreeLLMAPI'ye ulaşılamadı (%s). Program açık mı? Anahtar kaydedildi ama bulut kapalı kaldı." % e)
            return 1
        ayar.yaz({"bulut": {"etkin": True}})
        print("✔ Bağlandı: %d model. Gizli olmayan metin işleri (özet, çeviri, haber) artık buluta da gidebilir." % n)
        return 0

    if g.komut == "dis-akil-kur":
        from . import platform_kur
        r = platform_kur.dis_akil_kur()
        return 0 if any(r.values()) else 2

    if g.komut == "dis-akil-bagla":
        from . import platform_kur
        platform_kur.dis_akil_bagla()
        return 0

    if g.komut == "masaustu-ac":
        from . import platform_kur
        return 0 if platform_kur.masaustu_ac(g.python314) else 2

    if g.komut == "platform-hazirla":
        from . import platform_kur
        print("Kod ajanı, hazır araçlar ve beceriler hazırlanıyor (bir kez; 2-5 dk)…")
        r = platform_kur.hepsi(py314=g.python314 or None)
        hata = [k for k, (d, _) in r.items() if d == "hata"]
        print("SONUÇ: %s" % ("TAMAM" if not hata else "EKSİK: " + ", ".join(hata)))
        return 0 if not hata else 2

    if g.komut == "beceri":
        from . import beceri, pazar

        def onay(o):
            print("\n— %s  (%s, commit %s)" % (o["ad"], o["kaynak"], o["commit"][:10]))
            print("  Lisans: %s · %d dosya, %d KB · %s" % (o["lisans"], o["dosya"], o["boyut_kb"], "güvenilen kaynak" if o["guvenilen"] else "GÜVENİLMEYEN KAYNAK"))
            print("  Ne işe yarar: %s" % o["aciklama"])
            for y, n, s_ in o["bulgular"][:12]:
                print("  ⚠ %s: %s → …%s…" % (y, n, s_))
            if o["guvenilen"] and g.evet and not o["bulgular"]:
                return True
            if o["guvenilen"]:
                return input("  Kurulsun mu? (E/H): ").strip().upper().startswith("E")
            return input("  Güvenilmeyen kaynak. Kurmak için KABUL yazın: ").strip() == "KABUL"
        try:
            if g.islem == "liste":
                k = pazar.kilit_oku()["beceriler"]
                for ad, x in sorted(beceri.katalog().items()):
                    kl = k.get(ad)
                    print("- %s%s\n    %s" % (ad, (" [%s @ %s, %s]" % (kl["kaynak"], kl["commit"][:10], kl["lisans"])) if kl else "", x["aciklama"][:160]))
            elif g.islem == "anthropic":      # seçkin Anthropic becerileri (Apache-2.0): belge, beceri üretme, MCP, web testi, tasarım
                for ad in pazar.ANTHROPIC_SECKIN:
                    try:
                        for r in pazar.kur("anthropic:" + ad, onay=onay):
                            print("  %s %s" % ("✔ kuruldu" if r["kuruldu"] else "– kurulmadı", r["ad"]))
                    except pazar.PazarHata as h:
                        print("  ✘ %s: %s" % (ad, h))
            elif g.islem == "kur":
                for r in pazar.kur(g.ad, onay=onay):
                    print("  %s %s" % ("✔ kuruldu" if r["kuruldu"] else "– kurulmadı", r["ad"]))
            elif g.islem == "guncelle":
                print(pazar.guncelle(g.ad, lambda o: (print("  eklenen %s / silinen %s / değişen %s" % (o["eklenen"], o["silinen"], o["degisen"])) or
                                                     input("  Güncellensin mi? (E/H): ").strip().upper().startswith("E"))))
            elif g.islem == "kaldir":
                print("Çöpe taşındı: %s" % pazar.kaldir(g.ad))
            elif g.islem == "denetle":
                for ad, d in pazar.denetle():
                    print("%s %s%s" % ("✔" if not d else "✘", ad, (" — değişen: %s" % ", ".join(d)) if d else ""))
        except pazar.PazarHata as h:
            print("✘ %s" % h)
            return 1
        return 0

    if g.komut == "medya-hazirla":
        from . import medya
        from faster_whisper import WhisperModel
        print("Ses tanıma modeli indiriliyor / denetleniyor…")
        WhisperModel((ayar.oku().get("medya") or {}).get("whisper", "large-v3-turbo"), device="cpu", compute_type="int8",
                     download_root=str(ayar.KOK / "modeller" / "whisper"))
        print("Türkçe ses (seslendirme) indiriliyor / denetleniyor…")
        medya._piper_model()
        print("ffmpeg: %s" % medya.ffmpeg())
        print("Yazı okuyucu (OCR) hazırlanıyor…")
        import tempfile

        from PIL import Image, ImageDraw
        with tempfile.TemporaryDirectory() as g:
            im = Image.new("RGB", (400, 120), "white")
            ImageDraw.Draw(im).text((20, 40), "BILGIN 2026", fill="black")
            im = im.resize((1200, 360))
            im.save(g + "/d.png")
            print("  OCR denemesi: %s" % (medya.ocr(g + "/d.png") or "okunamadı"))
        print("✔ Medya hazır.")
        return 0

    if g.komut == "telefon-koprusu":
        from .gorusme import kur
        return kur()
    if g.komut == "sinav":
        from .sinav import calistir
        return calistir(g.adlar)
    if g.komut == "olc":
        from .olc import calistir as olc_calistir
        return olc_calistir(g.gorevler, g.tekrar, g.kollar)
    if g.komut == "ilk-gun":
        from .ilk_gun import calistir as ig_calistir
        ig_calistir(g.yalniz)
        return 0
    return 0


def _hatayi_birak():
    """Durma nedeni ekranda kaybolmasın: kur.ps1 bunu kurulum raporuna ekler."""
    import traceback
    m = traceback.format_exc()
    print(m, file=sys.stderr)
    try:
        ayar.GUNLUK.mkdir(parents=True, exist_ok=True)
        (ayar.GUNLUK / "komut-hata.txt").write_text(m[-3000:], encoding="utf-8")
    except OSError:
        pass


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:      # noqa: BLE001
        _hatayi_birak()
        sys.exit(1)
