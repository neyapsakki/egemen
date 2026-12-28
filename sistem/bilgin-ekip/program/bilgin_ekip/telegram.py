"""Telegram kanalı — telefondan Telegram'a yazılan mesaj iş olur, sonuç Telegram'a döner (araştırma 21.12.2026: OpenClaw / Hermes'in iyi
fikri, ama güvenli hâli). Bu bilgisayarda HİÇBİR KAPI AÇILMAZ: yalnız dışarıya doğru «uzun bekleme» (getUpdates) ile çalışır.
* Bot jetonunu kullanıcı kendisi girer (TELEGRAM-AC.cmd); gizli kasada «telegram.token».
* Yalnız «/bagla <kod>» ile bağlanmış Telegram hesaplarının mesajı kabul edilir; ötekiler yok sayılır.
* Onaylar yine Depo'dan (iki dokunuş) gelir; Telegram'dan onay verilmez.
* Not: mesajlar ve sonuç özetleri Telegram sunucularından geçer (gizli işler için Depo'yu kullanın)."""
import json
import logging
import secrets
import threading
import time
import urllib.parse
import urllib.request

from . import ayar

log = logging.getLogger("ekip.telegram")
API = "https://api.telegram.org/bot%s/%s"
ESLEME = lambda: ayar.KOK / "telegram-isler.json"      # noqa: E731 — iş no → sohbet no (sonuç oraya gider)


def ayarlar():
    v = {"etkin": False, "izinli": [], "bagla_kodu": ""}
    v.update(ayar.oku().get("telegram") or {})
    return v


def _cagir(yontem, veri=None, sure=70):
    t = ayar.gizli_oku("telegram.token")
    if not t:
        raise RuntimeError("Telegram jetonu yok (TELEGRAM-AC.cmd)")
    govde = urllib.parse.urlencode(veri or {}).encode() if veri is not None else None
    with urllib.request.urlopen(urllib.request.Request(API % (t, yontem), data=govde), timeout=sure) as c:
        j = json.loads(c.read().decode("utf-8"))
    if not j.get("ok"):
        raise RuntimeError(str(j.get("description"))[:200])
    return j.get("result")


def gonder(sohbet, metin):
    for i in range(0, min(len(metin), 12000), 3900):      # Telegram ileti sınırı 4096
        _cagir("sendMessage", {"chat_id": sohbet, "text": metin[i:i + 3900], "disable_web_page_preview": "true"}, 30)


def _esleme():
    try:
        return json.loads(ESLEME().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def is_bitti(iid, durum, sonuc, depo_adres=""):
    e = _esleme()
    sohbet = e.pop(str(iid), None)
    if not sohbet:
        return False
    ESLEME().write_text(json.dumps(e), encoding="utf-8")
    simge = {"dogrulandi": "✅", "cevap": "💬", "danisma": "⚠", "basarisiz": "❌", "iptal": "⏹"}.get(durum, "•")
    try:
        gonder(sohbet, "%s İş #%s bitti (%s)\n\n%s%s" % (simge, iid, durum, (sonuc or "")[:3000],
                                                       ("\n\nAyrıntı ve dosyalar: %s/#ekip/%s" % (depo_adres.rstrip("/"), iid)) if depo_adres else ""))
        return True
    except Exception as h:      # noqa: BLE001
        log.warning("Telegram'a sonuç gönderilemedi: %s", h)
        return False


class Kanal:
    def __init__(self, depo, durum_islevi=None):
        self.depo, self.durum_islevi = depo, durum_islevi
        self._dur = threading.Event()

    def baslat(self):
        if ayarlar()["etkin"] and ayar.gizli_oku("telegram.token"):
            threading.Thread(target=self._dongu, daemon=True, name="telegram").start()
            return True
        return False

    def _dongu(self):
        ofset, bekle = 0, 5
        while not self._dur.is_set():
            try:
                for u in _cagir("getUpdates", {"offset": ofset, "timeout": 50, "allowed_updates": '["message"]'}) or []:
                    ofset = u["update_id"] + 1
                    self.isle(u.get("message") or {})
                bekle = 5
            except Exception as h:      # noqa: BLE001 — internet yok / jeton yanlış: bekleyip yeniden dene
                log.warning("Telegram: %s", h)
                time.sleep(bekle)
                bekle = min(300, bekle * 2)

    def isle(self, m):
        sohbet = (m.get("chat") or {}).get("id")
        metin = (m.get("text") or m.get("caption") or "").strip()
        if not sohbet:
            return
        a = ayarlar()
        if metin.startswith("/bagla"):
            kod = metin.split(maxsplit=1)[1].strip() if len(metin.split()) > 1 else ""
            if a["bagla_kodu"] and secrets.compare_digest(kod, a["bagla_kodu"]):
                ayar.yaz({"telegram": {"izinli": sorted(set(a["izinli"]) | {sohbet}), "bagla_kodu": ""}})
                gonder(sohbet, "✔ Bağlandı. Bundan sonra buraya yazdığınız her mesaj Asıl bilgisayara iş olarak gider.\n"
                               "/durum — bilgisayarın durumu")
            return
        if sohbet not in a["izinli"]:
            return      # tanımadığı kişiye cevap bile vermez
        if m.get("photo") or m.get("document") or m.get("video") or m.get("voice"):
            gonder(sohbet, "Dosya / ses Telegram'dan alınmıyor; Depo → Asistan → 📎 ile ekleyin. (Yazılı mesajlar iş olur.)")
            if not metin:
                return
        if metin in ("/durum", "/start"):
            gonder(sohbet, self.durum_islevi() if self.durum_islevi else "Çalışıyor.")
            return
        if not metin:
            return
        try:
            iid = self.depo.is_ekle(metin, "otomatik", "telegram")
        except Exception as h:      # noqa: BLE001
            gonder(sohbet, "İş açılamadı: %s" % str(h)[:200])
            return
        e = _esleme()
        e[str(iid)] = sohbet
        ESLEME().write_text(json.dumps(e), encoding="utf-8")
        gonder(sohbet, "📥 İş #%s sıraya alındı. Bitince sonucu buraya yazacağım. Onay gerekirse Depo'ya bildirim gelir." % iid)


def bagla_kodu_uret():
    k = "%06d" % secrets.randbelow(10 ** 6)
    ayar.yaz({"telegram": {"bagla_kodu": k}})
    return k
