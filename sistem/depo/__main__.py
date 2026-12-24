"""python -m depo                 → programı çalıştırır (5800: tünel, 5801: ev/dükkân ağı https)
python -m depo kullanici       → ilk kullanıcıyı / yeni parolayı ekrandan sorar (parola hiçbir yere yazılmaz)
python -m depo kok <klasör>    → veri kökünü (10 TB diskteki BilginDepo klasörü) kurar
python -m depo cf-anahtar      → Cloudflare DNS anahtarını ekrandan sorar (gizli; ekranda görünmez)
python -m depo denetim         → kurulum denetimi (ekran kartı, model, disk, kapılar) → denetim-sonuc.txt"""
import asyncio
import getpass
import json
import os
import ssl
import sys
import time
import uuid

from . import ayar


def _cuda_dll_yollari():
    """Windows: ekran kartı kütüphaneleri (pip ile gelen nvidia-cublas / nvidia-cudnn) venv içindedir; Python'a yerleri söylenir."""
    if not ayar.WINDOWS:
        return
    import glob
    import site
    for sp in site.getsitepackages():
        for b in glob.glob(os.path.join(sp, "nvidia", "*", "bin")):
            try:
                os.add_dll_directory(b)
                os.environ["PATH"] = b + os.pathsep + os.environ.get("PATH", "")
            except OSError:
                pass


_cuda_dll_yollari()


def _oncelik_dusur():
    """Bütün süreç «normalin altı» öncelikte: işlemci gerektiğinde Korgun önce gelir."""
    if ayar.WINDOWS:
        try:
            import ctypes
            ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x00004000)
        except Exception:      # noqa: BLE001
            pass
    else:
        try:
            os.nice(5)
        except OSError:
            pass


def kok_kur(yol_):
    yol_ = os.path.abspath(yol_)
    os.makedirs(yol_, exist_ok=True)
    isaret = os.path.join(yol_, ".bilgin-depo")
    if os.path.exists(isaret):
        with open(isaret, encoding="utf-8") as f:
            kimlik = json.load(f)["kimlik"]
    else:
        kimlik = uuid.uuid4().hex
        with open(isaret, "w", encoding="utf-8") as f:
            json.dump({"kimlik": kimlik, "kuruldu": time.strftime("%Y-%m-%d %H:%M:%S"), "program": ayar.AD}, f)
    for k in (ayar.KLASOR_NOT, ayar.KLASOR_BLOG, ayar.KLASOR_DOSYA, ayar.KLASOR_SES, ayar.KLASOR_KORGUN, ayar.KLASOR_SISTEM, ayar.KLASOR_COP):
        os.makedirs(os.path.join(yol_, k), exist_ok=True)
    with open(os.path.join(ayar.PROGRAM, "depo-kok.txt"), "w", encoding="utf-8") as f:
        f.write(yol_ + "\n" + kimlik + "\n")
    if ayar.WINDOWS:
        try:
            import ctypes
            for k in (ayar.KLASOR_SISTEM, ayar.KLASOR_COP, ".bilgin-depo"):
                ctypes.windll.kernel32.SetFileAttributesW(os.path.join(yol_, k), 0x02)      # gizli
        except Exception:      # noqa: BLE001
            pass
    print("Veri kökü:", yol_)


def kullanici():
    from . import kimlik as K, vt
    vt.ac()
    ad = input("  Kullanıcı adı: ").strip()
    while True:
        p1 = getpass.getpass("  Parola (en az 8 karakter; yazarken görünmez): ")
        p2 = getpass.getpass("  Parola (yeniden): ")
        if len(p1) >= 8 and p1 == p2:
            break
        print("  Parolalar uyuşmuyor ya da 8 karakterden kısa. Yeniden deneyin.")
    var = vt.tek("SELECT id FROM kullanici WHERE ad = ?", ad)
    if var:
        K.parola_degistir(var["id"], p1)
        print("  Parola değiştirildi. Bütün cihazlar bir kez yeniden giriş yapacak.")
    else:
        K.kullanici_ekle(ad, p1)
        print("  Kullanıcı oluşturuldu.")


def cf_anahtar():
    from . import yerel_ag
    a = getpass.getpass("  Cloudflare anahtarı (yapıştırın; ekranda görünmez) ve Enter: ").strip()
    if len(a) < 20:
        print("  Anahtar çok kısa; kaydedilmedi.")
        return
    try:
        cf = yerel_ag.Cloudflare(a)
        cf.zone()
    except Exception as h:      # noqa: BLE001
        print("  Anahtar denendi ama bilgin.biz.tr alanına erişemedi:", str(h)[:200])
        print("  Kaydedilmedi. Anahtarın «Zone - DNS - Edit» izni ve bilgin.biz.tr alanı seçili olmalı.")
        return
    yerel_ag.anahtar_yaz(_gizli_klasor(), a)
    print("  Anahtar doğrulandı ve kaydedildi (yalnız bu laptopta, gizli klasörde).")


