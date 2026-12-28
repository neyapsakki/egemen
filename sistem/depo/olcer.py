"""2.4 — Sıcaklık kaydı: mayalama dolabı, soğuk oda, fırın için küçük ölçer (ESP32) dakikada bir değer yollar; Depo saklar, sınır aşılınca ya da ölçer susunca telefona haber verir.

GÜVENLİK: Ölçerin anahtarı (olc_…) yalnız KENDİ değerini yazabilir; hiçbir şeyi okuyamaz, notlara / dosyalara ulaşamaz. Anahtar yalnız kurulurken bir kez gösterilir, Depo'da özeti durur.
Alarm iki ardışık ölçümle verilir (kapı açılıp kapanınca boşuna çalmasın). Kayıt 400 gün saklanır."""
import asyncio
import hashlib
import math
import secrets
import time
from datetime import datetime, timedelta

from . import vt

SEMA = """
CREATE TABLE IF NOT EXISTS olcer (id INTEGER PRIMARY KEY, ad TEXT NOT NULL, birim TEXT NOT NULL DEFAULT '°C', alt REAL, ust REAL, ozet TEXT NOT NULL UNIQUE, son REAL, son_zaman TEXT, disari INTEGER NOT NULL DEFAULT 0, durum TEXT NOT NULL DEFAULT 'bekliyor', olusturma TEXT NOT NULL, silindi TEXT);
CREATE TABLE IF NOT EXISTS olcer_kayit (id INTEGER PRIMARY KEY, olcer_id INTEGER NOT NULL, zaman TEXT NOT NULL, deger REAL NOT NULL);
CREATE INDEX IF NOT EXISTS olcer_kayit_z ON olcer_kayit(olcer_id, zaman);
"""
_TABLO, F = set(), "%Y-%m-%d %H:%M:%S"
SUSTU_DK = 30


class Hata(Exception):
    pass


def tablolar():
    p = vt.dosya()
    if p in _TABLO:
        return
    with vt._KILIT:
        vt.ac_kilitsiz().executescript(SEMA)
    _TABLO.add(p)


def _sayi(x, ad, bos=True):
    if x in (None, "") and bos:
        return None
    try:
        v = float(str(x).replace(",", "."))
    except ValueError:
        v = math.nan
    if not math.isfinite(v) or abs(v) > 1e6:
        raise Hata("%s sayı olmalı." % ad)
    return v


def ekle(ad, alt, ust, birim, kim):
    tablolar()
    ad, alt, ust = str(ad or "").strip()[:40], _sayi(alt, "En az"), _sayi(ust, "En çok")
    if not ad:
        raise Hata("Bir ad yazın (ör. Soğuk oda).")
    if alt is not None and ust is not None and alt >= ust:
        raise Hata("«En az», «En çok»tan küçük olmalı.")
    a = "olc_" + secrets.token_urlsafe(24)
    with vt.Islem() as c:
        c.execute("INSERT INTO olcer (ad, birim, alt, ust, ozet, olusturma) VALUES (?, ?, ?, ?, ?, ?)", (ad, str(birim or "°C").strip()[:8], alt, ust, hashlib.sha256(a.encode()).hexdigest(), vt.simdi()))
        i = c.execute("SELECT last_insert_rowid()").fetchone()[0]
        vt.gecmis_yaz(c, kim, "olcer_ekle", "olcer:%d" % i, ayrinti={"ad": ad})
    return i, a


def duzelt(oid, ad, alt, ust, kim):
    o = _al(oid)
    ad, alt, ust = str(ad or "").strip()[:40] or o["ad"], _sayi(alt, "En az"), _sayi(ust, "En çok")
    if alt is not None and ust is not None and alt >= ust:
        raise Hata("«En az», «En çok»tan küçük olmalı.")
    with vt.Islem() as c:
        c.execute("UPDATE olcer SET ad = ?, alt = ?, ust = ?, disari = 0 WHERE id = ?", (ad, alt, ust, o["id"]))
        vt.gecmis_yaz(c, kim, "olcer_duzelt", "olcer:%d" % o["id"], ayrinti={"ad": ad, "alt": alt, "ust": ust})


