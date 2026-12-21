"""2.0 — Tek gecelik ölçüm: YENİ motor (tek ajan + test kapısı + kademe merdiveni) ile ESKİ dört rollü zinciri gerçek işlerde yarıştırır.

    python -m bilgin_ekip olc                (OLC.cmd çift tık; bilgisayar gece açık kalsın)
    python -m bilgin_ekip olc --tekrar 2 --gorevler python-hata-duzelt zam-hesabi

Kurallar (araştırma 21.12.2026):
* Her görev her kolda 3 kez koşulur (tek koşu gürültüdür). Görevler karışık sırayla döner (saat / ısınma etkisi dağılsın).
* Başarıyı ajanın göremediği GİZLİ test belirler (sınavın denetleyicisi). Ajan bu testi hiçbir aşamada görmez.
* Dış danışma (Claude / Gemini) ölçüm boyunca kapalı: iki kol da yalnız yerel modelle yarışır; kotanız harcanmaz.
* Altyapı hatası (model sunucusu düştü vb.) başarısızlık sayılmaz, ayrıca sayılır.
* Karar kuralı: kollar arasında 2 görevden küçük fark = fark yok → daha hızlı kol kazanır.
Yarıda kalırsa yeniden çalıştırınca kaldığı yerden devam eder (sonuclar.json)."""
import json
import random
import shutil
import statistics
import time

from . import SURUM, ayar

# 2.1 kolları: yeni = 2.1 motoru (Kademe 1 düşünme «low»); yeni_high = aynı motor, Kademe 1 «high» (low gerçekten yetiyor mu);
# ikinci = 2.1 motoru, ikinci model (ör. Qwen3.6-35B-A3B; ayarlıysa); eski = dört rollü zincir (2.0 öncesi)
ZOR = ["python-hata-duzelt", "python-hata-ayikla", "zam-hesabi", "json-gunluk", "csv-temizle", "excel-ciro", "pdf-siparis", "dosya-duzenle"]
KOLLAR = ["yeni", "yeni_high", "eski"]
KOL_AD = {"yeni": "YENİ motor (low)", "yeni_high": "YENİ motor (high)", "ikinci": "YENİ motor · ikinci model", "eski": "ESKİ zincir"}


