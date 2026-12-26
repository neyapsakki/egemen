"""Zamanlanmış görevler — ör. «her sabah 07:45 sabah bülteni». İşçi, saati gelince Depo'da kendisi iş açar (sonuç telefona / Telegram'a gelir).
Görevler ayar.json → "zamanli" listesinde: {"ad", "saat": "07:45", "gunler": "her_gun" | "hafta_ici" | [0..6], "metin", "tur", "etkin"}.
Bilgisayar o saatte kapalıysa açıldığında bir kez çalışır; saatinin üstünden 3 saatten çok geçtiyse o gün atlanır (2.5.4: gece
23:00'te ilk bağlantıda sabah bülteni başlamış, sorular onun arkasında beklemişti). Komut değil, yalnız iş metni çalıştırılır (OpenClaw'daki zamanlanmış görev
açığı bu sınırla oluşmaz)."""
import json
import logging
import time

from . import ayar

log = logging.getLogger("ekip.zamanli")
GECIKME_DK = 180
KAYIT = lambda: ayar.KOK / "zamanli-son.json"      # noqa: E731

SABAH_BULTENI = {
    "ad": "Sabah bülteni", "saat": "07:45", "gunler": "her_gun", "tur": "arastirma", "etkin": True,
    "metin": ("SABAH BÜLTENİ: Şu haber kaynaklarının son 24 saatteki haberlerini web_oku ile oku: https://www.aa.com.tr/tr/rss/default?cat=guncel , "
              "https://feeds.bbci.co.uk/turkce/rss.xml , https://rss.dw.com/xml/rss-tur-all . En önemli 10 haberi 1-2 cümleyle, "
              "kaynak bağlantısıyla özetle. Un, buğday, ekmek, enerji, akaryakıt, döviz, asgari ücret gibi bir fırını ilgilendiren haberleri "
              "«Fırını ilgilendirenler» başlığıyla ayrıca yaz. Uydurma; okuyamadığın kaynağı belirt. Notlara ekleme, yalnız cevap olarak yaz."),
}


def gorevler():
    a = ayar.oku()
    if "zamanli" not in a:      # ilk kurulumda sabah bülteni hazır gelir (ayardan kapatılır)
        ayar.yaz({"zamanli": [SABAH_BULTENI]})
        return [SABAH_BULTENI]
    return [dict(g, metin=str(g.get("metin") or "").replace(". metin_isle ile en önemli", ". En önemli")) for g in a.get("zamanli") or [] if isinstance(g, dict)]      # 2.5.8: eski bülten sözünde ajanda olmayan bir araç adı geçiyordu


def _gun_uygun(g, t):
    gunler = g.get("gunler", "her_gun")
    if gunler == "her_gun":
        return True
    if gunler == "hafta_ici":
        return t.tm_wday < 5
    return isinstance(gunler, list) and t.tm_wday in gunler


def zamani_gelenler(simdi=None):
    t = time.localtime(simdi or time.time())
    bugun = time.strftime("%Y-%m-%d", t)
    try:
        son = json.loads(KAYIT().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        son = {}
    l = []
    for g in gorevler():
        if not g.get("etkin") or not _gun_uygun(g, t):
            continue
        try:
            sa, dk = [int(x) for x in str(g.get("saat", "")).split(":")]
        except ValueError:
            continue
        if 0 <= (t.tm_hour * 60 + t.tm_min) - (sa * 60 + dk) <= GECIKME_DK and son.get(g["ad"]) != bugun:
            l.append(g)
    return l, son, bugun


def denetle(depo, simdi=None):
    l, son, bugun = zamani_gelenler(simdi)
    for g in l:
        try:
            iid = depo.is_ekle(g["metin"], g.get("tur") or "otomatik", "zamanli")
            log.info("zamanlanmış görev açıldı: %s → iş %s", g["ad"], iid)
            from . import telegram      # Telegram bağlıysa sonuç oraya da gelsin (ör. sabah bülteni)
            t = telegram.ayarlar()
            if t["etkin"] and t["izinli"]:
                e = telegram._esleme()
                e[str(iid)] = t["izinli"][0]
                telegram.ESLEME().write_text(json.dumps(e), encoding="utf-8")
        except Exception as h:      # noqa: BLE001 — Depo'ya ulaşılamadı: bir sonraki turda yeniden dener
            log.warning("zamanlanmış görev açılamadı (%s): %s", g["ad"], h)
            continue
        son[g["ad"]] = bugun
        KAYIT().write_text(json.dumps(son, ensure_ascii=False), encoding="utf-8")
    return len(l)