def sil(oid, kim):
    o = _al(oid)
    with vt.Islem() as c:
        c.execute("UPDATE olcer SET silindi = ? WHERE id = ?", (vt.simdi(), o["id"]))
        vt.gecmis_yaz(c, kim, "olcer_sil", "olcer:%d" % o["id"])


def _al(oid):
    tablolar()
    o = vt.tek("SELECT * FROM olcer WHERE id = ? AND silindi IS NULL", int(oid))
    if not o:
        raise Hata("Ölçer bulunamadı.")
    return o


def _y(v, birim):
    return ("%.1f" % v).replace(".", ",") + " " + birim


def _haber(o, baslik, metin):
    from . import bildirim as BL
    BL.herkese({"baslik": baslik, "metin": metin, "id": None, "adres": "/#olcer/%d" % o["id"], "etiket": "olcer-%d" % o["id"]})


def yaz(anahtar, deger):
    """Ölçerden gelen değer. Dakikada birden sık gelen kaydedilmez (alarm yine işler)."""
    tablolar()
    if not str(anahtar or "").startswith("olc_"):
        return None
    o = vt.tek("SELECT * FROM olcer WHERE ozet = ? AND silindi IS NULL", hashlib.sha256(str(anahtar).encode()).hexdigest())
    if not o:
        return None
    v = _sayi(deger, "Değer", False)
    if o["birim"] == "°C" and (v == 85 and (o["son"] is None or abs(o["son"] - 85) > 5) or v <= -127):      # DS18B20 bozuk okuma kodları
        raise Hata("Ölçer bozuk değer yolladı (%g); kablosunu denetleyin." % v)
    dis = o["alt"] is not None and v < o["alt"] or o["ust"] is not None and v > o["ust"]
    n = o["disari"] + 1 if dis else 0
    d = "alarm" if n >= 2 or dis and o["durum"] == "alarm" else "iyi" if not dis else o["durum"] if o["durum"] != "sustu" else "iyi"
    s = datetime.now()
    with vt.Islem() as c:
        r = c.execute("SELECT MAX(zaman) AS z FROM olcer_kayit WHERE olcer_id = ?", (o["id"],)).fetchone()
        if not r["z"] or (s - datetime.strptime(r["z"], F)).total_seconds() >= 50:
            c.execute("INSERT INTO olcer_kayit (olcer_id, zaman, deger) VALUES (?, ?, ?)", (o["id"], s.strftime(F), v))
        c.execute("UPDATE olcer SET son = ?, son_zaman = ?, disari = ?, durum = ? WHERE id = ?", (v, s.strftime(F), min(n, 99), d, o["id"]))
    if d == "alarm" and o["durum"] != "alarm":
        _haber(o, "%s: %s" % (o["ad"], _y(v, o["birim"])), "%s sınırın dışında (%s)." % ("Sıcaklık" if o["birim"] == "°C" else "Değer", " – ".join(_y(x, o["birim"]) for x in (o["alt"], o["ust"]) if x is not None)))
    elif d == "iyi" and o["durum"] in ("alarm", "sustu"):
        _haber(o, "%s normale döndü" % o["ad"], _y(v, o["birim"]))
    return {"durum": d}


def liste():
    tablolar()
    return [{k: o[k] for k in ("id", "ad", "birim", "alt", "ust", "son", "son_zaman", "durum")} for o in vt.oku("SELECT * FROM olcer WHERE silindi IS NULL ORDER BY ad")]