def calistir(gorev_adlari=None, tekrar=3, kollar=None):
    from . import dis_akil, sinav
    from .ajan import Ekip
    from .araclar import Baglam
    from .danisman import Danisman
    from .llm import Model
    from .model import Sunucu, nvidia
    from .motor import Motor
    dis_akil.otomatik_danis = lambda *a, **k: None      # ölçümde dış danışma yok (adil kıyas, kota harcanmaz)
    kollar = kollar or (KOLLAR + (["ikinci"] if ayar.oku()["model"].get("ikinci_dosya") else []))
    from . import govde
    ajan_varsayilan = govde.BUTCE["ajan"]
    sun = Sunucu()
    if not sun.hazirla("ana"):
        print("Model başlatılamadı:", sun.son_hata[-400:])
        return 1
    m = Model(kurtar=lambda: sun.baslat("ana"))
    gorevler = {g["ad"]: g for g in sinav.GOREVLER}
    adlar = [a for a in (gorev_adlari or ZOR) if a in gorevler and _uygun(gorevler[a])]
    kok = ayar.KOK / "olcum"
    kok.mkdir(parents=True, exist_ok=True)
    dosya = kok / "sonuclar.json"
    sonuc = json.loads(dosya.read_text(encoding="utf-8")) if dosya.is_file() else []
    yapilan = {(x["gorev"], x["kol"], x["tekrar"]) for x in sonuc}
    plan = [(a, k, t) for t in range(1, tekrar + 1) for a in adlar for k in kollar]
    random.Random(21122026).shuffle(plan)
    t_bas = time.time()
    for i, (ad, kol, t) in enumerate(plan, 1):
        if (ad, kol, t) in yapilan:
            continue
        g = gorevler[ad]
        kl = kok / "isler" / ("%s_%s_%d" % (ad, kol, t))
        if kl.exists():
            shutil.rmtree(kl, ignore_errors=True)
        kl.mkdir(parents=True)
        g["hazirla"](kl)
        print("\n[%d/%d] %s · %s · tekrar %d" % (i, len(plan), ad, kol, t), flush=True)
        b = Baglam("olc-%s-%s-%d" % (ad, kol, t), kl, olay=lambda x, tur="adim": print("   " + x[:150], flush=True) or False,
                   onay_islevi=lambda s, a="": True)
        b.model = m
        is_ = {"id": b.is_id, "metin": g["metin"], "tur": g["tur"], "_sinav": True}
        t0 = time.time()
        altyapi = False
        try:
            govde.BUTCE["ajan"] = ("high", 8192, 16384) if kol == "yeni_high" else ajan_varsayilan
            if not sun.hazirla("ikinci" if kol == "ikinci" else "ana"):
                raise RuntimeError("model açılamadı: %s" % sun.son_hata[-200:])
            if kol == "eski":
                r = Ekip(m, Danisman(m, sun)).calistir(is_, b)
            else:
                r = Motor(sun, m).calistir(is_, b)
        except Exception as e:      # noqa: BLE001
            r = {"durum": "basarisiz", "sonuc": "%s: %s" % (type(e).__name__, e)}
            altyapi = True
        sure = time.time() - t0
        try:
            ok, not_ = g["denetle"](kl, r.get("sonuc", ""))
        except Exception as e:      # noqa: BLE001
            ok, not_ = False, "denetim hatası: %s" % e
        mo = r.get("motor") or {}
        altyapi = altyapi or mo.get("durma_nedeni") == "altyapi_hatasi" or "Model hatası" in str(r.get("sonuc", ""))[:300] \
            or "Modele ulaşılamadı" in str(r.get("sonuc", ""))[:300]
        sonuc.append({"gorev": ad, "kol": kol, "tekrar": t, "gecti": bool(ok), "elle": ok is None, "sure_sn": round(sure),
                      "durum": r.get("durum"), "bitti_dedi": r.get("durum") in ("dogrulandi", "cevap"), "altyapi": altyapi,
                      "kademe": mo.get("kademe"), "durma": mo.get("durma_nedeni"), "not": str(not_)[:300],
                      "kanit": mo.get("kanit"), "gpu_wh": mo.get("gpu_wh"), "uretim": (mo.get("vekil") or {}).get("uretim"),
                      "bozuk_arguman": (mo.get("vekil") or {}).get("bozuk_arguman"),
                      "yabanci_harf": any("yabancı harf" in str(x) for x in (r.get("dogrulama") or "").splitlines() if "✘" in x)})
        dosya.write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")
        print("   → %s (%d sn)%s" % ("GEÇTİ" if ok else "KALDI", sure, " [altyapı hatası]" if altyapi else ""), flush=True)
    govde.BUTCE["ajan"] = ajan_varsayilan
    rapor = rapor_yaz(sonuc, kollar, adlar, tekrar, time.time() - t_bas, nvidia() or {})
    (kok / ("OLCUM-RAPORU_%s.md" % time.strftime("%d-%m_%H%M"))).write_text(rapor, encoding="utf-8")
    print("\n" + rapor.split("## Görev görev")[0])
    print("Rapor: %s" % kok)
    return 0


def _uygun(g):
    import importlib.util
    gerekli = g.get("gerekli")
    if gerekli and not any(shutil.which(x) for x in ((gerekli,) if isinstance(gerekli, str) else gerekli)):
        return False
    if any(not importlib.util.find_spec(x) for x in g.get("gerekli_py", ())):
        return False
    return not (g.get("kosul") and not g["kosul"]())