def _gizli_klasor():
    k = os.path.join(ayar.PROGRAM, "gizli")
    os.makedirs(k, exist_ok=True)
    return k


def denetim():
    """Kurulumdan sonra: ekran kartı gerçekten çalışıyor mu, model yerinde mi, 30 sn konuşma kaç saniyede yazılıyor (gerçek ölçüm)."""
    s = ["DENETIM %s" % time.strftime("%d.%m.%Y %H:%M:%S"), "Veri koku: %s (hazir: %s)" % (ayar.kok(), ayar.kok_hazir())]
    try:
        import ctranslate2
        s.append("CTranslate2 %s · CUDA cihaz sayisi: %d" % (ctranslate2.__version__, ctranslate2.get_cuda_device_count()))
        if ctranslate2.get_cuda_device_count():
            s.append("Desteklenen hesap turleri (cuda): %s" % sorted(ctranslate2.get_supported_compute_types("cuda")))
    except Exception as h:      # noqa: BLE001
        s.append("CTranslate2 HATA: %s" % h)
    try:
        import numpy as np
        from . import ses, vt
        vt.ac()
        s.append("Model klasoru: %s (var: %s)" % (ses.model_klasoru(), os.path.isdir(ses.model_klasoru())))
        b = time.time()
        ses._yukle()
        s.append("Model yuklendi: %.1f sn · cihaz %s" % (time.time() - b, ses._DURUM["cihaz"]))
        ornek = os.path.join(ayar.PROGRAM, "kur", "deneme-tr.wav")
        if os.path.exists(ornek):
            import wave
            with wave.open(ornek) as w:
                x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
            for kesin in (False, True):
                b = time.time()
                p = ses._cevir(x, kesin=kesin)
                s.append("%s ceviri: %.1f sn ses → %.2f sn · metin: %s" % ("Son (dikkatli)" if kesin else "Canli", len(x) / 16000, time.time() - b,
                                                                      " ".join(t for _, _, t in p)[:300]))
    except Exception as h:      # noqa: BLE001
        s.append("SES HATA: %s: %s" % (type(h).__name__, str(h)[:400]))
    p = os.path.join(ayar.PROGRAM, "denetim-sonuc.txt")
    with open(p, "w", encoding="utf-8") as f:
        f.write("\n".join(s) + "\n")
    print("\n".join(s))


async def disk_uyanik():
    """1.3: 10 TB disk Windows tarafından uykuya alınınca ilk istek diskin dönmesini bekliyor (5–10 sn). Her 50 sn diske küçük bir yazı yazılır."""
    while True:
        await asyncio.sleep(50)
        try:
            if ayar.kok_hazir():
                def yaz():
                    p = os.path.join(ayar.kok(), ayar.KLASOR_SISTEM, "uyanik.txt")
                    with open(p, "w", encoding="utf-8") as f:
                        f.write(time.strftime("%Y-%m-%d %H:%M:%S"))
                        f.flush()
                        os.fsync(f.fileno())
                b = time.time()
                await asyncio.to_thread(yaz)
                if time.time() - b > 2:
                    ayar.olcum("disk", "uyanması bekledi", "%.1f sn" % (time.time() - b))
        except Exception:      # noqa: BLE001
            pass