def ayrinti(oid, saat=24):
    """Grafik için en çok 300 nokta (her dilimin ortalaması ile en düşük / en yüksek değeri)."""
    o, saat = _al(oid), min(max(int(saat or 24), 1), 24 * 31)
    s = datetime.now()
    l = vt.oku("SELECT zaman, deger FROM olcer_kayit WHERE olcer_id = ? AND zaman >= ? ORDER BY zaman", o["id"], (s - timedelta(hours=saat)).strftime(F))
    dl, k = saat * 3600 / 300, {}
    for r in l:
        z = datetime.strptime(r["zaman"], F)
        k.setdefault(int((z - s).total_seconds() // dl), []).append(r["deger"])
    v = [r["deger"] for r in l]
    return {"olcer": {a: o[a] for a in ("id", "ad", "birim", "alt", "ust", "son", "son_zaman", "durum")}, "saat": saat, "nokta": [[round(a * dl / 3600, 3), round(sum(x) / len(x), 2), min(x), max(x)] for a, x in sorted(k.items())],
            "ozet": {"en_az": min(v), "en_cok": max(v), "ortalama": round(sum(v) / len(v), 2), "olcum": len(v), "disarida": sum(1 for x in v if o["alt"] is not None and x < o["alt"] or o["ust"] is not None and x > o["ust"])} if v else None}


def csv(oid):
    """Denetimde gösterilecek döküm (Excel'de açılır)."""
    o = _al(oid)
    return o["ad"], "\ufeffZaman;%s (%s)\r\n" % (o["ad"].replace(";", ","), o["birim"]) + "".join("%s;%s\r\n" % (r["zaman"], str(round(r["deger"], 2)).replace(".", ",")) for r in vt.oku("SELECT zaman, deger FROM olcer_kayit WHERE olcer_id = ? ORDER BY zaman", o["id"]))


def bakim():
    """Susan ölçeri haber verir, 400 günden eskiyi siler."""
    tablolar()
    e = (datetime.now() - timedelta(minutes=SUSTU_DK)).strftime(F)
    for o in vt.oku("SELECT * FROM olcer WHERE silindi IS NULL AND son_zaman IS NOT NULL AND son_zaman < ? AND durum <> 'sustu'", e):
        with vt.Islem() as c:
            c.execute("UPDATE olcer SET durum = 'sustu', disari = 0 WHERE id = ?", (o["id"],))
        _haber(o, "%s: ölçüm gelmiyor" % o["ad"], "Son değer %s, %s. Elektriği ya da interneti kesilmiş olabilir." % (_y(o["son"], o["birim"]), o["son_zaman"][11:16]))
    with vt.Islem() as c:
        c.execute("DELETE FROM olcer_kayit WHERE zaman < ?", ((datetime.now() - timedelta(days=400)).strftime(F),))


async def zamanlayici():
    def tur():
        from . import dugme
        if dugme.acik("olcer"):
            with vt.ana():
                bakim()
    while True:
        await asyncio.sleep(300)
        try:
            await asyncio.to_thread(tur)
        except Exception:      # noqa: BLE001
            pass


def arduino(adres, anahtar):
    """ESP32 + DS18B20 için hazır program. Wi-Fi adı ve parolası karta yazılır, Depo'ya gelmez."""
    return """// Depo sıcaklık ölçeri: ESP32 + DS18B20 (veri ucu GPIO4, 4,7 kΩ direnç 3,3 V'a)
// Arduino IDE: kart «ESP32 Dev Module»; kütüphaneler: OneWire, DallasTemperature
#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <HTTPClient.h>
#include <OneWire.h>
#include <DallasTemperature.h>

const char* WIFI_AD     = "WIFI-ADI";      // <- değiştirin
const char* WIFI_PAROLA = "WIFI-PAROLASI"; // <- değiştirin
const char* ADRES   = "%s/v1/olcum";
const char* ANAHTAR = "%s";

OneWire hat(4);
DallasTemperature sensor(&hat);
unsigned long son = 0;

void setup() {
  Serial.begin(115200);
  sensor.begin();
  WiFi.mode(WIFI_STA);
  WiFi.setAutoReconnect(true);
  WiFi.begin(WIFI_AD, WIFI_PAROLA);
}

void loop() {
  if (son != 0 && millis() - son < 60000UL) { delay(50); return; }
  son = millis();
  if (WiFi.status() != WL_CONNECTED) { WiFi.reconnect(); delay(5000); }
  sensor.requestTemperatures();
  float c = sensor.getTempCByIndex(0);
  if (c == DEVICE_DISCONNECTED_C) { Serial.println("Sensor yok"); return; }
  WiFiClientSecure agac;
  agac.setInsecure();      // bağlantı şifreli; sertifika denetlenmez (anahtar yalnız bu ölçerin değerini yazabilir)
  HTTPClient h;
  h.setTimeout(15000);
  h.begin(agac, ADRES);
  h.addHeader("Content-Type", "application/json");
  h.addHeader("Authorization", String("Bearer ") + ANAHTAR);
  int k = h.POST(String("{\\"deger\\":") + String(c, 2) + "}");
  Serial.printf("%%.2f C -> %%d\\n", c, k);
  h.end();
}
""" % (adres.rstrip("/"), anahtar)