def rapor_yaz(sonuc, kollar, adlar, tekrar, toplam_sn, gpu):
    def kol_ozet(k):
        x = [s for s in sonuc if s["kol"] == k and not s["altyapi"]]
        gecen = [s for s in x if s["gecti"]]
        coz = {a for a in adlar if sum(1 for s in x if s["gorev"] == a and s["gecti"]) * 2 > sum(1 for s in x if s["gorev"] == a)}
        return {"kosu": len(x), "gecen": len(gecen), "cozdugu": coz,
                "medyan_sn": round(statistics.median([s["sure_sn"] for s in gecen])) if gecen else None,
                "yalanci": sum(1 for s in x if s["bitti_dedi"] and not s["gecti"]),
                "wh": round(sum(s["gpu_wh"] for s in gecen if isinstance(s.get("gpu_wh"), (int, float))) / max(1, len(gecen)), 2) if gecen else None,
                "yabanci": sum(1 for s in x if s.get("yabanci_harf")), "bozuk": sum(s.get("bozuk_arguman") or 0 for s in x),
                "altyapi": sum(1 for s in sonuc if s["kol"] == k and s["altyapi"])}
    oz = {k: kol_ozet(k) for k in kollar}
    md = ["# Bilgin Ekip — Tek gecelik ölçüm raporu", "",
          "- Tarih: %s · Bilgin Ekip %s · model: %s · ekran kartı: %s" % (time.strftime("%d.%m.%Y %H:%M"), SURUM,
                                                                        ayar.oku()["model"].get("ad"), gpu.get("ad") or "-"),
          "- %d görev × %d tekrar × %d kol · toplam süre %d sa %02d dk" % (len(adlar), tekrar, len(kollar), toplam_sn // 3600, toplam_sn % 3600 // 60),
          "- Başarıyı ajanın görmediği gizli test belirledi. Dış danışma kapalıydı.", "", "## Sonuç", ""]
    for k in kollar:
        o = oz[k]
        md.append("- **%s**: %d/%d koşu geçti · çoğunlukla çözdüğü görev: %d/%d · geçen koşu başına medyan süre: %s · "
                  "«bitti dedi ama testte kaldı»: %d · yabancı harf: %d · bozuk araç çağrısı: %d · geçen iş başına enerji: %s · "
                  "altyapı hatası (sayılmadı): %d" % (
                      KOL_AD.get(k, k), o["gecen"], o["kosu"], len(o["cozdugu"]), len(adlar),
                      ("%d dk %02d sn" % (o["medyan_sn"] // 60, o["medyan_sn"] % 60)) if o["medyan_sn"] is not None else "-", o["yalanci"],
                      o["yabanci"], o["bozuk"], ("%.1f Wh" % o["wh"]) if o["wh"] is not None else "-", o["altyapi"]))
    if "yeni" in oz and "eski" in oz:
        a, b_ = oz["yeni"]["cozdugu"], oz["eski"]["cozdugu"]
        md += ["", "- Yalnız YENİ'nin çözdüğü: %s" % (", ".join(sorted(a - b_)) or "yok"),
               "- Yalnız ESKİ'nin çözdüğü: %s" % (", ".join(sorted(b_ - a)) or "yok")]
        fark = len(a) - len(b_)
        if not a and not b_:
            karar = "İki kol da hiçbir görevi çözemedi → sorun motorda değil, model / ayarda olabilir (DURUM.cmd ile modeli kontrol edin)."
        elif abs(fark) < 2:
            hiz = {k: oz[k]["medyan_sn"] or 10 ** 9 for k in ("yeni", "eski")}
            kazan = min(hiz, key=hiz.get)
            karar = "Fark 2 görevden küçük → anlamlı fark yok; daha hızlı olan **%s** kullanılsın." % ("YENİ motor" if kazan == "yeni" else "ESKİ zincir")
        else:
            karar = "**%s** açıkça daha iyi (%+d görev)." % ("YENİ motor" if fark > 0 else "ESKİ zincir", fark)
        md += ["", "**Karar:** " + karar]
    if "yeni" in oz and "yeni_high" in oz:
        a, h = oz["yeni"], oz["yeni_high"]
        if len(h["cozdugu"]) - len(a["cozdugu"]) >= 2:
            md.append("- Kademe 1 düşünme: **high** açıkça daha iyi (%+d görev) → ayar.json'da değiştirilmesi önerilir." % (len(h["cozdugu"]) - len(a["cozdugu"])))
        else:
            md.append("- Kademe 1 düşünme: **low** yeterli (high ile fark 2 görevden küçük); low daha hızlı, kalsın.")
    if "ikinci" in oz and "yeni" in oz:
        md.append("- İkinci model: %d görev (ana model: %d)." % (len(oz["ikinci"]["cozdugu"]), len(oz["yeni"]["cozdugu"])))
    md += ["", "## Görev görev", ""]
    for ad in adlar:
        md.append("### %s" % ad)
        for k in kollar:
            x = [s for s in sonuc if s["gorev"] == ad and s["kol"] == k]
            md.append("- %s: %s" % (k, " · ".join("%s %ds%s" % ("✔" if s["gecti"] else "✘", s["sure_sn"],
                                                              (" k%s" % s["kademe"]) if s.get("kademe") else "") for s in x) or "-"))
        md.append("")
    return "\n".join(md)