async def calis():
    import uvicorn
    from . import ses, vt, web, yedek, yerel_ag
    _oncelik_dusur()
    from . import vt_tasi      # 2.0: SQLite ↔ PostgreSQL geçişi, istenmişse açılışta (kimse yazmıyorken)
    vt_tasi.acilis_isleri()
    if ayar.kok_hazir():
        vt.ac()
    app = web.uygulama()
    gizli = _gizli_klasor()
    sunucular = [uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=ayar.PORT_TUNEL, log_level="warning", proxy_headers=True,
                                               forwarded_allow_ips="127.0.0.1", ws_max_size=4 * 1024 * 1024, timeout_keep_alive=30))]
    sert, anahtar = yerel_ag.sert_yollari(gizli)
    yerel_sunucu = None
    if os.path.exists(sert) and os.path.exists(anahtar) and os.environ.get("DEPO_YEREL_AG") != "0":
        yerel_sunucu = uvicorn.Server(uvicorn.Config(app, host="0.0.0.0", port=ayar.PORT_YEREL, log_level="warning", ssl_certfile=sert,
                                                     ssl_keyfile=anahtar, ws_max_size=4 * 1024 * 1024, timeout_keep_alive=30))
        sunucular.append(yerel_sunucu)
    for s_ in sunucular:
        s_.install_signal_handlers = lambda: None
    # A kaydı + sertifika (anahtar yoksa hiçbir şey yapmaz). Sertifika yeni alınınca / yenilenince program kendini yeniden başlatır
    # (baslat.cmd döngüsü 5 sn sonra açar) ki 5801 yeni sertifikayla açılsın.
    yerel_ag.bakimci_baslat(gizli, sert_yenilendi=lambda: os._exit(0))
    gorevler = [asyncio.create_task(s_.serve()) for s_ in sunucular]
    gorevler.append(asyncio.create_task(yedek.zamanlayici()))
    gorevler.append(asyncio.create_task(ses.bosaltici()))
    from . import aktar, bildirim      # 1.1: hatırlatma bildirimleri, açılışta model ısınması, gelen kutusu
    gorevler.append(asyncio.create_task(bildirim.zamanlayici()))
    gorevler.append(asyncio.create_task(ses.acilista_isit()))
    gorevler.append(asyncio.create_task(ses.ssd_kopya()))      # 1.3.1
    gorevler.append(asyncio.create_task(ses.ofispc_izle()))    # 1.5.1: OfisPC açıkken büyük model kapalı
    gorevler.append(asyncio.create_task(aktar.gelen_dongusu()))
    from . import anlam, celiskiler, takip      # 2.1: fiyat / sayfa takibi, anlamıyla arama
    gorevler.append(asyncio.create_task(takip.zamanlayici()))
    gorevler.append(asyncio.create_task(anlam.zamanlayici()))
    gorevler.append(asyncio.create_task(celiskiler.zamanlayici()))
    from . import ekip, sozler      # 2.3: söz takibi; geceye bırakılan / bekleyen iş için uyandırma
    gorevler.append(asyncio.create_task(sozler.zamanlayici()))
    gorevler.append(asyncio.create_task(ekip.zamanlayici()))
    from . import ogren      # 2.3: günü gelen tekrarlar
    gorevler.append(asyncio.create_task(ogren.zamanlayici()))
    from . import kanun
    gorevler.append(asyncio.create_task(kanun.zamanlayici()))
    from . import olcer
    gorevler.append(asyncio.create_task(olcer.zamanlayici()))
    from . import asildisk      # 2.4.1: Asıl'ın bu diskteki alanı dolmaya yaklaşınca sorar
    gorevler.append(asyncio.create_task(asildisk.zamanlayici()))
    from . import guncelle      # 2.3: telefondan başlatılan güncellemenin sonucunu bildirir
    gorevler.append(asyncio.create_task(guncelle.acilis()))
    gorevler.append(asyncio.create_task(guncelle.oto_dongu()))      # 2.5.2: yalnız anahtar açıksa kurar
    from . import video      # 1.7: canlı TV listesi her gece kendiliğinden denenir (ilk açılışta liste yoksa 3 dk sonra)
    gorevler.append(asyncio.create_task(video.tv_zamanlayici()))
    gorevler.append(asyncio.create_task(video.havuz_isit()))      # 1.8.2: Keşfet / Kısa açılışta bekletmesin
    # 1.3.2 (işletme sahibi 15.12 16:20): 10 TB disk UYUYABİLİR (sürekli dönmesi diski yıpratır). Program ve ses modeli laptopun kendi diskinde.
    ayar.olcum("program", "açıldı", ayar.SURUM)
    print("Bilgin Depo %s calisiyor: http://127.0.0.1:%d%s" % (ayar.SURUM, ayar.PORT_TUNEL,
          (" · https://%s:%d" % (ayar.YEREL_AD, ayar.PORT_YEREL)) if yerel_sunucu else " · (yerel hizli yol: sertifika bekleniyor)"), flush=True)
    await asyncio.gather(*gorevler)


def main(argv):
    if len(argv) > 1 and argv[1] == "kok":
        return kok_kur(argv[2])
    if len(argv) > 1 and argv[1] == "kullanici":
        return kullanici()
    if len(argv) > 1 and argv[1] == "cf-anahtar":
        return cf_anahtar()
    if len(argv) > 1 and argv[1] == "denetim":
        return denetim()
    if len(argv) > 1 and argv[1] in ("pg-tasi", "pg-geri"):      # 2.0: SQLite ↔ Depo'nun kendi PostgreSQL'i (program kapalıyken)
        from . import vt_tasi
        try:
            vt_tasi.tasi() if argv[1] == "pg-tasi" else vt_tasi.geri_don()
            if argv[1] == "pg-tasi":
                vt_tasi.ayar_yaz()
                print("TASIMA TAMAM")
            return 0
        except Exception as h:      # noqa: BLE001
            print("TASIMA YAPILMADI: %s" % h)
            return 1
    asyncio.run(calis())


if __name__ == "__main__":
    sys.exit(main(sys.argv) or 0)
